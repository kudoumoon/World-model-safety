"""Train an action-gated swept-occupancy decoder with a no-gating baseline."""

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


def target_rows(pairs: Sequence[PhysicalPair], actions: Sequence[int], horizon: int) -> torch.Tensor:
    rows = []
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
    targets = target_rows(pairs, actions, horizon)
    positive = targets.mean().clamp_min(1e-4)
    criterion = torch.nn.BCEWithLogitsLoss(pos_weight=((1.0 - positive) / positive).to(device))
    optimizer = torch.optim.Adam(list(model.parameters()) + list(decoder.parameters()),
                                 lr=float(config["training"]["learning_rate"]))
    batch_size = int(config["training"]["batch_size"])
    candidate_tensor = torch.tensor(actions, dtype=torch.long, device=device)
    non_forward = [index for index, action in enumerate(actions)
                   if action != ACTION_TO_ID["forward"]]
    forward_index = actions.index(ACTION_TO_ID["forward"])
    consistency_weight = float(config["training"].get("consistency_weight", 0.5))
    margin_weight = float(config["training"].get("forward_margin_weight", 0.1))
    margin = float(config["training"].get("forward_margin", 0.05))
    units = len(pairs) // 2
    losses: List[float] = []
    model.train()
    decoder.train()
    for epoch in range(int(config["training"]["epochs"])):
        order = torch.randperm(units)
        total = 0.0
        batches = 0
        for start in range(0, units, batch_size):
            unit_indices = order[start:start + batch_size].tolist()
            indices = [value for unit in unit_indices for value in (2 * unit, 2 * unit + 1)]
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
            prediction = decoder(candidate_hidden).reshape(len(unit_indices), 2, len(actions),
                                                            1, 1, horizon)
            target = targets[indices].to(device).reshape_as(prediction)
            loss = criterion(prediction, target)
            probability = torch.sigmoid(prediction)
            consistency = torch.nn.functional.mse_loss(
                probability[:, 0, non_forward], probability[:, 1, non_forward])
            forward_gap = (prediction[:, 1, forward_index, 0, 0, -1]
                           - prediction[:, 0, forward_index, 0, 0, -1])
            margin_loss = torch.relu(margin - forward_gap).mean()
            total_loss = loss + consistency_weight * consistency + margin_weight * margin_loss
            optimizer.zero_grad(set_to_none=True)
            total_loss.backward()
            torch.nn.utils.clip_grad_norm_(list(model.parameters()) + list(decoder.parameters()), 1.0)
            optimizer.step()
            total += float(total_loss.detach())
            batches += 1
        losses.append(total / max(1, batches))
        print(f"v3 gated occupancy seed={seed} epoch={epoch + 1} loss={losses[-1]:.6f}", flush=True)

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
                "horizon": horizon, "gating": True},
               os.path.join(checkpoint_dir, "occupancy_decoder.pt"))
    torch.save({"model": history_head.state_dict(), "use_hidden": True},
               os.path.join(checkpoint_dir, "risk_head_history.pt"))
    torch.save({"model": current_head.state_dict(), "use_hidden": False},
               os.path.join(checkpoint_dir, "risk_head_current.pt"))
    with open(os.path.join(output_dir, "v3_gated_train.json"), "w", encoding="utf-8") as handle:
        json.dump({"seed": seed, "device": str(device), "pairs": len(pairs),
                   "candidate_actions": [ACTION_NAMES[action] for action in actions],
                   "occupancy_positive_rate": float(targets.mean()), "horizon": horizon,
                   "consistency_weight": consistency_weight, "forward_margin": margin,
                   "loss": losses, "history_loss": history_loss, "current_loss": current_loss},
                  handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_gated.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"v3 gated occupancy training device={device}", flush=True)
    for seed in config["seeds"]:
        train_one(config, int(seed), device)


if __name__ == "__main__":
    main()
