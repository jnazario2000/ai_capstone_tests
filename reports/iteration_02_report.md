# Verification Report - Iteration 02

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s44_20261202_102637_285440` | **Condition**: `structured_report` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.9000`
- **Functional Tests**: `11/13` passed (`2` failed)
- **Coverage**: `89.2%`
- **Total Findings**: `2`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.71s): Syntax & import check passed (4 files checked).
- **STATIC** [PASS] (1.84s): Static analysis passed: 0 error(s), 0 warning(s) across Ruff & mypy (7 warning(s) ignored).
- **TESTS** [FAIL] (1.57s): Tests failed: 11/13 passed, 2 failed, coverage=89.2%.
- **SECURITY** [PASS] (0.89s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.1357`
- **Coverage Delta**: `-3.42%`
- **Fixes (Newly Passing Tests)**:
  - `tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision`
- **Newly Introduced Findings (2)**:
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:19 - tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_co
  - [pytest/TEST_FAILED] tests/test_04_power_pellets_and_frightened_ai.py:50 - tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless: 
- **Resolved Findings**: `9`

## 3. Failing Tests & Tracebacks
### `tests/test_04_power_pellets_and_frightened_ai.py::test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo` [FAILED] (0.00s)
- Summary: AssertionError: assert (1, 6) == (1, 5)
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:9-19):
     9:         "#.Po G G #",
    10:         "##########",
    11:     ]
    12:     g = PacManGame(level, lives=3, frightened_duration=6, respawn_duration=3)
    13:     # Tick 1: Pac-Man eats 'o' at (1, 3) (+50).
    14:     # Both ghosts become frightened and do NOT move on the activation tick!
    15:     g.step("RIGHT")
    16:     assert g.score == 50
    17:     assert g.frightened_timer == 6
    18:     assert all(gh.frightened for gh in g.ghosts)
>>> 19:     assert g.ghosts[0].pos == (1, 5)

tests/test_04_power_pellets_and_frightened_ai.py:19: in test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo
    assert g.ghosts[0].pos == (1, 5)
E   AssertionError: assert (1, 6) == (1, 5)
E     
E     At index 1 diff: 6 != 5
E     
E     Full diff: (-: missing in left side, +: extra in left side)
E       (
E           1,
E     -     5,...
E     
E     ...Full output truncated, use '-vv' to show
```
### `tests/test_04_power_pellets_and_frightened_ai.py::test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless` [FAILED] (0.00s)
- Summary: assert 50 == 250
```text
Test context (tests/test_04_power_pellets_and_frightened_ai.py:40-50):
    40:         "#########",
    41:         "#PoGo  .#",
    42:         "#########",
    43:     ]
    44:     g = PacManGame(level, lives=3, frightened_duration=5, respawn_duration=3)
    45:     # Eat first 'o' at (1, 2) (+50)
    46:     g.step("RIGHT")
    47:     assert g.score == 50
    48:     # Step onto frightened ghost at (1, 3) -> eat for +200, ghost enters respawn_timer=3 at spawn (1, 3)
    49:     g.step("RIGHT")
>>> 50:     assert g.score == 250

tests/test_04_power_pellets_and_frightened_ai.py:50: in test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless
    assert g.score == 250
E   assert 50 == 250
E    +  where 50 = <game.PacManGame object at 0x75435b7a8d10>.score
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `24` functions, `13` tests (`5` import edges, `28` call edges, `211` test-coverage edges).
### Suspect #1: `PacManGame.step` (`function` @ `game.py:52-126`) — score=10.127, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via called_or_imported_by:calls
- Evidence: 1-hop neighbor of get_opposite_direction via called_or_imported_by:calls
- Evidence: 1-hop neighbor of move_ghost via called_or_imported_by:calls
- Related failing tests (2, ochiai=0.41): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> ai.py:get_opposite_direction`, `--calls--> ai.py:move_ghost`, `--calls--> board.py:Board.remove_pellet`, `--calls--> entities.py:PacMan.set_direction`
### Suspect #2: `move_ghost` (`function` @ `ai.py:27-81`) — score=7.624, hop=0
- Evidence: 1-hop neighbor of calculate_manhattan_distance via called_or_imported_by:calls
- Evidence: 1-hop neighbor of get_opposite_direction via called_or_imported_by:calls
- Evidence: 1-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Related failing tests (2, ochiai=0.58): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> ai.py:calculate_manhattan_distance`, `--calls--> ai.py:get_opposite_direction`, `--calls--> board.py:Board.get_next_pos`, `--calls--> board.py:Board.is_wall`
### Suspect #3: `Board.get_next_pos` (`function` @ `board.py:51-80`) — score=5.185, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via calls
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 1-hop neighbor of move_ghost via calls
- Related failing tests (2, ochiai=0.41): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- ai.py:move_ghost`, `<--calls-- game.py:PacManGame._move_pacman`, `<--defines-- board.py:Board`
### Suspect #4: `Board.is_wall` (`function` @ `board.py:45-49`) — score=5.185, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via calls
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 1-hop neighbor of move_ghost via calls
- Related failing tests (2, ochiai=0.41): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- ai.py:move_ghost`, `<--calls-- board.py:Board.get_next_pos`, `<--calls-- game.py:PacManGame._move_pacman`, `<--defines-- board.py:Board`
### Suspect #5: `get_opposite_direction` (`function` @ `ai.py:11-20`) — score=4.914, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via calls
- Evidence: 1-hop neighbor of move_ghost via calls
- Evidence: 2-hop neighbor of Board.get_next_pos via calls
- Related failing tests (2, ochiai=0.58): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- ai.py:move_ghost`, `<--calls-- game.py:PacManGame.step`, `<--defines-- ai.py:ai.py`
### Suspect #6: `calculate_manhattan_distance` (`function` @ `ai.py:23-24`) — score=4.816, hop=0
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 1-hop neighbor of move_ghost via calls
- Evidence: 2-hop neighbor of Board.get_next_pos via calls
- Related failing tests (2, ochiai=0.58): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- ai.py:move_ghost`, `<--defines-- ai.py:ai.py`
### Suspect #7: `PacManGame._move_pacman` (`function` @ `game.py:128-142`) — score=4.507, hop=0
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 2-hop neighbor of move_ghost via called_or_imported_by:calls
- Evidence: 1-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Related failing tests (2, ochiai=0.41): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board.get_next_pos`, `--calls--> board.py:Board.is_wall`, `<--calls-- game.py:PacManGame.step`, `<--defines-- game.py:PacManGame`
### Suspect #8: `PacMan.set_direction` (`function` @ `entities.py:32-35`) — score=3.791, hop=0
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 2-hop neighbor of move_ghost via calls
- Evidence: 1-hop neighbor of PacManGame.set_direction via calls
- Related failing tests (2, ochiai=0.41): `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- game.py:PacManGame.set_direction`, `<--calls-- game.py:PacManGame.step`, `<--defines-- entities.py:PacMan`

## 5. Ranked Findings (Syntax / Security / Static)
- None.
