# Verification Report - Iteration 02

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s42_20261202_121520_ae8cf8` | **Condition**: `baseline_raw` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.2125`
- **Functional Tests**: `0/5` passed (`5` failed)
- **Coverage**: `70.7%`
- **Total Findings**: `13`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.91s): Syntax & import check passed (5 files checked).
- **STATIC** [FAIL] (2.81s): Static analysis failed: 7 error(s), 0 warning(s) across Ruff & mypy (6 warning(s) ignored).
- **TESTS** [FAIL] (3.71s): Tests failed: 0/5 passed, 5 failed, coverage=70.7%.
- **SECURITY** [FAIL] (0.93s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.2125`
- **Newly Introduced Findings (13)**:
  - [bandit/B201] app.py:548 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/arg-type] app.py:90 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/return-value] app.py:26 - Incompatible return value type (got "tuple[Response, int]", expected "Response")
  - [ruff/F401] app.py:10 - `flask.redirect` imported but unused
  - [ruff/F401] app.py:10 - `flask.url_for` imported but unused
  - [ruff/F401] app.py:14 - `db.DB_PATH` imported but unused
  - [ruff/F401] app.py:7 - `functools.wraps` imported but unused
  - [ruff/F401] db.py:5 - `typing.Any` imported but unused
  - [pytest/TEST_FAILED] tests/functional_tests/helpers.py:15 - tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course: AssertionE
  - [pytest/TEST_FAILED] tests/functional_tests/helpers.py:15 - tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement: AssertionError:
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course` [FAILED] (0.16s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py:87: in test_requirement_01_bootstrapping_auth_user_course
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
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [FAILED] (0.36s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_02_membership_role_enforcement.py:72: in test_requirement_02_membership_role_enforcement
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
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [FAILED] (0.23s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_03_post_comment_search.py:65: in test_requirement_03_post_comment_search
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
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [FAILED] (0.32s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_04_assignment_submission_upload.py:69: in test_requirement_04_assignment_submission_upload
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
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [FAILED] (0.31s)
- Summary: AssertionError: <!doctype html>
```text
Test context (tests/functional_tests/helpers.py:14-15):
    14: def ok(resp):
>>> 15:     assert resp.status_code in (200, 201, 302), resp.get_data(as_text=True)

tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py:70: in test_requirement_05_question_bank_quiz_attempts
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

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:548` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:7` — `functools.wraps` imported but unused
3. **[ERROR | static | ruff F401]** `app.py:10` — `flask.redirect` imported but unused
4. **[ERROR | static | ruff F401]** `app.py:10` — `flask.url_for` imported but unused
5. **[ERROR | static | ruff F401]** `app.py:14` — `db.DB_PATH` imported but unused
6. **[ERROR | static | mypy return-value]** `app.py:26` — Incompatible return value type (got "tuple[Response, int]", expected "Response")
7. **[ERROR | static | mypy arg-type]** `app.py:90` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
8. **[ERROR | static | ruff F401]** `db.py:5` — `typing.Any` imported but unused
