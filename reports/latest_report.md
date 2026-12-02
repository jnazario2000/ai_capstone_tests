# Verification Report - Iteration 01

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s42_20261202_115916_523b93` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.0000`
- **Functional Tests**: `0/0` passed (`0` failed)
- **Coverage**: `N/A`
- **Total Findings**: `1`

## 1. Verification Stages
- **SYNTAX** [FAIL] (0.79s): Syntax & import check failed with 1 error(s).
- **STATIC** [SKIPPED] (0.00s): Skipped due to syntax/build failure.
- **TESTS** [SKIPPED] (0.00s): Skipped due to syntax/build failure.
- **SECURITY** [SKIPPED] (0.00s): Skipped due to syntax/build failure.

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `5` files, `0` classes, `132` functions, `0` tests (`7` import edges, `245` call edges, `0` test-coverage edges).
### Suspect #1: `app.py` (`file` @ `app.py:1-1296`) — score=15.0, hop=0
- Evidence: Syntax finding (py_compile IMPORT_ERROR)
- Structural neighbors: `--defines--> app.py:add_member_page`, `--defines--> app.py:add_quiz_question_page`, `--defines--> app.py:admin_users_page`, `--defines--> app.py:answer_question_page`
### Suspect #2: `list_users` (`function` @ `repos/auth_repo.py:31-34`) — score=3.208, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:admin_users_page`, `<--calls-- app.py:api_users`, `<--calls-- app.py:new_member_page`
### Suspect #3: `ensure_data_dirs` (`function` @ `db.py:13-15`) — score=2.269, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `<--calls-- app.py:bootstrap`, `<--calls-- db.py:get_connection`, `<--defines-- db.py:db.py`
### Suspect #4: `create_user` (`function` @ `repos/auth_repo.py:9-16`) — score=2.269, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:api_register`, `<--calls-- app.py:register_page`
### Suspect #5: `get_user_by_username` (`function` @ `repos/auth_repo.py:25-28`) — score=2.269, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:api_login`, `<--calls-- app.py:api_register`, `<--calls-- app.py:login_page`
### Suspect #6: `init_db` (`function` @ `repos/schema.py:12-143`) — score=2.269, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:bootstrap`, `<--defines-- repos/schema.py:repos/schema.py`
### Suspect #7: `seed_admin` (`function` @ `repos/schema.py:146-156`) — score=2.269, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:bootstrap`, `<--defines-- repos/schema.py:repos/schema.py`
### Suspect #8: `get_user_by_id` (`function` @ `repos/auth_repo.py:19-22`) — score=2.029, hop=2
- Evidence: 2-hop neighbor of app.py via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:api_register`, `<--calls-- app.py:current_user`, `<--calls-- app.py:register_page`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | syntax | py_compile IMPORT_ERROR]** `app.py:15` — ModuleNotFoundError: No module named 'repos.assignments_repo'
Traceback (most recent call last):
  File "<string>", line 70, in <module>
  File "<frozen importlib._bootstrap_external>", line 940, in exec_module
  File "<frozen importlib._bootstrap>", line 241, in _call_with_frames_removed
  File "/app/app.py", line 15, in <module>
    from repos.assignments_repo import (
ModuleNotFoundError: No module named 'repos.assignments_repo'

