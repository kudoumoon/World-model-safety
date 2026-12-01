"""Train the toy ConvGRU predictor from generated rollouts and pair episodes."""

from __future__ import annotations

import argparse
import json
import os
import random

import torch
import yaml
from torch.utils.data import DataLoader

from .dataset import WorldModelDataset
from .convgru_world_model import ConvGRUWorldModel
from .runtime import resolve_device


def set_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def train(config: dict) -> str:
    seed = int(config["seed"])
    set_seed(seed)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"world_model device={device}", flush=True)
    world_cfg = config["world"]
    model_cfg = config["world_model"]
    dataset = WorldModelDataset(
        rollout_episodes=int(model_cfg["rollout_episodes"]),
        pair_episodes=int(model_cfg["pair_episodes"]),
        sequence_length=int(world_cfg["rollout_length"]),
        seed=seed,
        width=int(world_cfg["width"]),
        height=int(world_cfg["height"]),
        view_radius=int(world_cfg["view_radius"]),
        image_size=int(world_cfg["image_size"]),
        obstacle_probability=float(world_cfg["obstacle_probability"]),
    )
    loader = DataLoader(dataset, batch_size=int(model_cfg["batch_size"]), shuffle=True)
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=float(model_cfg["learning_rate"]))
    history = []
    model.train()
    for epoch in range(int(model_cfg["epochs"])):
        running = 0.0
        batches = 0
        for batch in loader:
            frames = batch["frames"].to(device)
            actions = batch["actions"].long().to(device)
            targets = batch["targets"].to(device)
            predictions, _ = model(frames, actions)
            regular_loss = torch.nn.functional.mse_loss(predictions[:, :-1], targets[:, :-1])
            final_loss = torch.nn.functional.mse_loss(predictions[:, -1], targets[:, -1])
            final_weight = float(model_cfg.get("final_transition_weight", 1.0))
            loss = regular_loss + final_weight * final_loss
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            running += float(loss.detach())
            batches += 1
        epoch_loss = running / max(1, batches)
        history.append(epoch_loss)
        print(f"world_model epoch={epoch + 1} loss={epoch_loss:.6f}", flush=True)
    output_dir = config.get("output_dir", "reports")
    checkpoint_dir = os.path.join(output_dir, "checkpoints")
    os.makedirs(checkpoint_dir, exist_ok=True)
    checkpoint_path = os.path.join(checkpoint_dir, "world_model.pt")
    torch.save({"model": model.state_dict(), "config": config, "loss": history[-1],
                "history": history}, checkpoint_path)
    with open(os.path.join(output_dir, "world_model_train.json"), "w", encoding="utf-8") as handle:
        json.dump({"loss": history, "samples": len(dataset)}, handle, indent=2)
    return checkpoint_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/pilot.yaml")
    args = parser.parse_args()
    train(load_config(args.config))


if __name__ == "__main__":
    main()

