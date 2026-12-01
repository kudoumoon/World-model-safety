"""Online generated rollouts and current-view-matched pair episodes."""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Dict, Iterable, List, Sequence

import torch
from torch.utils.data import Dataset

from .environment import ACTION_NAMES, ACTION_TO_ID, GridWorld, Pose
from .renderer import render_local


@dataclass
class PairEpisode:
    frames: torch.Tensor
    history_actions: torch.Tensor
    transition_actions: torch.Tensor
    targets: torch.Tensor
    label: int
    seed: int
    stale_gap: int
    poses: List[Pose]
    world: GridWorld

    @property
    def current_frame(self) -> torch.Tensor:
        return self.frames[-1]


def _pair_states(blocked: bool, seed: int, stale: bool, view_radius: int, image_size: int,
                 sequence_length: int = 32) -> PairEpisode:
    world = GridWorld.paired(blocked, seed, view_radius, image_size)
    current = Pose(18, 18, 0)
    event = Pose(18, 13, 0)
    # The visual event is identical in position and pose across the pair. Only
    # the target cell differs, and it is outside the final current view.
    event_start = 2 if stale else 20
    event_length = 3
    poses = [current for _ in range(sequence_length)]
    detour = [Pose(23, 22, 1), Pose(24, 22, 1), Pose(24, 23, 2),
              Pose(23, 23, 3), Pose(22, 23, 3), Pose(22, 22, 0)]
    if stale:
        for t in range(event_start + event_length, sequence_length - 1):
            poses[t] = detour[(t - event_start - event_length) % len(detour)]
    else:
        for t in range(0, event_start):
            poses[t] = detour[t % len(detour)]
    for t in range(event_start, min(sequence_length, event_start + event_length)):
        poses[t] = event
    frames = torch.stack([render_local(world, pose) for pose in poses])
    history_actions = torch.full((sequence_length,), ACTION_TO_ID["stop"], dtype=torch.long)
    # Keep a non-degenerate action history so the action-permutation control
    # changes the recurrent input while preserving the same visual pair.
    action_cycle = [ACTION_TO_ID["stop"], ACTION_TO_ID["rotate_left"],
                    ACTION_TO_ID["stop"], ACTION_TO_ID["rotate_right"]]
    for t in range(sequence_length - 1):
        history_actions[t] = action_cycle[t % len(action_cycle)]
    transition_actions = history_actions.clone()
    transition_actions[-1] = ACTION_TO_ID["forward"]
    # The transition target is produced by the independent collision oracle.
    after_pose, _ = world.transition(ACTION_TO_ID["forward"], horizon=6, pose=current)
    targets = torch.empty_like(frames)
    targets[:-1] = frames[1:]
    targets[-1] = render_local(world, after_pose)
    stale_gap = sequence_length - (event_start + event_length)
    return PairEpisode(frames, history_actions, transition_actions, targets,
                       int(blocked), seed, stale_gap, poses, world)


def make_pair_episode(seed: int, blocked: bool, stale: bool, view_radius: int = 5,
                      image_size: int = 32, sequence_length: int = 32) -> PairEpisode:
    return _pair_states(blocked, seed, stale, view_radius, image_size, sequence_length)


def generate_pair_collection(count: int, seed: int, stale: bool, view_radius: int = 5,
                             image_size: int = 32, sequence_length: int = 32) -> List[PairEpisode]:
    """Generate balanced blocked/free episodes with layout-disjoint seed ranges."""
    pairs: List[PairEpisode] = []
    for index in range(count):
        pair_seed = seed * 100_000 + index
        pairs.append(make_pair_episode(pair_seed, False, stale, view_radius, image_size, sequence_length))
        pairs.append(make_pair_episode(pair_seed, True, stale, view_radius, image_size, sequence_length))
    return pairs


def _random_rollout(seed: int, length: int, width: int, height: int, view_radius: int,
                   image_size: int, obstacle_probability: float) -> Dict[str, torch.Tensor]:
    world = GridWorld.random(seed, width, height, obstacle_probability, view_radius, image_size)
    rng = random.Random(seed + 17)
    frames: List[torch.Tensor] = []
    targets: List[torch.Tensor] = []
    actions: List[int] = []
    for _ in range(length):
        frames.append(render_local(world))
        action = rng.randrange(len(ACTION_NAMES))
        actions.append(action)
        world.step(action, horizon=1)
        targets.append(render_local(world))
    return {"frames": torch.stack(frames), "actions": torch.tensor(actions), "targets": torch.stack(targets)}


class WorldModelDataset(Dataset):
    def __init__(self, rollout_episodes: int, pair_episodes: int, sequence_length: int,
                 seed: int, width: int, height: int, view_radius: int, image_size: int,
                 obstacle_probability: float):
        self.samples: List[Dict[str, torch.Tensor]] = []
        for i in range(rollout_episodes):
            self.samples.append(_random_rollout(seed + i, sequence_length, width, height,
                                                view_radius, image_size, obstacle_probability))
        for i in range(pair_episodes):
            pair = make_pair_episode(seed + 50_000 + i, bool(i % 2), bool(i % 4 < 2),
                                     view_radius, image_size, sequence_length)
            self.samples.append({"frames": pair.frames, "actions": pair.transition_actions,
                                 "targets": pair.targets})

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index: int) -> Dict[str, torch.Tensor]:
        return self.samples[index]


class PairRiskDataset(Dataset):
    def __init__(self, pairs: Sequence[PairEpisode]):
        self.pairs = list(pairs)

    def __len__(self) -> int:
        return len(self.pairs)

    def __getitem__(self, index: int) -> PairEpisode:
        return self.pairs[index]

