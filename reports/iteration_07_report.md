# Verification Report - Iteration 07

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s44_20261202_113416_7e5dd5` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.8500`
- **Functional Tests**: `10/13` passed (`3` failed)
- **Coverage**: `88.0%`
- **Total Findings**: `3`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.83s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (2.21s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (43 warning(s) ignored).
- **TESTS** [FAIL] (1.72s): Tests failed: 10/13 passed, 3 failed, coverage=88.0%.
- **SECURITY** [PASS] (1.08s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 06
- **Has Regressions**: `True` | **Progress Delta**: `-0.0500`
- **Coverage Delta**: `-1.97%`
- **REGRESSIONS (Newly Failing Tests)**:
  - `tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game`
- **Newly Introduced Findings (1)**:
  - [pytest/TEST_FAILED] tests/test_03_ghost_collisions_and_swaps.py:26 - tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game: assert -1 == 0

## 3. Failing Tests & Tracebacks
### `tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game` [FAILED] (0.00s)
- Summary: assert -1 == 0
```text
Test context (tests/test_03_ghost_collisions_and_swaps.py:16-26):
    16:     # Pac-Man moves RIGHT to (1, 2); ghost chases LEFT to (1, 2) -> same-tile collision!
    17:     g.step("RIGHT")
    18:     assert g.lives == 1
    19:     assert g.status == "playing"
    20:     # Both entities reset to spawn after non-fatal death
    21:     assert g.pacman.pos == (1, 1)
    22:     assert g.ghosts[0].pos == (1, 3)
    23: 
    24:     # Second collision reduces lives to 0 -> status == 'lost'
    25:     g.step("RIGHT")
>>> 26:     assert g.lives == 0

tests/test_03_ghost_collisions_and_swaps.py:26: in test_ghost_collision_decrements_lives_resets_positions_and_ends_game
    assert g.lives == 0
E   assert -1 == 0
E    +  where -1 = <game.PacManGame object at 0x743ceca2f790>.lives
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
E    +  where 50 = <game.PacManGame object at 0x743ceca57590>.score
```

## 5. Ranked Findings (Syntax / Security / Static)
- None.
