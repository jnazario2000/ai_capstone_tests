# Verification Report - Iteration 06

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s42_20261202_075415_14ebd9` | **Condition**: `baseline_raw` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.6750`
- **Functional Tests**: `8/13` passed (`5` failed)
- **Coverage**: `86.1%`
- **Total Findings**: `8`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.76s): Syntax & import check passed (2 files checked).
- **STATIC** [FAIL] (2.10s): Static analysis failed: 3 error(s), 0 warning(s) across Ruff & mypy (35 warning(s) ignored).
- **TESTS** [FAIL] (1.78s): Tests failed: 8/13 passed, 5 failed, coverage=86.1%.
- **SECURITY** [PASS] (0.98s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 05
- **Has Regressions**: `True` | **Progress Delta**: `+0.0500`
- **Coverage Delta**: `-2.86%`
- **REGRESSIONS (Newly Failing Tests)**:
  - `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`
  - `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- **Newly Introduced Findings (2)**:
  - [mypy/attr-defined] game.py:127 - "PacMan" has no attribute "prev_pos"
  - [pytest/TEST_FAILED] tests/test_05_cli_playable.py:24 - tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid: AssertionError: DEFAULT_LEVEL must contain at least 2 'G' spawns, f
- **Resolved Findings**: `3`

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
E    +  where 10 = <game.PacManGame object at 0x7ea91a5ef310>.score
```
### `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid` [FAILED] (0.00s)
- Summary: AssertionError: DEFAULT_LEVEL must contain at least 2 'G' spawns, found 1
```text
Test context (tests/test_05_cli_playable.py:14-24):
    14:     assert len(rows) >= 7, f"DEFAULT_LEVEL must have at least 7 rows, got {len(rows)}"
    15:     row_lengths = [len(r) for r in rows]
    16:     assert len(set(row_lengths)) == 1, (
    17:         f"All rows in DEFAULT_LEVEL must have equal width (rectangular grid), got lengths: {row_lengths}"
    18:     )
    19:     assert row_lengths[0] >= 11, (
    20:         f"DEFAULT_LEVEL must be at least 11 columns wide, got {row_lengths[0]}"
    21:     )
    22:     flat = "".join(rows)
    23:     assert flat.count("P") == 1, f"DEFAULT_LEVEL must contain exactly 1 'P' spawn, found {flat.count('P')}"
>>> 24:     assert flat.count("G") >= 2, f"DEFAULT_LEVEL must contain at least 2 'G' spawns, found {flat.count('G')}"

tests/test_05_cli_playable.py:24: in test_default_level_is_playable_and_valid
    assert flat.count("G") >= 2, f"DEFAULT_LEVEL must contain at least 2 'G' spawns, found {flat.count('G')}"
E   AssertionError: DEFAULT_LEVEL must contain at least 2 'G' spawns, found 1
E   assert 1 >= 2
E    +  where 1 = <built-in method count of str object at 0x7ea91a605470>('G')
E    +    where <built-in method count of str object at 0x7ea91a605470> = '######################o........#........o##.###.###.#.###.###.##.#   #   #   #   #.##.###.###.#.###.###.##.........P.........##.###.#####.###.###.##.#     #     #   #.##.##### # #####.#.####o....  G  ....o#   ######################'.count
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
E    +  where 10 = <game.PacManGame object at 0x7ea91a5ef2d0>.score
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `entities.py:1` — `dataclasses.field` imported but unused
2. **[ERROR | static | ruff F401]** `game.py:1` — `sys` imported but unused
3. **[ERROR | static | mypy attr-defined]** `game.py:127` — "PacMan" has no attribute "prev_pos"
