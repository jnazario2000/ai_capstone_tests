# Verification Report - Iteration 02

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s42_20261202_070916_aacc21` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.7500`
- **Functional Tests**: `9/13` passed (`4` failed)
- **Coverage**: `90.4%`
- **Total Findings**: `5`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.66s): Syntax & import check passed (4 files checked).
- **STATIC** [FAIL] (1.85s): Static analysis failed: 1 error(s), 0 warning(s) across Ruff & mypy (44 warning(s) ignored).
- **TESTS** [FAIL] (1.53s): Tests failed: 9/13 passed, 4 failed, coverage=90.4%.
- **SECURITY** [PASS] (0.88s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.1889`
- **Coverage Delta**: `+12.76%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`
  - `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
  - `tests/test_05_cli_playable.py::test_run_cli_quit_early_and_windows_bat_launcher_exists`
- **Newly Introduced Findings (1)**:
  - [mypy/truthy-function] game.py:228 - Function "output_fn" could always be true in boolean context
- **Resolved Findings**: `11`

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
E    +  where 10 = <game.PacManGame object at 0x705c686b19d0>.score
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `13` functions, `13` tests (`5` import edges, `15` call edges, `131` test-coverage edges).
### Suspect #1: `PacManGame.step` (`function` @ `game.py:52-162`) — score=10.173, hop=0
- Evidence: 1-hop neighbor of move_ghost via called_or_imported_by:calls
- Evidence: 1-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Related failing tests (4, ochiai=0.58): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> ai.py:move_ghost`, `--calls--> board.py:Board.get_next_pos`, `--calls--> game.py:PacManGame._summary_dict`, `--calls--> game.py:PacManGame.set_direction`
### Suspect #2: `run_cli` (`function` @ `game.py:178-244`) — score=8.93, hop=0
- Evidence: Static finding (mypy truthy-function)
- Evidence: 2-hop neighbor of move_ghost via called_or_imported_by:calls
- Evidence: 2-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Related failing tests (4, ochiai=0.35): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.render_ascii`, `--calls--> game.py:PacManGame`, `--calls--> game.py:PacManGame.render_ascii`, `--calls--> game.py:PacManGame.step`
### Suspect #3: `Board.get_next_pos` (`function` @ `board.py:49-78`) — score=7.885, hop=0
- Evidence: 1-hop neighbor of move_ghost via calls
- Evidence: 1-hop neighbor of Board.is_wall via called_or_imported_by:calls
- Related failing tests (4, ochiai=0.58): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- ai.py:move_ghost`, `<--calls-- game.py:PacManGame.step`, `<--defines-- board.py:Board`
### Suspect #4: `move_ghost` (`function` @ `ai.py:22-80`) — score=6.674, hop=0
- Evidence: 1-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Evidence: 2-hop neighbor of Board.is_wall via called_or_imported_by:calls
- Related failing tests (4, ochiai=0.60): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.get_next_pos`, `<--calls-- game.py:PacManGame.step`, `<--defines-- ai.py:ai.py`
### Suspect #5: `Board.is_wall` (`function` @ `board.py:43-47`) — score=4.834, hop=0
- Evidence: 2-hop neighbor of move_ghost via calls
- Evidence: 1-hop neighbor of Board.get_next_pos via calls
- Related failing tests (4, ochiai=0.58): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- board.py:Board.get_next_pos`, `<--defines-- board.py:Board`
### Suspect #6: `PacManGame._summary_dict` (`function` @ `game.py:164-172`) — score=4.786, hop=0
- Evidence: 2-hop neighbor of move_ghost via calls
- Evidence: 2-hop neighbor of Board.get_next_pos via calls
- Related failing tests (4, ochiai=0.58): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- game.py:PacManGame.step`, `<--defines-- game.py:PacManGame`
### Suspect #7: `PacManGame.set_direction` (`function` @ `game.py:47-50`) — score=4.786, hop=0
- Evidence: 2-hop neighbor of move_ghost via calls
- Evidence: 2-hop neighbor of Board.get_next_pos via calls
- Related failing tests (4, ochiai=0.58): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- game.py:PacManGame.step`, `<--defines-- game.py:PacManGame`
### Suspect #8: `Board.__init__` (`function` @ `board.py:6-20`) — score=4.299, hop=0
- Evidence: 1-hop neighbor of Board._parse_board via called_or_imported_by:calls
- Related failing tests (4, ochiai=0.55): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board._parse_board`, `<--defines-- board.py:Board`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | mypy truthy-function]** `game.py:228` — Function "output_fn" could always be true in boolean context
