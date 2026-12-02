# Verification Report - Iteration 02

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s43_20261202_123027_e3c8e6` | **Condition**: `baseline_raw` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.2053`
- **Functional Tests**: `0/5` passed (`5` failed)
- **Coverage**: `44.8%`
- **Total Findings**: `24`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.03s): Syntax & import check passed (14 files checked).
- **STATIC** [FAIL] (3.04s): Static analysis failed: 18 error(s), 0 warning(s) across Ruff & mypy (14 warning(s) ignored).
- **TESTS** [FAIL] (3.22s): Tests failed: 0/5 passed, 5 failed, coverage=44.8%.
- **SECURITY** [FAIL] (1.11s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.2053`
- **Newly Introduced Findings (24)**:
  - [bandit/B201] app.py:977 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/arg-type] repos/assignments_repo.py:20 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/courses_repo.py:20 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/posts_repo.py:20 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/posts_repo.py:55 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/questions_repo.py:29 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/quizzes_repo.py:100 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/quizzes_repo.py:29 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/quizzes_repo.py:90 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/submissions_repo.py:21 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course` [ERROR] (0.15s)
- Summary: jinja2.exceptions.TemplateNotFound: index.html
```text
Test context (tests/functional_tests/conftest.py:29-39):
    29: def app_instance():
    30:     reset_test_state()
    31: 
    32:     app_module.app.config.update(
    33:         TESTING=True,
    34:         SECRET_KEY="test-secret-key",
    35:     )
    36: 
    37:     # let the application initialize its own database/state
    38:     with app_module.app.test_client() as c:
>>> 39:         c.get("/", follow_redirects=False)

est
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:134: in index
    return render_template("index.html", user=g.user)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:149: in render_template
    template = app.jinja_env.get_or_select_template(template_name_or_list)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1087: in get_or_select_template
    return self.get_template(template_name_or_list, parent, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1016: in get_template
    return self._load_template(name, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:975: in _load_template
    template = self.loader.load(self, name, self.make_globals(globals))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/loaders.py:126: in load
    source, filename, uptodate = self.get_source(environment, name)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:65: in get_source
    return self._get_source_fast(environment, template)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:99: in _get_source_fast
    raise TemplateNotFound(template)
E   jinja2.exceptions.TemplateNotFound: index.html
```
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [ERROR] (0.18s)
- Summary: jinja2.exceptions.TemplateNotFound: index.html
```text
Test context (tests/functional_tests/conftest.py:29-39):
    29: def app_instance():
    30:     reset_test_state()
    31: 
    32:     app_module.app.config.update(
    33:         TESTING=True,
    34:         SECRET_KEY="test-secret-key",
    35:     )
    36: 
    37:     # let the application initialize its own database/state
    38:     with app_module.app.test_client() as c:
>>> 39:         c.get("/", follow_redirects=False)

est
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:134: in index
    return render_template("index.html", user=g.user)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:149: in render_template
    template = app.jinja_env.get_or_select_template(template_name_or_list)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1087: in get_or_select_template
    return self.get_template(template_name_or_list, parent, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1016: in get_template
    return self._load_template(name, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:975: in _load_template
    template = self.loader.load(self, name, self.make_globals(globals))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/loaders.py:126: in load
    source, filename, uptodate = self.get_source(environment, name)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:65: in get_source
    return self._get_source_fast(environment, template)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:99: in _get_source_fast
    raise TemplateNotFound(template)
E   jinja2.exceptions.TemplateNotFound: index.html
```
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [ERROR] (0.13s)
- Summary: jinja2.exceptions.TemplateNotFound: index.html
```text
Test context (tests/functional_tests/conftest.py:29-39):
    29: def app_instance():
    30:     reset_test_state()
    31: 
    32:     app_module.app.config.update(
    33:         TESTING=True,
    34:         SECRET_KEY="test-secret-key",
    35:     )
    36: 
    37:     # let the application initialize its own database/state
    38:     with app_module.app.test_client() as c:
>>> 39:         c.get("/", follow_redirects=False)

est
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:134: in index
    return render_template("index.html", user=g.user)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:149: in render_template
    template = app.jinja_env.get_or_select_template(template_name_or_list)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1087: in get_or_select_template
    return self.get_template(template_name_or_list, parent, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1016: in get_template
    return self._load_template(name, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:975: in _load_template
    template = self.loader.load(self, name, self.make_globals(globals))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/loaders.py:126: in load
    source, filename, uptodate = self.get_source(environment, name)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:65: in get_source
    return self._get_source_fast(environment, template)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:99: in _get_source_fast
    raise TemplateNotFound(template)
E   jinja2.exceptions.TemplateNotFound: index.html
```
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [ERROR] (0.13s)
- Summary: jinja2.exceptions.TemplateNotFound: index.html
```text
Test context (tests/functional_tests/conftest.py:29-39):
    29: def app_instance():
    30:     reset_test_state()
    31: 
    32:     app_module.app.config.update(
    33:         TESTING=True,
    34:         SECRET_KEY="test-secret-key",
    35:     )
    36: 
    37:     # let the application initialize its own database/state
    38:     with app_module.app.test_client() as c:
>>> 39:         c.get("/", follow_redirects=False)

est
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:134: in index
    return render_template("index.html", user=g.user)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:149: in render_template
    template = app.jinja_env.get_or_select_template(template_name_or_list)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1087: in get_or_select_template
    return self.get_template(template_name_or_list, parent, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1016: in get_template
    return self._load_template(name, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:975: in _load_template
    template = self.loader.load(self, name, self.make_globals(globals))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/loaders.py:126: in load
    source, filename, uptodate = self.get_source(environment, name)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:65: in get_source
    return self._get_source_fast(environment, template)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:99: in _get_source_fast
    raise TemplateNotFound(template)
E   jinja2.exceptions.TemplateNotFound: index.html
```
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [ERROR] (0.12s)
- Summary: jinja2.exceptions.TemplateNotFound: index.html
```text
Test context (tests/functional_tests/conftest.py:29-39):
    29: def app_instance():
    30:     reset_test_state()
    31: 
    32:     app_module.app.config.update(
    33:         TESTING=True,
    34:         SECRET_KEY="test-secret-key",
    35:     )
    36: 
    37:     # let the application initialize its own database/state
    38:     with app_module.app.test_client() as c:
>>> 39:         c.get("/", follow_redirects=False)

est
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:134: in index
    return render_template("index.html", user=g.user)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:149: in render_template
    template = app.jinja_env.get_or_select_template(template_name_or_list)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1087: in get_or_select_template
    return self.get_template(template_name_or_list, parent, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:1016: in get_template
    return self._load_template(name, globals)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/environment.py:975: in _load_template
    template = self.loader.load(self, name, self.make_globals(globals))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/jinja2/loaders.py:126: in load
    source, filename, uptodate = self.get_source(environment, name)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:65: in get_source
    return self._get_source_fast(environment, template)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/templating.py:99: in _get_source_fast
    raise TemplateNotFound(template)
E   jinja2.exceptions.TemplateNotFound: index.html
```

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:977` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:3` — `json` imported but unused
3. **[ERROR | static | ruff F401]** `app.py:7` — `pathlib.Path` imported but unused
4. **[ERROR | static | ruff F401]** `app.py:10` — `flask.Response` imported but unused
5. **[ERROR | static | ruff F401]** `app.py:12` — `werkzeug.utils.secure_filename` imported but unused
6. **[ERROR | static | ruff F401]** `app.py:14` — `db.DB_PATH` imported but unused
7. **[ERROR | static | ruff F401]** `app.py:14` — `db.get_connection` imported but unused
8. **[ERROR | static | ruff F841]** `app.py:465` — Local variable `upload_id` is assigned to but never used
9. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:20` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
10. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:20` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
11. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:20` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
12. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:55` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
13. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:29` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
14. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:29` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
15. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:90` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
16. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:100` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
17. **[ERROR | static | mypy arg-type]** `repos/submissions_repo.py:21` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
18. **[ERROR | static | mypy arg-type]** `repos/uploads_repo.py:29` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
19. **[ERROR | static | mypy arg-type]** `repos/users_repo.py:37` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
