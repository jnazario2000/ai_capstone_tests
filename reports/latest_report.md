# Verification Report - Iteration 07

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s43_20261202_095821_7f2d35` | **Condition**: `baseline_raw` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.8500`
- **Functional Tests**: `11/13` passed (`2` failed)
- **Coverage**: `91.9%`
- **Total Findings**: `3`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.92s): Syntax & import check passed (4 files checked).
- **STATIC** [FAIL] (2.24s): Static analysis failed: 1 error(s), 0 warning(s) across Ruff & mypy (5 warning(s) ignored).
- **TESTS** [FAIL] (1.81s): Tests failed: 11/13 passed, 2 failed, coverage=91.9%.
- **SECURITY** [PASS] (1.08s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 06
- **Has Regressions**: `True` | **Progress Delta**: `+0.8500`
- **Newly Introduced Findings (3)**:
  - [ruff/F401] game.py:2 - `sys` imported but unused
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:17 - tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_co
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:61 - tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless: 
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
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
E    +  where 5 = <game.PacManGame object at 0x78ed3e67a090>.frightened_timer
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless` [FAILED] (0.00s)
- Summary: assert 4 == 5
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:51-61):
    51:     assert g.combo_count == 1
    52:     assert g.ghosts[0].respawn_timer > 0
    53:     assert g.ghosts[0].frightened is False
    54: 
    55:     # Stepping on/past a respawning ghost at (1, 3) -> (1, 4) to eat second 'o' (+50 -> 300)
    56:     # must NOT hurt Pac-Man, must reset combo_count to 0, and must NOT frighten the respawning ghost
    57:     g.step("RIGHT")
    58:     assert g.lives == 3
    59:     assert g.score == 300
    60:     assert g.combo_count == 0
>>> 61:     assert g.frightened_timer == 5

tests/test_04_power_pellets_and_frightened_ai.py:61: in test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless
    assert g.frightened_timer == 5
E   assert 4 == 5
E    +  where 4 = <game.PacManGame object at 0x78ed3e6a0790>.frightened_timer
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `game.py:2` — `sys` imported but unused
