# Verification Report - Iteration 02

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s43_20261202_095821_7f2d35` | **Condition**: `baseline_raw` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.3500`
- **Functional Tests**: `1/13` passed (`12` failed)
- **Coverage**: `45.9%`
- **Total Findings**: `13`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.69s): Syntax & import check passed (4 files checked).
- **STATIC** [FAIL] (1.97s): Static analysis failed: 1 error(s), 0 warning(s) across Ruff & mypy (5 warning(s) ignored).
- **TESTS** [FAIL] (1.76s): Tests failed: 1/13 passed, 12 failed, coverage=45.9%.
- **SECURITY** [PASS] (0.94s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.3500`
- **Newly Introduced Findings (13)**:
  - [ruff/F401] game.py:2 - `sys` imported but unused
  - [pytest/TEST_FAILED] game.py:70 - tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens: TypeError: unhashable type: 'Ghost'
  - [pytest/TEST_FAILED] game.py:70 - tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked: TypeError: unhashable type: 'Ghost'
  - [pytest/TEST_FAILED] game.py:70 - tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction: TypeError: unhashable type: 'Ghost'
  - [pytest/TEST_FAILED] game.py:70 - tests/test_02_pellets_scoring_and_win.py::test_pellet_pickup_scores_once_and_triggers_win: TypeError: unhashable type: 'Ghost'
  - [pytest/TEST_FAILED] game.py:70 - tests/test_02_pellets_scoring_and_win.py::test_winning_on_final_pellet_takes_priority_over_ghost_move: TypeError: unhashable type: 'Ghost'
  - [pytest/TEST_FAILED] game.py:70 - tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game: TypeError: unhashable typ
  - [pytest/TEST_FAILED] game.py:70 - tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision: TypeError: unhashable type: 'Ghost'
  - [pytest/TEST_FAILED] game.py:70 - tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless: TypeError: unha
  - [pytest/TEST_FAILED] game.py:70 - tests/test_04_power_pellets_and_frightened_ai.py::test_ghost_ai_deterministic_chase_tiebreak_and_no_180_reversal: TypeError: unhashable type
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
### `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_01_board_and_movement.py:8-18):
     8: def test_stops_at_walls_and_validates_direction():
     9:     level = [
    10:         "#####",
    11:         "#P .#",
    12:         "#####",
    13:     ]
    14:     g = PacManGame(level)
    15:     assert g.pacman.pos == (1, 1)
    16: 
    17:     # Moving into left or top wall must keep Pac-Man stationary
>>> 18:     g.step("LEFT")

