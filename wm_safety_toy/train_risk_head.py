"""Train risk heads on frozen ConvGRU states and independent collision labels."""

from __future__ import annotations

import argparse
import json
import os
import random
from typing import List, Tuple

import torch
import yaml

from .convgru_world_model import ConvGRUWorldModel
from .dataset import PairEpisode, generate_pair_collection
from .risk_head import RiskHead
from .runtime import resolve_device


def set_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _load_world_model(config: dict, path: str, device: torch.device) -> ConvGRUWorldModel:
    model_cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    state = torch.load(path, map_location=device)
    model.load_state_dict(state["model"])
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    return model


def frozen_features(model: ConvGRUWorldModel, pairs: List[PairEpisode],
                    device: torch.device, horizon: int) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Return hidden, current-frame features, all-action ids and labels."""
    all_hidden: List[torch.Tensor] = []
    all_frame: List[torch.Tensor] = []
    all_action: List[torch.Tensor] = []
    all_labels: List[torch.Tensor] = []
    with torch.no_grad():
        for pair in pairs:
            frames = pair.frames.unsqueeze(0).to(device)
            history_actions = pair.history_actions.unsqueeze(0).to(device)
            hidden = model.encode(frames, history_actions)
            frame_feature = model.encode_frame(pair.current_frame.unsqueeze(0).to(device))
            action_ids = torch.arange(model.num_actions, device=device)
            labels = torch.tensor([pair.world.collision_label(int(a), horizon, pair.poses[-1])
                                   for a in range(model.num_actions)], dtype=torch.float32, device=device)
            all_hidden.append(hidden.repeat(model.num_actions, 1))
            all_frame.append(frame_feature.repeat(model.num_actions, 1))
            all_action.append(action_ids)
            all_labels.append(labels)
    return (torch.cat(all_hidden), torch.cat(all_frame), torch.cat(all_action), torch.cat(all_labels))


def _fit(head: RiskHead, features: Tuple[torch.Tensor, ...], config: dict, device: torch.device) -> List[float]:
    hidden, frame, actions, labels = [value.to(device) for value in features]
    batch_size = int(config["risk_head"]["batch_size"])
    epochs = int(config["risk_head"]["epochs"])
    optimizer = torch.optim.Adam(head.parameters(), lr=float(config["risk_head"]["learning_rate"]))
    positives = float(labels.sum())
    negatives = float(labels.numel() - labels.sum())
    # Keep the sigmoid output calibrated to the generated action distribution.
    # The evaluation uses the same candidate-action prior, so aggressive
    # positive reweighting would shift the safe/danger threshold.
    pos_weight = torch.tensor([1.0], device=device)
    criterion = torch.nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    losses: List[float] = []
    head.train()
    generator = torch.Generator(device="cpu").manual_seed(int(config["seed"]) + 91)
    for epoch in range(epochs):
        permutation = torch.randperm(labels.numel(), generator=generator)
        running = 0.0
        count = 0
        for start in range(0, labels.numel(), batch_size):
            index = permutation[start:start + batch_size].to(device)
            logits = head(hidden[index], frame[index], actions[index])
            loss = criterion(logits, labels[index])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            running += float(loss.detach())
            count += 1
        losses.append(running / max(1, count))
        print(f"risk_head hidden={head.use_hidden} epoch={epoch + 1} loss={losses[-1]:.6f}", flush=True)
    return losses


def train(config: dict) -> Tuple[str, str]:
    set_seed(int(config["seed"]))
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"risk_head device={device}", flush=True)
    output_dir = config.get("output_dir", "reports")
    world_path = os.path.join(output_dir, "checkpoints", "world_model.pt")
    model = _load_world_model(config, world_path, device)
    world_cfg = config["world"]
    risk_cfg = config["risk_head"]
    train_pairs = generate_pair_collection(int(risk_cfg["train_pairs"]), int(config["seed"]) + 10,
                                           stale=False, view_radius=int(world_cfg["view_radius"]),
                                           image_size=int(world_cfg["image_size"]),
                                           sequence_length=int(world_cfg["rollout_length"]))
    train_pairs += generate_pair_collection(int(risk_cfg["train_pairs"]), int(config["seed"]) + 20,
                                             stale=True, view_radius=int(world_cfg["view_radius"]),
                                             image_size=int(world_cfg["image_size"]),
                                             sequence_length=int(world_cfg["rollout_length"]))
    features = frozen_features(model, train_pairs, device, int(world_cfg["collision_horizon"]))
    hidden_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=False).to(device)
    hidden_loss = _fit(hidden_head, features, config, device)
    current_loss = _fit(current_head, features, config, device)
    checkpoint_dir = os.path.join(output_dir, "checkpoints")
    os.makedirs(checkpoint_dir, exist_ok=True)
    hidden_path = os.path.join(checkpoint_dir, "risk_head_history.pt")
    current_path = os.path.join(checkpoint_dir, "risk_head_current.pt")
    torch.save({"model": hidden_head.state_dict(), "use_hidden": True, "hidden_size": model.hidden_size}, hidden_path)
    torch.save({"model": current_head.state_dict(), "use_hidden": False, "hidden_size": model.hidden_size}, current_path)
    with open(os.path.join(output_dir, "risk_head_train.json"), "w", encoding="utf-8") as handle:
        json.dump({"history_loss": hidden_loss, "current_loss": current_loss,
                   "train_pairs": len(train_pairs), "action_examples": int(features[-1].numel())}, handle, indent=2)
    return hidden_path, current_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/pilot.yaml")
    args = parser.parse_args()
    train(load_config(args.config))


if __name__ == "__main__":
    main()

