"""Main Pac-Man game logic and CLI entrypoint."""

from __future__ import annotations
from board import Board
from entities import PacMan, Ghost
from ai import move_ghost

DEFAULT_LEVEL = [
    "###########",
    "#o..P..o..#",
    "#.###.###.#",
    "#.#G...G#.#",
    "#.###.###.#",
    "#.........#",
    "###########"
]


class PacManGame:
    def __init__(
        self,
        level_map: list[str] | str = DEFAULT_LEVEL,
        *,
        lives: int = 3,
        frightened_duration: int = 10,
        respawn_duration: int = 3
    ):
        self.board = Board(level_map)
        self.max_lives = lives
        self.lives = lives
        self.frightened_duration = frightened_duration
        self.respawn_duration = respawn_duration

        self.score = 0
        self.tick = 0
        self.status = "playing"  # "playing", "won", "lost"
        self.frightened_timer = 0
        self.combo_count = 0
        self.frightened_tick_counter = 0

        self.pacman = PacMan(spawn=self.board.pacman_spawn or (1, 1))
        self.ghosts = [Ghost(spawn=spawn) for spawn in self.board.ghost_spawns]
        self._prev_pacman_pos = self.pacman.pos

    @property
    def remaining_pellets(self) -> int:
        return self.board.remaining_pellets()

    def set_direction(self, direction: str | None) -> None:
        self.pacman.set_direction(direction)

    def step(self, direction: str | None = None) -> dict:
        if self.status != "playing":
            return {
                "tick": self.tick,
                "score": self.score,
                "lives": self.lives,
                "status": self.status,
                "pacman_pos": self.pacman.pos,
                "remaining_pellets": self.remaining_pellets,
            }

        if direction is not None:
            self.set_direction(direction)

        self.tick += 1

        # Track previous pacman pos before move
        self._prev_pacman_pos = self.pacman.pos

        # 1. Move Pac-Man
        self._move_pacman()

        # 2. Resolve tile pickup
        power_pellet_activated = False
        pellet_type = self.board.remove_pellet(self.pacman.pos)
        if pellet_type == "pellet":
            self.score += 10
        elif pellet_type == "power_pellet":
            self.score += 50
            self.frightened_timer = self.frightened_duration
            self.combo_count = 0
            self.frightened_tick_counter = 0
            power_pellet_activated = True
            for ghost in self.ghosts:
                if ghost.respawn_timer == 0:
                    ghost.frightened = True
                    # Reverse frightened ghost current direction if set
                    if ghost.direction:
                        from ai import get_opposite_direction
                        ghost.direction = get_opposite_direction(ghost.direction)

        # 3. Check win condition before ghosts move
        if self.remaining_pellets == 0:
            self.status = "won"
            return self._summary_dict()

        # 4. Move ghosts
        if self.frightened_timer > 0 and not power_pellet_activated:
            self.frightened_tick_counter += 1
        elif power_pellet_activated:
            self.frightened_tick_counter = 0

        for ghost in self.ghosts:
            move_ghost(ghost, self.board, self.pacman.pos, self.frightened_tick_counter)

        # 5. Resolve collisions (same-tile AND head-on swap)
        collision_occurred = self._resolve_collisions()
        if collision_occurred:
            if self.status == "lost":
                return self._summary_dict()

        # 6. Decrement frightened_timer at end of tick on ticks AFTER power-pellet activation
        if self.frightened_timer > 0:
            if power_pellet_activated:
                # Do not decrement on the activation tick itself
                pass
            else:
                self.frightened_timer -= 1
                if self.frightened_timer == 0:
                    for ghost in self.ghosts:
                        ghost.frightened = False
                    self.combo_count = 0
                    self.frightened_tick_counter = 0

        return self._summary_dict()

    def _move_pacman(self) -> None:
        # If pending direction is set and walkable, turn and move
        if self.pacman.pending_direction is not None:
            next_pos = self.board.get_next_pos(self.pacman.pos, self.pacman.pending_direction)
            if not self.board.is_wall(next_pos):
                self.pacman.direction = self.pacman.pending_direction
                self.pacman.pos = next_pos
                return

        # Otherwise, if current direction is walkable, keep moving
        if self.pacman.direction is not None:
            next_pos = self.board.get_next_pos(self.pacman.pos, self.pacman.direction)
            if not self.board.is_wall(next_pos):
                self.pacman.pos = next_pos
                return

        # If both blocked, remain stationary (retain pending direction)

    def _resolve_collisions(self) -> bool:
        # Collision occurs when Pac-Man and active ghost (respawn_timer == 0) occupy same tile
        # OR swap adjacent tiles head-on (pacman_pos == ghost_prev_pos and ghost_pos == pacman_prev_pos)
        for ghost in self.ghosts:
            if ghost.respawn_timer > 0:
                continue

            same_tile = (self.pacman.pos == ghost.pos)
            head_on = (self.pacman.pos == ghost.prev_pos and ghost.pos == self._prev_pacman_pos)

            if same_tile or head_on:
                if ghost.frightened:
                    # Eat frightened ghost
                    points = 200 * (2 ** min(self.combo_count, 3))  # 200, 400, 800, 1600 max
                    self.score += points
                    self.combo_count += 1
                    ghost.pos = ghost.spawn
                    ghost.prev_pos = ghost.spawn
                    ghost.frightened = False
                    ghost.respawn_timer = self.respawn_duration
                    ghost.direction = None
                else:
                    # Normal ghost collision: lose life
                    self.lives -= 1
                    if self.lives <= 0:
                        self.status = "lost"
                    else:
                        self._reset_positions_after_death()
                    return True

        self._prev_pacman_pos = self.pacman.pos
        return False

    def _reset_positions_after_death(self) -> None:
        self.pacman.reset()
        for ghost in self.ghosts:
            ghost.reset()
        self.frightened_timer = 0
        self.combo_count = 0
        self.frightened_tick_counter = 0
        self._prev_pacman_pos = self.pacman.pos

    def render_ascii(self) -> str:
        frightened_active = self.frightened_timer > 0
        return self.board.render_ascii(self.pacman.pos, self.ghosts, frightened_active)

    def _summary_dict(self) -> dict:
        return {
            "tick": self.tick,
            "score": self.score,
            "lives": self.lives,
            "status": self.status,
            "pacman_pos": self.pacman.pos,
            "remaining_pellets": self.remaining_pellets,
        }


