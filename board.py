"""Board parsing, wall checks, wraparound tunnel math, pellet tracking, and ASCII rendering."""

from __future__ import annotations


class Board:
    def __init__(self, level_map: list[str] | str):
        if isinstance(level_map, str):
            self.grid = [list(row) for row in level_map.strip("\n").splitlines()]
        else:
            self.grid = [list(row) for row in level_map]
        
        self.height = len(self.grid)
        self.width = len(self.grid[0]) if self.height > 0 else 0
        
        # Track pellets, power pellets, floor tiles, pacman spawn, and ghost spawns
        self.pellets: set[tuple[int, int]] = set()
        self.power_pellets: set[tuple[int, int]] = set()
        self.pacman_spawn: tuple[int, int] | None = None
        self.ghost_spawns: list[tuple[int, int]] = []
        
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
                    self.grid[r][c] = ' '  # Floor underneath
                elif char == 'G':
                    self.ghost_spawns.append((r, c))
                    self.grid[r][c] = ' '  # Floor underneath
                elif char == '#':
                    self.grid[r][c] = '#'
                else:
                    self.grid[r][c] = ' '

        if self.pacman_spawn is None:
            self.pacman_spawn = (1, 1)

    def is_wall(self, pos: tuple[int, int]) -> bool:
        r, c = pos
        if r < 0 or r >= self.height or c < 0 or c >= self.width:
            return True
        return self.grid[r][c] == '#'

    def get_next_pos(self, pos: tuple[int, int], direction: str | None) -> tuple[int, int]:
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

        # Check horizontal tunnel wraparound
        if next_c < 0 and r >= 0 and r < self.height:
            if not self.is_wall((r, self.width - 1)):
                return (r, self.width - 1)
        elif next_c >= self.width and r >= 0 and r < self.height:
            if not self.is_wall((r, 0)):
                return (r, 0)

        # Standard boundary or wall check
        if 0 <= next_r < self.height and 0 <= next_c < self.width:
            return (next_r, next_c)
        
        return pos

    def remaining_pellets(self) -> int:
        return len(self.pellets) + len(self.power_pellets)

    def remove_pellet(self, pos: tuple[int, int]) -> str | None:
        if pos in self.pellets:
            self.pellets.remove(pos)
            return "pellet"
        if pos in self.power_pellets:
            self.power_pellets.remove(pos)
            return "power_pellet"
        return None

    def render_ascii(self, pacman_pos: tuple[int, int], ghosts: list, frightened: bool) -> str:
        # Build dynamic grid copy
        display_grid = [row[:] for row in self.grid]
        
        # Place pellets & power pellets
        for r, c in self.pellets:
            display_grid[r][c] = '.'
        for r, c in self.power_pellets:
            display_grid[r][c] = 'o'

        # Place ghosts (only if not respawning or show them at spawn if respawning)
        # Note: ghosts list contains Ghost entities
        for g in ghosts:
            gr, gc = g.pos
            if 0 <= gr < self.height and 0 <= gc < self.width:
                if g.respawn_timer == 0:
                    display_grid[gr][gc] = 'g' if g.frightened else 'G'

        # Place Pac-Man (overrides ghost if same cell)
        pr, pc = pacman_pos
        if 0 <= pr < self.height and 0 <= pc < self.width:
            display_grid[pr][pc] = 'P'

        return "\n".join("".join(row) for row in display_grid)