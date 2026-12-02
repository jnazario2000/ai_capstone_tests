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
    prev_pos: Optional[Tuple[int, int]] = None