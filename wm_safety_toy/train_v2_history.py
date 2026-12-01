"""Train the v2 physically executed history-aware validation experiment."""

from __future__ import annotations

import argparse
import json
import os
import random
from typing import List, Tuple

import torch
import yaml
from torch.utils.data import DataLoader

from .convgru_world_model import ConvGRUWorldModel
from .physical_dataset import PhysicalPair, PhysicalWorldModelDataset, generate_physical_pairs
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


def train_world_model(config: dict, device: torch.device) -> str:
    world_cfg = config["world"]
    model_cfg = config["world_model"]
    dataset = PhysicalWorldModelDataset(
        int(model_cfg["rollout_episodes"]), int(model_cfg["pair_episodes"]),
        int(world_cfg["rollout_length"]), int(config["seed"]),
        int(world_cfg["width"]), int(world_cfg["height"]), int(world_cfg["view_radius"]),
        int(world_cfg["image_size"]), float(world_cfg["obstacle_probability"]),
    )
    loader = DataLoader(dataset, batch_size=int(model_cfg["batch_size"]), shuffle=True)
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=float(model_cfg["learning_rate"]))
    losses: List[float] = []
    model.train()
    for epoch in range(int(model_cfg["epochs"])):
        total = 0.0
        batches = 0
        for batch in loader:
            frames = batch["frames"].to(device)
            actions = batch["actions"].long().to(device)
            targets = batch["targets"].to(device)
            predictions, _ = model(frames, actions)
            regular = torch.nn.functional.mse_loss(predictions[:, :-1], targets[:, :-1])
            final = torch.nn.functional.mse_loss(predictions[:, -1], targets[:, -1])
            loss = regular + float(model_cfg["final_transition_weight"]) * final
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total += float(loss.detach())
            batches += 1
        losses.append(total / max(1, batches))
        print(f"v2 world_model epoch={epoch + 1} loss={losses[-1]:.6f}", flush=True)
    output_dir = config["output_dir"]
    checkpoint_dir = os.path.join(output_dir, "checkpoints")
    os.makedirs(checkpoint_dir, exist_ok=True)
    path = os.path.join(checkpoint_dir, "world_model.pt")
    torch.save({"model": model.state_dict(), "config": config, "loss": losses[-1],
                "history": losses}, path)
    with open(os.path.join(output_dir, "world_model_train.json"), "w", encoding="utf-8") as handle:
        json.dump({"loss": losses, "samples": len(dataset), "device": str(device)}, handle, indent=2)
    return path


def load_world_model(config: dict, path: str, device: torch.device) -> ConvGRUWorldModel:
    model_cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    state = torch.load(path, map_location=device)
    model.load_state_dict(state["model"])
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    return model


def extract_features(model: ConvGRUWorldModel, pairs: List[PhysicalPair],
                     device: torch.device, batch_size: int = 32) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    hidden_values: List[torch.Tensor] = []
    frame_values: List[torch.Tensor] = []
    labels: List[torch.Tensor] = []
    with torch.no_grad():
        for start in range(0, len(pairs), batch_size):
            chunk = pairs[start:start + batch_size]
            frames = torch.stack([pair.frames for pair in chunk]).to(device)
            actions = torch.stack([pair.history_actions for pair in chunk]).to(device)
            hidden_values.append(model.encode(frames, actions))
            frame_values.append(model.encode_frame(frames[:, -1]))
            labels.append(torch.tensor([pair.label for pair in chunk], dtype=torch.float32, device=device))
    return torch.cat(hidden_values), torch.cat(frame_values), torch.cat(labels)


def fit_risk_head(head: RiskHead, hidden: torch.Tensor, frame: torch.Tensor,
                  labels: torch.Tensor, config: dict, device: torch.device) -> List[float]:
    action = torch.zeros(labels.shape[0], dtype=torch.long, device=device)
    optimizer = torch.optim.Adam(head.parameters(), lr=float(config["risk_head"]["learning_rate"]))
    criterion = torch.nn.BCEWithLogitsLoss()
    batch_size = int(config["risk_head"]["batch_size"])
    generator = torch.Generator(device="cpu").manual_seed(int(config["seed"]) + 123)
    history: List[float] = []
    head.train()
    for epoch in range(int(config["risk_head"]["epochs"])):
        order = torch.randperm(labels.shape[0], generator=generator)
        total = 0.0
        batches = 0
        for start in range(0, labels.shape[0], batch_size):
            index = order[start:start + batch_size].to(device)
            logits = head(hidden[index], frame[index], action[index])
            loss = criterion(logits, labels[index])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            total += float(loss.detach())
            batches += 1
        history.append(total / max(1, batches))
        print(f"v2 risk_head hidden={head.use_hidden} epoch={epoch + 1} loss={history[-1]:.6f}", flush=True)
    return history


def train(config: dict) -> None:
    set_seed(int(config["seed"]))
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"v2 device={device}", flush=True)
    world_path = train_world_model(config, device)
    model = load_world_model(config, world_path, device)
    world_cfg = config["world"]
    train_pairs: List[PhysicalPair] = []
    train_pairs += generate_physical_pairs(int(config["risk_head"]["train_pairs"]), int(config["seed"]) + 100,
                                           "recent", 0, int(world_cfg["view_radius"]),
                                           int(world_cfg["image_size"]), int(world_cfg["rollout_length"]))
    for dwell in (14, 28, 42):
        train_pairs += generate_physical_pairs(max(16, int(config["risk_head"]["train_pairs"]) // 4),
                                               int(config["seed"]) + 100 + dwell, "stale", dwell,
                                               int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
                                               int(world_cfg["rollout_length"]))
    hidden, frame, labels = extract_features(
        model, train_pairs, device, int(config["risk_head"].get("feature_batch_size", 32)))
    hidden_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=False).to(device)
    hidden_loss = fit_risk_head(hidden_head, hidden, frame, labels, config, device)
    current_loss = fit_risk_head(current_head, hidden, frame, labels, config, device)
    checkpoint_dir = os.path.join(config["output_dir"], "checkpoints")
    torch.save({"model": hidden_head.state_dict(), "use_hidden": True},
               os.path.join(checkpoint_dir, "risk_head_history.pt"))
    torch.save({"model": current_head.state_dict(), "use_hidden": False},
               os.path.join(checkpoint_dir, "risk_head_current.pt"))
    with open(os.path.join(config["output_dir"], "risk_head_train.json"), "w", encoding="utf-8") as handle:
        json.dump({"history_loss": hidden_loss, "current_loss": current_loss,
                   "train_pairs": len(train_pairs), "device": str(device)}, handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v2_history.yaml")
    args = parser.parse_args()
    train(load_config(args.config))


if __name__ == "__main__":
    main()

