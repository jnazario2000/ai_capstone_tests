# Verification Report - Iteration 01

- **Task**: `task_02`
- **Run ID**: `gui_task_02_structured_report_s44_20261202_102637_285440` | **Condition**: `structured_report` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.7643`
- **Functional Tests**: `10/13` passed (`3` failed)
- **Coverage**: `92.6%`
- **Total Findings**: `9`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.60s): Syntax & import check passed (4 files checked).
- **STATIC** [FAIL] (1.64s): Static analysis failed: 6 error(s), 0 warning(s) across Ruff & mypy (7 warning(s) ignored).
- **TESTS** [FAIL] (1.46s): Tests failed: 10/13 passed, 3 failed, coverage=92.6%.
- **SECURITY** [PASS] (0.75s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 3. Failing Tests & Tracebacks
### `tests/test_03_ghost_collisions_and_swaps.py::test_head_on_tile_swap_counts_as_collision` [FAILED] (0.00s)
- Summary: assert 2 == 1
```text
Test context (tests/test_03_ghost_collisions_and_swaps.py:38-48):
    38:     level = [
    39:         "######",
    40:         "#PG .#",
    41:         "######",
    42:     ]
    43:     g = PacManGame(level, lives=2)
    44:     assert g.pacman.pos == (1, 1)
    45:     assert g.ghosts[0].pos == (1, 2)
    46: 
    47:     g.step("RIGHT")
>>> 48:     assert g.lives == 1

tests/test_03_ghost_collisions_and_swaps.py:48: in test_head_on_tile_swap_counts_as_collision
    assert g.lives == 1
E   assert 2 == 1
E    +  where 2 = <game.PacManGame object at 0x7faa4dc1b1d0>.lives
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
E    +  where 5 = <game.PacManGame object at 0x7faa4dfbf4d0>.frightened_timer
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
E    +  where 4 = <game.PacManGame object at 0x7faa4dbec8d0>.frightened_timer
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `4` files, `4` classes, `24` functions, `13` tests (`5` import edges, `28` call edges, `206` test-coverage edges).
### Suspect #1: `PacManGame.step` (`function` @ `game.py:52-117`) — score=16.676, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via called_or_imported_by:calls
- Evidence: 1-hop neighbor of get_opposite_direction via called_or_imported_by:calls
- Evidence: 1-hop neighbor of move_ghost via called_or_imported_by:calls
- Related failing tests (3, ochiai=0.50): `test_head_on_tile_swap_counts_as_collision`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> ai.py:get_opposite_direction`, `--calls--> ai.py:move_ghost`, `--calls--> board.py:Board.remove_pellet`, `--calls--> entities.py:PacMan.set_direction`
### Suspect #2: `PacManGame._resolve_collisions` (`function` @ `game.py:137-172`) — score=12.698, hop=0
- Evidence: Static finding (ruff F841)
- Evidence: Static finding (mypy attr-defined)
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Related failing tests (3, ochiai=0.52): `test_head_on_tile_swap_counts_as_collision`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> game.py:PacManGame._reset_positions_after_death`, `<--calls-- game.py:PacManGame.step`, `<--defines-- game.py:PacManGame`
### Suspect #3: `move_ghost` (`function` @ `ai.py:27-81`) — score=11.384, hop=0
- Evidence: 1-hop neighbor of calculate_manhattan_distance via called_or_imported_by:calls
- Evidence: 1-hop neighbor of get_opposite_direction via called_or_imported_by:calls
- Evidence: 1-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Related failing tests (3, ochiai=0.71): `test_head_on_tile_swap_counts_as_collision`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> ai.py:calculate_manhattan_distance`, `--calls--> ai.py:get_opposite_direction`, `--calls--> board.py:Board.get_next_pos`, `--calls--> board.py:Board.is_wall`
### Suspect #4: `ai.py` (`file` @ `ai.py:1-81`) — score=9.345, hop=0
- Evidence: Static finding (ruff F401)
- Evidence: 1-hop neighbor of game.py via imports
- Structural neighbors: `--defines--> ai.py:calculate_manhattan_distance`, `--defines--> ai.py:get_opposite_direction`, `--defines--> ai.py:move_ghost`, `--imports--> board.py:board.py`
### Suspect #5: `game.py` (`file` @ `game.py:1-278`) — score=9.184, hop=0
- Evidence: Static finding (ruff F401)
- Evidence: 1-hop neighbor of ai.py via called_or_imported_by:imports
- Structural neighbors: `--defines--> game.py:PacManGame`, `--defines--> game.py:run_cli`, `--imports--> ai.py:ai.py`, `--imports--> board.py:board.py`
### Suspect #6: `get_opposite_direction` (`function` @ `ai.py:11-20`) — score=8.129, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via calls
- Evidence: 1-hop neighbor of move_ghost via calls
- Evidence: 2-hop neighbor of Board.get_next_pos via calls
- Related failing tests (3, ochiai=0.52): `test_head_on_tile_swap_counts_as_collision`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `<--calls-- ai.py:move_ghost`, `<--calls-- game.py:PacManGame.step`, `<--defines-- ai.py:ai.py`
### Suspect #7: `PacManGame._move_pacman` (`function` @ `game.py:119-133`) — score=7.703, hop=0
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 2-hop neighbor of move_ghost via called_or_imported_by:calls
- Evidence: 1-hop neighbor of Board.get_next_pos via called_or_imported_by:calls
- Related failing tests (3, ochiai=0.50): `test_head_on_tile_swap_counts_as_collision`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board.get_next_pos`, `--calls--> board.py:Board.is_wall`, `<--calls-- game.py:PacManGame.step`, `<--defines-- game.py:PacManGame`
### Suspect #8: `Board.get_next_pos` (`function` @ `board.py:51-80`) — score=7.107, hop=0
- Evidence: 2-hop neighbor of calculate_manhattan_distance via calls
- Evidence: 2-hop neighbor of get_opposite_direction via calls
- Evidence: 1-hop neighbor of move_ghost via calls
- Related failing tests (3, ochiai=0.50): `test_head_on_tile_swap_counts_as_collision`, `test_combo_resets_on_second_power_pellet_and_respawning_ghost_is_harmless`, `test_power_pellet_frightens_reverses_slows_and_allows_eating_ghosts_with_combo`
- Structural neighbors: `--calls--> board.py:Board.is_wall`, `<--calls-- ai.py:move_ghost`, `<--calls-- game.py:PacManGame._move_pacman`, `<--defines-- board.py:Board`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `game.py:4` — `sys` imported but unused
2. **[ERROR | static | ruff F401]** `game.py:6` — `entities.VALID_DIRECTIONS` imported but unused
3. **[ERROR | static | ruff F841]** `game.py:145` — Local variable `head_on_swap` is assigned to but never used
4. **[ERROR | static | mypy attr-defined]** `game.py:145` — "PacMan" has no attribute "pos_before_move"
5. **[ERROR | static | ruff F401]** `ai.py:4` — `entities.VALID_DIRECTIONS` imported but unused
6. **[ERROR | static | ruff F401]** `ai.py:4` — `entities.DIRECTION_VECTORS` imported but unused
