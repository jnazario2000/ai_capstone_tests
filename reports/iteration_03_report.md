# Verification Report - Iteration 03

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s43_20261202_123027_e3c8e6` | **Condition**: `baseline_raw` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.8583`
- **Functional Tests**: `5/5` passed (`0` failed)
- **Coverage**: `77.9%`
- **Total Findings**: `12`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.12s): Syntax & import check passed (14 files checked).
- **STATIC** [FAIL] (3.15s): Static analysis failed: 11 error(s), 0 warning(s) across Ruff & mypy (14 warning(s) ignored).
- **TESTS** [PASS] (4.53s): Tests passed: 5/5 passed, 0 failed, coverage=77.9%.
- **SECURITY** [FAIL] (1.15s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `True` | **Progress Delta**: `+0.6530`
- **Coverage Delta**: `+33.08%`
- **Fixes (Newly Passing Tests)**:
  - `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course`
  - `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement`
  - `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search`
  - `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload`
  - `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts`
- **Newly Introduced Findings (1)**:
  - [bandit/B201] app.py:989 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
- **Resolved Findings**: `13`

## 3. Failing Tests & Tracebacks
- None.

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:989` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:20` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
3. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:20` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
4. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:20` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
5. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:55` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
6. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:29` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
7. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:29` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
8. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:90` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
9. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:100` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
10. **[ERROR | static | mypy arg-type]** `repos/submissions_repo.py:21` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
11. **[ERROR | static | mypy arg-type]** `repos/uploads_repo.py:29` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
12. **[ERROR | static | mypy arg-type]** `repos/users_repo.py:37` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
