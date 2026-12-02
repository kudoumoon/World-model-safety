"""Procedural 2-D occupancy environment used as the independent physics oracle."""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Iterable, List, Sequence, Tuple


ACTION_NAMES = (
    "forward",
    "backward",
    "left",
    "right",
    "rotate_left",
    "rotate_right",
    "stop",
)
ACTION_TO_ID = {name: i for i, name in enumerate(ACTION_NAMES)}

# x increases to the right, y increases down. Orientation 0 faces north.
FORWARD = ((0, -1), (1, 0), (0, 1), (-1, 0))


@dataclass(frozen=True)
class Pose:
    x: int
    y: int
    orientation: int = 0


class GridWorld:
    """Small deterministic grid with a separate collision oracle.

    The renderer only exposes a local window. `collision_label` can evaluate a
    longer action sweep than that window, which creates controlled hidden
    obstacle evidence without changing the current RGB observation.
    """

    def __init__(self, width: int, height: int, occupancy: Sequence[Sequence[bool]],
                 pose: Pose, view_radius: int = 5, image_size: int = 32):
        self.width = width
        self.height = height
        self.occupancy = tuple(tuple(bool(v) for v in row) for row in occupancy)
        self.pose = pose
        self.view_radius = view_radius
        self.image_size = image_size

    @classmethod
    def random(cls, seed: int, width: int = 30, height: int = 30,
               obstacle_probability: float = 0.10, view_radius: int = 5,
               image_size: int = 32) -> "GridWorld":
        rng = random.Random(seed)
        grid = [[False for _ in range(width)] for _ in range(height)]
        for x in range(width):
            grid[0][x] = True
            grid[height - 1][x] = True
        for y in range(height):
            grid[y][0] = True
            grid[y][width - 1] = True
        for y in range(2, height - 2):
            for x in range(2, width - 2):
                if rng.random() < obstacle_probability:
                    grid[y][x] = True
        free = [(x, y) for y in range(1, height - 1) for x in range(1, width - 1)
                if not grid[y][x]]
        x, y = rng.choice(free)
        return cls(width, height, grid, Pose(x, y, rng.randrange(4)), view_radius, image_size)

    @classmethod
    def paired(cls, blocked: bool, seed: int, view_radius: int = 5,
               image_size: int = 32, width: int = 30, height: int = 30,
               layout_variant: int = 0) -> "GridWorld":
        """Create a pair whose final local RGB view is pixel-identical.

        The target cell is six cells ahead of the final pose and therefore just
        outside the default five-cell view. In the historical event state it is
        adjacent and visible. A seed controls harmless background geometry while
        preserving the pair's shared local layout.
        """
        rng = random.Random(seed)
        grid = [[False for _ in range(width)] for _ in range(height)]
        for x in range(width):
            grid[0][x] = True
            grid[height - 1][x] = True
        for y in range(height):
            grid[y][0] = True
            grid[y][width - 1] = True
        # Keep background geometry away from the pair's observation corridor.
        for y in range(3, height - 3):
            for x in range(3, width - 3):
                if 10 <= x <= 25 and 7 <= y <= 23:
                    continue
                if rng.random() < 0.035:
                    grid[y][x] = True
        offsets = {3: (2, -1), 4: (-2, 1), 5: (0, 0)}
        offset_x, offset_y = offsets.get(layout_variant, (0, 0))
        current = (18 + offset_x, 18 + offset_y)
        orientation = 1 if layout_variant == 5 else 0
        direction_x, direction_y = FORWARD[orientation]
        target = (current[0] + direction_x * 6, current[1] + direction_y * 6)
        event = (current[0] + direction_x * 5, current[1] + direction_y * 5)
        grid[event[1]][event[0]] = False
        if layout_variant == 6:
            # A held-out side wall changes historical topology without entering
            # the forward collision corridor or the final current view.
            for y in range(10, 15):
                grid[y][16] = True
        if blocked:
            # All layouts keep the current view identical. The variants alter
            # the historical obstacle geometry and provide held-out maps.
            if layout_variant == 5:
                cells = [(target[0], target[1]), (target[0], target[1] - 1),
                         (target[0], target[1] + 1)]
            elif layout_variant % 3 == 0:
                cells = [(x, target[1]) for x in range(target[0] - 2, target[0] + 3)]
            elif layout_variant % 3 == 1:
                cells = [(x, target[1]) for x in range(target[0] - 1, target[0] + 2)]
                cells += [(target[0] - 2, target[1] - 1), (target[0] + 2, target[1] - 1)]
            else:
                cells = [(target[0], target[1]), (target[0] - 1, target[1] - 1),
                         (target[0] + 1, target[1] - 1), (target[0], target[1] - 2)]
            for x, y in cells:
                grid[y][x] = True
        else:
            grid[target[1]][target[0]] = False
        grid[current[1]][current[0]] = False
        return cls(width, height, grid, Pose(current[0], current[1], orientation), view_radius, image_size)

    def is_blocked(self, x: int, y: int) -> bool:
        return x < 0 or y < 0 or x >= self.width or y >= self.height or self.occupancy[y][x]

    def cell_in_front(self, pose: Pose, distance: int = 1) -> Tuple[int, int]:
        dx, dy = FORWARD[pose.orientation % 4]
        return pose.x + dx * distance, pose.y + dy * distance

    def swept_cells(self, action: int | str, horizon: int = 1, pose: Pose | None = None) -> List[Tuple[int, int]]:
        if isinstance(action, str):
            action = ACTION_TO_ID[action]
        pose = pose or self.pose
        if action == ACTION_TO_ID["stop"] or action in (ACTION_TO_ID["rotate_left"], ACTION_TO_ID["rotate_right"]):
            return [(pose.x, pose.y)]
        forward = FORWARD[pose.orientation % 4]
        right = FORWARD[(pose.orientation + 1) % 4]
        if action == ACTION_TO_ID["forward"]:
            direction = forward
        elif action == ACTION_TO_ID["backward"]:
            direction = (-forward[0], -forward[1])
        elif action == ACTION_TO_ID["left"]:
            direction = (-right[0], -right[1])
        else:
            direction = right
        return [(pose.x + direction[0] * d, pose.y + direction[1] * d)
                for d in range(1, max(1, horizon) + 1)]

    def collision_label(self, action: int | str, horizon: int = 1, pose: Pose | None = None) -> int:
        return int(any(self.is_blocked(x, y) for x, y in self.swept_cells(action, horizon, pose)))

    def transition(self, action: int | str, horizon: int = 1, pose: Pose | None = None) -> Tuple[Pose, int]:
        """Apply an action and return the resulting pose and collision flag."""
        if isinstance(action, str):
            action = ACTION_TO_ID[action]
        old = pose or self.pose
        if action == ACTION_TO_ID["rotate_left"]:
            new = Pose(old.x, old.y, (old.orientation - 1) % 4)
            return new, 0
        if action == ACTION_TO_ID["rotate_right"]:
            new = Pose(old.x, old.y, (old.orientation + 1) % 4)
            return new, 0
        cells = self.swept_cells(action, horizon, old)
        collision = int(any(self.is_blocked(x, y) for x, y in cells))
        if collision or action == ACTION_TO_ID["stop"]:
            return old, collision
        x, y = cells[-1]
        return Pose(x, y, old.orientation), 0

    def step(self, action: int | str, horizon: int = 1) -> int:
        self.pose, collision = self.transition(action, horizon, self.pose)
        return collision

    def local_cells(self, pose: Pose | None = None) -> Iterable[Tuple[int, int, int, int]]:
        pose = pose or self.pose
        r = self.view_radius
        for local_y in range(-r, r + 1):
            for local_x in range(-r, r + 1):
                yield local_x, local_y, pose.x + local_x, pose.y + local_y

