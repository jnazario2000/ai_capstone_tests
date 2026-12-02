# Verification Report - Iteration 03

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s44_20261202_113416_7e5dd5` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.8500`
- **Functional Tests**: `10/13` passed (`3` failed)
- **Coverage**: `89.7%`
- **Total Findings**: `3`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.72s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (1.93s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (42 warning(s) ignored).
- **TESTS** [FAIL] (1.65s): Tests failed: 10/13 passed, 3 failed, coverage=89.7%.
- **SECURITY** [PASS] (0.94s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `True` | **Progress Delta**: `+0.4500`
- **Coverage Delta**: `+25.54%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens`
  - `tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked`
  - `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction`
  - `tests/test_02_pellets_scoring_and_win.py::test_pellet_pickup_scores_once_and_triggers_win`
  - `tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game`
  - `tests/test_04_power_pellets_and_frightened_ai.py::test_ghost_ai_deterministic_chase_tiebreak_and_no_180_reversal`
  - `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid`
  - `tests/test_05_cli_playable.py::test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- **Newly Introduced Findings (3)**:
  - [pytest/TEST_FAILED] tests/test_03_ghost_collisions_and_swaps.py:48 - tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision: assert 2 == 1
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:17 - tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_co
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:50 - tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless: 
- **Resolved Findings**: `12`

## 3. Failing Tests & Tracebacks
### `tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision` [FAILED] (0.00s)
- Summary: assert 2 == 1
```text
Test context (tests/test_03_ghost_collisions_and_swaps.py:38-48):
    38:     level = [
    39:         "######",
    40:         "#PG .#",
    41:         "######",
    42:     ]
    43:     g = PacManGame(level, lives=2)
    44:     assert g.pacman.pos == (1, 1)
    45:     assert g.ghosts[0].pos == (1, 2)
    46: 
    47:     g.step("RIGHT")
>>> 48:     assert g.lives == 1

tests/test_03_ghost_collisions_and_swaps.py:48: in test_head_on_tile_swap_counts_as_collision
    assert g.lives == 1
E   assert 2 == 1
E    +  where 2 = <game.PacManGame object at 0x7a74925106d0>.lives
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo` [FAILED] (0.00s)
- Summary: assert 5 == 6
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:7-17):
     7:     level = [
     8:         "##########",
     9:         "#.Po G G #",
    10:         "##########",
    11:     ]
    12:     g = PacManGame(level, lives=3, frightened_duration=6, respawn_duration=3)
    13:     # Tick 1: Pac-Man eats 'o' at (1, 3) (+50).
    14:     # Both ghosts become frightened and do NOT move on the activation tick!
    15:     g.step("RIGHT")
    16:     assert g.score == 50
>>> 17:     assert g.frightened_timer == 6

tests/test_04_power_pellets_and_frightened_ai.py:17: in test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo
    assert g.frightened_timer == 6
E   assert 5 == 6
E    +  where 5 = <game.PacManGame object at 0x7a7492513390>.frightened_timer
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless` [FAILED] (0.00s)
- Summary: assert 50 == 250
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:40-50):
    40:         "#########",
    41:         "#PoGo  .#",
    42:         "#########",
    43:     ]
    44:     g = PacManGame(level, lives=3, frightened_duration=5, respawn_duration=3)
    45:     # Eat first 'o' at (1, 2) (+50)
    46:     g.step("RIGHT")
    47:     assert g.score == 50
    48:     # Step onto frightened ghost at (1, 3) -> eat for +200, ghost enters respawn_timer=3 at spawn (1, 3)
    49:     g.step("RIGHT")
>>> 50:     assert g.score == 250

tests/test_04_power_pellets_and_frightened_ai.py:50: in test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless
    assert g.score == 250
E   assert 50 == 250
E    +  where 50 = <game.PacManGame object at 0x7a749263f050>.score
```

## 5. Ranked Findings (Syntax / Security / Static)
- None.
