"""Deterministic ghost movement AI."""

from typing import Tuple
from entities import Ghost
from board import Board

DIRECTION_VECTORS = {
    "UP": (-1, 0),
    "LEFT": (0, -1),
    "DOWN": (1, 0),
    "RIGHT": (0, 1)
}

TIE_BREAK_ORDER = ["UP", "LEFT", "DOWN", "RIGHT"]
OPPOSITE_DIRECTION = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT"
}

def move_ghost(ghost: Ghost, pacman_pos: Tuple[int, int], board: Board, frightened_tick: bool) -> None:
    ghost.prev_pos = ghost.pos
    if ghost.respawn_timer > 0:
        ghost.respawn_timer -= 1
        if ghost.respawn_timer == 0:
            ghost.pos = ghost.spawn
            ghost.direction = None
            ghost.frightened = False
        return

    if ghost.frightened and not frightened_tick:
        # Frightened ghosts move at half speed (skip odd / activation ticks)
        return

    current_pos = ghost.pos
    current_dir = ghost.direction
    opposite_dir = OPPOSITE_DIRECTION.get(current_dir) if current_dir else None

    valid_moves = []
    for d in TIE_BREAK_ORDER:
        next_pos = board.get_next_pos(current_pos, d)
        if next_pos != current_pos:  # Wall check passed and moved
            valid_moves.append((d, next_pos))

    if not valid_moves:
        return

    # Filter out 180-degree reverse if options exist, unless trapped in a dead end
    non_reverse_moves = [m for m in valid_moves if m[0] != opposite_dir]
    candidate_moves = non_reverse_moves if non_reverse_moves else valid_moves

    best_move = None
    if ghost.frightened:
        # Maximize Manhattan distance
        max_dist = -1
        for d, pos in candidate_moves:
            dist = abs(pos[0] - pacman_pos[0]) + abs(pos[1] - pacman_pos[1])
            if dist > max_dist:
                max_dist = dist
                best_move = (d, pos)
            elif dist == max_dist:
                # Tie break order
                if best_move is None or TIE_BREAK_ORDER.index(d) < TIE_BREAK_ORDER.index(best_move[0]):
                    best_move = (d, pos)
    else:
        # Minimize Manhattan distance
        min_dist = 999999
        for d, pos in candidate_moves:
            dist = abs(pos[0] - pacman_pos[0]) + abs(pos[1] - pacman_pos[1])
            if dist < min_dist:
                min_dist = dist
                best_move = (d, pos)
            elif dist == min_dist:
                if best_move is None or TIE_BREAK_ORDER.index(d) < TIE_BREAK_ORDER.index(best_move[0]):
                    best_move = (d, pos)

    if best_move:
        ghost.direction = best_move[0]
        ghost.pos = best_move[1]