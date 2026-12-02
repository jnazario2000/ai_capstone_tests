# Verification Report - Iteration 02

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s44_20261202_123807_20c1de` | **Condition**: `structured_report` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.1795`
- **Functional Tests**: `0/5` passed (`5` failed)
- **Coverage**: `54.0%`
- **Total Findings**: `29`

## 1. Verification Stages
- **SYNTAX** [PASS] (0.99s): Syntax & import check passed (16 files checked).
- **STATIC** [FAIL] (3.05s): Static analysis failed: 21 error(s), 0 warning(s) across Ruff & mypy (21 warning(s) ignored).
- **TESTS** [FAIL] (2.90s): Tests failed: 0/5 passed, 5 failed, coverage=54.0%.
- **SECURITY** [FAIL] (1.13s): Security checks failed: 3 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.1795`
- **Newly Introduced Findings (29)**:
  - [bandit/B105] app.py:91 - [hardcoded_password_string] Possible hardcoded password: 'educollab-dev-secret' (confidence=MEDIUM)
  - [bandit/B201] app.py:1144 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [bandit/B110] repos/uploads_repo.py:43 - [try_except_pass] Try, Except, Pass detected. (confidence=HIGH)
  - [mypy/index] app.py:382 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:420 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:474 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:519 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:563 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:601 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:653 - Value of type "dict[str, Any] | None" is not indexable
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course` [ERROR] (0.08s)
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

request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:225: in index
    return render_template("index.html", user=None)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [ERROR] (0.07s)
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

request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:225: in index
    return render_template("index.html", user=None)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [ERROR] (0.06s)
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

request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:225: in index
    return render_template("index.html", user=None)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [ERROR] (0.06s)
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

request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:225: in index
    return render_template("index.html", user=None)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [ERROR] (0.06s)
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

request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:225: in index
    return render_template("index.html", user=None)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `16` files, `0` classes, `225` functions, `5` tests (`15` import edges, `434` call edges, `40` test-coverage edges).
### Suspect #1: `app.py` (`file` @ `app.py:1-1144`) — score=40.557, hop=0
- Evidence: Static finding (ruff F401)
- Evidence: Security finding (bandit B105)
- Evidence: Security finding (bandit B201)
- Structural neighbors: `--defines--> app.py:admin_users_html`, `--defines--> app.py:api_assignment_submissions`, `--defines--> app.py:api_assignments_create`, `--defines--> app.py:api_assignments_delete`
### Suspect #2: `current_user` (`function` @ `app.py:103-107`) — score=38.73, hop=0
- Evidence: 1-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/users_repo.py:get_user_by_id`, `<--calls-- app.py:admin_users_html`, `<--calls-- app.py:api_login_required`, `<--calls-- app.py:api_me`
### Suspect #3: `index` (`function` @ `app.py:222-225`) — score=33.579, hop=0
- Evidence: In traceback of failing test tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course (app.py:225)
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> app.py:current_user`, `<--defines-- app.py:app.py`
### Suspect #4: `seed_admin` (`function` @ `repos/schema.py:147-155`) — score=19.227, hop=0
- Evidence: 1-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:execute`, `--calls--> repos/_db.py:fetchone`, `--calls--> repos/_db.py:get_conn`, `--calls--> repos/schema.py:now_iso`
### Suspect #5: `init_db` (`function` @ `repos/schema.py:13-144`) — score=16.587, hop=0
- Evidence: 1-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:get_conn`, `<--calls-- app.py:bootstrap`, `<--defines-- repos/schema.py:repos/schema.py`
### Suspect #6: `ensure_data_dirs` (`function` @ `db.py:12-14`) — score=16.087, hop=0
- Evidence: 1-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `<--calls-- app.py:bootstrap`, `<--calls-- repos/_db.py:get_conn`, `<--defines-- db.py:db.py`
### Suspect #7: `bootstrap` (`function` @ `app.py:164-170`) — score=16.083, hop=0
- Evidence: 1-hop neighbor of current_user via called_or_imported_by:calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> app.py:current_user`, `--calls--> db.py:ensure_data_dirs`, `--calls--> repos/schema.py:init_db`, `--calls--> repos/schema.py:seed_admin`
### Suspect #8: `execute` (`function` @ `repos/_db.py:27-31`) — score=15.812, hop=0
- Evidence: Static finding (mypy arg-type)
- Evidence: 2-hop neighbor of bootstrap via calls
- Evidence: 2-hop neighbor of ensure_data_dirs via called_or_imported_by:calls
- Related failing tests (5): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:get_conn`, `<--calls-- repos/_db.py:fetchall`, `<--calls-- repos/_db.py:fetchone`, `<--calls-- repos/assignments_repo.py:create_assignment`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:1144` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[LOW | security | bandit B105]** `app.py:91` — [hardcoded_password_string] Possible hardcoded password: 'educollab-dev-secret' (confidence=MEDIUM)
3. **[LOW | security | bandit B110]** `repos/uploads_repo.py:43` — [try_except_pass] Try, Except, Pass detected. (confidence=HIGH)
4. **[ERROR | static | ruff F401]** `app.py:4` — `os` imported but unused
5. **[ERROR | static | ruff F401]** `app.py:7` — `pathlib.Path` imported but unused
6. **[ERROR | static | ruff F401]** `app.py:12` — `db.DB_PATH` imported but unused
7. **[ERROR | static | ruff F401]** `app.py:13` — `repos.auth_repo.get_user_by_username` imported but unused
8. **[ERROR | static | ruff F401]** `app.py:32` — `repos.comments_repo.get_comment` imported but unused
9. **[ERROR | static | ruff F401]** `app.py:67` — `repos.quiz_repo.get_quiz_attempt` imported but unused
10. **[ERROR | static | ruff F401]** `app.py:77` — `repos.submissions_repo.get_submission` imported but unused
11. **[ERROR | static | mypy index]** `app.py:382` — Value of type "dict[str, Any] | None" is not indexable
12. **[ERROR | static | mypy index]** `app.py:420` — Value of type "dict[str, Any] | None" is not indexable
13. **[ERROR | static | mypy index]** `app.py:474` — Value of type "dict[str, Any] | None" is not indexable
14. **[ERROR | static | mypy index]** `app.py:519` — Value of type "dict[str, Any] | None" is not indexable
15. **[ERROR | static | ruff F841]** `app.py:563` — Local variable `upload` is assigned to but never used
16. **[ERROR | static | mypy index]** `app.py:563` — Value of type "dict[str, Any] | None" is not indexable
17. **[ERROR | static | mypy index]** `app.py:601` — Value of type "dict[str, Any] | None" is not indexable
18. **[ERROR | static | mypy index]** `app.py:653` — Value of type "dict[str, Any] | None" is not indexable
19. **[ERROR | static | ruff F841]** `app.py:709` — Local variable `attempt` is assigned to but never used
20. **[ERROR | static | mypy index]** `app.py:709` — Value of type "dict[str, Any] | None" is not indexable
21. **[ERROR | static | ruff F401]** `repos/schema.py:3` — `sqlite3` imported but unused
22. **[ERROR | static | ruff F401]** `repos/_db.py:4` — `pathlib.Path` imported but unused
23. **[ERROR | static | mypy arg-type]** `repos/_db.py:31` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
24. **[ERROR | static | ruff F401]** `repos/auth_repo.py:13` — `.users_repo.get_user_by_id` imported but unused
