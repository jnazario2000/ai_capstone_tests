from __future__ import annotations
import sys
from board import Board
from entities import PacMan, Ghost, VALID_DIRECTIONS
from ai import calculate_ghost_move, get_opposite_direction


DEFAULT_LEVEL = [
    "#############",
    "#.#..o...o#.#",
    "###.###.###.#",
    "#P..#G#...G.#",
    "#.###.###.###",
    "#...o.....o.#",
    "#############",
]


class PacManGame:
    def __init__(
        self,
        level_map: list[str] | str = DEFAULT_LEVEL,
        *,
        lives: int = 3,
        frightened_duration: int = 10,
        respawn_duration: int = 3,
    ):
        self.board = Board(level_map)
        self.lives = lives
        self.frightened_duration = frightened_duration
        self.respawn_duration = respawn_duration

        self.score = 0
        self.tick = 0
        self.status = "playing"  # "playing", "won", "lost"
        self.frightened_timer = 0
        self.combo_count = 0
        self.frightened_tick_counter = 0

        self.pacman = PacMan(pos=self.board.pacman_spawn, spawn=self.board.pacman_spawn)
        self.ghosts = [Ghost(pos=spawn, spawn=spawn) for spawn in self.board.ghost_spawns]

    @property
    def remaining_pellets(self) -> int:
        return self.board.remaining_pellets

    def set_direction(self, direction: str | None) -> None:
        if direction not in VALID_DIRECTIONS:
            raise ValueError(f"Invalid direction: {direction}")
        self.pacman.pending_direction = direction

    def step(self, direction: str | None = None) -> dict:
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

        # Track previous positions for head-on swap collision detection
        pacman_prev_pos = self.pacman.pos
        ghost_prev_positions = {id(g): g.pos for g in self.ghosts}

        # 1. Move Pac-Man (buffered turn + tunnel wrap)
        self._move_pacman()

        # 2. Resolve tile pickup
        pellet_type = self.board.remove_pellet(self.pacman.pos)
        power_pellet_activated = False
        if pellet_type == "pellet":
            self.score += 10
        elif pellet_type == "power":
            self.score += 50
            self.frightened_timer = self.frightened_duration
            self.combo_count = 0
            self.frightened_tick_counter = 0
            power_pellet_activated = True
            for g in self.ghosts:
                if g.respawn_timer == 0:
                    g.frightened = True
                    if g.direction is not None:
                        g.direction = get_opposite_direction(g.direction)

        # 3. Check win condition before ghosts move
        if self.remaining_pellets == 0:
            self.status = "won"
            return self._build_step_dict()

        # 4. Move ghosts
        if self.frightened_timer > 0 and not power_pellet_activated:
            self.frightened_tick_counter += 1

        for g in self.ghosts:
            if g.respawn_timer > 0:
                g.respawn_timer -= 1
                if g.respawn_timer == 0:
                    g.frightened = False
            else:
                new_pos, new_dir = calculate_ghost_move(
                    g, self.pacman.pos, self.board, self.frightened_tick_counter
                )
                g.pos = new_pos
                g.direction = new_dir

        # 5. Resolve collisions (Same-tile AND head-on swap)
        collision_occurred = self._resolve_collisions(pacman_prev_pos, ghost_prev_positions)
        if collision_occurred and self.status == "lost":
            return self._build_step_dict()

        # 6. Decrement frightened_timer at end of tick on ticks AFTER power-pellet activation
        if self.frightened_timer > 0 and not power_pellet_activated:
            self.frightened_timer -= 1
            if self.frightened_timer == 0:
                for g in self.ghosts:
                    g.frightened = False
                self.combo_count = 0

        return self._build_step_dict()

    def _move_pacman(self) -> None:
        p = self.pacman
        # Try pending direction first if set and valid (walkable)
        if p.pending_direction is not None:
            next_pos = self.board.get_wrapped_pos(p.pos, p.pending_direction)
            if next_pos != p.pos:
                p.direction = p.pending_direction
                p.pos = next_pos
                return

        # Otherwise, keep moving in current direction if walkable
        if p.direction is not None:
            next_pos = self.board.get_wrapped_pos(p.pos, p.direction)
            if next_pos != p.pos:
                p.pos = next_pos
                return

        # If both are blocked, remain stationary

    def _resolve_collisions(
        self,
        pacman_prev_pos: tuple[int, int],
        ghost_prev_positions: dict[int, tuple[int, int]],
    ) -> bool:
        collision = False
        for g in self.ghosts:
            if g.respawn_timer > 0:
                continue

            g_prev = ghost_prev_positions[id(g)]
            same_tile = self.pacman.pos == g.pos
            head_on = (self.pacman.pos == g_prev) and (g.pos == pacman_prev_pos)

            if same_tile or head_on:
                collision = True
                if g.frightened:
                    # Eat frightened ghost
                    points = 200 * (2 ** min(self.combo_count, 3))
                    self.score += points
                    self.combo_count += 1
                    g.pos = g.spawn
                    g.frightened = False
                    g.respawn_timer = self.respawn_duration
                    g.direction = None
                else:
                    # Lose life
                    self.lives -= 1
                    if self.lives <= 0:
                        self.status = "lost"
                    else:
                        self._reset_positions()
                    return True
        return collision

    def _reset_positions(self) -> None:
        self.pacman.reset()
        for g in self.ghosts:
            g.reset()
        self.frightened_timer = 0
        self.combo_count = 0
        self.frightened_tick_counter = 0

    def _build_step_dict(self) -> dict:
        return {
            "tick": self.tick,
            "score": self.score,
            "lives": self.lives,
            "status": self.status,
            "pacman_pos": self.pacman.pos,
            "remaining_pellets": self.remaining_pellets,
        }

    def render_ascii(self) -> str:
        return self.board.render_ascii(self.pacman.pos, self.ghosts)


