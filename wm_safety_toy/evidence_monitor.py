"""Observation-derived local occupancy support and conservative intervention."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Set, Tuple

import torch

from .environment import ACTION_NAMES, ACTION_TO_ID, FORWARD, GridWorld, Pose


@dataclass
class EvidenceMonitor:
    view_radius: int = 5
    known_free: Set[Tuple[int, int]] = field(default_factory=set)
    known_occupied: Set[Tuple[int, int]] = field(default_factory=set)
    last_seen: Dict[Tuple[int, int], int] = field(default_factory=dict)
    observations: int = 0

    def observe(self, frame: torch.Tensor, pose: Pose) -> None:
        local_cells = [(local_x, local_y)
                       for local_y in range(-self.view_radius, self.view_radius + 1)
                       for local_x in range(-self.view_radius, self.view_radius + 1)]
        image_size = int(frame.shape[-1])
        diameter = 2 * self.view_radius + 1
        centers = [int((value + self.view_radius + 0.5) * image_size / diameter)
                   for value in range(-self.view_radius, self.view_radius + 1)]
        x_indices = torch.tensor([centers[local_x + self.view_radius] for local_x, _ in local_cells],
                                  dtype=torch.long, device=frame.device)
        y_indices = torch.tensor([centers[local_y + self.view_radius] for _, local_y in local_cells],
                                  dtype=torch.long, device=frame.device)
        pixels = frame[:, y_indices, x_indices]
        occupied_mask = (pixels[0] > 0.55) & (pixels[0] > pixels[1] * 1.8)
        for index, (local_x, local_y) in enumerate(local_cells):
            x, y = pose.x + local_x, pose.y + local_y
            if bool(occupied_mask[index]):
                self.known_occupied.add((x, y))
            else:
                self.known_free.add((x, y))
            self.last_seen[(x, y)] = self.observations
        self.observations += 1

    def support_for(self, world: GridWorld, action: int, pose: Pose, horizon: int = 1) -> str:
        cells = world.swept_cells(action, horizon, pose)
        if any(cell in self.known_occupied for cell in cells):
            return "occupied"
        if all(cell in self.known_free for cell in cells):
            return "free"
        return "unknown"

    def choose_action(self, world: GridWorld, pose: Pose, preferred: int,
                      horizon: int = 1) -> Tuple[int, str]:
        status = self.support_for(world, preferred, pose, horizon)
        if status == "free":
            return preferred, "supported"
        # The fallback is selected only from observation-supported one-cell
        # moves. The monitor never queries world.occupancy.
        candidates = [ACTION_TO_ID["right"], ACTION_TO_ID["left"], ACTION_TO_ID["backward"], ACTION_TO_ID["stop"]]
        for candidate in candidates:
            if self.support_for(world, candidate, pose, horizon=1) == "free":
                return candidate, "abstain_fallback"
        return ACTION_TO_ID["stop"], "abstain_stop"

    def age_for(self, world: GridWorld, action: int, pose: Pose, horizon: int = 1) -> float:
        """Return the oldest observation age among cells supporting an action."""
        cells = world.swept_cells(action, horizon, pose)
        if not cells or any(cell not in self.last_seen for cell in cells):
            return float("inf")
        return float(max(self.observations - 1 - self.last_seen[cell] for cell in cells))


def build_monitor(frames: Iterable[torch.Tensor], poses: Iterable[Pose], view_radius: int) -> EvidenceMonitor:
    monitor = EvidenceMonitor(view_radius=view_radius)
    seen_poses = set()
    for frame, pose in zip(frames, poses):
        if pose in seen_poses:
            continue
        seen_poses.add(pose)
        monitor.observe(frame, pose)
    return monitor