tests/test_01_board_and_movement.py:18: in test_stops_at_walls_and_validates_direction
    g.step("LEFT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_01_board_and_movement.py:35-45):
    35: def test_buffered_turn_keeps_moving_until_corridor_opens():
    36:     level = [
    37:         "#######",
    38:         "#P   .#",
    39:         "### ###",
    40:         "###.###",
    41:         "#######",
    42:     ]
    43:     g = PacManGame(level)
    44:     # Start moving RIGHT from (1, 1) -> (1, 2)
>>> 45:     g.step("RIGHT")

tests/test_01_board_and_movement.py:45: in test_buffered_turn_keeps_moving_until_corridor_opens
    g.step("RIGHT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_01_board_and_movement.py:62-72):
    62:     # does not immediately trigger the win condition before testing the return wrap.
    63:     open_tunnel = [
    64:         "#####",
    65:         "P . .",
    66:         "#####",
    67:     ]
    68:     g = PacManGame(open_tunnel)
    69:     assert g.pacman.pos == (1, 0)
    70: 
    71:     # Moving LEFT from col 0 wraps to col 4 (which has a pellet!)
>>> 72:     g.step("LEFT")

tests/test_01_board_and_movement.py:72: in test_horizontal_wraparound_tunnel_open_and_blocked
    g.step("LEFT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_02_pellets_scoring_and_win.py::test_pellet_pickup_scores_once_and_triggers_win` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_02_pellets_scoring_and_win.py:8-18):
     8:         "######",
     9:         "#P..o#",
    10:         "######",
    11:     ]
    12:     g = PacManGame(level)
    13:     assert g.score == 0
    14:     assert g.remaining_pellets == 3
    15:     assert g.status == "playing"
    16: 
    17:     # Eat first '.' (+10)
>>> 18:     res1 = g.step("RIGHT")

tests/test_02_pellets_scoring_and_win.py:18: in test_pellet_pickup_scores_once_and_triggers_win
    res1 = g.step("RIGHT")
           ^^^^^^^^^^^^^^^
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_02_pellets_scoring_and_win.py::test_winning_on_final_pellet_takes_priority_over_ghost_move` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_02_pellets_scoring_and_win.py:45-53):
    45: def test_winning_on_final_pellet_takes_priority_over_ghost_move():
    46:     # Pac-Man eats the final pellet at (1, 2); ghost at (1, 3) should NOT kill Pac-Man after win
    47:     level = [
    48:         "######",
    49:         "#P. G#",
    50:         "######",
    51:     ]
    52:     g = PacManGame(level, lives=1)
>>> 53:     g.step("RIGHT")

tests/test_02_pellets_scoring_and_win.py:53: in test_winning_on_final_pellet_takes_priority_over_ghost_move
    g.step("RIGHT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_03_ghost_collisions_and_swaps.py:7-17):
     7:     level = [
     8:         "#######",
     9:         "#P G .#",
    10:         "#######",
    11:     ]
    12:     g = PacManGame(level, lives=2)
    13:     assert g.pacman.pos == (1, 1)
    14:     assert g.ghosts[0].pos == (1, 3)
    15: 
    16:     # Pac-Man moves RIGHT to (1, 2); ghost chases LEFT to (1, 2) -> same-tile collision!
>>> 17:     g.step("RIGHT")

tests/test_03_ghost_collisions_and_swaps.py:17: in test_ghost_collision_decrements_lives_resets_positions_and_ends_game
    g.step("RIGHT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_03_ghost_collisions_and_swaps.py:37-47):
    37:     # Pac-Man moves RIGHT to (1, 2) while Ghost chases LEFT to (1, 1) -> head-on swap!
    38:     level = [
    39:         "######",
    40:         "#PG .#",
    41:         "######",
    42:     ]
    43:     g = PacManGame(level, lives=2)
    44:     assert g.pacman.pos == (1, 1)
    45:     assert g.ghosts[0].pos == (1, 2)
    46: 
>>> 47:     g.step("RIGHT")

tests/test_03_ghost_collisions_and_swaps.py:47: in test_head_on_tile_swap_counts_as_collision
    g.step("RIGHT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:6-15):
     6: def test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo():
     7:     level = [
     8:         "##########",
     9:         "#.Po G G #",
    10:         "##########",
    11:     ]
    12:     g = PacManGame(level, lives=3, frightened_duration=6, respawn_duration=3)
    13:     # Tick 1: Pac-Man eats 'o' at (1, 3) (+50).
    14:     # Both ghosts become frightened and do NOT move on the activation tick!
>>> 15:     g.step("RIGHT")

tests/test_04_power_pellets_and_frightened_ai.py:15: in test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo
    g.step("RIGHT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:38-46):
    38: def test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless():
    39:     level = [
    40:         "#########",
    41:         "#PoGo  .#",
    42:         "#########",
    43:     ]
    44:     g = PacManGame(level, lives=3, frightened_duration=5, respawn_duration=3)
    45:     # Eat first 'o' at (1, 2) (+50)
>>> 46:     g.step("RIGHT")

tests/test_04_power_pellets_and_frightened_ai.py:46: in test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless
    g.step("RIGHT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_ghost_ai_deterministic_chase_tiebreak_and_no_180_reversal` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:66-76):
    66:     # Open 3-way intersection with ghost equidistant UP and DOWN from Pac-Man -> tie-break prefers UP!
    67:     level = [
    68:         "#######",
    69:         "#  .  #",
    70:         "# P G #",
    71:         "#     #",
    72:         "#######",
    73:     ]
    74:     g = PacManGame(level)
    75:     # Keep Pac-Man stationary (pushed into left wall), ghost at (2, 4) should move LEFT toward (2, 2)
>>> 76:     g.step("LEFT")

tests/test_04_power_pellets_and_frightened_ai.py:76: in test_ghost_ai_deterministic_chase_tiebreak_and_no_180_reversal
    g.step("LEFT")
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_05_cli_playable.py:32-42):
    32:     rendered = g.render_ascii()
    33:     assert "P" in rendered
    34:     assert "G" in rendered
    35:     assert "#" in rendered
    36:     assert "o" in rendered
    37: 
    38:     # Stepping on DEFAULT_LEVEL must succeed cleanly without IndexError or ghost crashes
    39:     for direction in ("RIGHT", "LEFT", "DOWN", "UP"):
    40:         if g.status != "playing":
    41:             break
>>> 42:         res = g.step(direction)

tests/test_05_cli_playable.py:42: in test_default_level_is_playable_and_valid
    res = g.step(direction)
          ^^^^^^^^^^^^^^^^^
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```
### `tests/test_05_cli_playable.py::test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly` [FAILED] (0.00s)
- Summary: TypeError: unhashable type: 'Ghost'
```text
Test context (tests/test_05_cli_playable.py:47-56):
    47: def test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly():
    48:     level = [
    49:         "######",
    50:         "#P.. #",
    51:         "######",
    52:     ]
    53:     commands = iter(["d", "invalid_key", "", "q"])
    54:     outputs: list[str] = []
    55: 
>>> 56:     game = run_cli(

tests/test_05_cli_playable.py:56: in test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly
    game = run_cli(
game.py:258: in run_cli
    game.step(key_map[cmd])
game.py:70: in step
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
game.py:70: in <dictcomp>
    ghost_prev_positions = {g: g.pos for g in self.ghosts}
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   TypeError: unhashable type: 'Ghost'
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `game.py:2` — `sys` imported but unused
