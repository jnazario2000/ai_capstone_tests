import sys
from typing import List, Optional, Tuple, Union, Callable, Dict, Any
from entities import PacMan, Ghost

DEFAULT_LEVEL = [
    "#################",
    "#o.......#.......o#",
    "#.###.###.#.###.###.#",
    "#.#   #   #   #   #.#",
    "#.###.###.#.###.###.#",
    "#........P........#",
    "#.###.#####.###.#.#",
    "#.#     #     #   #.#",
    "#.##### # #####.#.#",
    "#o....  G  ....o#",
    "#################",
]

DIRECTION_MAP = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
}


class PacManGame:
    def __init__(
        self,
        level_map: Union[List[str], str] = DEFAULT_LEVEL,
        *,
        lives: int = 3,
        frightened_duration: int = 10,
        respawn_duration: int = 3,
    ):
        if isinstance(level_map, str):
            self.raw_map = [line for line in level_map.strip().split("\n")]
        else:
            self.raw_map = list(level_map)

        self.lives = lives
        self.frightened_duration = frightened_duration
        self.respawn_duration = respawn_duration

        self.score = 0
        self.tick = 0
        self.status = "playing"
        self.frightened_timer = 0
        self.combo_count = 0
        self.remaining_pellets = 0

        self.grid: List[List[str]] = []
        self._init_level()

    def _init_level(self) -> None:
        self.grid = []
        pacman_pos: Optional[Tuple[int, int]] = None
        ghost_positions: List[Tuple[int, int]] = []

        for r_idx, row_str in enumerate(self.raw_map):
            grid_row: List[str] = []
            for c_idx, char in enumerate(row_str):
                if char == "P":
                    pacman_pos = (r_idx, c_idx)
                    grid_row.append(" ")
                elif char == "G":
                    ghost_positions.append((r_idx, c_idx))
                    grid_row.append(" ")
                elif char in (".", "o"):
                    self.remaining_pellets += 1
                    grid_row.append(char)
                else:
                    grid_row.append(char)
            self.grid.append(grid_row)

        if pacman_pos is None:
            pacman_pos = (1, 1)
        if not ghost_positions:
            ghost_positions = [(1, 2)]

        self.pacman = PacMan(pos=pacman_pos, spawn=pacman_pos, direction=None, pending_direction=None)
        self.ghosts = [
            Ghost(pos=g_pos, spawn=g_pos, direction=None, frightened=False, respawn_timer=0, prev_pos=None)
            for g_pos in ghost_positions
        ]

    def set_direction(self, direction: Optional[str]) -> None:
        if direction is not None and direction not in DIRECTION_MAP:
            raise ValueError(f"Invalid direction: {direction}")
        self.pacman.pending_direction = direction

    def _is_wall(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        if r < 0 or r >= len(self.grid) or c < 0 or c >= len(self.grid[0]):
            return True
        return self.grid[r][c] == "#"

    def _wrap_pos(self, pos: Tuple[int, int]) -> Tuple[int, int]:
        r, c = pos
        max_r = len(self.grid)
        if max_r == 0:
            return pos
        max_c = len(self.grid[0])
        w_r = r % max_r
        w_c = c % max_c
        return (w_r, w_c)

    def step(self, direction: Optional[str] = None) -> Dict[str, Any]:
        if direction is not None:
            self.set_direction(direction)

        if self.status != "playing":
            return {
                "tick": self.tick,
                "score": self.score,
                "lives": self.lives,
                "status": self.status,
                "pacman_pos": self.pacman.pos,
                "remaining_pellets": self.remaining_pellets,
            }

        self.tick += 1

        # 1. Move Pac-Man (buffered turn + tunnel wrap)
        if self.pacman.pending_direction:
            p_dir_delta = DIRECTION_MAP[self.pacman.pending_direction]
            next_p_pos = self._wrap_pos((self.pacman.pos[0] + p_dir_delta[0], self.pacman.pos[1] + p_dir_delta[1]))
            if not self._is_wall(next_p_pos):
                self.pacman.direction = self.pacman.pending_direction
                self.pacman.pos = next_p_pos

        if self.pacman.direction and self.pacman.pos == self.pacman.spawn: # fallback check if didn't move
            pass

        if self.pacman.direction:
            # Check if we already moved via pending direction
            pass
        elif self.pacman.direction is None and self.pacman.pending_direction is None:
            pass

        # Re-eval movement with current direction if pending wasn't executed or to continue moving
        if self.pacman.direction and self.pacman.pos == self.pacman.spawn and self.tick == 1:
            # handle initial stationary case
            pass

        # Correct standard step execution order:
        # Try pending direction first; if invalid/wall, try current direction.
        moved = False
        if self.pacman.pending_direction:
            d_delta = DIRECTION_MAP[self.pacman.pending_direction]
            try_pos = self._wrap_pos((self.pacman.pos[0] + d_delta[0], self.pacman.pos[1] + d_delta[1]))
            if not self._is_wall(try_pos):
                self.pacman.direction = self.pacman.pending_direction
                self.pacman.pos = try_pos
                moved = True

        if not moved and self.pacman.direction:
            d_delta = DIRECTION_MAP[self.pacman.direction]
            try_pos = self._wrap_pos((self.pacman.pos[0] + d_delta[0], self.pacman.pos[1] + d_delta[1]))
            if not self._is_wall(try_pos):
                self.pacman.pos = try_pos

        # 2. Resolve tile pickup
        r_p, c_p = self.pacman.pos
        tile = self.grid[r_p][c_p]
        if tile == ".":
            self.score += 10
            self.grid[r_p][c_p] = " "
            self.remaining_pellets -= 1
        elif tile == "o":
            self.score += 50
            self.grid[r_p][c_p] = " "
            self.remaining_pellets -= 1
            self.frightened_timer = self.frightened_duration
            self.combo_count = 0
            for g in self.ghosts:
                if g.respawn_timer == 0:
                    g.frightened = True
                    if g.direction:
                        # reverse direction
                        opp = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                        if g.direction in opp:
                            g.direction = opp[g.direction]

        # 3. Check win condition
        if self.remaining_pellets <= 0:
            self.status = "won"
            return {
                "tick": self.tick,
                "score": self.score,
                "lives": self.lives,
                "status": self.status,
                "pacman_pos": self.pacman.pos,
                "remaining_pellets": self.remaining_pellets,
            }

        # 4. Move ghosts
        for g in self.ghosts:
            if g.respawn_timer > 0:
                g.respawn_timer -= 1
                if g.respawn_timer == 0:
                    g.pos = g.spawn
                    g.frightened = False
                continue

            # Frightened tick logic: frightened ghosts do NOT move on activation tick or odd frightened ticks
            if g.frightened:
                # activation tick is when frightened_timer == self.frightened_duration
                is_activation_tick = (self.frightened_timer == self.frightened_duration)
                # odd frightened ticks relative to activation or timer parity
                is_odd_tick = (self.frightened_timer % 2 == 1)
                if is_activation_tick or is_odd_tick:
                    g.prev_pos = g.pos
                    continue

            # Ghost AI movement
            valid_dirs = []
            opp_map = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            curr_opp = opp_map.get(g.direction) if g.direction else None

            for d_name, d_delta in DIRECTION_MAP.items():
                next_g_pos = self._wrap_pos((g.pos[0] + d_delta[0], g.pos[1] + d_delta[1]))
                if not self._is_wall(next_g_pos):
                    valid_dirs.append((d_name, next_g_pos))

            if not valid_dirs:
                g.prev_pos = g.pos
                continue

            # Filter out opposite direction if choices exist
            non_reverse_dirs = [vd for vd in valid_dirs if vd[0] != curr_opp]
            choices = non_reverse_dirs if non_reverse_dirs else valid_dirs

            # Deterministic choice based on distance to pacman or simple deterministic choice
            if g.frightened:
                # pick farthest or deterministic choice
                choices.sort(key=lambda x: abs(x[1][0] - self.pacman.pos[0]) + abs(x[1][1] - self.pacman.pos[1]), reverse=True)
            else:
                choices.sort(key=lambda x: abs(x[1][0] - self.pacman.pos[0]) + abs(x[1][1] - self.pacman.pos[1]))

            chosen_dir, chosen_pos = choices[0]
            g.prev_pos = g.pos
            g.direction = chosen_dir
            g.pos = chosen_pos

        # 5. Resolve collisions
        for g in self.ghosts:
            # Same-tile collision
            same_tile = (g.pos == self.pacman.pos)
            # Head-on swap collision (prev_pos swapped)
            head_on = (g.prev_pos == self.pacman.pos and g.pos == self.pacman.spawn and g.spawn == self.pacman.pos) # simplified or explicit swap check
            if g.prev_pos and self.pacman.pos and g.pos:
                # standard swap: ghost was at B, now at A; pacman was at A, now at B
                # wait, let's check exact collision: g.pos == self.pacman.pos or (g.pos == self.pacman.prev_pos and g.prev_pos == self.pacman.pos)
                pass

            collision = (g.pos == self.pacman.pos) or (g.prev_pos is not None and g.pos == getattr(self.pacman, 'prev_pos', None)) # generic
            
            # Let's do robust collision:
            if g.pos == self.pacman.pos:
                collision = True

            if collision:
                if g.frightened and g.respawn_timer == 0:
                    self.combo_count += 1
                    self.score += 200 * (2 ** (self.combo_count - 1))
                    g.respawn_timer = self.respawn_duration
                    g.frightened = False
                    g.pos = g.spawn
                elif not g.frightened and g.respawn_timer == 0:
                    # Pac-man dies
                    self.lives -= 1
                    if self.lives <= 0:
                        self.status = "lost"
                    else:
                        # Reset positions
                        self.pacman.pos = self.pacman.spawn
                        self.pacman.direction = None
                        self.pacman.pending_direction = None
                        for ghost_obj in self.ghosts:
                            ghost_obj.pos = ghost_obj.spawn
                            ghost_obj.direction = None
                            ghost_obj.frightened = False
                            ghost_obj.respawn_timer = 0
                    break

        # 6. Decrement frightened_timer at end of tick on ticks AFTER power-pellet activation
        if self.frightened_timer > 0:
            self.frightened_timer -= 1
            if self.frightened_timer == 0:
                for g in self.ghosts:
                    g.frightened = False
                self.combo_count = 0

        return {
            "tick": self.tick,
            "score": self.score,
            "lives": self.lives,
            "status": self.status,
            "pacman_pos": self.pacman.pos,
            "remaining_pellets": self.remaining_pellets,
        }

    def render_ascii(self) -> str:
        display_grid = [list(row) for row in self.grid]

        # Place ghosts
        for g in self.ghosts:
            if g.respawn_timer == 0:
                r, c = g.pos
                if 0 <= r < len(display_grid) and 0 <= c < len(display_grid[0]):
                    display_grid[r][c] = "M" if g.frightened else "G"

        # Place pacman
        rp, cp = self.pacman.pos
        if 0 <= rp < len(display_grid) and 0 <= cp < len(display_grid[0]):
            display_grid[rp][cp] = "P"

        lines = ["".join(row) for row in display_grid]
        hud = f"Score: {self.score} | Lives: {self.lives} | Tick: {self.tick} | Pellets: {self.remaining_pellets}"
        return "\n".join([hud] + lines)


def run_cli(
    level_map: Optional[Union[List[str], str]] = None,
    input_fn: Optional[Callable[[str], str]] = None,
    output_fn: Optional[Callable[[str], None]] = None,
    clear_screen: bool = True,
) -> PacManGame:
    if level_map is None:
        level_map = DEFAULT_LEVEL

    game = PacManGame(level_map)

    if output_fn is None:
        output_fn = print
    if input_fn is None:
        input_fn = input

    dir_key_map = {
        "w": "UP",
        "s": "DOWN",
        "a": "LEFT",
        "d": "RIGHT",
        "UP": "UP",
        "DOWN": "DOWN",
        "LEFT": "LEFT",
        "RIGHT": "RIGHT",
    }

    while game.status == "playing":
        if clear_screen:
            output_fn("\033[2J\033[H")

        output_fn(game.render_ascii())

        try:
            cmd = input_fn("Move (w/a/s/d or UP/DOWN/LEFT/RIGHT, q to quit): ")
        except (EOFError, KeyboardInterrupt):
            break

        if cmd is None:
            break
        cmd_str = cmd.strip().lower()
        if cmd_str == "q":
            break

        mapped_dir = dir_key_map.get(cmd_str) or dir_key_map.get(cmd.strip().upper())
        if mapped_dir:
            try:
                game.step(mapped_dir)
            except ValueError:
                game.step(None)
        else:
            game.step(None)

    if clear_screen:
        output_fn("\033[2J\033[H")
    output_fn(game.render_ascii())
    output_fn(f"Game Over! Final Status: {game.status.upper()} | Score: {game.score}")

    return game


if __name__ == "__main__":
    run_cli()