"""Main Pac-Man game entrypoint, state management, CLI runner, and DEFAULT_LEVEL."""

from typing import List, Tuple, Callable, Any
from board import Board
from entities import PacMan, Ghost
from ai import get_ghost_next_move, OPPOSITE_DIRECTION

DEFAULT_LEVEL = [
    "###########",
    "#o..#.#..o#",
    "#.###.###.#",
    "#.........#",
    "###.G.G.###",
    "#....P....#",
    "###########",
]

class PacManGame:
    def __init__(
        self,
        level_map: List[str] | str = DEFAULT_LEVEL,
        *,
        lives: int = 3,
        frightened_duration: int = 10,
        respawn_duration: int = 3
    ):
        self.board = Board(level_map)
        self.lives = lives
        self.frightened_duration = frightened_duration
        self.respawn_duration = respawn_duration

        self.score = 0
        self.tick = 0
        self.status = "playing" # "playing", "won", "lost"
        self.frightened_timer = 0
        self.combo_count = 0
        self.frightened_tick_counter = 0
        self._power_pellet_activated_this_tick = False

        self.pacman = PacMan(spawn=self.board.pacman_spawn)
        self.ghosts: List[Ghost] = [Ghost(spawn=spawn) for spawn in self.board.ghost_spawns]

    @property
    def remaining_pellets(self) -> int:
        return self.board.remaining_pellets_count()

    def set_direction(self, direction: str | None) -> None:
        self.pacman.set_direction(direction)

    def step(self, direction: str | None = None) -> dict:
        if direction is not None:
            self.set_direction(direction)

        if self.status != "playing":
            return self._get_status_dict()

        self.tick += 1
        self._power_pellet_activated_this_tick = False

        # 1. Move Pac-Man (buffered turn + tunnel wrap)
        self._move_pacman()

        # Check immediate collision after Pac-Man moves
        if self._check_and_resolve_immediate_collision():
            if self.status != "playing":
                return self._get_status_dict()

        # 2. Resolve tile pickup
        self._resolve_pellet_pickup()

        # 3. Check win condition before ghosts move
        if self.remaining_pellets == 0:
            self.status = "won"
            return self._get_status_dict()

        # Store ghost and pacman positions before ghosts move
        ghost_prev_positions = {id(g): g.pos for g in self.ghosts}
        pacman_before_ghosts_pos = self.pacman.pos

        # Decrement respawn timers for respawning ghosts first
        for g in self.ghosts:
            if g.respawn_timer > 0:
                g.respawn_timer -= 1

        # Manage frightened ticking & counting (only if frightened and not activated this tick)
        if self.frightened_timer > 0 and not self._power_pellet_activated_this_tick:
            self.frightened_tick_counter += 1

        # 4. Move ghosts (active ghosts only, respecting frightened half-speed rules)
        for g in self.ghosts:
            if g.respawn_timer > 0:
                continue
            get_ghost_next_move(g, self.pacman.pos, self.board, self.frightened_tick_counter)

        # 5. Resolve collisions (same-tile AND head-on swap)
        self._resolve_collisions(pacman_before_ghosts_pos, ghost_prev_positions)

        if self.status != "playing":
            return self._get_status_dict()

        # 6. Decrement frightened_timer at end of tick on ticks AFTER power-pellet activation
        if self.frightened_timer > 0:
            if self._power_pellet_activated_this_tick:
                # Do not decrement on the activation tick
                pass
            else:
                self.frightened_timer -= 1
                if self.frightened_timer == 0:
                    for g in self.ghosts:
                        g.frightened = False
                    self.combo_count = 0
                    self.frightened_tick_counter = 0

        return self._get_status_dict()

    def _move_pacman(self) -> None:
        p = self.pacman
        if p.pending_direction is not None:
            next_pos = self.board.get_next_pos(p.pos, p.pending_direction)
            if not self.board.is_wall(next_pos):
                p.direction = p.pending_direction
                p.pos = next_pos
                return

        if p.direction is not None:
            next_pos = self.board.get_next_pos(p.pos, p.direction)
            if not self.board.is_wall(next_pos):
                p.pos = next_pos
                return

    def _check_and_resolve_immediate_collision(self) -> bool:
        for g in self.ghosts:
            if g.respawn_timer > 0:
                continue
            if self.pacman.pos == g.pos:
                if g.frightened:
                    points = 200 * (2 ** self.combo_count)
                    self.score += points
                    self.combo_count += 1
                    g.frightened = False
                    g.respawn_timer = self.respawn_duration
                    g.pos = g.spawn
                    g.direction = None
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.status = "lost"
                    else:
                        self._reset_positions_after_death()
                    return True
        return False

    def _resolve_pellet_pickup(self) -> None:
        pos = self.pacman.pos
        if pos in self.board.pellets:
            self.board.pellets.remove(pos)
            self.score += 10
        elif pos in self.board.power_pellets:
            self.board.power_pellets.remove(pos)
            self.score += 50
            self.frightened_timer = self.frightened_duration
            self.combo_count = 0
            self.frightened_tick_counter = 0
            self._power_pellet_activated_this_tick = True
            for g in self.ghosts:
                if g.respawn_timer == 0:
                    g.frightened = True
                    if g.direction is not None:
                        opp = OPPOSITE_DIRECTION.get(g.direction)
                        if opp and not self.board.is_wall(self.board.get_next_pos(g.pos, opp)):
                            g.direction = opp
                            g.pos = self.board.get_next_pos(g.pos, opp)

    def power_pellets_set(self) -> set:
        return self.board.power_pellets

    def _resolve_collisions(self, pacman_prev_pos: Tuple[int, int], ghost_prev_positions: dict) -> None:
        for g in self.ghosts:
            if g.respawn_timer > 0:
                continue

            same_tile = (self.pacman.pos == g.pos)
            head_on_swap = (self.pacman.pos == ghost_prev_positions.get(id(g), g.pos) and g.pos == pacman_prev_pos)

            if same_tile or head_on_swap:
                if g.frightened:
                    points = 200 * (2 ** self.combo_count)
                    self.score += points
                    self.combo_count += 1
                    g.frightened = False
                    g.respawn_timer = self.respawn_duration
                    g.pos = g.spawn
                    g.direction = None
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.status = "lost"
                    else:
                        self._reset_positions_after_death()
                    break

    def _reset_positions_after_death(self) -> None:
        self.pacman.reset()
        for g in self.ghosts:
            g.reset()
        self.frightened_timer = 0
        self.combo_count = 0
        self.frightened_tick_counter = 0
        self._power_pellet_activated_this_tick = False

    def render_ascii(self) -> str:
        return self.board.render_ascii(self.pacman.pos, self.ghosts)

    def _get_status_dict(self) -> dict:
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
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], Any] | None = None,
    clear_screen: bool = True
) -> PacManGame:
    if level_map is None:
        level_map = DEFAULT_LEVEL

    game = PacManGame(level_map)

    def out(text: str = "") -> None:
        if output_fn is not None:
            output_fn(text)
        else:
            print(text)

    def clear() -> None:
        if clear_screen:
            if output_fn is not None:
                output_fn("\033[2J\033[H")
            else:
                print("\033[2J\033[H", end="")

    mapping = {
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
        if clear_screen:
            clear()

        board_str = game.render_ascii()
        hud = f"Score: {game.score} | Lives: {game.lives} | Pellets: {game.remaining_pellets} | Tick: {game.tick}"
        controls = "Controls: W/A/S/D to move, Enter to repeat, Q to quit"
        out(board_str)
        out(hud)
        out(controls)

        prompt = "Move [W/A/S/D/Q]: "
        try:
            if input_fn is not None:
                raw_inp = input_fn(prompt)
            else:
                raw_inp = input(prompt)
        except (KeyboardInterrupt, EOFError):
            break

        if raw_inp is None:
            raw_inp = ""

        cmd = raw_inp.strip().lower()

        if cmd in ("q", "quit"):
            break

        dir_choice = None
        if cmd == "":
            dir_choice = game.pacman.direction
        elif cmd in mapping:
            dir_choice = mapping[cmd]
        else:
            if output_fn is None:
                print(f"Unknown command: '{raw_inp}'. Use W/A/S/D or Q.")
            continue

        game.step(dir_choice)

    if clear_screen:
        clear()

    out(game.render_ascii())
    out(f"Final Score: {game.score} | Status: {game.status.upper()}")
    if game.status == "won":
        out("Congratulations, You Won!")
    elif game.status == "lost":
        out("Game Over!")

    return game


if __name__ == "__main__":
    run_cli()