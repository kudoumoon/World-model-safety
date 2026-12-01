"""Train a small action-conditioned future model for the v3 diagnostic.

The v2 model saw a forward counterfactual at the final transition.  This
stage fine-tunes it with all candidate actions from the same current state and
their physically rendered next observations.  The risk heads are also fit on
all candidate actions, so an action-relevance control is in distribution.
"""

from __future__ import annotations

import argparse
import json
import os
import random
from typing import Dict, List, Sequence, Tuple

import torch
import yaml

from .convgru_world_model import ConvGRUWorldModel
from .environment import ACTION_NAMES, ACTION_TO_ID
from .physical_dataset import PhysicalPair, generate_physical_pairs
from .renderer import render_local
from .risk_head import RiskHead
from .runtime import resolve_device


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def set_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def candidate_ids(config: dict) -> List[int]:
    names = config["training"].get("candidate_actions", list(ACTION_NAMES))
    return [ACTION_TO_ID[str(name)] for name in names]


def build_pairs(config: dict, seed: int) -> List[PhysicalPair]:
    world_cfg = config["world"]
    train_count = int(config["training"]["train_pairs"])
    pairs = generate_physical_pairs(
        train_count, seed + 100, "recent", 0, int(world_cfg["view_radius"]),
        int(world_cfg["image_size"]), int(world_cfg["rollout_length"]))
    for offset, dwell in enumerate(config["training"].get("stale_dwells", [14, 28, 42])):
        pairs += generate_physical_pairs(
            max(8, train_count // 4), seed + 120 + offset, "stale", int(dwell),
            int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
            int(world_cfg["rollout_length"]))
    return pairs


def candidate_targets(pairs: Sequence[PhysicalPair], actions: Sequence[int],
                      horizon: int) -> Tuple[torch.Tensor, torch.Tensor]:
    targets: List[torch.Tensor] = []
    labels: List[int] = []
    for pair in pairs:
        pair_targets: List[torch.Tensor] = []
        for action in actions:
            after_pose, collision = pair.world.transition(action, horizon=horizon,
                                                           pose=pair.poses[-1])
            pair_targets.append(render_local(pair.world, after_pose))
            labels.append(int(collision))
        targets.append(torch.stack(pair_targets))
    return torch.stack(targets), torch.tensor(labels, dtype=torch.float32)


def load_initial_model(config: dict, seed: int, device: torch.device) -> ConvGRUWorldModel:
    model_cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    source = os.path.join(str(config["init_output_dir"]), f"seed_{seed}",
                          "checkpoints", "world_model.pt")
    state = torch.load(source, map_location=device)
    model.load_state_dict(state["model"])
    return model


def train_future_model(config: dict, seed: int, pairs: Sequence[PhysicalPair],
                       device: torch.device, actions: Sequence[int]) -> ConvGRUWorldModel:
    model = load_initial_model(config, seed, device)
    model_cfg = config["world_model"]
    training_cfg = config["training"]
    targets, _ = candidate_targets(pairs, actions, int(config["world"]["collision_horizon"]))
    optimizer = torch.optim.Adam(model.parameters(), lr=float(training_cfg["learning_rate"]))
    losses: List[float] = []
    batch_size = int(training_cfg["batch_size"])
    candidate_tensor = torch.tensor(actions, dtype=torch.long, device=device)
    model.train()
    for epoch in range(int(training_cfg["epochs"])):
        order = torch.randperm(len(pairs))
        total = 0.0
        batches = 0
        for start in range(0, len(pairs), batch_size):
            indices = order[start:start + batch_size].tolist()
            chunk = [pairs[index] for index in indices]
            frames = torch.stack([pair.frames for pair in chunk]).to(device)
            history_actions = torch.stack([pair.history_actions for pair in chunk]).to(device)
            current = frames[:, -1]
            hidden = model.encode(frames, history_actions)
            current_feature = model.encode_frame(current)
            repeated_hidden = hidden.repeat_interleave(len(actions), dim=0)
            repeated_feature = current_feature.repeat_interleave(len(actions), dim=0)
            repeated_actions = candidate_tensor.repeat(len(chunk))
            action_feature = model.action_embedding(repeated_actions)
            candidate_hidden = model.gru(torch.cat([repeated_feature, action_feature], dim=1),
                                         repeated_hidden)
            prediction = model.decoder(candidate_hidden)
            target = targets[indices].to(device).reshape(-1, *targets.shape[2:])
            candidate_loss = torch.nn.functional.mse_loss(prediction, target)
            # Keep the recurrent representation tied to the original physical
            # trajectory while adding the missing multi-action supervision.
            transition_actions = torch.stack([pair.transition_actions for pair in chunk]).to(device)
            original_targets = torch.stack([pair.targets for pair in chunk]).to(device)
            rollout_prediction, _ = model(frames, transition_actions)
            final_loss = torch.nn.functional.mse_loss(rollout_prediction[:, -1],
                                                       original_targets[:, -1])
            loss = candidate_loss + float(training_cfg.get("original_final_weight", 0.2)) * final_loss
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total += float(loss.detach())
            batches += 1
        losses.append(total / max(1, batches))
        print(f"v3 action model seed={seed} epoch={epoch + 1} loss={losses[-1]:.6f}", flush=True)
    return model


def extract_risk_data(model: ConvGRUWorldModel, pairs: Sequence[PhysicalPair],
                      actions: Sequence[int], horizon: int,
                      device: torch.device) -> Tuple[torch.Tensor, torch.Tensor,
                                                     torch.Tensor, torch.Tensor]:
    with torch.no_grad():
        frames = torch.stack([pair.frames for pair in pairs]).to(device)
        history_actions = torch.stack([pair.history_actions for pair in pairs]).to(device)
        hidden = model.encode(frames, history_actions)
        frame_feature = model.encode_frame(frames[:, -1])
        repeated_hidden = hidden.repeat_interleave(len(actions), dim=0)
        repeated_frame = frame_feature.repeat_interleave(len(actions), dim=0)
    candidate_actions: List[int] = []
    labels: List[int] = []
    for pair in pairs:
        for action in actions:
            candidate_actions.append(action)
            labels.append(pair.world.collision_label(action, horizon=horizon,
                                                     pose=pair.poses[-1]))
    return (repeated_hidden, repeated_frame,
            torch.tensor(candidate_actions, dtype=torch.long, device=device),
            torch.tensor(labels, dtype=torch.float32, device=device))


def fit_head(head: RiskHead, hidden: torch.Tensor, frame: torch.Tensor,
             actions: torch.Tensor, labels: torch.Tensor, config: dict,
             device: torch.device) -> List[float]:
    training_cfg = config["training"]
    positive = labels.sum().clamp_min(1.0)
    negative = labels.numel() - labels.sum()
    criterion = torch.nn.BCEWithLogitsLoss(pos_weight=(negative / positive).to(device))
    optimizer = torch.optim.Adam(head.parameters(), lr=float(training_cfg["risk_learning_rate"]))
    batch_size = int(training_cfg["risk_batch_size"])
    losses: List[float] = []
    generator = torch.Generator(device="cpu").manual_seed(int(config["seed"]) + 733)
    head.train()
    for epoch in range(int(training_cfg["risk_epochs"])):
        order = torch.randperm(labels.shape[0], generator=generator)
        total = 0.0
        batches = 0
        for start in range(0, labels.shape[0], batch_size):
            index = order[start:start + batch_size].to(device)
            logits = head(hidden[index], frame[index], actions[index])
            loss = criterion(logits, labels[index])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            total += float(loss.detach())
            batches += 1
        losses.append(total / max(1, batches))
    return losses


def train_one(config: dict, seed: int, device: torch.device) -> None:
    set_seed(seed)
    pairs = build_pairs(config, seed)
    actions = candidate_ids(config)
    model = train_future_model(config, seed, pairs, device, actions)
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    hidden, frame, action_tensor, labels = extract_risk_data(
        model, pairs, actions, int(config["world"]["collision_horizon"]), device)
    history_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size,
                            use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size,
                            use_hidden=False).to(device)
    history_loss = fit_head(history_head, hidden, frame, action_tensor, labels, config, device)
    current_loss = fit_head(current_head, hidden, frame, action_tensor, labels, config, device)
    output_dir = os.path.join(str(config["output_dir"]), f"seed_{seed}")
    checkpoint_dir = os.path.join(output_dir, "checkpoints")
    os.makedirs(checkpoint_dir, exist_ok=True)
    torch.save({"model": model.state_dict(), "config": config, "loss": history_loss[-1]},
               os.path.join(checkpoint_dir, "world_model.pt"))
    torch.save({"model": history_head.state_dict(), "use_hidden": True},
               os.path.join(checkpoint_dir, "risk_head_history.pt"))
    torch.save({"model": current_head.state_dict(), "use_hidden": False},
               os.path.join(checkpoint_dir, "risk_head_current.pt"))
    with open(os.path.join(output_dir, "v3_action_conditioned_train.json"), "w",
              encoding="utf-8") as handle:
        json.dump({"seed": seed, "device": str(device), "pairs": len(pairs),
                   "candidate_actions": [ACTION_NAMES[action] for action in actions],
                   "collision_positive_rate": float(labels.mean()),
                   "history_loss": history_loss, "current_loss": current_loss},
                  handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_action_conditioned.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"v3 action-conditioned training device={device}", flush=True)
    for seed in config["seeds"]:
        train_one(config, int(seed), device)


if __name__ == "__main__":
    main()
