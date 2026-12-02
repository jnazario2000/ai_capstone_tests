# Verification Report - Iteration 04

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s44_20261202_113416_7e5dd5` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.8500`
- **Functional Tests**: `10/13` passed (`3` failed)
- **Coverage**: `88.6%`
- **Total Findings**: `3`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.84s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (2.09s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (43 warning(s) ignored).
- **TESTS** [FAIL] (1.66s): Tests failed: 10/13 passed, 3 failed, coverage=88.6%.
- **SECURITY** [PASS] (1.02s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 03
- **Has Regressions**: `True` | **Progress Delta**: `+0.0000`
- **Coverage Delta**: `-1.15%`
- **Newly Introduced Findings (2)**:
  - [pytest/TEST_FAILED] tests/test_03_ghost_collisions_and_swaps.py:48 - tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision: assert 0 == 1
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:19 - tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_co
- **Resolved Findings**: `2`

## 3. Failing Tests & Tracebacks
### `tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision` [FAILED] (0.00s)
- Summary: assert 0 == 1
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
E   assert 0 == 1
E    +  where 0 = <game.PacManGame object at 0x7006770c3b10>.lives
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 6) == (1, 5)
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:9-19):
     9:         "#.Po G G #",
    10:         "##########",
    11:     ]
    12:     g = PacManGame(level, lives=3, frightened_duration=6, respawn_duration=3)
    13:     # Tick 1: Pac-Man eats 'o' at (1, 3) (+50).
    14:     # Both ghosts become frightened and do NOT move on the activation tick!
    15:     g.step("RIGHT")
    16:     assert g.score == 50
    17:     assert g.frightened_timer == 6
    18:     assert all(gh.frightened for gh in g.ghosts)
>>> 19:     assert g.ghosts[0].pos == (1, 5)

tests/test_04_power_pellets_and_frightened_ai.py:19: in test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo
    assert g.ghosts[0].pos == (1, 5)
E   AssertionError: assert (1, 6) == (1, 5)
E     
E     At index 1 diff: 6 != 5
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       (
E           1,
E     -     5,...
E     
E     ...Full output truncated, use '-vv' to show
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
E    +  where 50 = <game.PacManGame object at 0x7006771cb9d0>.score
```

## 5. Ranked Findings (Syntax / Security / Static)
- None.
