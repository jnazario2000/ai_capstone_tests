# Verification Report - Iteration 04

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s42_20261202_115916_523b93` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.9333`
- **Functional Tests**: `5/5` passed (`0` failed)
- **Coverage**: `65.6%`
- **Total Findings**: `2`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.20s): Syntax & import check passed (15 files checked).
- **STATIC** [FAIL] (3.39s): Static analysis failed: 2 error(s), 0 warning(s) across Ruff & mypy (3 warning(s) ignored).
- **TESTS** [PASS] (4.71s): Tests passed: 5/5 passed, 0 failed, coverage=65.6%.
- **SECURITY** [PASS] (1.33s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 03
- **Has Regressions**: `True` | **Progress Delta**: `+0.0262`
- **Coverage Delta**: `-0.04%`
- **Newly Introduced Findings (2)**:
  - [mypy/return-value] app.py:142 - Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "dict[str, Any] | flask.wrappers.Response")
  - [mypy/return-value] app.py:263 - Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "flask.wrappers.Response")
- **Resolved Findings**: `13`

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `15` files, `0` classes, `187` functions, `5` tests (`37` import edges, `432` call edges, `205` test-coverage edges).
### Suspect #1: `handle_http_exception` (`function` @ `app.py:258-263`) — score=4.053, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 2-hop neighbor of require_login via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:wants_json`, `<--defines-- app.py:app.py`
### Suspect #2: `require_login` (`function` @ `app.py:137-143`) — score=4.053, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 2-hop neighbor of handle_http_exception via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:api_error`, `--calls--> app.py:current_user`, `--calls--> app.py:wants_json`, `<--calls-- app.py:admin_users_page`
### Suspect #3: `wants_json` (`function` @ `app.py:127-128`) — score=2.513, hop=1
- Evidence: 1-hop neighbor of require_login via calls
- Evidence: 1-hop neighbor of handle_http_exception via calls
- Structural neighbors: `<--calls-- app.py:create_question_page`, `<--calls-- app.py:create_quiz_page`, `<--calls-- app.py:create_submission_page`, `<--calls-- app.py:handle_http_exception`
### Suspect #4: `list_users` (`function` @ `repos/auth_repo.py:31-34`) — score=0.802, hop=2
- Evidence: 2-hop neighbor of require_login via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:admin_users_page`, `<--calls-- app.py:api_users`, `<--calls-- app.py:new_member_page`
### Suspect #5: `create_course` (`function` @ `repos/courses_repo.py:9-27`) — score=0.802, hop=2
- Evidence: 2-hop neighbor of require_login via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:api_courses`, `<--calls-- app.py:create_course_page`
### Suspect #6: `list_courses` (`function` @ `repos/courses_repo.py:36-39`) — score=0.802, hop=2
- Evidence: 2-hop neighbor of require_login via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:api_courses`, `<--calls-- app.py:courses_page`, `<--defines-- repos/courses_repo.py:repos/courses_repo.py`
### Suspect #7: `list_user_memberships` (`function` @ `repos/memberships_repo.py:61-67`) — score=0.802, hop=2
- Evidence: 2-hop neighbor of require_login via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:api_memberships`, `<--calls-- app.py:me_page`, `<--calls-- app.py:memberships_page`
### Suspect #8: `list_my_attempts` (`function` @ `repos/quiz_attempts_repo.py:53-59`) — score=0.802, hop=2
- Evidence: 2-hop neighbor of require_login via calls
- Structural neighbors: `--calls--> db.py:get_connection`, `<--calls-- app.py:api_my_attempts`, `<--calls-- app.py:my_quizzes_page`, `<--defines-- repos/quiz_attempts_repo.py:repos/quiz_attempts_repo.py`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | mypy return-value]** `app.py:142` — Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "dict[str, Any] | flask.wrappers.Response")
2. **[ERROR | static | mypy return-value]** `app.py:263` — Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "flask.wrappers.Response")
