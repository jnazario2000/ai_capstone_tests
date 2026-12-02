# Verification Report - Iteration 07

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s42_20261202_075415_14ebd9` | **Condition**: `baseline_raw` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.7250`
- **Functional Tests**: `9/13` passed (`4` failed)
- **Coverage**: `87.8%`
- **Total Findings**: `7`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.79s): Syntax & import check passed (2 files checked).
- **STATIC** [FAIL] (2.07s): Static analysis failed: 3 error(s), 0 warning(s) across Ruff & mypy (35 warning(s) ignored).
- **TESTS** [FAIL] (1.65s): Tests failed: 9/13 passed, 4 failed, coverage=87.8%.
- **SECURITY** [PASS] (1.01s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 06
- **Has Regressions**: `True` | **Progress Delta**: `+0.0500`
- **Coverage Delta**: `+1.74%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid`
- **Newly Introduced Findings (1)**:
  - [mypy/attr-defined] game.py:126 - "PacMan" has no attribute "prev_pos"
- **Resolved Findings**: `2`

## 3. Failing Tests & Tracebacks
### `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 2) == (1, 3)
```text
Test context (tests/test_01_board_and_movement.py:17-27):
    17:     # Moving into left or top wall must keep Pac-Man stationary
    18:     g.step("LEFT")
    19:     assert g.pacman.pos == (1, 1)
    20:     g.step("UP")
    21:     assert g.pacman.pos == (1, 1)
    22: 
    23:     # Moving right into open floor succeeds, then stops at right wall
    24:     g.step("RIGHT")
    25:     assert g.pacman.pos == (1, 2)
    26:     g.step("RIGHT")
>>> 27:     assert g.pacman.pos == (1, 3)

tests/test_01_board_and_movement.py:27: in test_stops_at_walls_and_validates_direction
    assert g.pacman.pos == (1, 3)
E   AssertionError: assert (1, 2) == (1, 3)
E     
E     At index 1 diff: 2 != 3
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       (
E           1,
E     -     3,...
E     
E     ...Full output truncated, use '-vv' to show
```
### `tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 1) == (1, 2)
```text
Test context (tests/test_01_board_and_movement.py:36-46):
    36:     level = [
    37:         "#######",
    38:         "#P   .#",
    39:         "### ###",
    40:         "###.###",
    41:         "#######",
    42:     ]
    43:     g = PacManGame(level)
    44:     # Start moving RIGHT from (1, 1) -> (1, 2)
    45:     g.step("RIGHT")
>>> 46:     assert g.pacman.pos == (1, 2)

tests/test_01_board_and_movement.py:46: in test_buffered_turn_keeps_moving_until_corridor_opens
    assert g.pacman.pos == (1, 2)
E   AssertionError: assert (1, 1) == (1, 2)
E     
E     At index 1 diff: 1 != 2
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       (
E           1,
E     -     2,...
E     
E     ...Full output truncated, use '-vv' to show
```
### `tests/test_02_pellets_scoring_and_win.py::test_pellet_pickup_scores_once_and_triggers_win` [FAILED] (0.00s)
- Summary: assert 10 == 20
```text
Test context (tests/test_02_pellets_scoring_and_win.py:19-29):
    19:     assert res1["score"] == 10
    20:     assert g.remaining_pellets == 2
    21: 
    22:     # Walking back onto the already-eaten tile must NOT double-score
    23:     g.step("LEFT")
    24:     g.step("RIGHT")
    25:     assert g.score == 10
    26: 
    27:     # Eat second '.' (+10 -> 20)
    28:     g.step("RIGHT")
>>> 29:     assert g.score == 20

tests/test_02_pellets_scoring_and_win.py:29: in test_pellet_pickup_scores_once_and_triggers_win
    assert g.score == 20
E   assert 10 == 20
E    +  where 10 = <game.PacManGame object at 0x7bc62b13eb50>.score
```
### `tests/test_05_cli_playable.py::test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly` [FAILED] (0.00s)
- Summary: assert 10 == 20
```text
Test context (tests/test_05_cli_playable.py:56-65):
    56:     game = run_cli(
    57:         level_map=level,
    58:         input_fn=lambda _prompt="": next(commands),
    59:         output_fn=outputs.append,
    60:         clear_screen=False,
    61:     )
    62: 
    63:     assert isinstance(game, PacManGame)
    64:     # 'd' ate first pellet (+10), 'invalid_key' ignored, '' repeated RIGHT eating second pellet (+10 -> 20)
>>> 65:     assert game.score == 20

tests/test_05_cli_playable.py:65: in test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly
    assert game.score == 20
E   assert 10 == 20
E    +  where 10 = <game.PacManGame object at 0x7bc62ba636d0>.score
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `entities.py:1` — `dataclasses.field` imported but unused
2. **[ERROR | static | ruff F401]** `game.py:1` — `sys` imported but unused
3. **[ERROR | static | mypy attr-defined]** `game.py:126` — "PacMan" has no attribute "prev_pos"
