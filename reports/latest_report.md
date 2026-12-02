# Verification Report - Iteration 03

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s42_20261202_115916_523b93` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.9071`
- **Functional Tests**: `5/5` passed (`0` failed)
- **Coverage**: `65.7%`
- **Total Findings**: `13`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.12s): Syntax & import check passed (15 files checked).
- **STATIC** [FAIL] (3.22s): Static analysis failed: 13 error(s), 0 warning(s) across Ruff & mypy (3 warning(s) ignored).
- **TESTS** [PASS] (4.70s): Tests passed: 5/5 passed, 0 failed, coverage=65.7%.
- **SECURITY** [PASS] (1.28s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `True` | **Progress Delta**: `+0.7029`
- **Coverage Delta**: `+35.23%`
- **Fixes (Newly Passing Tests)**:
  - `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course`
  - `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement`
  - `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search`
  - `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload`
  - `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts`
- **Newly Introduced Findings (13)**:
  - [mypy/return-value] app.py:139 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:140 - Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "dict[str, Any] | flask.wrappers.Response")
  - [mypy/return-value] app.py:154 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:164 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:174 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:181 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:191 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:198 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:208 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
  - [mypy/return-value] app.py:215 - Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
- **Resolved Findings**: `29`

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `15` files, `0` classes, `187` functions, `5` tests (`37` import edges, `432` call edges, `205` test-coverage edges).
### Suspect #1: `require_login` (`function` @ `app.py:135-141`) — score=14.42, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 1-hop neighbor of require_course_member via calls
- Evidence: 1-hop neighbor of require_staff via calls
- Structural neighbors: `--calls--> app.py:api_error`, `--calls--> app.py:current_user`, `--calls--> app.py:wants_json`, `<--calls-- app.py:admin_users_page`
### Suspect #2: `require_attempt_owner` (`function` @ `app.py:219-228`) — score=10.189, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 1-hop neighbor of require_login via called_or_imported_by:calls
- Evidence: 2-hop neighbor of require_owner_or_staff_for_post via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:api_error`, `--calls--> app.py:require_login`, `--calls--> app.py:wants_json`, `--calls--> repos/quiz_attempts_repo.py:get_attempt`
### Suspect #3: `require_owner_or_staff_for_comment` (`function` @ `app.py:185-199`) — score=10.189, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 1-hop neighbor of require_login via called_or_imported_by:calls
- Evidence: 2-hop neighbor of require_owner_or_staff_for_post via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:api_error`, `--calls--> app.py:course_member_role`, `--calls--> app.py:require_login`, `--calls--> app.py:wants_json`
### Suspect #4: `require_owner_or_staff_for_post` (`function` @ `app.py:168-182`) — score=10.189, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 1-hop neighbor of require_login via called_or_imported_by:calls
- Evidence: 2-hop neighbor of require_owner_or_staff_for_comment via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:api_error`, `--calls--> app.py:course_member_role`, `--calls--> app.py:require_login`, `--calls--> app.py:wants_json`
### Suspect #5: `require_submission_owner_or_staff` (`function` @ `app.py:202-216`) — score=10.189, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 1-hop neighbor of require_login via called_or_imported_by:calls
- Evidence: 2-hop neighbor of require_owner_or_staff_for_post via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:api_error`, `--calls--> app.py:course_member_role`, `--calls--> app.py:require_login`, `--calls--> app.py:wants_json`
### Suspect #6: `wants_json` (`function` @ `app.py:127-128`) — score=9.58, hop=1
- Evidence: 1-hop neighbor of require_login via calls
- Evidence: 1-hop neighbor of require_course_member via calls
- Evidence: 1-hop neighbor of require_staff via calls
- Structural neighbors: `<--calls-- app.py:create_question_page`, `<--calls-- app.py:create_quiz_page`, `<--calls-- app.py:create_submission_page`, `<--calls-- app.py:handle_http_exception`
### Suspect #7: `api_error` (`function` @ `app.py:131-132`) — score=7.517, hop=1
- Evidence: 1-hop neighbor of require_login via calls
- Evidence: 1-hop neighbor of require_course_member via calls
- Evidence: 1-hop neighbor of require_staff via calls
- Structural neighbors: `<--calls-- app.py:api_assignment_detail`, `<--calls-- app.py:api_course_detail`, `<--calls-- app.py:api_download_upload`, `<--calls-- app.py:api_login`
### Suspect #8: `handle_http_exception` (`function` @ `app.py:256-259`) — score=7.388, hop=0
- Evidence: Static finding (mypy return-value)
- Evidence: 2-hop neighbor of require_login via called_or_imported_by:calls
- Evidence: 2-hop neighbor of require_course_member via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:wants_json`, `<--defines-- app.py:app.py`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | mypy return-value]** `app.py:139` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
2. **[ERROR | static | mypy return-value]** `app.py:140` — Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "dict[str, Any] | flask.wrappers.Response")
3. **[ERROR | static | mypy return-value]** `app.py:154` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
4. **[ERROR | static | mypy return-value]** `app.py:164` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
5. **[ERROR | static | mypy return-value]** `app.py:174` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
6. **[ERROR | static | mypy return-value]** `app.py:181` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
7. **[ERROR | static | mypy return-value]** `app.py:191` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
8. **[ERROR | static | mypy return-value]** `app.py:198` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
9. **[ERROR | static | mypy return-value]** `app.py:208` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
10. **[ERROR | static | mypy return-value]** `app.py:215` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
11. **[ERROR | static | mypy return-value]** `app.py:225` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
12. **[ERROR | static | mypy return-value]** `app.py:227` — Incompatible return value type (got "Response | tuple[Response, int]", expected "dict[str, Any] | Response")
13. **[ERROR | static | mypy return-value]** `app.py:259` — Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "flask.wrappers.Response | tuple[flask.wrappers.Response, int]")
