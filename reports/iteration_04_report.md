# Verification Report - Iteration 04

- **Task**: `task_01`
- **Run ID**: `gui_task_01_baseline_raw_s44_20261202_124433_505d2d` | **Condition**: `baseline_raw` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.2030`
- **Functional Tests**: `0/5` passed (`5` failed)
- **Coverage**: `50.3%`
- **Total Findings**: `38`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.09s): Syntax & import check passed (14 files checked).
- **STATIC** [FAIL] (3.18s): Static analysis failed: 32 error(s), 0 warning(s) across Ruff & mypy (14 warning(s) ignored).
- **TESTS** [FAIL] (3.13s): Tests failed: 0/5 passed, 5 failed, coverage=50.3%.
- **SECURITY** [FAIL] (1.18s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 03
- **Has Regressions**: `True` | **Progress Delta**: `+0.2030`
- **Newly Introduced Findings (38)**:
  - [bandit/B201] app.py:754 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/arg-type] app.py:337 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] app.py:698 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] app.py:721 - Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/index] app.py:394 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:408 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:458 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:472 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:499 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:519 - Value of type "dict[str, Any] | None" is not indexable
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course` [ERROR] (0.14s)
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

al/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:127: in index
    return render_template("index.html", user=current_user(), courses=courses_repo.list_courses())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [ERROR] (0.12s)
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

al/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:127: in index
    return render_template("index.html", user=current_user(), courses=courses_repo.list_courses())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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

al/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:127: in index
    return render_template("index.html", user=current_user(), courses=courses_repo.list_courses())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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

al/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:127: in index
    return render_template("index.html", user=current_user(), courses=courses_repo.list_courses())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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

al/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:127: in index
    return render_template("index.html", user=current_user(), courses=courses_repo.list_courses())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
1. **[HIGH | security | bandit B201]** `app.py:754` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:3` — `json` imported but unused
3. **[ERROR | static | ruff F401]** `app.py:7` — `pathlib.Path` imported but unused
4. **[ERROR | static | ruff F401]** `app.py:12` — `werkzeug.security.check_password_hash` imported but unused
5. **[ERROR | static | ruff F401]** `app.py:12` — `werkzeug.security.generate_password_hash` imported but unused
6. **[ERROR | static | ruff F401]** `app.py:13` — `werkzeug.utils.secure_filename` imported but unused
7. **[ERROR | static | mypy arg-type]** `app.py:337` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
8. **[ERROR | static | ruff F841]** `app.py:344` — Local variable `membership_id` is assigned to but never used
9. **[ERROR | static | mypy index]** `app.py:394` — Value of type "dict[str, Any] | None" is not indexable
10. **[ERROR | static | mypy index]** `app.py:408` — Value of type "dict[str, Any] | None" is not indexable
11. **[ERROR | static | mypy index]** `app.py:458` — Value of type "dict[str, Any] | None" is not indexable
12. **[ERROR | static | mypy index]** `app.py:472` — Value of type "dict[str, Any] | None" is not indexable
13. **[ERROR | static | mypy index]** `app.py:499` — Value of type "dict[str, Any] | None" is not indexable
14. **[ERROR | static | mypy index]** `app.py:519` — Value of type "dict[str, Any] | None" is not indexable
15. **[ERROR | static | mypy index]** `app.py:541` — Value of type "dict[str, Any] | None" is not indexable
16. **[ERROR | static | mypy index]** `app.py:576` — Value of type "dict[str, Any] | None" is not indexable
17. **[ERROR | static | mypy index]** `app.py:592` — Value of type "dict[str, Any] | None" is not indexable
18. **[ERROR | static | mypy index]** `app.py:624` — Value of type "dict[str, Any] | None" is not indexable
19. **[ERROR | static | mypy index]** `app.py:645` — Value of type "dict[str, Any] | None" is not indexable
20. **[ERROR | static | mypy index]** `app.py:664` — Value of type "dict[str, Any] | None" is not indexable
21. **[ERROR | static | mypy index]** `app.py:678` — Value of type "dict[str, Any] | None" is not indexable
22. **[ERROR | static | mypy arg-type]** `app.py:698` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
23. **[ERROR | static | mypy index]** `app.py:713` — Value of type "dict[str, Any] | None" is not indexable
24. **[ERROR | static | mypy arg-type]** `app.py:721` — Argument 1 to "int" has incompatible type "Any | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
25. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:23` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
26. **[ERROR | static | ruff F401]** `repos/courses_repo.py:6` — `.users_repo.get_user_by_id` imported but unused
27. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:22` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
28. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:23` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
29. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:64` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
30. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:49` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
... and 3 additional lower-priority finding(s).
