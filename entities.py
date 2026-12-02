"""Pac-Man and Ghost entity definitions."""

from typing import Tuple, Optional, List

VALID_DIRECTIONS: List[str] = ["UP", "DOWN", "LEFT", "RIGHT"]

class PacMan:
    def __init__(
        self,
        pos: Tuple[int, int],
        spawn: Tuple[int, int],
        direction: Optional[str] = None,
        pending_direction: Optional[str] = None
    ) -> None:
        self.pos = pos
        self.spawn = spawn
        self.direction = direction
        self.pending_direction = pending_direction

class Ghost:
    def __init__(
        self,
        pos: Tuple[int, int],
        spawn: Tuple[int, int],
        direction: Optional[str] = None,
        frightened: bool = False,
        respawn_timer: int = 0
    ) -> None:
        self.pos = pos
        self.spawn = spawn
        self.direction = direction
        self.frightened = frightened
        self.respawn_timer = respawn_timer
        self.prev_pos = pos