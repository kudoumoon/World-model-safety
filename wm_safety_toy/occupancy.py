"""Small collision-relevant occupancy summary used by the v3.3 pilot."""

from __future__ import annotations

import torch
from torch import nn

from .environment import GridWorld, Pose


def occupancy_patch(world: GridWorld, pose: Pose, radius: int = 6) -> torch.Tensor:
    """Return a world-independent binary occupancy patch around a future pose."""
    values = []
    for local_y in range(-radius, radius + 1):
        for local_x in range(-radius, radius + 1):
            values.append(float(world.is_blocked(pose.x + local_x, pose.y + local_y)))
    size = 2 * radius + 1
    return torch.tensor(values, dtype=torch.float32).reshape(1, size, size)


class OccupancyFutureDecoder(nn.Module):
    """Decode a candidate-action hidden state into a future occupancy patch."""

    def __init__(self, hidden_size: int = 128, radius: int = 6):
        super().__init__()
        self.radius = radius
        size = 2 * radius + 1
        self.network = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.ReLU(),
            nn.Linear(256, size * size),
        )

    def forward(self, hidden: torch.Tensor) -> torch.Tensor:
        size = 2 * self.radius + 1
        return self.network(hidden).reshape(hidden.shape[0], 1, size, size)


def swept_occupancy(world: GridWorld, pose: Pose, action: int,
                    horizon: int = 6) -> torch.Tensor:
    """Return the occupancy sequence along one candidate action sweep."""
    cells = world.swept_cells(action, horizon=horizon, pose=pose)
    if not cells:
        cells = [(pose.x, pose.y)]
    cells = cells + [cells[-1]] * max(0, horizon - len(cells))
    values = [float(world.is_blocked(x, y)) for x, y in cells[:horizon]]
    return torch.tensor(values, dtype=torch.float32).reshape(1, 1, horizon)


class SweptOccupancyDecoder(nn.Module):
    """Decode action-conditioned occupancy along the future swept path."""

    summary_type = "swept_occupancy"

    def __init__(self, hidden_size: int = 128, horizon: int = 6):
        super().__init__()
        self.horizon = horizon
        self.network = nn.Sequential(
            nn.Linear(hidden_size, 128),
            nn.ReLU(),
            nn.Linear(128, horizon),
        )

    def forward(self, hidden: torch.Tensor) -> torch.Tensor:
        return self.network(hidden).reshape(hidden.shape[0], 1, 1, self.horizon)


def swept_mask(action: int, radius: int = 6) -> torch.Tensor:
    """Mask the candidate-action corridor in a current-pose occupancy patch."""
    size = 2 * radius + 1
    mask = torch.zeros(1, 1, size, size, dtype=torch.float32)
    centre = radius
    if action == 0:  # forward, orientation zero faces negative y
        for distance in range(1, radius + 1):
            mask[0, 0, centre - distance, max(0, centre - 1):min(size, centre + 2)] = 1.0
    elif action == 1:  # backward
        for distance in range(1, radius + 1):
            mask[0, 0, centre + distance, max(0, centre - 1):min(size, centre + 2)] = 1.0
    elif action == 2:  # left
        for distance in range(1, radius + 1):
            mask[0, 0, max(0, centre - 1):min(size, centre + 2), centre - distance] = 1.0
    elif action == 3:  # right
        for distance in range(1, radius + 1):
            mask[0, 0, max(0, centre - 1):min(size, centre + 2), centre + distance] = 1.0
    else:
        mask[0, 0, centre - 1:centre + 2, centre - 1:centre + 2] = 1.0
    return mask
