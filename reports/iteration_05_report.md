# Verification Report - Iteration 05

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s43_20261202_094500_1ec8ad` | **Condition**: `structured_report` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.9500`
- **Functional Tests**: `12/13` passed (`1` failed)
- **Coverage**: `89.6%`
- **Total Findings**: `1`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.78s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (2.09s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (52 warning(s) ignored).
- **TESTS** [FAIL] (1.66s): Tests failed: 12/13 passed, 1 failed, coverage=89.6%.
- **SECURITY** [PASS] (0.99s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 04
- **Has Regressions**: `False` | **Progress Delta**: `+0.2000`
- **Coverage Delta**: `-1.22%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens`
  - `tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked`
  - `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction`
  - `tests/test_05_cli_playable.py::test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- **Resolved Findings**: `4`

## 3. Failing Tests & Tracebacks
### `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo` [FAILED] (0.00s)
- Summary: assert [200] == [200, 400]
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
E   assert [200] == [200, 400]
E     
E     Right contains one more item: 400
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       [
E           200,
E     -     400,
E       ]
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `15` functions, `13` tests (`5` import edges, `14` call edges, `130` test-coverage edges).
### Suspect #1: `select_ghost_move` (`function` @ `ai.py:43-93`) — score=4.663, hop=0
- Evidence: 1-hop neighbor of get_valid_moves via called_or_imported_by:calls
- Evidence: 1-hop neighbor of manhattan_distance via called_or_imported_by:calls
- Evidence: 2-hop neighbor of Board.is_wall via called_or_imported_by:calls
- Related failing tests (1, ochiai=0.41): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> ai.py:get_valid_moves`, `--calls--> ai.py:manhattan_distance`, `<--calls-- game.py:PacManGame.step`, `<--defines-- ai.py:ai.py`
### Suspect #2: `PacManGame.step` (`function` @ `game.py:52-207`) — score=4.468, hop=0
- Evidence: 2-hop neighbor of get_valid_moves via called_or_imported_by:calls
- Evidence: 2-hop neighbor of manhattan_distance via called_or_imported_by:calls
- Evidence: 1-hop neighbor of select_ghost_move via called_or_imported_by:calls
- Related failing tests (1, ochiai=0.29): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> ai.py:select_ghost_move`, `--calls--> board.py:Board.get_next_position`, `--calls--> game.py:PacManGame.set_direction`, `<--calls-- game.py:run_cli`
### Suspect #3: `get_valid_moves` (`function` @ `ai.py:27-40`) — score=4.168, hop=0
- Evidence: 2-hop neighbor of manhattan_distance via calls
- Evidence: 1-hop neighbor of select_ghost_move via calls
- Evidence: 2-hop neighbor of Board.get_next_position via called_or_imported_by:calls
- Related failing tests (1, ochiai=0.41): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- ai.py:select_ghost_move`, `<--defines-- ai.py:ai.py`
### Suspect #4: `Board.is_wall` (`function` @ `board.py:45-52`) — score=3.544, hop=0
- Evidence: 1-hop neighbor of get_valid_moves via calls
- Evidence: 2-hop neighbor of select_ghost_move via calls
- Evidence: 1-hop neighbor of Board.get_next_position via calls
- Related failing tests (1, ochiai=0.29): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- ai.py:get_valid_moves`, `<--calls-- board.py:Board.get_next_position`, `<--defines-- board.py:Board`
### Suspect #5: `manhattan_distance` (`function` @ `ai.py:23-24`) — score=3.298, hop=0
- Evidence: 2-hop neighbor of get_valid_moves via calls
- Evidence: 1-hop neighbor of select_ghost_move via calls
- Evidence: 2-hop neighbor of PacManGame.step via calls
- Related failing tests (1, ochiai=0.41): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- ai.py:select_ghost_move`, `<--defines-- ai.py:ai.py`
### Suspect #6: `Board.get_next_position` (`function` @ `board.py:62-86`) — score=3.147, hop=0
- Evidence: 2-hop neighbor of get_valid_moves via called_or_imported_by:calls
- Evidence: 2-hop neighbor of select_ghost_move via calls
- Evidence: 1-hop neighbor of Board.is_wall via called_or_imported_by:calls
- Related failing tests (1, ochiai=0.29): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- game.py:PacManGame.step`, `<--defines-- board.py:Board`
### Suspect #7: `Board.__init__` (`function` @ `board.py:5-19`) — score=2.149, hop=0
- Evidence: 1-hop neighbor of Board._parse_map via called_or_imported_by:calls
- Related failing tests (1, ochiai=0.28): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board._parse_map`, `<--defines-- board.py:Board`
### Suspect #8: `Board._parse_map` (`function` @ `board.py:21-43`) — score=2.149, hop=0
- Evidence: 1-hop neighbor of Board.__init__ via calls
- Related failing tests (1, ochiai=0.28): `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- board.py:Board.__init__`, `<--defines-- board.py:Board`

## 5. Ranked Findings (Syntax / Security / Static)
- None.
