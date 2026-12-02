from typing import List, Tuple
from board import Board
from entities import Ghost, PacMan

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
}

# Deterministic tie-break order for equal distances: UP, LEFT, DOWN, RIGHT
TIE_BREAK_ORDER = ["UP", "LEFT", "DOWN", "RIGHT"]


def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def get_valid_moves(board: Board, pos: Tuple[int, int], current_dir: str | None) -> List[str]:
    valid = []
    for d in TIE_BREAK_ORDER:
        dr, dc = DIRECTION_VECTORS[d]
        nr, nc = pos[0] + dr, pos[1] + dc
        # Check tunnel wrapping
        if nc < 0 or nc >= board.width:
            wrapped_nc = board.width - 1 if nc < 0 else 0
            if not board.is_wall((nr, wrapped_nc)):
                valid.append(d)
                continue
        if not board.is_wall((nr, nc)):
            valid.append(d)
    return valid


def select_ghost_move(
    board: Board, ghost: Ghost, pacman: PacMan, frightened: bool, frightened_tick_count: int
) -> Tuple[Tuple[int, int], str | None]:
    if ghost.respawn_timer > 0:
        return ghost.pos, ghost.direction

    # Frightened ghosts move at half speed: move only on even elapsed frightened ticks (2nd, 4th, 6th...)
    if frightened and (frightened_tick_count % 2 != 0):
        return ghost.pos, ghost.direction

    valid_dirs = get_valid_moves(board, ghost.pos, ghost.direction)
    if not valid_dirs:
        return ghost.pos, ghost.direction

    # Ghosts never reverse 180 degrees from their previous direction unless trapped in a dead end
    non_reverse_dirs = []
    if ghost.direction:
        opp = OPPOSITE_DIRECTION.get(ghost.direction)
        non_reverse_dirs = [d for d in valid_dirs if d != opp]

    chosen_dirs = non_reverse_dirs if non_reverse_dirs else valid_dirs

    best_dir = chosen_dirs[0]
    best_dist = -1 if frightened else 999999

    for d in TIE_BREAK_ORDER:
        if d not in chosen_dirs:
            continue
        dr, dc = DIRECTION_VECTORS[d]
        nr, nc = ghost.pos[0] + dr, ghost.pos[1] + dc
        if nc < 0 or nc >= board.width:
            nc = board.width - 1 if nc < 0 else 0
        
        dist = manhattan_distance((nr, nc), pacman.pos)

        if frightened:
            if dist > best_dist:
                best_dist = dist
                best_dir = d
        else:
            if dist < best_dist:
                best_dist = dist
                best_dir = d

    # Execute move
    dr, dc = DIRECTION_VECTORS[best_dir]
    nr, nc = ghost.pos[0] + dr, ghost.pos[1] + dc
    if nc < 0 or nc >= board.width:
        nc = board.width - 1 if nc < 0 else 0

    return (nr, nc), best_dir