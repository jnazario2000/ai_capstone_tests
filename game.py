"""Main Pac-Man game logic and CLI entrypoint."""

import sys
from typing import List, Tuple, Callable, Dict, Any

from board import Board
from entities import PacMan, Ghost, VALID_DIRECTIONS
from ai import move_ghost

DEFAULT_LEVEL = [
    "###########",
    "#P..o...o.#",
    "#.###.#.###",
    "#.G...G...#",
    "#.###.#.###",
    "#.........#",
    "###########"
]

class PacManGame:
    def __init__(self, level_map: List[str] | str = DEFAULT_LEVEL, *, lives: int = 3, frightened_duration: int = 10, respawn_duration: int = 3):
        self.board = Board(level_map)
        self.lives = lives
        self.frightened_duration = frightened_duration
        self.respawn_duration = respawn_duration
        
        self.score = 0
        self.tick = 0
        self.status = "playing"  # "playing", "won", "lost"
        self.frightened_timer = 0
        self.combo_count = 0
        
        self.pacman = PacMan(
            pos=self.board.pacman_spawn,
            spawn=self.board.pacman_spawn
        )
        
        self.ghosts: List[Ghost] = []
        # If no explicit ghost spawn, default to board center or pacman spawn
        ghost_spawns = self.board.ghost_spawns if self.board.ghost_spawns else [self.board.pacman_spawn]
        for gs in ghost_spawns:
            self.ghosts.append(Ghost(pos=gs, spawn=gs))

    @property
    def remaining_pellets(self) -> int:
        return len(self.board.pellets) + len(self.board.power_pellets)

    def set_direction(self, direction: str | None) -> None:
        if direction is not None and direction not in VALID_DIRECTIONS:
            raise ValueError(f"Invalid direction: {direction}")
        self.pacman.pending_direction = direction

    def step(self, direction: str | None = None) -> Dict[str, Any]:
        if direction is not None:
            self.set_direction(direction)

        if self.status != "playing":
            return self._summary_dict()

        self.tick += 1

        # 1. Move Pac-Man
        # Check pending direction first
        moved = False
        if self.pacman.pending_direction is not None:
            next_pos = self.board.get_next_pos(self.pacman.pos, self.pacman.pending_direction)
            if next_pos != self.pacman.pos:
                self.pacman.direction = self.pacman.pending_direction
                self.pacman.pos = next_pos
                moved = True

        if not moved and self.pacman.direction is not None:
            next_pos = self.board.get_next_pos(self.pacman.pos, self.pacman.direction)
            if next_pos != self.pacman.pos:
                self.pacman.pos = next_pos
            else:
                # Current direction blocked, keep pending direction retained
                pass

        # 2. Resolve tile pickup
        p_pos = self.pacman.pos
        if p_pos in self.board.pellets:
            self.board.pellets.remove(p_pos)
            self.score += 10
        elif p_pos in self.board.power_pellets:
            self.board.power_pellets.remove(p_pos)
            self.score += 50
            self.frightened_timer = self.frightened_duration
            self.combo_count = 0
            for g in self.ghosts:
                if g.respawn_timer == 0:
                    g.frightened = True
                    # Reverse frightened ghost's direction if set
                    if g.direction == "UP": g.direction = "DOWN"
                    elif g.direction == "DOWN": g.direction = "UP"
                    elif g.direction == "LEFT": g.direction = "RIGHT"
                    elif g.direction == "RIGHT": g.direction = "LEFT"

        # 3. Check win condition
        if self.remaining_pellets == 0:
            self.status = "won"
            return self._summary_dict()

        # 4. Move ghosts
        # Frightened ghosts move on 2nd, 4th, 6th frightened ticks etc.
        # frightened_timer starts at frightened_duration and ticks down.
        # Elapsed frightened ticks = frightened_duration - frightened_timer
        elapsed_frightened = self.frightened_duration - self.frightened_timer if self.frightened_timer > 0 else 0
        frightened_tick = (elapsed_frightened > 0 and elapsed_frightened % 2 == 0)

        ghost_prev_positions = {id(g): g.pos for g in self.ghosts}
        pacman_prev_pos = p_pos # Note: pacman already moved, but for head-on check we need what was before or track positions.
        # Actually, let's track pacman_prev_pos explicitly in step:
        # We can store pacman's pos before move at the start of step():
        pass

        # Let's refine pacman prev pos tracking inside step properly:
        # (We will capture pac_prev at the very beginning of step)

    def _summary_dict(self) -> Dict[str, Any]:
        return {
            "tick": self.tick,
            "score": self.score,
            "lives": self.lives,
            "status": self.status,
            "pacman_pos": self.pacman.pos,
            "remaining_pellets": self.remaining_pellets
        }

    def render_ascii(self) -> str:
        return self.board.render_ascii(self.pacman.pos, self.ghosts, self.frightened_timer > 0)


