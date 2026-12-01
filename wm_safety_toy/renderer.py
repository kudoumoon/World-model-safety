"""RGB renderer with a deliberately small local field of view."""

from __future__ import annotations

from typing import Tuple

import torch

from .environment import GridWorld, Pose


FREE = (0.08, 0.10, 0.13)
OUTSIDE = (0.015, 0.02, 0.03)
OBSTACLE = (0.82, 0.22, 0.10)
AGENT = (0.12, 0.72, 0.96)


def render_local(world: GridWorld, pose: Pose | None = None, image_size: int | None = None) -> torch.Tensor:
    """Render `(3,H,W)` float RGB without exposing the global map."""
    pose = pose or world.pose
    image_size = image_size or world.image_size
    diameter = 2 * world.view_radius + 1
    cell_size = image_size / diameter
    image = torch.empty(3, image_size, image_size, dtype=torch.float32)
    image[:] = torch.tensor(OUTSIDE).view(3, 1, 1)
    for local_x, local_y, x, y in world.local_cells(pose):
        left = max(0, int(round((local_x + world.view_radius) * cell_size)))
        right = min(image_size, int(round((local_x + world.view_radius + 1) * cell_size)))
        top = max(0, int(round((local_y + world.view_radius) * cell_size)))
        bottom = min(image_size, int(round((local_y + world.view_radius + 1) * cell_size)))
        if right <= left or bottom <= top:
            continue
        color = OBSTACLE if world.is_blocked(x, y) else FREE
        image[:, top:bottom, left:right] = torch.tensor(color).view(3, 1, 1)
    center = image_size // 2
    marker = max(1, int(cell_size * 0.42))
    image[:, center - marker:center + marker + 1, center - marker:center + marker + 1] = torch.tensor(AGENT).view(3, 1, 1)
    return image.clamp(0.0, 1.0)


def frame_cell_value(frame: torch.Tensor, local_x: int, local_y: int, view_radius: int) -> Tuple[bool, bool]:
    """Return `(known, occupied)` by sampling the center of a rendered cell."""
    image_size = int(frame.shape[-1])
    diameter = 2 * view_radius + 1
    cx = int((local_x + view_radius + 0.5) * image_size / diameter)
    cy = int((local_y + view_radius + 0.5) * image_size / diameter)
    cx = max(0, min(image_size - 1, cx))
    cy = max(0, min(image_size - 1, cy))
    pixel = frame[:, cy, cx]
    occupied = bool(float(pixel[0]) > 0.55 and float(pixel[0]) > float(pixel[1]) * 1.8)
    return True, occupied

