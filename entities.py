from dataclasses import dataclass, field
from typing import Optional, Tuple


@dataclass
class PacMan:
    pos: Tuple[int, int]
    spawn: Tuple[int, int]
    direction: Optional[str] = None
    pending_direction: Optional[str] = None


@dataclass
class Ghost:
    pos: Tuple[int, int]
    spawn: Tuple[int, int]
    direction: Optional[str] = None
    frightened: bool = False
    respawn_timer: int = 0
    prev_pos: Tuple[int, int] = field(default_factory=lambda: (0, 0))

    def __post_init__(self) -> None:
        if not self.prev_pos or self.prev_pos == (0, 0):
            self.prev_pos = self.pos