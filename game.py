import sys
from typing import List, Tuple, Callable, Optional, Dict, Any
from board import Board
from entities import PacMan, Ghost
from ai import select_ghost_move

DEFAULT_LEVEL: List[str] = [
    "#############",
    "#P..#..o..#.#",
    "#.###.###.#.#",
    "#o........#.#",
    "#.###.#.###.#",
    "#...G.#.G...#",
    "#############",
]


class PacManGame:
    def __init__(
        self,
        level_map: List[str] | str = DEFAULT_LEVEL,
        *,
        lives: int = 3,
        frightened_duration: int = 10,
        respawn_duration: int = 3,
    ) -> None:
        self.board = Board(level_map)
        self.lives: int = lives
        self.frightened_duration: int = frightened_duration
        self.respawn_duration: int = respawn_duration
        
        self.score: int = 0
        self.tick: int = 0
        self.status: str = "playing"  # "playing", "won", "lost"
        self.frightened_timer: int = 0
        self.combo_count: int = 0
        self.frightened_tick_counter: int = 0  # Tracks ticks since power pellet activated

        self.pacman = PacMan(pos=self.board.pacman_spawn, spawn=self.board.pacman_spawn)
        self.ghosts: List[Ghost] = [
            Ghost(pos=spawn, spawn=spawn) for spawn in self.board.ghost_spawns
        ]

    @property
    def remaining_pellets(self) -> int:
        return len(self.board.pellets) + len(self.board.power_pellets)

    def set_direction(self, direction: Optional[str]) -> None:
        if direction is not None and direction not in ("UP", "DOWN", "LEFT", "RIGHT"):
            raise ValueError(f"Invalid direction: {direction}")
        self.pacman.pending_direction = direction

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

        # 1. Move Pac-Man
        pacman_prev_pos = self.pacman.pos
        moved = False
        
        # Try pending direction first if available
        if self.pacman.pending_direction:
            next_pos = self.board.get_next_position(self.pacman.pos, self.pacman.pending_direction)
            if next_pos != self.pacman.pos:
                self.pacman.pos = next_pos
                self.pacman.direction = self.pacman.pending_direction
                moved = True

        # If not moved with pending, try current direction
        if not moved and self.pacman.direction:
            next_pos = self.board.get_next_position(self.pacman.pos, self.pacman.direction)
            if next_pos != self.pacman.pos:
                self.pacman.pos = next_pos
                moved = True
            else:
                self.pacman.direction = None

        # 2. Resolve tile pickup
        if self.pacman.pos in self.board.pellets:
            self.board.pellets.remove(self.pacman.pos)
            self.score += 10
        elif self.pacman.pos in self.board.power_pellets:
            self.board.power_pellets.remove(self.pacman.pos)
            self.score += 50
            self.frightened_timer = self.frightened_duration
            self.combo_count = 0
            self.frightened_tick_counter = 0
            for ghost in self.ghosts:
                if ghost.respawn_timer == 0:
                    ghost.frightened = True
                    if ghost.direction:
                        opp_map = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                        ghost.direction = opp_map.get(ghost.direction, ghost.direction)

        # 3. Check win condition
        if self.remaining_pellets == 0:
            self.status = "won"
            return {
                "tick": self.tick,
                "score": self.score,
                "lives": self.lives,
                "status": self.status,
                "pacman_pos": self.pacman.pos,
                "remaining_pellets": self.remaining_pellets,
            }

        # Store ghost previous positions for head-on swap collision check
        ghost_prev_positions = {id(g): g.pos for g in self.ghosts}

        # 4. Move ghosts
        is_frightened = self.frightened_timer > 0
        if is_frightened:
            self.frightened_tick_counter += 1

        for ghost in self.ghosts:
            ghost.prev_pos = ghost.pos
            if ghost.respawn_timer > 0:
                ghost.respawn_timer -= 1
                if ghost.respawn_timer == 0:
                    ghost.pos = ghost.spawn
                    ghost.prev_pos = ghost.spawn
            else:
                new_pos, new_dir = select_ghost_move(
                    self.board, ghost, self.pacman, is_frightened, self.frightened_tick_counter
                )
                ghost.pos = new_pos
                ghost.direction = new_dir

        # 5. Resolve collisions (Same-tile AND Head-On Swap)
        collision_occurred = False
        for ghost in self.ghosts:
            if ghost.respawn_timer > 0:
                continue
            
            same_tile = (self.pacman.pos == ghost.pos)
            head_on_swap = (pacman_prev_pos == ghost.pos and self.pacman.pos == ghost_prev_positions.get(id(ghost), ghost.pos))

            if same_tile or head_on_swap:
                if ghost.frightened:
                    # Eat ghost
                    points = 200 * (2 ** self.combo_count)
                    self.score += points
                    self.combo_count += 1
                    ghost.frightened = False
                    ghost.respawn_timer = self.respawn_duration
                    ghost.pos = ghost.spawn
                    ghost.prev_pos = ghost.spawn
                    ghost.direction = None
                else:
                    collision_occurred = True
                    break

        if collision_occurred:
            self.lives -= 1
            if self.lives <= 0:
                self.status = "lost"
            else:
                # Reset positions
                self.pacman.pos = self.pacman.spawn
                self.pacman.direction = None
                self.pacman.pending_direction = None
                self.frightened_timer = 0
                self.combo_count = 0
                self.frightened_tick_counter = 0
                for ghost in self.ghosts:
                    ghost.pos = ghost.spawn
                    ghost.spawn = ghost.spawn
                    ghost.direction = None
                    ghost.frightened = False
                    ghost.respawn_timer = 0
                    ghost.prev_pos = ghost.spawn

        # 6. Decrement frightened_timer at end of tick on ticks AFTER power-pellet activation
        if self.frightened_timer > 0:
            # Check if this tick was the activation tick. On activation tick, timer is set but we decrement on subsequent ticks.
            # Actually, standard behavior: decrement each tick after activation.
            self.frightened_timer -= 1
            if self.frightened_timer == 0:
                for ghost in self.ghosts:
                    ghost.frightened = False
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
        rows: List[str] = []
        for r, row_str in enumerate(self.board.grid):
            row_chars = list(row_str)
            for c in range(len(row_chars)):
                if row_chars[c] == ' ':
                    if (r, c) in self.board.pellets:
                        row_chars[c] = '.'
                    elif (r, c) in self.board.power_pellets:
                        row_chars[c] = 'o'
            rows.append("".join(row_chars))

        # Overlay ghosts and pacman
        grid_matrix = [list(r) for r in rows]

        # Draw ghosts
        for ghost in self.ghosts:
            gr, gc = ghost.pos
            if 0 <= gr < len(grid_matrix) and 0 <= gc < len(grid_matrix[0]):
                if ghost.respawn_timer > 0:
                    grid_matrix[gr][gc] = 'G'  # Or spawn indicator, but specs say G
                elif ghost.frightened:
                    grid_matrix[gr][gc] = 'g'
                else:
                    grid_matrix[gr][gc] = 'G'

        # Draw Pac-Man
        pr, pc = self.pacman.pos
        if 0 <= pr < len(grid_matrix) and 0 <= pc < len(grid_matrix[0]):
            grid_matrix[pr][pc] = 'P'

        return "\n".join("".join(row) for row in grid_matrix)


