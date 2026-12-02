# Verification Report - Iteration 02

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s42_20261202_115916_523b93` | **Condition**: `structured_report` | **Seed**: `42`
- **Overall Status**: FAIL
- **Progress Score**: `0.2042`
- **Functional Tests**: `0/5` passed (`5` failed)
- **Coverage**: `30.4%`
- **Total Findings**: `29`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.21s): Syntax & import check passed (15 files checked).
- **STATIC** [FAIL] (3.12s): Static analysis failed: 23 error(s), 0 warning(s) across Ruff & mypy (4 warning(s) ignored).
- **TESTS** [FAIL] (3.30s): Tests failed: 0/5 passed, 5 failed, coverage=30.4%.
- **SECURITY** [FAIL] (1.25s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.2042`
- **Newly Introduced Findings (29)**:
  - [bandit/B201] app.py:1296 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/arg-type] app.py:628 - Argument 1 to "int" has incompatible type "str | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/return-value] app.py:134 - Incompatible return value type (got "tuple[Response, int]", expected "Response")
  - [mypy/return-value] app.py:142 - Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "dict[str, Any] | flask.wrappers.Response")
  - [mypy/arg-type] repos/assignments_repo.py:19 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/auth_repo.py:16 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/comments_repo.py:19 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/arg-type] repos/courses_repo.py:18 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
  - [mypy/index] repos/memberships_repo.py:22 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/arg-type] repos/posts_repo.py:19 - Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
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

882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:268: in index
    return render_template("index.html")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement` [ERROR] (0.13s)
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

882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:268: in index
    return render_template("index.html")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search` [ERROR] (0.12s)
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

882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:268: in index
    return render_template("index.html")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [ERROR] (0.12s)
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

882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:268: in index
    return render_template("index.html")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [ERROR] (0.13s)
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

882: in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:880: in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.11/site-packages/flask/app.py:865: in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app.py:268: in index
    return render_template("index.html")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
- Graph indexed: `15` files, `0` classes, `187` functions, `5` tests (`37` import edges, `434` call edges, `40` test-coverage edges).
### Suspect #1: `index` (`function` @ `app.py:265-268`) — score=34.913, hop=0
- Evidence: In traceback of failing test tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course (app.py:268)
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> app.py:current_user`, `<--defines-- app.py:app.py`
### Suspect #2: `app.py` (`file` @ `app.py:1-1296`) — score=33.217, hop=0
- Evidence: Static finding (ruff F401)
- Evidence: Security finding (bandit B201)
- Evidence: 1-hop neighbor of repos/__init__.py via called_or_imported_by:imports
- Structural neighbors: `--defines--> app.py:add_member_page`, `--defines--> app.py:add_quiz_question_page`, `--defines--> app.py:admin_users_page`, `--defines--> app.py:answer_question_page`
### Suspect #3: `current_user` (`function` @ `app.py:114-118`) — score=27.95, hop=0
- Evidence: 1-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/auth_repo.py:get_user_by_id`, `<--calls-- app.py:api_me`, `<--calls-- app.py:bootstrap`, `<--calls-- app.py:index`
### Suspect #4: `get_connection` (`function` @ `db.py:18-23`) — score=26.376, hop=0
- Evidence: 2-hop neighbor of bootstrap via called_or_imported_by:calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> db.py:ensure_data_dirs`, `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:delete_assignment`, `<--calls-- repos/assignments_repo.py:get_assignment`
### Suspect #5: `now_iso` (`function` @ `repos/schema.py:8-9`) — score=21.508, hop=0
- Evidence: 2-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:update_assignment`, `<--calls-- repos/auth_repo.py:create_user`, `<--calls-- repos/comments_repo.py:create_comment`
### Suspect #6: `bootstrap` (`function` @ `app.py:102-106`) — score=18.985, hop=0
- Evidence: 1-hop neighbor of current_user via called_or_imported_by:calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> app.py:current_user`, `--calls--> db.py:ensure_data_dirs`, `--calls--> repos/schema.py:init_db`, `--calls--> repos/schema.py:seed_admin`
### Suspect #7: `seed_admin` (`function` @ `repos/schema.py:146-156`) — score=13.446, hop=0
- Evidence: 1-hop neighbor of bootstrap via calls
- Related failing tests (5, ochiai=1.00): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> db.py:get_connection`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:bootstrap`, `<--defines-- repos/schema.py:repos/schema.py`
### Suspect #8: `add_or_replace_membership` (`function` @ `repos/memberships_repo.py:9-22`) — score=13.099, hop=0
- Evidence: Static finding (mypy index)
- Evidence: 1-hop neighbor of get_connection via called_or_imported_by:calls
- Evidence: 1-hop neighbor of now_iso via called_or_imported_by:calls
- Related failing tests (5): `test_requirement_01_bootstrapping_auth_user_course`, `test_requirement_02_membership_role_enforcement`, `test_requirement_03_post_comment_search`, `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> db.py:get_connection`, `--calls--> repos/memberships_repo.py:get_membership_by_course_and_user`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:add_member_page`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:1296` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:6` — `functools.wraps` imported but unused
3. **[ERROR | static | ruff F401]** `app.py:7` — `typing.Callable` imported but unused
4. **[ERROR | static | ruff F401]** `app.py:7` — `typing.Iterable` imported but unused
5. **[ERROR | static | ruff F401]** `app.py:13` — `db.DB_PATH` imported but unused
6. **[ERROR | static | ruff F401]** `app.py:13` — `db.get_connection` imported but unused
7. **[ERROR | static | ruff F401]** `app.py:42` — `repos.memberships_repo.list_memberships` imported but unused
8. **[ERROR | static | mypy return-value]** `app.py:134` — Incompatible return value type (got "tuple[Response, int]", expected "Response")
9. **[ERROR | static | mypy return-value]** `app.py:142` — Incompatible return value type (got "werkzeug.wrappers.response.Response", expected "dict[str, Any] | flask.wrappers.Response")
10. **[ERROR | static | ruff F841]** `app.py:419` — Local variable `membership_id` is assigned to but never used
11. **[ERROR | static | mypy arg-type]** `app.py:628` — Argument 1 to "int" has incompatible type "str | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
12. **[ERROR | static | mypy index]** `repos/memberships_repo.py:22` — Value of type "dict[str, Any] | None" is not indexable
13. **[ERROR | static | ruff F401]** `repos/__init__.py:1` — `.schema` imported but unused; consider removing, adding to `__all__`, or using a redundant alias
14. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
15. **[ERROR | static | mypy arg-type]** `repos/auth_repo.py:16` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
16. **[ERROR | static | mypy arg-type]** `repos/comments_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
17. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:18` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
18. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
19. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
20. **[ERROR | static | mypy arg-type]** `repos/quiz_attempts_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
21. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
22. **[ERROR | static | mypy index]** `repos/submissions_repo.py:29` — Value of type "dict[str, Any] | None" is not indexable
23. **[ERROR | static | ruff F401]** `repos/uploads_repo.py:4` — `shutil` imported but unused
24. **[ERROR | static | mypy arg-type]** `repos/uploads_repo.py:26` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
