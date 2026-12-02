# Verification Report - Iteration 06

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s42_20261202_121520_ae8cf8` | **Condition**: `baseline_raw` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.4800`
- **Functional Tests**: `2/5` passed (`3` failed)
- **Coverage**: `89.2%`
- **Total Findings**: `8`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.03s): Syntax & import check passed (5 files checked).
- **STATIC** [FAIL] (3.05s): Static analysis failed: 4 error(s), 0 warning(s) across Ruff & mypy (5 warning(s) ignored).
- **TESTS** [FAIL] (4.10s): Tests failed: 2/5 passed, 3 failed, coverage=89.2%.
- **SECURITY** [FAIL] (1.05s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 05
- **Has Regressions**: `True` | **Progress Delta**: `+0.2550`
- **Coverage Delta**: `+20.27%`
- **Fixes (Newly Passing Tests)**:
  - `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course`
  - `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts`
- **Newly Introduced Findings (3)**:
  - [bandit/B201] app.py:610 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [ruff/F841] app.py:230 - Local variable `user` is assigned to but never used
  - [pytest/TEST_FAILED] tests/functional_tests/test_requirement_02_membership_role_enforcement.py:78 - tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membe
- **Resolved Findings**: `4`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [FAILED] (0.38s)
- Summary: TypeError: 'NoneType' object is not subscriptable
```text
Test context (tests/functional_tests/test_requirement_02_membership_role_enforcement.py:68-78):
    68:         r = client.put(
    69:             f"/api/courses/{course_id}/members/{student_membership_id}",
    70:             json={"role_in_course": "assistant"},
    71:         )
    72:         ok(r)
    73: 
    74:         row = conn.execute(
    75:             "SELECT role_in_course FROM memberships WHERE membership_id=?",
    76:             (student_membership_id,),
    77:         ).fetchone()
>>> 78:         assert row["role_in_course"] == "assistant"

tests/functional_tests/test_requirement_02_membership_role_enforcement.py:78: in test_requirement_02_membership_role_enforcement
    assert row["role_in_course"] == "assistant"
           ^^^^^^^^^^^^^^^^^^^^^
E   TypeError: 'NoneType' object is not subscriptable
```
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [FAILED] (0.26s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_03_post_comment_search.py:112: in test_requirement_03_post_comment_search
    ok(r)
tests/functional_tests/helpers.py:15: in ok
    assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: <!doctype html>
E   <html lang=en>
E   <title>405 Method Not Allowed</title>
E   <h1>Method Not Allowed</h1>
E   <p>The method is not allowed for the requested URL.</p>
```
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [FAILED] (0.40s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_04_assignment_submission_upload.py:115: in test_requirement_04_assignment_submission_upload
    ok(r)
tests/functional_tests/helpers.py:15: in ok
    assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: <!doctype html>
E   <html lang=en>
E   <title>404 Not Found</title>
E   <h1>Not Found</h1>
E   <p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:610` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | mypy return-value]** `app.py:64` — Incompatible return value type (got "tuple[Response, int]", expected "dict[str, Any] | Response")
3. **[ERROR | static | mypy arg-type]** `app.py:89` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
4. **[ERROR | static | ruff F841]** `app.py:230` — Local variable `user` is assigned to but never used
5. **[ERROR | static | ruff F401]** `db.py:5` — `typing.Any` imported but unused
