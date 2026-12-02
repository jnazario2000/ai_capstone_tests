# Verification Report - Iteration 06

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s44_20261202_124433_505d2d` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.4636`
- **Functional Tests**: `2/5` passed (`3` failed)
- **Coverage**: `72.3%`
- **Total Findings**: `31`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.20s): Syntax & import check passed (14 files checked).
- **STATIC** [FAIL] (3.37s): Static analysis failed: 27 error(s), 0 warning(s) across Ruff & mypy (14 warning(s) ignored).
- **TESTS** [FAIL] (8.27s): Tests failed: 2/5 passed, 3 failed, coverage=72.3%.
- **SECURITY** [FAIL] (1.24s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 05
- **Has Regressions**: `True` | **Progress Delta**: `+0.2600`
- **Coverage Delta**: `+19.68%`
- **Fixes (Newly Passing Tests)**:
  - `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course`
  - `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement`
- **Newly Introduced Findings (3)**:
  - [pytest/TEST_FAILED] tests/functional_tests/helpers.py:15 - tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search: AssertionError: {"error":"The re
  - [pytest/TEST_FAILED] tests/functional_tests/helpers.py:15 - tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload: AssertionError
  - [pytest/TEST_FAILED] tests/functional_tests/helpers.py:15 - tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts: AssertionError:
- **Resolved Findings**: `5`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [FAILED] (1.06s)
- Summary: AssertionError: {"error":"The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again."}
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_03_post_comment_search.py:92: in test_requirement_03_post_comment_search
    ok(r)
tests/functional_tests/helpers.py:15: in ok
    assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: {"error":"The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again."}
```
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [FAILED] (1.06s)
- Summary: AssertionError: {"error":"The method is not allowed for the requested URL."}
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_04_assignment_submission_upload.py:69: in test_requirement_04_assignment_submission_upload
    ok(r)
tests/functional_tests/helpers.py:15: in ok
    assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: {"error":"The method is not allowed for the requested URL."}
```
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [FAILED] (1.07s)
- Summary: AssertionError: {"error":"The method is not allowed for the requested URL."}
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py:70: in test_requirement_05_question_bank_quiz_attempts
    ok(r)
tests/functional_tests/helpers.py:15: in ok
    assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: {"error":"The method is not allowed for the requested URL."}
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:790` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:3` — `json` imported but unused
3. **[ERROR | static | mypy arg-type]** `app.py:339` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
4. **[ERROR | static | mypy index]** `app.py:396` — Value of type "dict[str, Any] | None" is not indexable
5. **[ERROR | static | mypy index]** `app.py:410` — Value of type "dict[str, Any] | None" is not indexable
6. **[ERROR | static | mypy index]** `app.py:460` — Value of type "dict[str, Any] | None" is not indexable
7. **[ERROR | static | mypy index]** `app.py:474` — Value of type "dict[str, Any] | None" is not indexable
8. **[ERROR | static | mypy index]** `app.py:501` — Value of type "dict[str, Any] | None" is not indexable
9. **[ERROR | static | mypy index]** `app.py:521` — Value of type "dict[str, Any] | None" is not indexable
10. **[ERROR | static | mypy index]** `app.py:545` — Value of type "dict[str, Any] | None" is not indexable
11. **[ERROR | static | mypy index]** `app.py:586` — Value of type "dict[str, Any] | None" is not indexable
12. **[ERROR | static | mypy index]** `app.py:605` — Value of type "dict[str, Any] | None" is not indexable
13. **[ERROR | static | mypy index]** `app.py:637` — Value of type "dict[str, Any] | None" is not indexable
14. **[ERROR | static | mypy index]** `app.py:662` — Value of type "dict[str, Any] | None" is not indexable
15. **[ERROR | static | mypy index]** `app.py:688` — Value of type "dict[str, Any] | None" is not indexable
16. **[ERROR | static | mypy index]** `app.py:709` — Value of type "dict[str, Any] | None" is not indexable
17. **[ERROR | static | mypy arg-type]** `app.py:734` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
18. **[ERROR | static | mypy index]** `app.py:749` — Value of type "dict[str, Any] | None" is not indexable
19. **[ERROR | static | mypy arg-type]** `app.py:757` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
20. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:23` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
21. **[ERROR | static | ruff F401]** `repos/courses_repo.py:6` — `.users_repo.get_user_by_id` imported but unused
22. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:22` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
23. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:23` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
24. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:64` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
25. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:49` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
26. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:32` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
27. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:81` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
28. **[ERROR | static | mypy arg-type]** `repos/uploads_repo.py:38` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
