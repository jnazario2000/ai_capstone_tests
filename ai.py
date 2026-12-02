"""Deterministic ghost movement AI."""

from __future__ import annotations
from entities import Ghost, VALID_DIRECTIONS, DIRECTION_VECTORS
from board import Board

# Deterministic tie-break order for equal distances
TIE_BREAK_ORDER = ["UP", "LEFT", "DOWN", "RIGHT"]


def get_opposite_direction(direction: str | None) -> str | None:
    if direction == "UP":
        return "DOWN"
    if direction == "DOWN":
        return "UP"
    if direction == "LEFT":
        return "RIGHT"
    if direction == "RIGHT":
        return "LEFT"
    return None


def calculate_manhattan_distance(pos1: tuple[int, int], pos2: tuple[int, int]) -> int:
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def move_ghost(ghost: Ghost, board: Board, pacman_pos: tuple[int, int], frightened_tick_count: int) -> None:
    ghost.prev_pos = ghost.pos

    if ghost.respawn_timer > 0:
        ghost.respawn_timer -= 1
        if ghost.respawn_timer == 0:
            ghost.pos = ghost.spawn
            ghost.prev_pos = ghost.spawn
            ghost.frightened = False
            ghost.direction = None
        return

    # Frightened ghosts move at half speed: only on even frightened ticks (2nd, 4th, 6th...)
    if ghost.frightened:
        if frightened_tick_count % 2 != 0:
            return  # Skip movement on odd frightened ticks or activation tick

    # Determine possible next moves (disallow 180 reverse unless trapped)
    valid_moves: list[str] = []
    opposite = get_opposite_direction(ghost.direction)

    for d in TIE_BREAK_ORDER:
        next_pos = board.get_next_pos(ghost.pos, d)
        if not board.is_wall(next_pos):
            valid_moves.append(d)

    if not valid_moves:
        return

    # Filter out opposite direction if there are alternative valid moves (avoid 180 reverse unless trapped)
    non_reverse_moves = [d for d in valid_moves if d != opposite]
    chosen_moves = non_reverse_moves if non_reverse_moves else valid_moves

    # Choose best move based on distance to Pac-Man
    best_direction = chosen_moves[0]
    best_distance = -1 if ghost.frightened else 999999

    for d in TIE_BREAK_ORDER:
        if d in chosen_moves:
            next_pos = board.get_next_pos(ghost.pos, d)
            dist = calculate_manhattan_distance(next_pos, pacman_pos)
            
            if ghost.frightened:
                # Maximize distance from Pac-Man
                if dist > best_distance:
                    best_distance = dist
                    best_direction = d
            else:
                # Minimize distance to Pac-Man
                if dist < best_distance:
                    best_distance = dist
                    best_direction = d

    ghost.direction = best_direction
    ghost.pos = board.get_next_pos(ghost.pos, best_direction)