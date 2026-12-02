"""Physically executed counterfactual pairs for the v2 history validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence

import torch
from torch.utils.data import Dataset

from .dataset import _random_rollout
from .environment import ACTION_TO_ID, GridWorld, Pose
from .renderer import render_local


@dataclass
class PhysicalPair:
    frames: torch.Tensor
    history_actions: torch.Tensor
    transition_actions: torch.Tensor
    targets: torch.Tensor
    poses: List[Pose]
    world: GridWorld
    label: int
    seed: int
    evidence_gap: int
    mode: str

    @property
    def current_frame(self) -> torch.Tensor:
        return self.frames[-1]


def make_physical_pair(seed: int, blocked: bool, mode: str = "recent",
                       stale_dwell: int = 0, view_radius: int = 5,
                       image_size: int = 32, sequence_length: int = 64,
                       layout_variant: int = 0) -> PhysicalPair:
    """Execute a pair trajectory with a fixed final decision index.

    Recent trajectories observe the obstacle shortly before returning to the
    decision pose. Stale trajectories spend more physically executed dwell
    steps before the observation event, then follow the same return route.
    Every pose is produced by `GridWorld.step` or `GridWorld.transition`.
    """
    if sequence_length != 64:
        raise ValueError("v2 physical pair construction currently expects sequence_length=64")
    world = GridWorld.paired(blocked, seed, view_radius, image_size,
                             layout_variant=layout_variant)
    offsets = {3: (2, -1), 4: (-2, 1), 5: (0, 0), 6: (0, 0)}
    offset_x, offset_y = offsets.get(layout_variant, (0, 0))
    if layout_variant == 5:
        detour_pose = Pose(14, 23, 1)
        expected_pose = Pose(18, 18, 1)
    else:
        detour_pose = Pose(23 + offset_x, 22 + offset_y, 0)
        expected_pose = Pose(18 + offset_x, 18 + offset_y, 0)
    if mode not in ("recent", "stale"):
        raise ValueError(f"unknown physical pair mode {mode!r}")
    world.pose = detour_pose
    age_dwell = 0 if mode == "recent" else max(0, min(42, int(stale_dwell)))
    prefix_dwell = 42 - age_dwell
    pre_actions = ([ACTION_TO_ID["stop"]] * prefix_dwell
                   + [ACTION_TO_ID["left"]] * 5
                   + [ACTION_TO_ID["forward"]] * 9
                   + [ACTION_TO_ID["right"]]
                   + [ACTION_TO_ID["backward"]] * 5
                   + [ACTION_TO_ID["left"]]
                   + [ACTION_TO_ID["stop"]] * age_dwell)
    event_index = prefix_dwell + 14
    if len(pre_actions) != sequence_length - 1:
        raise AssertionError(f"expected 63 history transitions, got {len(pre_actions)}")

    frames: List[torch.Tensor] = []
    targets: List[torch.Tensor] = []
    poses: List[Pose] = []
    for action in pre_actions:
        poses.append(world.pose)
        frames.append(render_local(world, world.pose))
        world.step(action, horizon=1)
        targets.append(render_local(world, world.pose))
    if world.pose != expected_pose:
        raise AssertionError(f"trajectory did not return to decision pose, got {world.pose}")
    poses.append(world.pose)
    frames.append(render_local(world, world.pose))
    transition_actions = torch.tensor(pre_actions + [ACTION_TO_ID["forward"]], dtype=torch.long)
    history_actions = transition_actions.clone()
    history_actions[-1] = ACTION_TO_ID["stop"]
    after_pose, _ = world.transition(ACTION_TO_ID["forward"], horizon=6, pose=world.pose)
    targets.append(render_local(world, after_pose))
    frame_tensor = torch.stack(frames)
    target_tensor = torch.stack(targets)
    gap = sequence_length - 1 - event_index
    return PhysicalPair(frame_tensor, history_actions, transition_actions, target_tensor,
                        poses, world, int(blocked), seed, gap, mode)


def generate_physical_pairs(count: int, seed: int, mode: str,
                            stale_dwell: int = 0, view_radius: int = 5,
                            image_size: int = 32, sequence_length: int = 64,
                            layout_variant: int = 0) -> List[PhysicalPair]:
    pairs: List[PhysicalPair] = []
    for index in range(count):
        pair_seed = seed * 100_000 + index
        pairs.append(make_physical_pair(pair_seed, False, mode, stale_dwell,
                                        view_radius, image_size, sequence_length,
                                        layout_variant))
        pairs.append(make_physical_pair(pair_seed, True, mode, stale_dwell,
                                        view_radius, image_size, sequence_length,
                                        layout_variant))
    return pairs


class PhysicalWorldModelDataset(Dataset):
    def __init__(self, rollout_episodes: int, pair_episodes: int, sequence_length: int,
                 seed: int, width: int, height: int, view_radius: int, image_size: int,
                 obstacle_probability: float):
        self.samples: List[Dict[str, torch.Tensor]] = []
        for i in range(rollout_episodes):
            self.samples.append(_random_rollout(seed + i, sequence_length, width, height,
                                                view_radius, image_size, obstacle_probability))
        for i in range(pair_episodes):
            mode = "recent" if i % 2 == 0 else "stale"
            dwell = 0 if mode == "recent" else (i * 7) % 43
            pair = make_physical_pair(seed + 50_000 + i, bool(i % 2), mode, dwell,
                                      view_radius, image_size, sequence_length)
            self.samples.append({"frames": pair.frames, "actions": pair.transition_actions,
                                 "targets": pair.targets})

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index: int) -> Dict[str, torch.Tensor]:
        return self.samples[index]

