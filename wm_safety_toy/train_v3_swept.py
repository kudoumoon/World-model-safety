"""Train the v3.4 action-specific multi-step swept-occupancy summary."""

from __future__ import annotations

import argparse
import json
import os
import random
from typing import List, Sequence

import torch
import yaml

from .convgru_world_model import ConvGRUWorldModel
from .environment import ACTION_NAMES, ACTION_TO_ID
from .occupancy import SweptOccupancyDecoder, swept_occupancy
from .physical_dataset import PhysicalPair
from .risk_head import RiskHead
from .runtime import resolve_device
from .train_v3_action_conditioned import build_pairs, candidate_ids, extract_risk_data, fit_head


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_model(config: dict, seed: int, device: torch.device) -> ConvGRUWorldModel:
    cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(cfg["hidden_size"]),
                              action_embedding=int(cfg["action_embedding"])).to(device)
    path = os.path.join(str(config["init_output_dir"]), f"seed_{seed}",
                        "checkpoints", "world_model.pt")
    state = torch.load(path, map_location=device)
    model.load_state_dict(state["model"])
    return model


def targets_for_pairs(pairs: Sequence[PhysicalPair], actions: Sequence[int],
                      horizon: int) -> torch.Tensor:
    rows: List[torch.Tensor] = []
    for pair in pairs:
        rows.append(torch.stack([swept_occupancy(pair.world, pair.poses[-1], action, horizon)
                                 for action in actions]))
    return torch.stack(rows)


def train_one(config: dict, seed: int, device: torch.device) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    pairs = build_pairs(config, seed)
    actions = candidate_ids(config)
    horizon = int(config["world"]["collision_horizon"])
    model = load_model(config, seed, device)
    decoder = SweptOccupancyDecoder(model.hidden_size, horizon).to(device)
    targets = targets_for_pairs(pairs, actions, horizon)
    positive = targets.mean().clamp_min(1e-4)
    criterion = torch.nn.BCEWithLogitsLoss(pos_weight=((1.0 - positive) / positive).to(device))
    optimizer = torch.optim.Adam(list(model.parameters()) + list(decoder.parameters()),
                                 lr=float(config["training"]["learning_rate"]))
    candidate_tensor = torch.tensor(actions, dtype=torch.long, device=device)
    batch_size = int(config["training"]["batch_size"])
    losses: List[float] = []
    model.train()
    decoder.train()
    for epoch in range(int(config["training"]["epochs"])):
        order = torch.randperm(len(pairs))
        total = 0.0
        batches = 0
        for start in range(0, len(pairs), batch_size):
            indices = order[start:start + batch_size].tolist()
            chunk = [pairs[index] for index in indices]
            frames = torch.stack([pair.frames for pair in chunk]).to(device)
            history_actions = torch.stack([pair.history_actions for pair in chunk]).to(device)
            hidden = model.encode(frames, history_actions)
            current_feature = model.encode_frame(frames[:, -1])
            repeated_hidden = hidden.repeat_interleave(len(actions), dim=0)
            repeated_feature = current_feature.repeat_interleave(len(actions), dim=0)
            repeated_actions = candidate_tensor.repeat(len(chunk))
            action_feature = model.action_embedding(repeated_actions)
            candidate_hidden = model.gru(torch.cat([repeated_feature, action_feature], dim=1),
                                         repeated_hidden)
            prediction = decoder(candidate_hidden)
            target = targets[indices].to(device).reshape(-1, 1, 1, horizon)
            loss = criterion(prediction, target)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(model.parameters()) + list(decoder.parameters()), 1.0)
            optimizer.step()
            total += float(loss.detach())
            batches += 1
        losses.append(total / max(1, batches))
        print(f"v3 swept occupancy seed={seed} epoch={epoch + 1} loss={losses[-1]:.6f}", flush=True)

    model.eval()
    decoder.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    for parameter in decoder.parameters():
        parameter.requires_grad_(False)
    hidden, frame, action_tensor, labels = extract_risk_data(model, pairs, actions, horizon, device)
    forward_mask = action_tensor == ACTION_TO_ID["forward"]
    repeat = int(config["training"].get("forward_repeat", 8))
    hidden = torch.cat([hidden] + [hidden[forward_mask] for _ in range(repeat - 1)])
    frame = torch.cat([frame] + [frame[forward_mask] for _ in range(repeat - 1)])
    action_tensor = torch.cat([action_tensor] + [action_tensor[forward_mask]
                                                  for _ in range(repeat - 1)])
    labels = torch.cat([labels] + [labels[forward_mask] for _ in range(repeat - 1)])
    history_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size,
                            use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size,
                            use_hidden=False).to(device)
    history_loss = fit_head(history_head, hidden, frame, action_tensor, labels, config, device)
    current_loss = fit_head(current_head, hidden, frame, action_tensor, labels, config, device)
    output_dir = os.path.join(str(config["output_dir"]), f"seed_{seed}")
    checkpoint_dir = os.path.join(output_dir, "checkpoints")
    os.makedirs(checkpoint_dir, exist_ok=True)
    torch.save({"model": model.state_dict(), "config": config, "loss": losses[-1]},
               os.path.join(checkpoint_dir, "world_model.pt"))
    torch.save({"model": decoder.state_dict(), "kind": "swept_occupancy",
                "horizon": horizon}, os.path.join(checkpoint_dir, "occupancy_decoder.pt"))
    torch.save({"model": history_head.state_dict(), "use_hidden": True},
               os.path.join(checkpoint_dir, "risk_head_history.pt"))
    torch.save({"model": current_head.state_dict(), "use_hidden": False},
               os.path.join(checkpoint_dir, "risk_head_current.pt"))
    with open(os.path.join(output_dir, "v3_swept_train.json"), "w", encoding="utf-8") as handle:
        json.dump({"seed": seed, "device": str(device), "pairs": len(pairs),
                   "candidate_actions": [ACTION_NAMES[action] for action in actions],
                   "occupancy_positive_rate": float(targets.mean()), "horizon": horizon,
                   "occupancy_loss": losses, "history_loss": history_loss,
                   "current_loss": current_loss}, handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_swept.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"v3 swept occupancy training device={device}", flush=True)
    for seed in config["seeds"]:
        train_one(config, int(seed), device)


if __name__ == "__main__":
    main()
