# Verification Report - Iteration 03

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s42_20261202_070916_aacc21` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: PASS
- **Progress Score**: `1.0000`
- **Functional Tests**: `13/13` passed (`0` failed)
- **Coverage**: `92.6%`
- **Total Findings**: `0`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.84s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (2.08s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (49 warning(s) ignored).
- **TESTS** [PASS] (1.69s): Tests passed: 13/13 passed, 0 failed, coverage=92.6%.
- **SECURITY** [PASS] (0.99s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `False` | **Progress Delta**: `+0.2500`
- **Coverage Delta**: `+2.20%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_01_board_and_movement.py::test_buffered_turn_keeps_moving_until_corridor_opens`
  - `tests/test_01_board_and_movement.py::test_horizontal_wraparound_tunnel_open_and_blocked`
  - `tests/test_01_board_and_movement.py::test_stops_at_walls_and_validates_direction`
  - `tests/test_05_cli_playable.py::test_run_cli_accepts_wasd_moves_ignores_bad_keys_and_quits_cleanly`
- **Resolved Findings**: `5`

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `15` functions, `13` tests (`5` import edges, `15` call edges, `146` test-coverage edges).
- No suspect regions localized.

## 5. Ranked Findings (Syntax / Security / Static)
- None.
