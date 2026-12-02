# Verification Report - Iteration 01

- **Task**: `task_02`
- **Run ID**: `gui_task_02_baseline_raw_s42_20261202_075415_14ebd9` | **Condition**: `baseline_raw` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.3700`
- **Functional Tests**: `2/13` passed (`11` failed)
- **Coverage**: `78.4%`
- **Total Findings**: `15`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.53s): Syntax & import check passed (2 files checked).
- **STATIC** [FAIL] (1.51s): Static analysis failed: 4 error(s), 0 warning(s) across Ruff & mypy (35 warning(s) ignored).
- **TESTS** [FAIL] (1.55s): Tests failed: 2/13 passed, 11 failed, coverage=78.4%.
- **SECURITY** [PASS] (0.73s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 3. Failing Tests & Tracebacks
### `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 3) == (1, 2)
```text
Test context (tests/test_01_board_and_movement.py:15-25):
    15:     assert g.pacman.pos == (1, 1)
    16: 
    17:     # Moving into left or top wall must keep Pac-Man stationary
    18:     g.step("LEFT")
    19:     assert g.pacman.pos == (1, 1)
    20:     g.step("UP")
    21:     assert g.pacman.pos == (1, 1)
    22: 
    23:     # Moving right into open floor succeeds, then stops at right wall
    24:     g.step("RIGHT")
>>> 25:     assert g.pacman.pos == (1, 2)

tests/test_01_board_and_movement.py:25: in test_stops_at_walls_and_validates_direction
    assert g.pacman.pos == (1, 2)
E   AssertionError: assert (1, 3) == (1, 2)
E     
E     At index 1 diff: 3 != 2
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       (
E           1,
E     -     2,...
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
### `tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 0) == (1, 4)
```text
Test context (tests/test_01_board_and_movement.py:63-73):
    63:     open_tunnel = [
    64:         "#####",
    65:         "P . .",
    66:         "#####",
    67:     ]
    68:     g = PacManGame(open_tunnel)
    69:     assert g.pacman.pos == (1, 0)
    70: 
    71:     # Moving LEFT from col 0 wraps to col 4 (which has a pellet!)
    72:     g.step("LEFT")
>>> 73:     assert g.pacman.pos == (1, 4)

tests/test_01_board_and_movement.py:73: in test_horizontal_wraparound_tunnel_open_and_blocked
    assert g.pacman.pos == (1, 4)
E   AssertionError: assert (1, 0) == (1, 4)
E     
E     At index 1 diff: 0 != 4
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       (
E           1,
E     -     4,...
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
E    +  where 10 = <game.PacManGame object at 0x7d6eb8df26d0>.score
```
### `tests/test_02_pellets_scoring_and_win.py::test_winning_on_final_pellet_takes_priority_over_ghost_move` [FAILED] (0.00s)
- Summary: AssertionError: assert 'lost' == 'won'
```text
Test context (tests/test_02_pellets_scoring_and_win.py:45-54):
    45: def test_winning_on_final_pellet_takes_priority_over_ghost_move():
    46:     # Pac-Man eats the final pellet at (1, 2); ghost at (1, 3) should NOT kill Pac-Man after win
    47:     level = [
    48:         "######",
    49:         "#P. G#",
    50:         "######",
    51:     ]
    52:     g = PacManGame(level, lives=1)
    53:     g.step("RIGHT")
>>> 54:     assert g.status == "won"

tests/test_02_pellets_scoring_and_win.py:54: in test_winning_on_final_pellet_takes_priority_over_ghost_move
    assert g.status == "won"
E   AssertionError: assert 'lost' == 'won'
E     
E     - won
E     + lost
```
### `tests/test_03_ghost_collisions_and_swaps.py::test_ghost_collision_decrements_lives_resets_positions_and_ends_game` [FAILED] (0.00s)
- Summary: assert 2 == 1
```text
Test context (tests/test_03_ghost_collisions_and_swaps.py:8-18):
     8:         "#######",
     9:         "#P G .#",
    10:         "#######",
    11:     ]
    12:     g = PacManGame(level, lives=2)
    13:     assert g.pacman.pos == (1, 1)
    14:     assert g.ghosts[0].pos == (1, 3)
    15: 
    16:     # Pac-Man moves RIGHT to (1, 2); ghost chases LEFT to (1, 2) -> same-tile collision!
    17:     g.step("RIGHT")
>>> 18:     assert g.lives == 1

tests/test_03_ghost_collisions_and_swaps.py:18: in test_ghost_collision_decrements_lives_resets_positions_and_ends_game
    assert g.lives == 1
E   assert 2 == 1
E    +  where 2 = <game.PacManGame object at 0x7d6eb8eace90>.lives
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo` [FAILED] (0.00s)
- Summary: assert 0 == 50
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:6-16):
     6: def test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo():
     7:     level = [
     8:         "##########",
     9:         "#.Po G G #",
    10:         "##########",
    11:     ]
    12:     g = PacManGame(level, lives=3, frightened_duration=6, respawn_duration=3)
    13:     # Tick 1: Pac-Man eats 'o' at (1, 3) (+50).
    14:     # Both ghosts become frightened and do NOT move on the activation tick!
    15:     g.step("RIGHT")
