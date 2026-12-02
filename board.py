from __future__ import annotations


class Board:
    """Handles grid parsing, wall checks, wraparound tunnels, pellet tracking, and ASCII rendering."""

    def __init__(self, level_map: list[str] | str):
        if isinstance(level_map, str):
            self.grid = [list(row) for row in level_map.strip("\n").splitlines()]
        else:
            self.grid = [list(row) for row in level_map]

        self.height = len(self.grid)
        self.width = len(self.grid[0]) if self.height > 0 else 0

        self.pellets: set[tuple[int, int]] = set()
        self.power_pellets: set[tuple[int, int]] = set()
        self.pacman_spawn: tuple[int, int] = (1, 1)
        self.ghost_spawns: list[tuple[int, int]] = []

        self._parse_grid()

    def _parse_grid(self) -> None:
        pacman_found = False
        for r in range(self.height):
            for c in range(self.width):
                char = self.grid[r][c]
                if char == ".":
                    self.pellets.add((r, c))
                    self.grid[r][c] = "."
                elif char == "o":
                    self.power_pellets.add((r, c))
                    self.grid[r][c] = "o"
                elif char == "P":
                    self.pacman_spawn = (r, c)
                    self.grid[r][c] = " "  # Empty floor underneath
                    pacman_found = True
                elif char == "G":
                    self.ghost_spawns.append((r, c))
                    self.grid[r][c] = " "  # Empty floor underneath
                elif char == "#":
                    pass
                else:
                    # Treat anything else as walkable space if not wall
                    if char != " ":
                        self.grid[r][c] = " "

        if not pacman_found and self.height > 0 and self.width > 0:
            self.pacman_spawn = (0, 0)
        if not self.ghost_spawns and self.height > 0 and self.width > 0:
            self.ghost_spawns.append((0, 1))

    @property
    def remaining_pellets(self) -> int:
        return len(self.pellets) + len(self.power_pellets)

    def is_wall(self, pos: tuple[int, int]) -> bool:
        r, c = pos
        if r < 0 or r >= self.height or c < 0 or c >= self.width:
            return True
        return self.grid[r][c] == "#"

    def get_wrapped_pos(self, pos: tuple[int, int], direction: str | None) -> tuple[int, int]:
        if direction is None:
            return pos
        dr, dc = self.get_delta(direction)
        r, c = pos
        nr, nc = r + dr, c + dc

        # Vertical out-of-bounds is always blocked
        if nr < 0 or nr >= self.height:
            return pos

        # Horizontal wraparound tunnels
        if nc < 0:
            nc = self.width - 1
        elif nc >= self.width:
            nc = 0

        if self.grid[nr][nc] == "#":
            return pos

        return (nr, nc)

    @staticmethod
    def get_delta(direction: str) -> tuple[int, int]:
        if direction == "UP":
            return (-1, 0)
        if direction == "DOWN":
            return (1, 0)
        if direction == "LEFT":
            return (0, -1)
        if direction == "RIGHT":
            return (0, 1)
        return (0, 0)

    def remove_pellet(self, pos: tuple[int, int]) -> str | None:
        if pos in self.pellets:
            self.pellets.remove(pos)
            return "pellet"
        if pos in self.power_pellets:
            self.power_pellets.remove(pos)
            return "power"
        return None

    def render_ascii(
        self,
        pacman_pos: tuple[int, int],
        ghosts: list,
        show_ghosts: bool = True,
    ) -> str:
        display = [row[:] for row in self.grid]

        # Draw pellets and power pellets
        for r, c in self.pellets:
            display[r][c] = "."
        for r, c in self.power_pellets:
            display[r][c] = "o"

        if show_ghosts:
            # Draw ghosts (reverse order or handle overlap gracefully)
            for g in ghosts:
                gr, gc = g.pos
                if 0 <= gr < self.height and 0 <= gc < self.width:
                    if g.respawn_timer > 0:
                        display[gr][gc] = "G"
                    elif g.frightened:
                        display[gr][gc] = "g"
                    else:
                        display[gr][gc] = "G"

        # Draw Pac-Man (Pac-Man takes precedence over ghosts if same tile)
        pr, pc = pacman_pos
        if 0 <= pr < self.height and 0 <= pc < self.width:
            display[pr][pc] = "P"

        return "\n".join("".join(row) for row in display)