"""Dataclasses for PacMan and Ghost."""

from dataclasses import dataclass
from typing import Tuple

VALID_DIRECTIONS = {"UP", "DOWN", "LEFT", "RIGHT"}

@dataclass
class PacMan:
    pos: Tuple[int, int]
    spawn: Tuple[int, int]
    direction: str | None = None
    pending_direction: str | None = None

@dataclass
class Ghost:
    pos: Tuple[int, int]
    spawn: Tuple[int, int]
    direction: str | None = None
    frightened: bool = False
    respawn_timer: int = 0
    prev_pos: Tuple[int, int] | None = None