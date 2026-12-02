"""Board parsing, wall checks, wraparound tunnel math, pellet tracking, and ASCII rendering."""

from typing import List, Tuple, Set

class Board:
    def __init__(self, level_map: List[str] | str):
        if isinstance(level_map, str):
            self.grid: List[List[str]] = [list(row) for row in level_map.strip("\n").split("\n")]
        else:
            self.grid = [list(row) for row in level_map]
            
        self.height = len(self.grid)
        self.width = len(self.grid[0]) if self.height > 0 else 0
        
        self.pellets: Set[Tuple[int, int]] = set()
        self.power_pellets: Set[Tuple[int, int]] = set()
        self.pacman_spawn: Tuple[int, int] = (1, 1)
        self.ghost_spawns: List[Tuple[int, int]] = []
        
        self._parse_board()

    def _parse_board(self) -> None:
        for r in range(self.height):
            for c in range(self.width):
                char = self.grid[r][c]
                if char == '.':
                    self.pellets.add((r, c))
                    self.grid[r][c] = '.'
                elif char == 'o':
                    self.power_pellets.add((r, c))
                    self.grid[r][c] = 'o'
                elif char == 'P':
                    self.pacman_spawn = (r, c)
                    self.grid[r][c] = ' '
                elif char == 'G':
                    self.ghost_spawns.append((r, c))
                    self.grid[r][c] = ' '
                elif char == '#':
                    self.grid[r][c] = '#'
                else:
                    self.grid[r][c] = ' '

    def is_wall(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        if r < 0 or r >= self.height or c < 0 or c >= self.width:
            return True
        return self.grid[r][c] == '#'

    def get_next_pos(self, pos: Tuple[int, int], direction: str | None) -> Tuple[int, int]:
        if direction is None:
            return pos
        r, c = pos
        dr, dc = 0, 0
        if direction == "UP":
            dr = -1
        elif direction == "DOWN":
            dr = 1
        elif direction == "LEFT":
            dc = -1
        elif direction == "RIGHT":
            dc = 1

        next_r = r + dr
        next_c = c + dc

        # Tunnel wrap
        if next_c < 0 and r >= 0 and r < self.height:
            if not self.is_wall((r, self.width - 1)):
                return (r, self.width - 1)
        elif next_c >= self.width and r >= 0 and r < self.height:
            if not self.is_wall((r, 0)):
                return (r, 0)

        if 0 <= next_r < self.height and 0 <= next_c < self.width:
            if not self.is_wall((next_r, next_c)):
                return (next_r, next_c)

        return pos

    def render_ascii(self, pacman_pos: Tuple[int, int], ghosts: list, frightened: bool) -> str:
        display_grid = [row[:] for row in self.grid]
        
        # Overlay pellets
        for r, c in self.pellets:
            display_grid[r][c] = '.'
        for r, c in self.power_pellets:
            display_grid[r][c] = 'o'
            
        # Overlay ghosts
        ghost_map = {}
        for g in ghosts:
            if g.respawn_timer > 0:
                continue
            symbol = 'g' if g.frightened else 'G'
            ghost_map[g.pos] = symbol
            
        for pos, sym in ghost_map.items():
            display_grid[pos[0]][pos[1]] = sym
            
        # Pac-Man takes precedence
        display_grid[pacman_pos[0]][pacman_pos[1]] = 'P'
        
        return "\n".join("".join(row) for row in display_grid)