def run_cli(
    level_map: list[str] | str | None = None,
    input_fn=None,
    output_fn=None,
    clear_screen: bool = True
) -> PacManGame:
    if level_map is None:
        level_map = DEFAULT_LEVEL
    
    if output_fn is None:
        output_fn = print

    if input_fn is None:
        input_fn = input

    game = PacManGame(level_map)

    def clear_term() -> None:
        if clear_screen:
            output_fn("\033[2J\033[H")

    key_map = {
        'w': 'UP',
        'up': 'UP',
        's': 'DOWN',
        'down': 'DOWN',
        'a': 'LEFT',
        'left': 'LEFT',
        'd': 'RIGHT',
        'right': 'RIGHT',
        '': None,  # Repeat current direction on Enter
    }

    while game.status == "playing":
        clear_term()
        board_str = game.render_ascii()
        hud = (
            f"Score: {game.score} | Lives: {game.lives} | Pellets: {game.remaining_pellets} "
            f"| Frightened: {game.frightened_timer}"
        )
        controls = "Controls: W/A/S/D to move, Enter to repeat, Q to quit"
        output_fn(board_str)
        output_fn(hud)
        output_fn(controls)

        try:
            raw_input = input_fn("Command: ")
        except (EOFError, KeyboardInterrupt):
            break

        if raw_input is None:
            cmd_key = ''
        else:
            cmd_key = raw_input.strip().lower()

        if cmd_key in ('q', 'quit'):
            break

        if cmd_key in key_map:
            direction = key_map[cmd_key]
            game.step(direction)
        else:
            output_fn(f"Unknown command: '{raw_input}'. Use W/A/S/D, Enter, or Q.")
            continue

    # Final summary render
    clear_term()
    output_fn(game.render_ascii())
    if game.status == "won":
        output_fn(f"\nYOU WON! Final Score: {game.score}")
    elif game.status == "lost":
        output_fn(f"\nGAME OVER! Final Score: {game.score}")
    else:
        output_fn(f"\nGame Exited. Final Score: {game.score}")

    return game


if __name__ == "__main__":
    run_cli()