def run_cli(
    level_map: Optional[List[str] | str] = None,
    input_fn: Optional[Callable[[str], str]] = None,
    output_fn: Optional[Callable[[str], None]] = None,
    clear_screen: bool = True,
) -> PacManGame:
    if level_map is None:
        level_map = DEFAULT_LEVEL
    if output_fn is None:
        output_fn = print
    if input_fn is None:
        input_fn = input

    game = PacManGame(level_map)

    while game.status == "playing":
        board_str = game.render_ascii()
        hud = (
            f"Score: {game.score} | Lives: {game.lives} | Pellets: {game.remaining_pellets} | "
            f"Tick: {game.tick}\n"
            f"Controls: W/A/S/D to move, Enter to repeat, Q to quit."
        )
        screen_output = f"{board_str}\n{hud}"

        if clear_screen:
            # ANSI escape to clear screen and move cursor to top-left safely
            output_fn("\033[2J\033[H")

        output_fn(screen_output)

        try:
            raw_input = input_fn("Command [W/A/S/D/Q]: ")
        except (EOFError, KeyboardInterrupt):
            break

        if raw_input is None:
            cmd = ""
        else:
            cmd = raw_input.strip().lower()

        if cmd in ("q", "quit"):
            break
        elif cmd in ("w", "up"):
            game.step("UP")
        elif cmd in ("s", "down"):
            game.step("DOWN")
        elif cmd in ("a", "left"):
            game.step("LEFT")
        elif cmd in ("d", "right"):
            game.step("RIGHT")
        elif cmd == "":
            # Repeat current direction / step without changing direction
            game.step()
        else:
            output_fn(f"Unknown command: '{raw_input}'. Use W, A, S, D, or Q.")
            # Small pause or continue so user can read hint if interactive
            continue

    # Final summary display
    board_str = game.render_ascii()
    final_hud = f"=== GAME OVER ({game.status.upper()}) ===\nFinal Score: {game.score} | Lives: {game.lives}"
    if clear_screen:
        output_fn("\033[2J\033[H")
    output_fn(f"{board_str}\n{final_hud}")

    return game


if __name__ == "__main__":
    run_cli()