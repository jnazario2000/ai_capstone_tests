from typing import List, Tuple, Set


class Board:
    def __init__(self, level_map: List[str] | str):
        if isinstance(level_map, str):
            self.grid: List[str] = [row for row in level_map.strip("\n").split("\n")]
        else:
            self.grid = list(level_map)
        
        self.height: int = len(self.grid)
        self.width: int = len(self.grid[0]) if self.height > 0 else 0
        
        self.pellets: Set[Tuple[int, int]] = set()
        self.power_pellets: Set[Tuple[int, int]] = set()
        self.pacman_spawn: Tuple[int, int] = (1, 1)
        self.ghost_spawns: List[Tuple[int, int]] = []
        
        self._parse_map()

    def _parse_map(self) -> None:
        cleaned_grid: List[str] = []
        for r, row_str in enumerate(self.grid):
            new_row_chars = []
            for c, char in enumerate(row_str):
                if char == '#':
                    new_row_chars.append('#')
                elif char == '.':
                    self.pellets.add((r, c))
                    new_row_chars.append(' ')
                elif char == 'o':
                    self.power_pellets.add((r, c))
                    new_row_chars.append(' ')
                elif char == 'P':
                    self.pacman_spawn = (r, c)
                    new_row_chars.append(' ')
                elif char == 'G':
                    self.ghost_spawns.append((r, c))
                    new_row_chars.append(' ')
                else:
                    new_row_chars.append(' ')
            cleaned_grid.append("".join(new_row_chars))
        self.grid = cleaned_grid
        if not self.ghost_spawns:
            self.ghost_spawns.append(self.pacman_spawn)

    def is_wall(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        if r < 0 or r >= self.height:
            return True
        # Handle wraparound tunnel columns
        if c < 0 or c >= self.width:
            return False  # Tunnel opening
        return self.grid[r][c] == '#'

    def wrap_position(self, pos: Tuple[int, int]) -> Tuple[int, int]:
        r, c = pos
        if c < 0:
            c = self.width - 1
        elif c >= self.width:
            c = 0
        return (r, c)

    def get_next_position(self, pos: Tuple[int, int], direction: str) -> Tuple[int, int]:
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
        nr, nc = r + dr, c + dc
        
        # Check tunnel wrap
        if nc < 0 or nc >= self.width:
            wrapped_c = self.width - 1 if nc < 0 else 0
            if not self.is_wall((nr, wrapped_c)):
                return (nr, wrapped_c)
            return pos
        
        if not self.is_wall((nr, nc)):
            return (nr, nc)
        
        return pos