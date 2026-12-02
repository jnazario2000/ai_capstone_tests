from __future__ import annotations
from board import Board
from entities import Ghost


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


def calculate_ghost_move(
    ghost: Ghost,
    pacman_pos: tuple[int, int],
    board: Board,
    frightened_tick_count: int,
) -> tuple[tuple[int, int], str | None]:
    """Determines next position and direction for a ghost based on AI rules."""
    if ghost.respawn_timer > 0:
        return ghost.pos, ghost.direction

    if ghost.frightened:
        # Frightened ghosts move at half speed: only move on even elapsed frightened ticks (2nd, 4th, 6th...)
        # frightened_tick_count tracks how many ticks frightened mode has been active.
        if frightened_tick_count % 2 != 0:
            return ghost.pos, ghost.direction

    current_pos = ghost.pos
    r, c = current_pos
    possible_moves: list[tuple[str, tuple[int, int]]] = []

    directions = ["UP", "LEFT", "DOWN", "RIGHT"]  # Deterministic tie-break order
    opposite = get_opposite_direction(ghost.direction)

    for d in directions:
        dr, dc = board.get_delta(d)
        nr, nc = r + dr, c + dc

        # Handle wraparound tunnels for ghosts too
        if nc < 0:
            nc = board.width - 1
        elif nc >= board.width:
            nc = 0

        if 0 <= nr < board.height and 0 <= nc < board.width:
            if not board.is_wall((nr, nc)):
                possible_moves.append((d, (nr, nc)))

    if not possible_moves:
        return current_pos, ghost.direction

    # Filter out 180-degree reverse unless trapped in a dead end
    non_reverse_moves = [(d, pos) for d, pos in possible_moves if d != opposite]
    valid_moves = non_reverse_moves if non_reverse_moves else possible_moves

    pr, pc = pacman_pos

    def manhattan(pos: tuple[int, int]) -> int:
        return abs(pos[0] - pr) + abs(pos[1] - pc)

    # Sort moves deterministically by distance
    if ghost.frightened:
        # Frightened: maximize Manhattan distance
        valid_moves.sort(key=lambda item: (-manhattan(item[1]), directions.index(item[0])))
    else:
        # Normal: minimize Manhattan distance
        valid_moves.sort(key=lambda item: (manhattan(item[1]), directions.index(item[0])))

    best_dir, best_pos = valid_moves[0]
    return best_pos, best_dir