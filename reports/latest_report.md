# Verification Report - Iteration 05

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s44_20261202_124433_505d2d` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.2036`
- **Functional Tests**: `0/5` passed (`5` failed)
- **Coverage**: `52.6%`
- **Total Findings**: `33`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.14s): Syntax & import check passed (14 files checked).
- **STATIC** [FAIL] (3.29s): Static analysis failed: 27 error(s), 0 warning(s) across Ruff & mypy (14 warning(s) ignored).
- **TESTS** [FAIL] (3.47s): Tests failed: 0/5 passed, 5 failed, coverage=52.6%.
- **SECURITY** [FAIL] (1.19s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 04
- **Has Regressions**: `True` | **Progress Delta**: `+0.0006`
- **Coverage Delta**: `+2.30%`
- **Newly Introduced Findings (23)**:
  - [bandit/B201] app.py:790 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/arg-type] app.py:339 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] app.py:734 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] app.py:757 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/index] app.py:396 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:410 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:460 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:474 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:501 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:521 - Value of type "dict[str, Any] | None" is not indexable
- **Resolved Findings**: `28`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course` [FAILED] (0.14s)
- Summary: TypeError: cannot convert dictionary update sequence element #0 to a sequence
```text
Test context (tests/functional_tests/helpers.py:22-23):
    22: def register(client, username, password, display_name):
>>> 23:     return client.post(

1/site-packages/werkzeug/test.py:1171: in post
    return self.open(*args, **kw)
           ^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/testing.py:235: in open
    response = super().open(
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1120: in open
    response_parts = self.run_wsgi_app(request.environ, buffered=buffered)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:992: in run_wsgi_app
    rv = run_wsgi_app(self.application, environ, buffered=buffered)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1268: in run_wsgi_app
    app_rv = app(environ, start_response)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1498: in __call__
    return self.wsgi_app(environ, start_response)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1476: in wsgi_app
    response = self.handle_exception(e)
               ^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1473: in wsgi_app
    response = self.full_dispatch_request()
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:772: in handle_user_exception
    return self.ensure_sync(handler)(e)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:116: in handle_exception
    raise exc
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:149: in api_register
    user = auth_repo.create_user(
repos/auth_repo.py:47: in create_user
    return dict(user) if user else {}
           ^^^^^^^^^^
E   TypeError: cannot convert dictionary update sequence element #0 to a sequence
```
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [FAILED] (0.07s)
- Summary: TypeError: tuple indices must be integers or slices, not str
```text
Test context (tests/functional_tests/helpers.py:33-34):
    33: def login(client, username, password):
>>> 34:     return client.post(

response = super().open(
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1120: in open
    response_parts = self.run_wsgi_app(request.environ, buffered=buffered)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:992: in run_wsgi_app
    rv = run_wsgi_app(self.application, environ, buffered=buffered)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1268: in run_wsgi_app
    app_rv = app(environ, start_response)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1498: in __call__
    return self.wsgi_app(environ, start_response)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1476: in wsgi_app
    response = self.handle_exception(e)
               ^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1473: in wsgi_app
    response = self.full_dispatch_request()
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:772: in handle_user_exception
    return self.ensure_sync(handler)(e)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:116: in handle_exception
    raise exc
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:182: in api_login
    user = auth_repo.verify_login(str(data.get("username", "")), str(data.get("password", "")))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
repos/auth_repo.py:55: in verify_login
    if not check_password_hash(str(user["password_hash"]), password):
                                   ^^^^^^^^^^^^^^^^^^^^^
E   TypeError: tuple indices must be integers or slices, not str
```
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [FAILED] (0.07s)
- Summary: TypeError: tuple indices must be integers or slices, not str
```text
Test context (tests/functional_tests/helpers.py:33-34):
    33: def login(client, username, password):
>>> 34:     return client.post(

response = super().open(
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1120: in open
    response_parts = self.run_wsgi_app(request.environ, buffered=buffered)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:992: in run_wsgi_app
    rv = run_wsgi_app(self.application, environ, buffered=buffered)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1268: in run_wsgi_app
    app_rv = app(environ, start_response)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1498: in __call__
    return self.wsgi_app(environ, start_response)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1476: in wsgi_app
    response = self.handle_exception(e)
               ^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1473: in wsgi_app
    response = self.full_dispatch_request()
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:772: in handle_user_exception
    return self.ensure_sync(handler)(e)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:116: in handle_exception
    raise exc
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:182: in api_login
    user = auth_repo.verify_login(str(data.get("username", "")), str(data.get("password", "")))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
repos/auth_repo.py:55: in verify_login
    if not check_password_hash(str(user["password_hash"]), password):
                                   ^^^^^^^^^^^^^^^^^^^^^
E   TypeError: tuple indices must be integers or slices, not str
```
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [FAILED] (0.07s)
- Summary: TypeError: tuple indices must be integers or slices, not str
```text
Test context (tests/functional_tests/helpers.py:33-34):
    33: def login(client, username, password):
>>> 34:     return client.post(

response = super().open(
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1120: in open
    response_parts = self.run_wsgi_app(request.environ, buffered=buffered)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:992: in run_wsgi_app
    rv = run_wsgi_app(self.application, environ, buffered=buffered)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1268: in run_wsgi_app
    app_rv = app(environ, start_response)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1498: in __call__
    return self.wsgi_app(environ, start_response)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1476: in wsgi_app
    response = self.handle_exception(e)
               ^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1473: in wsgi_app
    response = self.full_dispatch_request()
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:772: in handle_user_exception
    return self.ensure_sync(handler)(e)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:116: in handle_exception
    raise exc
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:182: in api_login
    user = auth_repo.verify_login(str(data.get("username", "")), str(data.get("password", "")))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
repos/auth_repo.py:55: in verify_login
    if not check_password_hash(str(user["password_hash"]), password):
                                   ^^^^^^^^^^^^^^^^^^^^^
E   TypeError: tuple indices must be integers or slices, not str
```
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [FAILED] (0.07s)
- Summary: TypeError: tuple indices must be integers or slices, not str
```text
Test context (tests/functional_tests/helpers.py:33-34):
    33: def login(client, username, password):
>>> 34:     return client.post(

response = super().open(
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1120: in open
    response_parts = self.run_wsgi_app(request.environ, buffered=buffered)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:992: in run_wsgi_app
    rv = run_wsgi_app(self.application, environ, buffered=buffered)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/werkzeug/test.py:1268: in run_wsgi_app
    app_rv = app(environ, start_response)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1498: in __call__
    return self.wsgi_app(environ, start_response)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1476: in wsgi_app
    response = self.handle_exception(e)
               ^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:1473: in wsgi_app
    response = self.full_dispatch_request()
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:772: in handle_user_exception
    return self.ensure_sync(handler)(e)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:116: in handle_exception
    raise exc
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:182: in api_login
    user = auth_repo.verify_login(str(data.get("username", "")), str(data.get("password", "")))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
repos/auth_repo.py:55: in verify_login
    if not check_password_hash(str(user["password_hash"]), password):
                                   ^^^^^^^^^^^^^^^^^^^^^
E   TypeError: tuple indices must be integers or slices, not str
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