def run_cli(
    level_map=None,
    input_fn=None,
    output_fn=None,
    clear_screen: bool = True,
) -> PacManGame:
    if level_map is None:
        level_map = DEFAULT_LEVEL
    if output_fn is None:
        output_fn = print
    if input_fn is None:
        input_fn = input

    game = PacManGame(level_map)

    key_map = {
        "w": "UP",
        "up": "UP",
        "s": "DOWN",
        "down": "DOWN",
        "a": "LEFT",
        "left": "LEFT",
        "d": "RIGHT",
        "right": "RIGHT",
    }

    while game.status == "playing":
        output_data = []
        if clear_screen:
            output_data.append("\033[2J\033[H")

        output_data.append(game.render_ascii())
        output_data.append(
            f"Score: {game.score} | Lives: {game.lives} | Pellets: {game.remaining_pellets} | Tick: {game.tick}"
        )
        output_data.append("Controls: W/A/S/D to move, Enter (empty) to repeat, Q to quit.")

        output_fn("\n".join(output_data))

        try:
            raw_input = input_fn("Command [W/A/S/D/Q]: ")
        except (EOFError, KeyboardInterrupt):
            break

        if raw_input is None:
            cmd = ""
        else:
            cmd = str(raw_input).strip().lower()

        if cmd in ("q", "quit"):
            break
        elif cmd == "":
            # Repeat current direction (pass None to step)
            game.step(None)
        elif cmd in key_map:
            game.step(key_map[cmd])
        else:
            # Ignore unknown keys gracefully with hint
            output_fn(f"Unknown command '{raw_input}'. Use W, A, S, D, Q, or Enter.")
            continue

    # Final summary render
    output_data = []
    if clear_screen:
        output_data.append("\033[2J\033[H")

    output_data.append(game.render_ascii())
    output_data.append(
        f"Score: {game.score} | Lives: {game.lives} | Pellets: {game.remaining_pellets} | Tick: {game.tick}"
    )

    if game.status == "won":
        output_data.append("CONGRATULATIONS! YOU WON!")
    elif game.status == "lost":
        output_data.append("GAME OVER! YOU LOST.")
    else:
        output_data.append("GAME EXITED.")

    output_data.append(f"Final Score: {game.score}")
    output_fn("\n".join(output_data))

    return game


if __name__ == "__main__":
    run_cli()