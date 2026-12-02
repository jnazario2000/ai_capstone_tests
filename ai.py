"""Deterministic ghost movement AI (normal chase, frightened flee, dead-end handling, tie-breaking)."""

from typing import Tuple, List
from entities import Ghost
from board import Board

DIRECTION_VECTORS = {
    "UP": (-1, 0),
    "LEFT": (0, -1),
    "DOWN": (1, 0),
    "RIGHT": (0, 1),
}

OPPOSITE_DIRECTION = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
    None: None,
}

TIE_BREAK_ORDER = ["UP", "LEFT", "DOWN", "RIGHT"]

def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

def get_ghost_next_move(ghost: Ghost, pacman_pos: Tuple[int, int], board: Board, frightened_tick_counter: int) -> None:
    if ghost.respawn_timer > 0:
        return

    if ghost.frightened:
        # Frightened ghosts move at half speed: move only on even elapsed frightened ticks (2nd, 4th, 6th...)
        if frightened_tick_counter % 2 != 0:
            return

    r, c = ghost.pos
    valid_moves: List[Tuple[str, Tuple[int, int]]] = []

    for d in TIE_BREAK_ORDER:
        dr, dc = DIRECTION_VECTORS[d]
        next_pos = board.wrap_position((r + dr, c + dc))
        if not board.is_wall(next_pos):
            valid_moves.append((d, next_pos))

    if not valid_moves:
        return

    # Never reverse 180 degrees unless trapped in a dead end (i.e. only valid move is opposite)
    non_reverse_moves = []
    opp = OPPOSITE_DIRECTION.get(ghost.direction)
    for d, pos in valid_moves:
        if d != opp:
            non_reverse_moves.append((d, pos))

    chosen_pool = non_reverse_moves if non_reverse_moves else valid_moves

    best_dir = chosen_pool[0][0]
    best_dist = manhattan_distance(chosen_pool[0][1], pacman_pos)

    for d, pos in chosen_pool:
        dist = manhattan_distance(pos, pacman_pos)
        if ghost.frightened:
            # Maximize distance
            if dist > best_dist:
                best_dist = dist
                best_dir = d
        else:
            # Minimize distance
            if dist < best_dist:
                best_dist = dist
                best_dir = d

    ghost.direction = best_dir
    dr, dc = DIRECTION_VECTORS[best_dir]
    ghost.pos = board.wrap_position((r + dr, c + dc))