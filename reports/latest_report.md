# Verification Report - Iteration 03

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s43_20261202_122459_934512` | **Condition**: `structured_report` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.9062`
- **Functional Tests**: `5/5` passed (`0` failed)
- **Coverage**: `79.8%`
- **Total Findings**: `15`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.15s): Syntax & import check passed (15 files checked).
- **STATIC** [FAIL] (3.24s): Static analysis failed: 15 error(s), 0 warning(s) across Ruff & mypy (6 warning(s) ignored).
- **TESTS** [PASS] (2.75s): Tests passed: 5/5 passed, 0 failed, coverage=79.8%.
- **SECURITY** [PASS] (1.17s): Security checks passed: 0 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `False` | **Progress Delta**: `+0.0540`
- **Coverage Delta**: `-2.42%`
- **Resolved Findings**: `31`

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `15` files, `0` classes, `211` functions, `5` tests (`15` import edges, `438` call edges, `236` test-coverage edges).
### Suspect #1: `connect` (`function` @ `repos/schema.py:158-162`) — score=11.965, hop=1
- Evidence: 2-hop neighbor of repos/courses_repo.py via calls
- Evidence: 2-hop neighbor of repos/posts_repo.py via calls
- Evidence: 1-hop neighbor of repos/schema.py via defines
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:delete_assignment`, `<--calls-- repos/assignments_repo.py:get_assignment`, `<--calls-- repos/assignments_repo.py:list_assignments`
### Suspect #2: `now_iso` (`function` @ `repos/schema.py:154-155`) — score=11.965, hop=1
- Evidence: 2-hop neighbor of repos/courses_repo.py via calls
- Evidence: 2-hop neighbor of repos/posts_repo.py via calls
- Evidence: 1-hop neighbor of repos/schema.py via defines
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:update_assignment`, `<--calls-- repos/auth_repo.py:create_user`, `<--calls-- repos/comments_repo.py:create_comment`
### Suspect #3: `now_iso` (`function` @ `app.py:84-87`) — score=11.67, hop=1
- Evidence: 2-hop neighbor of repos/courses_repo.py via calls
- Evidence: 2-hop neighbor of repos/posts_repo.py via calls
- Evidence: 1-hop neighbor of create_user via calls
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:update_assignment`, `<--calls-- repos/auth_repo.py:create_user`, `<--calls-- repos/comments_repo.py:create_comment`
### Suspect #4: `require_row` (`function` @ `app.py:206-209`) — score=6.706, hop=2
- Evidence: 2-hop neighbor of create_user via calls
- Evidence: 2-hop neighbor of create_upload_record via calls
- Evidence: 2-hop neighbor of create_submission via calls
- Structural neighbors: `<--calls-- app.py:api_create_assignment`, `<--calls-- app.py:api_create_comment`, `<--calls-- app.py:api_create_course`, `<--calls-- app.py:api_create_post`
### Suspect #5: `api_json` (`function` @ `app.py:807-808`) — score=6.488, hop=2
- Evidence: 2-hop neighbor of create_user via calls
- Evidence: 2-hop neighbor of create_upload_record via calls
- Evidence: 2-hop neighbor of create_submission via calls
- Structural neighbors: `<--calls-- app.py:api_add_member`, `<--calls-- app.py:api_add_quiz_question`, `<--calls-- app.py:api_answer_question`, `<--calls-- app.py:api_create_assignment`
### Suspect #6: `current_user` (`function` @ `app.py:100-104`) — score=6.198, hop=2
- Evidence: 2-hop neighbor of create_upload_record via calls
- Evidence: 2-hop neighbor of create_submission via calls
- Evidence: 2-hop neighbor of create_quiz via calls
- Structural neighbors: `--calls--> repos/auth_repo.py:get_user_by_id`, `<--calls-- app.py:api_create_assignment`, `<--calls-- app.py:api_create_comment`, `<--calls-- app.py:api_create_course`
### Suspect #7: `create_course` (`function` @ `repos/courses_repo.py:9-19`) — score=4.305, hop=0
- Evidence: Static finding (mypy arg-type)
- Evidence: 1-hop neighbor of repos/courses_repo.py via defines
- Evidence: 2-hop neighbor of repos/schema.py via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:now_iso`, `--calls--> repos/schema.py:connect`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:api_create_course`
### Suspect #8: `create_post` (`function` @ `repos/posts_repo.py:9-19`) — score=4.305, hop=0
- Evidence: Static finding (mypy arg-type)
- Evidence: 1-hop neighbor of repos/posts_repo.py via defines
- Evidence: 2-hop neighbor of repos/schema.py via called_or_imported_by:calls
- Structural neighbors: `--calls--> app.py:now_iso`, `--calls--> repos/schema.py:connect`, `--calls--> repos/schema.py:now_iso`, `<--calls-- app.py:api_create_post`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[ERROR | static | ruff F401]** `repos/schema.py:6` — `typing.Iterable` imported but unused
2. **[ERROR | static | ruff F401]** `repos/courses_repo.py:3` — `sqlite3` imported but unused
3. **[ERROR | static | mypy arg-type]** `repos/courses_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
4. **[ERROR | static | ruff F401]** `repos/posts_repo.py:3` — `sqlite3` imported but unused
5. **[ERROR | static | mypy arg-type]** `repos/posts_repo.py:19` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
6. **[ERROR | static | mypy arg-type]** `repos/assignments_repo.py:18` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
7. **[ERROR | static | mypy arg-type]** `repos/auth_repo.py:33` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
8. **[ERROR | static | mypy arg-type]** `repos/comments_repo.py:18` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
9. **[ERROR | static | mypy arg-type]** `repos/memberships_repo.py:40` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
10. **[ERROR | static | mypy arg-type]** `repos/questions_repo.py:18` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
11. **[ERROR | static | mypy arg-type]** `repos/quiz_attempts_repo.py:18` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
12. **[ERROR | static | mypy arg-type]** `repos/quiz_attempts_repo.py:48` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
13. **[ERROR | static | mypy arg-type]** `repos/quizzes_repo.py:18` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
14. **[ERROR | static | mypy arg-type]** `repos/submissions_repo.py:39` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
15. **[ERROR | static | mypy arg-type]** `repos/uploads_repo.py:21` — Argument 1 to "int" has incompatible type "int | None"; expected "str | Buffer | SupportsInt | SupportsIndex | SupportsTrunc"