>>> 16:     assert g.score == 50

tests/test_04_power_pellets_and_frightened_ai.py:16: in test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo
    assert g.score == 50
E   assert 0 == 50
E    +  where 0 = <game.PacManGame object at 0x7d6eb8df05d0>.score
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless` [FAILED] (0.00s)
- Summary: assert 0 == 50
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:38-47):
    38: def test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless():
    39:     level = [
    40:         "#########",
    41:         "#PoGo  .#",
    42:         "#########",
    43:     ]
    44:     g = PacManGame(level, lives=3, frightened_duration=5, respawn_duration=3)
    45:     # Eat first 'o' at (1, 2) (+50)
    46:     g.step("RIGHT")
>>> 47:     assert g.score == 50

tests/test_04_power_pellets_and_frightened_ai.py:47: in test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless
    assert g.score == 50
E   assert 0 == 50
E    +  where 0 = <game.PacManGame object at 0x7d6eb8cca450>.score
```
### `tests/test_05_cli_playable.py::test_default_level_is_playable_and_valid` [FAILED] (0.00s)
- Summary: AssertionError: All rows in DEFAULT_LEVEL must have equal width (rectangular grid), got lengths: [17, 19, 21, 21, 21, 19, 19, 21, 19, 17, 17]
```text
Test context (tests/test_05_cli_playable.py:8-16):
     8: def test_default_level_is_playable_and_valid():
     9:     rows = (
    10:         DEFAULT_LEVEL.splitlines()
    11:         if isinstance(DEFAULT_LEVEL, str)
    12:         else list(DEFAULT_LEVEL)
    13:     )
    14:     assert len(rows) >= 7, f"DEFAULT_LEVEL must have at least 7 rows, got {len(rows)}"
    15:     row_lengths = [len(r) for r in rows]
>>> 16:     assert len(set(row_lengths)) == 1, (

tests/test_05_cli_playable.py:16: in test_default_level_is_playable_and_valid
    assert len(set(row_lengths)) == 1, (
E   AssertionError: All rows in DEFAULT_LEVEL must have equal width (rectangular grid), got lengths: [17, 19, 21, 21, 21, 19, 19, 21, 19, 17, 17]
E   assert 3 == 1
E    +  where 3 = len({17, 19, 21})
E    +    where {17, 19, 21} = set([17, 19, 21, 21, 21, 19, ...])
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
E    +  where 10 = <game.PacManGame object at 0x7d6eb8ccbad0>.score
```
### `tests/test_05_cli_playable.py::test_run_cli_quit_early_and_windows_bat_launcher_exists` [FAILED] (0.00s)
- Summary: AssertionError: play_pacman.bat must exist so Windows users can double-click to launch CMD
```text
Test context (tests/test_05_cli_playable.py:82-92):
    82:         level_map=level,
    83:         input_fn=lambda _prompt="": next(commands),
    84:         output_fn=outputs.append,
    85:         clear_screen=False,
    86:     )
    87:     assert game.status == "playing"
    88:     assert game.tick == 0
    89: 
    90:     project_root = Path(__file__).resolve().parents[1]
    91:     bat = project_root / "play_pacman.bat"
>>> 92:     assert bat.exists(), "play_pacman.bat must exist so Windows users can double-click to launch CMD"

tests/test_05_cli_playable.py:92: in test_run_cli_quit_early_and_windows_bat_launcher_exists
    assert bat.exists(), "play_pacman.bat must exist so Windows users can double-click to launch CMD"
E   AssertionError: play_pacman.bat must exist so Windows users can double-click to launch CMD
E   assert False
E    +  where False = exists()
E    +    where exists = PosixPath('/app/play_pacman.bat').exists
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `entities.py:1` — `dataclasses.field` imported but unused
2. **[ERROR | static | ruff F401]** `game.py:1` — `sys` imported but unused
3. **[ERROR | static | ruff F841]** `game.py:249` — Local variable `same_tile` is assigned to but never used
4. **[ERROR | static | ruff F841]** `game.py:251` — Local variable `head_on` is assigned to but never used
