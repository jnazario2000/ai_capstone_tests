"""Dataclasses for PacMan and Ghost entities."""

from __future__ import annotations
from dataclasses import dataclass, field


VALID_DIRECTIONS = {"UP", "DOWN", "LEFT", "RIGHT"}

DIRECTION_VECTORS = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
}


@dataclass
class PacMan:
    spawn: tuple[int, int]
    pos: tuple[int, int] = field(init=False)
    direction: str | None = None
    pending_direction: str | None = None

    def __post_init__(self) -> None:
        self.pos = self.spawn

    def reset(self) -> None:
        self.pos = self.spawn
        self.direction = None
        self.pending_direction = None

    def set_direction(self, direction: str | None) -> None:
        if direction is not None and direction not in VALID_DIRECTIONS:
            raise ValueError(f"Invalid direction: {direction}")
        self.pending_direction = direction


@dataclass
class Ghost:
    spawn: tuple[int, int]
    pos: tuple[int, int] = field(init=False)
    direction: str | None = None
    prev_pos: tuple[int, int] = field(init=False)
    frightened: bool = False
    respawn_timer: int = 0

    def __post_init__(self) -> None:
        self.pos = self.spawn
        self.prev_pos = self.spawn

    def reset(self) -> None:
        self.pos = self.spawn
        self.prev_pos = self.spawn
        self.direction = None
        self.frightened = False
        self.respawn_timer = 0