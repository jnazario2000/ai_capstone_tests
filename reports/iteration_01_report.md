# Verification Report - Iteration 01

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s42_20261202_070916_aacc21` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.5611`
- **Functional Tests**: `6/13` passed (`7` failed)
- **Coverage**: `77.6%`
- **Total Findings**: `15`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.51s): Syntax & import check passed (4 files checked).
- **STATIC** [FAIL] (1.51s): Static analysis failed: 8 error(s), 0 warning(s) across Ruff & mypy (42 warning(s) ignored).
- **TESTS** [FAIL] (1.34s): Tests failed: 6/13 passed, 7 failed, coverage=77.6%.
- **SECURITY** [PASS] (0.69s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 3. Failing Tests & Tracebacks
### `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 1) == (1, 2)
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
E    +  where 5 = <game.PacManGame object at 0x796573ec6fd0>.frightened_timer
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
E    +  where 4 = <game.PacManGame object at 0x796573e65210>.frightened_timer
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
E    +  where 10 = <game.PacManGame object at 0x796573e13090>.score
```
### `tests/test_05_cli_playable.py::test_run_cli_quit_early_and_windows_bat_launcher_exists` [FAILED] (0.00s)
- Summary: AssertionError: assert 'lost' == 'playing'
```text
Test context (tests/test_05_cli_playable.py:77-87):
    77:     ]
    78:     commands = iter(["q"])
    79:     outputs: list[str] = []
    80: 
    81:     game = run_cli(
    82:         level_map=level,
    83:         input_fn=lambda _prompt="": next(commands),
    84:         output_fn=outputs.append,
    85:         clear_screen=False,
    86:     )
>>> 87:     assert game.status == "playing"

tests/test_05_cli_playable.py:87: in test_run_cli_quit_early_and_windows_bat_launcher_exists
    assert game.status == "playing"
E   AssertionError: assert 'lost' == 'playing'
E     
E     - playing
E     + lost
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `14` functions, `13` tests (`5` import edges, `18` call edges, `131` test-coverage edges).
### Suspect #1: `PacManGame.step` (`function` @ `game.py:53-115`) — score=22.154, hop=0
- Evidence: Static finding (ruff F841)
- Evidence: Static finding (mypy return)
- Evidence: 2-hop neighbor of move_ghost via called_or_imported_by:calls
- Related failing tests (7): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.get_next_pos`, `--calls--> game.py:PacManGame._summary_dict`, `--calls--> game.py:PacManGame.set_direction`, `<--calls-- game.py:run_cli`
### Suspect #2: `Board.get_next_pos` (`function` @ `board.py:49-78`) — score=15.091, hop=0
- Related failing tests (7, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- ai.py:move_ghost`, `<--calls-- game.py:PacManGame.step`, `<--calls-- game.py:_accurate_step`
### Suspect #3: `game.py` (`file` @ `game.py:1-322`) — score=15.0, hop=0
- Evidence: Static finding (ruff F401)
- Evidence: Static finding (mypy method-assign)
- Structural neighbors: `--defines--> game.py:PacManGame`, `--defines--> game.py:_accurate_step`, `--defines--> game.py:run_cli`, `--imports--> ai.py:ai.py`
### Suspect #4: `_accurate_step` (`function` @ `game.py:135-244`) — score=12.931, hop=0
- Related failing tests (7, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> ai.py:move_ghost`, `--calls--> board.py:Board.get_next_pos`, `--calls--> game.py:PacManGame._summary_dict`, `--calls--> game.py:PacManGame.set_direction`
### Suspect #5: `move_ghost` (`function` @ `ai.py:22-80`) — score=11.242, hop=0
- Related failing tests (7, ochiai=0.68): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.get_next_pos`, `<--calls-- game.py:_accurate_step`, `<--defines-- ai.py:ai.py`
### Suspect #6: `run_cli` (`function` @ `game.py:249-318`) — score=11.159, hop=0
- Evidence: 2-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Evidence: 2-hop neighbor of PacManGame._summary_dict via called_or_imported_by:calls
- Evidence: 2-hop neighbor of PacManGame.set_direction via called_or_imported_by:calls
- Related failing tests (7, ochiai=0.53): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.render_ascii`, `--calls--> game.py:PacManGame`, `--calls--> game.py:PacManGame.render_ascii`, `--calls--> game.py:PacManGame.step`
### Suspect #7: `PacManGame._summary_dict` (`function` @ `game.py:120-128`) — score=10.406, hop=0
- Related failing tests (7, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- game.py:PacManGame.step`, `<--calls-- game.py:_accurate_step`, `<--defines-- game.py:PacManGame`
### Suspect #8: `PacManGame.set_direction` (`function` @ `game.py:48-51`) — score=10.406, hop=0
- Related failing tests (7, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- game.py:PacManGame.step`, `<--calls-- game.py:_accurate_step`, `<--defines-- game.py:PacManGame`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `game.py:3` — `sys` imported but unused
2. **[ERROR | static | ruff F401]** `game.py:4` — `typing.Tuple` imported but unused
3. **[ERROR | static | ruff F401]** `game.py:4` — `typing.Callable` imported but unused
4. **[ERROR | static | mypy return]** `game.py:53` — Missing return statement
5. **[ERROR | static | ruff F841]** `game.py:109` — Local variable `frightened_tick` is assigned to but never used
6. **[ERROR | static | ruff F841]** `game.py:111` — Local variable `ghost_prev_positions` is assigned to but never used
7. **[ERROR | static | ruff F841]** `game.py:112` — Local variable `pacman_prev_pos` is assigned to but never used
8. **[ERROR | static | mypy method-assign]** `game.py:246` — Cannot assign to a method