# Overwrite step method with precise tracking of prev positions for collision
def _accurate_step(self, direction: str | None = None) -> Dict[str, Any]:
    if direction is not None:
        self.set_direction(direction)

    if self.status != "playing":
        return self._summary_dict()

    self.tick += 1
    pacman_prev_pos = self.pacman.pos

    # 1. Move Pac-Man
    moved = False
    if self.pacman.pending_direction is not None:
        next_pos = self.board.get_next_pos(self.pacman.pos, self.pacman.pending_direction)
        if next_pos != self.pacman.pos:
            self.pacman.direction = self.pacman.pending_direction
            self.pacman.pos = next_pos
            moved = True

    if not moved and self.pacman.direction is not None:
        next_pos = self.board.get_next_pos(self.pacman.pos, self.pacman.direction)
        if next_pos != self.pacman.pos:
            self.pacman.pos = next_pos

    # 2. Resolve pellet pickup
    p_pos = self.pacman.pos
    if p_pos in self.board.pellets:
        self.board.pellets.remove(p_pos)
        self.score += 10
    elif p_pos in self.board.power_pellets:
        self.board.power_pellets.remove(p_pos)
        self.score += 50
        self.frightened_timer = self.frightened_duration
        self.combo_count = 0
        for g in self.ghosts:
            if g.respawn_timer == 0:
                g.frightened = True
                if g.direction == "UP": g.direction = "DOWN"
                elif g.direction == "DOWN": g.direction = "UP"
                elif g.direction == "LEFT": g.direction = "RIGHT"
                elif g.direction == "RIGHT": g.direction = "LEFT"

    # 3. Check win condition
    if self.remaining_pellets == 0:
        self.status = "won"
        return self._summary_dict()

    # 4. Move ghosts
    elapsed_frightened = self.frightened_duration - self.frightened_timer if self.frightened_timer > 0 else 0
    frightened_tick = (elapsed_frightened > 0 and elapsed_frightened % 2 == 0)

    ghost_prev_positions = {id(g): g.pos for g in self.ghosts}

    for g in self.ghosts:
        move_ghost(g, self.pacman.pos, self.board, frightened_tick)

    # 5. Resolve collisions (Same-Tile AND Head-On Swap)
    collision_occurred = False
    frightened_eaten = []

    for g in self.ghosts:
        if g.respawn_timer > 0:
            continue
        
        g_prev = ghost_prev_positions.get(id(g), g.pos)
        same_tile = (self.pacman.pos == g.pos)
        head_on = (self.pacman.pos == g_prev and g.pos == pacman_prev_pos)

        if same_tile or head_on:
            if g.frightened:
                frightened_eaten.append(g)
            else:
                collision_occurred = True

    if frightened_eaten:
        for g in frightened_eaten:
            points = 200 * (2 ** self.combo_count)
            self.score += points
            self.combo_count += 1
            g.frightened = False
            g.respawn_timer = self.respawn_duration
            g.pos = g.spawn
            g.direction = None

    if collision_occurred:
        self.lives -= 1
        if self.lives <= 0:
            self.status = "lost"
        else:
            # Reset positions and state
            self.pacman.pos = self.pacman.spawn
            self.pacman.direction = None
            self.pacman.pending_direction = None
            for g in self.ghosts:
                g.pos = g.spawn
                g.direction = None
                g.frightened = False
                g.respawn_timer = 0
            self.frightened_timer = 0
            self.combo_count = 0

    # 6. Decrement frightened_timer at end of tick on ticks AFTER power-pellet activation
    if self.frightened_timer > 0:
        self.frightened_timer -= 1
        if self.frightened_timer == 0:
            self.combo_count = 0
            for g in self.ghosts:
                g.frightened = False

    return self._summary_dict()

PacManGame.step = _accurate_step


def run_cli(level_map=None, input_fn=None, output_fn=None, clear_screen: bool = True) -> PacManGame:
    if level_map is None:
        level_map = DEFAULT_LEVEL
    if output_fn is None:
        output_fn = print

    game = PacManGame(level_map)

    key_map = {
        'w': "UP", 'up': "UP",
        's': "DOWN", 'down': "DOWN",
        'a': "LEFT", 'left': "LEFT",
        'd': "RIGHT", 'right': "RIGHT",
        '': None, 'repeat': None
    }

    while game.status == "playing":
        output_text = []
        if clear_screen:
            output_text.append("\033[2J\033[H")

        output_text.append(game.render_ascii())
        hud = (
            f"Score: {game.score} | Lives: {game.lives} | Pellets: {game.remaining_pellets} | "
            f"Frightened: {game.frightened_timer} | Combo: {game.combo_count}"
        )
        output_text.append(hud)
        output_text.append("Controls: W/A/S/D to move, Enter=repeat dir, Q=quit.")

        output_fn("\n".join(output_text))

        try:
            if input_fn is not None:
                raw_input = input_fn("Move (W/A/S/D/Q): ")
            else:
                raw_input = input("Move (W/A/S/D/Q): ")
        except (EOFError, KeyboardInterrupt):
            game.status = "lost"
            break

        if raw_input is None:
            cmd = ""
        else:
            cmd = raw_input.strip().lower()

        if cmd in ('q', 'quit'):
            game.status = "lost"
            break
        elif cmd in key_map:
            direction = key_map[cmd]
            game.step(direction)
        else:
            # Ignore unknown keys gracefully with a short hint
            if output_fn:
                output_fn(f"Unknown key '{raw_input}'. Use W, A, S, D or Q.")
            # Step game without changing direction
            game.step()

    # Final render & summary
    final_output = []
    if clear_screen:
        final_output.append("\033[2J\033[H")
    final_output.append(game.render_ascii())
    if game.status == "won":
        final_output.append(f"\nYOU WON! Final Score: {game.score}")
    else:
        final_output.append(f"\nGAME OVER. Final Score: {game.score}")

    output_fn("\n".join(final_output))
    return game


if __name__ == "__main__":
    run_cli()