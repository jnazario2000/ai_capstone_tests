from __factory__ import annotations
from dataclasses import dataclass


VALID_DIRECTIONS = {"UP", "DOWN", "LEFT", "RIGHT", None}


@dataclass
class PacMan:
    pos: tuple[int, int]
    spawn: tuple[int, int]
    direction: str | None = None
    pending_direction: str | None = None

    def reset(self) -> None:
        self.pos = self.spawn
        self.direction = None
        self.pending_direction = None


@dataclass
class Ghost:
    pos: tuple[int, int]
    spawn: tuple[int, int]
    direction: str | None = None
    frightened: bool = False
    respawn_timer: int = 0

    def reset(self) -> None:
        self.pos = self.spawn
        self.spawn_pos = self.spawn
        self.direction = None
        self.frightened = False
        self.respawn_timer = 0