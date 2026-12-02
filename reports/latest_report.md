# Verification Report - Iteration 04

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s44_20261202_123807_20c1de` | **Condition**: `structured_report` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.9500`
- **Functional Tests**: `5/5` passed (`0` failed)
- **Coverage**: `74.8%`
- **Total Findings**: `1`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.18s): Syntax & import check passed (16 files checked).
- **STATIC** [FAIL] (3.30s): Static analysis failed: 1 error(s), 0 warning(s) across Ruff & mypy (18 warning(s) ignored).
- **TESTS** [PASS] (2.69s): Tests passed: 5/5 passed, 0 failed, coverage=74.8%.
- **SECURITY** [PASS] (1.24s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 03
- **Has Regressions**: `True` | **Progress Delta**: `+0.3009`
- **Coverage Delta**: `+1.49%`
- **Fixes (Newly Passing Tests)**:
  - `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload`
  - `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts`
- **Newly Introduced Findings (1)**:
  - [mypy/index] app.py:746 - Value of type "dict[str, Any] | None" is not indexable
- **Resolved Findings**: `13`

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `16` files, `0` classes, `226` functions, `5` tests (`15` import edges, `367` call edges, `264` test-coverage edges).
### Suspect #1: `quiz_start_html` (`function` @ `app.py:744-747`) — score=3.75, hop=0
- Evidence: Static finding (mypy index)
- Structural neighbors: `--calls--> app.py:course_member_required`, `--calls--> app.py:current_user`, `--calls--> repos/quiz_repo.py:create_quiz_attempt`, `<--defines-- app.py:app.py`
### Suspect #2: `course_member_required` (`function` @ `app.py:133-140`) — score=1.191, hop=1
- Evidence: 1-hop neighbor of quiz_start_html via calls
- Structural neighbors: `--calls--> app.py:current_user`, `--calls--> repos/memberships_repo.py:get_membership_by_course_and_user`, `<--calls-- app.py:assignments_detail_html`, `<--calls-- app.py:assignments_list_html`
### Suspect #3: `current_user` (`function` @ `app.py:98-102`) — score=1.191, hop=1
- Evidence: 1-hop neighbor of quiz_start_html via calls
- Structural neighbors: `--calls--> app.py:get_user_by_id`, `--calls--> repos/users_repo.py:get_user_by_id`, `<--calls-- app.py:api_login_required`, `<--calls-- app.py:api_me`
### Suspect #4: `create_quiz_attempt` (`function` @ `repos/quiz_repo.py:55-60`) — score=1.191, hop=1
- Evidence: 1-hop neighbor of quiz_start_html via calls
- Structural neighbors: `--calls--> repos/_db.py:execute`, `--calls--> repos/quiz_repo.py:get_quiz_attempt`, `--calls--> repos/quiz_repo.py:now_iso`, `<--calls-- app.py:api_quiz_start`
### Suspect #5: `api_quiz_start` (`function` @ `app.py:1163-1165`) — score=0.507, hop=2
- Evidence: 2-hop neighbor of quiz_start_html via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:json_response`, `--calls--> repos/quiz_repo.py:create_quiz_attempt`, `<--defines-- app.py:app.py`
### Suspect #6: `execute` (`function` @ `repos/_db.py:26-32`) — score=0.507, hop=2
- Evidence: 2-hop neighbor of quiz_start_html via calls
- Structural neighbors: `--calls--> repos/_db.py:get_conn`, `<--calls-- repos/_db.py:fetchall`, `<--calls-- repos/_db.py:fetchone`, `<--calls-- repos/assignments_repo.py:create_assignment`
### Suspect #7: `get_quiz_attempt` (`function` @ `repos/quiz_repo.py:63-64`) — score=0.507, hop=2
- Evidence: 2-hop neighbor of quiz_start_html via calls
- Structural neighbors: `--calls--> repos/_db.py:fetchone`, `<--calls-- repos/quiz_repo.py:create_quiz_attempt`, `<--defines-- repos/quiz_repo.py:repos/quiz_repo.py`
### Suspect #8: `now_iso` (`function` @ `repos/quiz_repo.py:9-10`) — score=0.507, hop=2
- Evidence: 2-hop neighbor of quiz_start_html via calls
- Structural neighbors: `<--calls-- repos/quiz_repo.py:create_quiz`, `<--calls-- repos/quiz_repo.py:create_quiz_answer`, `<--calls-- repos/quiz_repo.py:create_quiz_attempt`, `<--calls-- repos/quiz_repo.py:submit_quiz_attempt`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | mypy index]** `app.py:746` — Value of type "dict[str, Any] | None" is not indexable
