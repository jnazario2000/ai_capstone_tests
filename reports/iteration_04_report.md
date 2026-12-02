# Verification Report - Iteration 04

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s42_20261202_075415_14ebd9` | **Condition**: `baseline_raw` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.6250`
- **Functional Tests**: `7/13` passed (`6` failed)
- **Coverage**: `88.9%`
- **Total Findings**: `9`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.70s): Syntax & import check passed (2 files checked).
- **STATIC** [FAIL] (1.98s): Static analysis failed: 3 error(s), 0 warning(s) across Ruff & mypy (35 warning(s) ignored).
- **TESTS** [FAIL] (1.64s): Tests failed: 7/13 passed, 6 failed, coverage=88.9%.
- **SECURITY** [PASS] (0.96s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 03
- **Has Regressions**: `True` | **Progress Delta**: `+0.2050`
- **Coverage Delta**: `+10.54%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked`
  - `tests/test_02_pellets_scoring_and_win.py::test_winning_on_final_pellet_takes_priority_over_ghost_move`
  - `tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game`
  - `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid`
- **Newly Introduced Findings (4)**:
  - [mypy/attr-defined] game.py:128 - "PacMan" has no attribute "prev_pos"
  - [pytest/TEST_FAILED] tests/test_01_board_and_movement.py:27 - tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction: AssertionError: assert (1, 2) == (1, 3)
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:17 - tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_co
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:61 - tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless: 
- **Resolved Findings**: `9`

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
E    +  where 10 = <game.PacManGame object at 0x721c6ff43250>.score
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
E    +  where 5 = <game.PacManGame object at 0x721c6f9e1110>.frightened_timer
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
E    +  where 4 = <game.PacManGame object at 0x721c6f9e3fd0>.frightened_timer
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
E    +  where 10 = <game.PacManGame object at 0x721c6f9d3710>.score
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `entities.py:1` — `dataclasses.field` imported but unused
2. **[ERROR | static | ruff F401]** `game.py:1` — `sys` imported but unused
3. **[ERROR | static | mypy attr-defined]** `game.py:128` — "PacMan" has no attribute "prev_pos"
