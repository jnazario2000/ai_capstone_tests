# Verification Report - Iteration 03

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s43_20261202_094500_1ec8ad` | **Condition**: `structured_report` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.7500`
- **Functional Tests**: `8/13` passed (`5` failed)
- **Coverage**: `90.8%`
- **Total Findings**: `5`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.75s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (2.15s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (52 warning(s) ignored).
- **TESTS** [FAIL] (1.67s): Tests failed: 8/13 passed, 5 failed, coverage=90.8%.
- **SECURITY** [PASS] (0.96s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `True` | **Progress Delta**: `+0.7500`
- **Newly Introduced Findings (5)**:
  - [pytest/TEST_FAILED] tests/test_01_board_and_movement.py:25 - tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction: AssertionError: assert (1, 1) == (1, 2)
  - [pytest/TEST_FAILED] tests/test_01_board_and_movement.py:46 - tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens: AssertionError: assert (1, 1) == (1, 2)
  - [pytest/TEST_FAILED] tests/test_01_board_and_movement.py:73 - tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked: AssertionError: assert (1, 0) == (1, 4)
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:33 - tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_co
  - [pytest/TEST_FAILED] tests/test_05_cli_playable.py:65 - tests/test_05_cli_playable.py::test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly: assert 10 == 20
- **Resolved Findings**: `1`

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
- Summary: AssertionError: assert [600] == [200, 400]
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:23-33):
    23:     eaten_scores = []
    24:     for _ in range(6):
    25:         prev_score = g.score
    26:         g.step("RIGHT")
    27:         if g.score - prev_score >= 200:
    28:             eaten_scores.append(g.score - prev_score)
    29:         if len(eaten_scores) == 2:
    30:             break
    31: 
    32:     # First eaten ghost awards +200, second awards +400 (escalating combo multiplier!)
>>> 33:     assert eaten_scores == [200, 400]

tests/test_04_power_pellets_and_frightened_ai.py:33: in test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo
    assert eaten_scores == [200, 400]
E   AssertionError: assert [600] == [200, 400]
E     
E     At index 0 diff: 600 != 200
E     Right contains one more item: 400
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       [
E     -     200,...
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
E    +  where 10 = <game.PacManGame object at 0x7a5934077fd0>.score
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `15` functions, `13` tests (`5` import edges, `14` call edges, `151` test-coverage edges).
### Suspect #1: `PacManGame.step` (`function` @ `game.py:52-203`) — score=9.698, hop=0
- Evidence: 2-hop neighbor of get_valid_moves via called_or_imported_by:calls
- Related failing tests (5, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> ai.py:select_ghost_move`, `--calls--> board.py:Board.get_next_position`, `--calls--> game.py:PacManGame.set_direction`, `<--calls-- game.py:run_cli`
### Suspect #2: `select_ghost_move` (`function` @ `ai.py:43-93`) — score=9.09, hop=0
- Evidence: 1-hop neighbor of get_valid_moves via called_or_imported_by:calls
- Related failing tests (5, ochiai=0.67): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> ai.py:get_valid_moves`, `--calls--> ai.py:manhattan_distance`, `<--calls-- game.py:PacManGame.step`, `<--defines-- ai.py:ai.py`
### Suspect #3: `get_valid_moves` (`function` @ `ai.py:27-40`) — score=7.539, hop=0
- Evidence: 2-hop neighbor of manhattan_distance via calls
- Related failing tests (5, ochiai=0.67): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- ai.py:select_ghost_move`, `<--defines-- ai.py:ai.py`
### Suspect #4: `Board.is_wall` (`function` @ `board.py:47-54`) — score=7.205, hop=0
- Evidence: 1-hop neighbor of get_valid_moves via calls
- Related failing tests (5, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- ai.py:get_valid_moves`, `<--calls-- board.py:Board.get_next_position`, `<--defines-- board.py:Board`
### Suspect #5: `Board.get_next_position` (`function` @ `board.py:64-88`) — score=7.089, hop=0
- Evidence: 2-hop neighbor of get_valid_moves via called_or_imported_by:calls
- Related failing tests (5, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- game.py:PacManGame.step`, `<--defines-- board.py:Board`
### Suspect #6: `manhattan_distance` (`function` @ `ai.py:23-24`) — score=5.594, hop=0
- Evidence: 2-hop neighbor of get_valid_moves via calls
- Related failing tests (5, ochiai=0.67): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- ai.py:select_ghost_move`, `<--defines-- ai.py:ai.py`
### Suspect #7: `PacManGame.set_direction` (`function` @ `game.py:47-50`) — score=5.113, hop=0
- Evidence: 2-hop neighbor of select_ghost_move via calls
- Related failing tests (5, ochiai=0.65): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `<--calls-- game.py:PacManGame.step`, `<--defines-- game.py:PacManGame`
### Suspect #8: `Board.__init__` (`function` @ `board.py:5-19`) — score=4.806, hop=0
- Evidence: 1-hop neighbor of Board._parse_map via called_or_imported_by:calls
- Related failing tests (5, ochiai=0.62): `test_buffered_turn_keeps_moving_until_corridor_opens`, `test_horizontal_wraparound_tunnel_open_and_blocked`, `test_stops_at_walls_and_validates_direction`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`, `test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- Structural neighbors: `--calls--> board.py:Board._parse_map`, `<--defines-- board.py:Board`

## 5. Ranked Findings (Syntax / Security / Static)
- None.
