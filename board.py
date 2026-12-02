"""Board parsing, wall checks, wraparound tunnels, pellet tracking, and ASCII rendering."""

from typing import List, Tuple, Set

class Board:
    def __init__(self, level_map: List[str] | str):
        if isinstance(level_map, str):
            self.grid = [line for line in level_map.splitlines() if line]
        else:
            self.grid = [str(row) for row in level_map]

        self.height = len(self.grid)
        self.width = len(self.grid[0]) if self.height > 0 else 0

        self.walls: Set[Tuple[int, int]] = set()
        self.pellets: Set[Tuple[int, int]] = set()
        self.power_pellets: Set[Tuple[int, int]] = set()
        self.pacman_spawn: Tuple[int, int] = (0, 0)
        self.ghost_spawns: List[Tuple[int, int]] = []

        self._parse_map()

    def _parse_map(self) -> None:
        p_found = False
        for r in range(self.height):
            row_str = self.grid[r]
            for c in range(min(self.width, len(row_str))):
                char = row_str[c]
                pos = (r, c)
                if char == '#':
                    self.walls.add(pos)
                elif char == '.':
                    self.pellets.add(pos)
                elif char == 'o':
                    self.power_pellets.add(pos)
                elif char == 'P':
                    if not p_found:
                        self.pacman_spawn = pos
                        p_found = True
                elif char == 'G':
                    self.ghost_spawns.append(pos)
                elif char == ' ':
                    pass

        if not p_found and self.height > 0 and self.width > 0:
            self.pacman_spawn = (0, 0)
        if not self.ghost_spawns and self.height > 0 and self.width > 0:
            self.ghost_spawns.append((0, 1))

    def is_wall(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        if r < 0 or r >= self.height or c < 0 or c >= self.width:
            return True
        return pos in self.walls

    def wrap_position(self, pos: Tuple[int, int]) -> Tuple[int, int]:
        r, c = pos
        if r < 0 or r >= self.height:
            return pos
        if c < 0:
            wrap_c = self.width - 1
            if not self.is_wall((r, wrap_c)):
                return (r, wrap_c)
            return (r, 0)
        elif c >= self.width:
            wrap_c = 0
            if not self.is_wall((r, wrap_c)):
                return (r, wrap_c)
            return (r, self.width - 1)
        return pos

    def get_next_pos(self, pos: Tuple[int, int], direction: str | None) -> Tuple[int, int]:
        if direction is None:
            return pos
        dr, dc = 0, 0
        if direction == "UP":
            dr = -1
        elif direction == "DOWN":
            dr = 1
        elif direction == "LEFT":
            dc = -1
        elif direction == "RIGHT":
            dc = 1

        r, c = pos
        raw_next = (r + dr, c + dc)
        return self.wrap_position(raw_next)

    def remaining_pellets_count(self) -> int:
        return len(self.pellets) + len(self.power_pellets)

    def render_ascii(self, pacman_pos: Tuple[int, int], ghosts: list) -> str:
        ghost_map = {}
        for g in ghosts:
            if g.respawn_timer == 0:
                ghost_map[g.pos] = 'g' if g.frightened else 'G'

        output_rows = []
        for r in range(self.height):
            row_chars = []
            for c in range(self.width):
                pos = (r, c)
                if pos == pacman_pos:
                    row_chars.append('P')
                elif pos in ghost_map:
                    row_chars.append(ghost_map[pos])
                elif pos in self.pellets:
                    row_chars.append('.')
                elif pos in self.power_pellets:
                    row_chars.append('o')
                elif pos in self.walls:
                    row_chars.append('#')
                else:
                    row_chars.append(' ')
            output_rows.append("".join(row_chars))
        return "\n".join(output_rows)