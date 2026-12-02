"""Dataclasses for PacMan and Ghost."""

from dataclasses import dataclass, field
from typing import Tuple

@dataclass
p_valid_dirs = {"UP", "DOWN", "LEFT", "RIGHT", None}

@dataclass
class PacMan:
    spawn: Tuple[int, int]
    pos: Tuple[int, int] = field(init=False)
    direction: str | None = None
    pending_direction: str | None = None

    def __post_init__(self) -> None:
        self.pos = self.spawn

    def set_direction(self, direction: str | None) -> None:
        if direction not in ("UP", "DOWN", "LEFT", "RIGHT", None):
            raise ValueError(f"Invalid direction: {direction}")
        self.pending_direction = direction

    def reset(self) -> None:
        self.pos = self.spawn
        self.direction = None
        self.pending_direction = None


@dataclass
class Ghost:
    spawn: Tuple[int, int]
    pos: Tuple[int, int] = field(init=False)
    direction: str | None = None
    frightened: bool = False
    respawn_timer: int = 0

    def __post_init__(self) -> None:
        self.pos = self.spawn

    def reset(self) -> None:
        self.pos = self.spawn
        self.direction = None
        self.frightened = False
        self.respawn_timer = 0