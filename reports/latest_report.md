# Verification Report - Iteration 07

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s44_20261202_124433_505d2d` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.4637`
- **Functional Tests**: `2/5` passed (`3` failed)
- **Coverage**: `71.7%`
- **Total Findings**: `30`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.23s): Syntax & import check passed (14 files checked).
- **STATIC** [FAIL] (3.43s): Static analysis failed: 26 error(s), 0 warning(s) across Ruff & mypy (14 warning(s) ignored).
- **TESTS** [FAIL] (8.34s): Tests failed: 2/5 passed, 3 failed, coverage=71.7%.
- **SECURITY** [FAIL] (1.26s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 06
- **Has Regressions**: `True` | **Progress Delta**: `+0.0001`
- **Coverage Delta**: `-0.53%`
- **Newly Introduced Findings (17)**:
  - [bandit/B201] app.py:832 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/arg-type] app.py:338 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] app.py:760 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] app.py:791 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/index] app.py:395 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:409 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:459 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:473 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:512 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:532 - Value of type "dict[str, Any] | None" is not indexable
- **Resolved Findings**: `18`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [FAILED] (1.07s)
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
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [FAILED] (1.06s)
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
1. **[HIGH | security | bandit B201]** `app.py:832` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | mypy arg-type]** `app.py:338` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
3. **[ERROR | static | mypy index]** `app.py:395` — Value of type "dict[str, Any] | None" is not indexable
4. **[ERROR | static | mypy index]** `app.py:409` — Value of type "dict[str, Any] | None" is not indexable
5. **[ERROR | static | mypy index]** `app.py:459` — Value of type "dict[str, Any] | None" is not indexable
6. **[ERROR | static | mypy index]** `app.py:473` — Value of type "dict[str, Any] | None" is not indexable
7. **[ERROR | static | mypy index]** `app.py:512` — Value of type "dict[str, Any] | None" is not indexable
8. **[ERROR | static | mypy index]** `app.py:532` — Value of type "dict[str, Any] | None" is not indexable
9. **[ERROR | static | mypy index]** `app.py:556` — Value of type "dict[str, Any] | None" is not indexable
10. **[ERROR | static | mypy index]** `app.py:603` — Value of type "dict[str, Any] | None" is not indexable
11. **[ERROR | static | mypy index]** `app.py:622` — Value of type "dict[str, Any] | None" is not indexable
12. **[ERROR | static | mypy index]** `app.py:663` — Value of type "dict[str, Any] | None" is not indexable
13. **[ERROR | static | mypy index]** `app.py:688` — Value of type "dict[str, Any] | None" is not indexable
14. **[ERROR | static | mypy index]** `app.py:714` — Value of type "dict[str, Any] | None" is not indexable
15. **[ERROR | static | mypy index]** `app.py:735` — Value of type "dict[str, Any] | None" is not indexable
16. **[ERROR | static | mypy arg-type]** `app.py:760` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
17. **[ERROR | static | mypy index]** `app.py:783` — Value of type "dict[str, Any] | None" is not indexable
18. **[ERROR | static | mypy arg-type]** `app.py:791` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
19. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:23` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
20. **[ERROR | static | ruff F401]** `repos/courses_repo.py:6` — `.users_repo.get_user_by_id` imported but unused
21. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:22` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
22. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:23` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
23. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:64` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
24. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:49` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
25. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:32` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
26. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:81` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
27. **[ERROR | static | mypy arg-type]** `repos/uploads_repo.py:38` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
