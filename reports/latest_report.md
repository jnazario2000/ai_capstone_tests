# Verification Report - Iteration 02

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s43_20261202_122459_934512` | **Condition**: `structured_report` | **Seed**: `43`
- **Overall Status**: FAIL
- **Progress Score**: `0.8522`
- **Functional Tests**: `5/5` passed (`0` failed)
- **Coverage**: `82.2%`
- **Total Findings**: `46`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.01s): Syntax & import check passed (15 files checked).
- **STATIC** [FAIL] (3.11s): Static analysis failed: 45 error(s), 0 warning(s) across Ruff & mypy (6 warning(s) ignored).
- **TESTS** [PASS] (2.66s): Tests passed: 5/5 passed, 0 failed, coverage=82.2%.
- **SECURITY** [FAIL] (1.16s): Security checks failed: 1 finding(s) (1 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 01
- **Has Regressions**: `True` | **Progress Delta**: `+0.8522`
- **Newly Introduced Findings (46)**:
  - [bandit/B201] app.py:1186 - [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary
  - [mypy/index] app.py:1016 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:1030 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:1045 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:1081 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:1131 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:1161 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:394 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:433 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:495 - Value of type "dict[str, Any] | None" is not indexable
- **Resolved Findings**: `1`

## 3. Failing Tests & Tracebacks
- None.

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `15` files, `0` classes, `210` functions, `5` tests (`16` import edges, `379` call edges, `231` test-coverage edges).
### Suspect #1: `app.py` (`file` @ `app.py:1-1186`) — score=36.651, hop=0
- Evidence: Static finding (ruff F401)
- Evidence: Security finding (bandit B201)
- Evidence: 1-hop neighbor of repos/courses_repo.py via called_or_imported_by:imports
- Structural neighbors: `--defines--> app.py:add_member_page`, `--defines--> app.py:add_quiz_question_page`, `--defines--> app.py:admin_users_page`, `--defines--> app.py:answer_question_page`
### Suspect #2: `current_user` (`function` @ `app.py:120-124`) — score=33.594, hop=1
- Evidence: 1-hop neighbor of app.py via defines
- Evidence: 1-hop neighbor of create_submission_page via calls
- Evidence: 1-hop neighbor of upload_file_page via calls
- Structural neighbors: `--calls--> repos/auth_repo.py:get_user_by_id`, `<--calls-- app.py:api_create_assignment`, `<--calls-- app.py:api_create_comment`, `<--calls-- app.py:api_create_course`
### Suspect #3: `connect` (`function` @ `repos/schema.py:158-162`) — score=25.551, hop=1
- Evidence: 2-hop neighbor of app.py via defines
- Evidence: 2-hop neighbor of search_comments_page via calls
- Evidence: 2-hop neighbor of create_submission_page via calls
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:delete_assignment`, `<--calls-- repos/assignments_repo.py:get_assignment`, `<--calls-- repos/assignments_repo.py:list_assignments`
### Suspect #4: `now_iso` (`function` @ `repos/schema.py:154-155`) — score=23.586, hop=1
- Evidence: 2-hop neighbor of app.py via defines
- Evidence: 2-hop neighbor of create_submission_page via calls
- Evidence: 2-hop neighbor of upload_file_page via calls
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:update_assignment`, `<--calls-- repos/auth_repo.py:create_user`, `<--calls-- repos/comments_repo.py:create_comment`
### Suspect #5: `now_iso` (`function` @ `app.py:104-107`) — score=22.341, hop=1
- Evidence: 1-hop neighbor of app.py via defines
- Evidence: 2-hop neighbor of create_submission_page via calls
- Evidence: 2-hop neighbor of upload_file_page via calls
- Structural neighbors: `<--calls-- repos/assignments_repo.py:create_assignment`, `<--calls-- repos/assignments_repo.py:update_assignment`, `<--calls-- repos/auth_repo.py:create_user`, `<--calls-- repos/comments_repo.py:create_comment`
### Suspect #6: `api_json` (`function` @ `app.py:766-767`) — score=17.014, hop=1
- Evidence: 1-hop neighbor of app.py via defines
- Evidence: 2-hop neighbor of create_user via calls
- Evidence: 2-hop neighbor of create_upload_record via calls
- Structural neighbors: `<--calls-- app.py:api_add_member`, `<--calls-- app.py:api_add_quiz_question`, `<--calls-- app.py:api_answer_question`, `<--calls-- app.py:api_create_assignment`
### Suspect #7: `get_course` (`function` @ `repos/courses_repo.py:22-25`) — score=14.457, hop=1
- Evidence: 2-hop neighbor of app.py via calls
- Evidence: 1-hop neighbor of search_comments_page via calls
- Evidence: 1-hop neighbor of upload_file_page via calls
- Structural neighbors: `--calls--> repos/schema.py:connect`, `<--calls-- app.py:api_get_course`, `<--calls-- app.py:edit_assignment_page`, `<--calls-- app.py:edit_course_page`
### Suspect #8: `get_upload` (`function` @ `repos/uploads_repo.py:24-27`) — score=14.448, hop=1
- Evidence: 2-hop neighbor of app.py via calls
- Evidence: 1-hop neighbor of download_upload_page via calls
- Evidence: 1-hop neighbor of api_download_upload via calls
- Structural neighbors: `--calls--> repos/schema.py:connect`, `<--calls-- app.py:api_download_upload`, `<--calls-- app.py:download_upload_page`, `<--defines-- repos/uploads_repo.py:repos/uploads_repo.py`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[HIGH | security | bandit B201]** `app.py:1186` — [flask_debug_true] A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code. (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:8` — `flask.Response` imported but unused
3. **[ERROR | static | ruff F401]** `app.py:8` — `flask.abort` imported but unused
4. **[ERROR | static | ruff F401]** `app.py:11` — `db.DB_PATH` imported but unused
5. **[ERROR | static | ruff F401]** `app.py:30` — `repos.comments_repo.get_comment` imported but unused
6. **[ERROR | static | ruff F401]** `app.py:46` — `repos.memberships_repo.list_memberships` imported but unused
7. **[ERROR | static | ruff F401]** `app.py:76` — `repos.submissions_repo.get_submission` imported but unused
8. **[ERROR | static | ruff F401]** `app.py:90` — `repos.quiz_attempts_repo.get_attempt` imported but unused
9. **[ERROR | static | mypy index]** `app.py:394` — Value of type "dict[str, Any] | None" is not indexable
10. **[ERROR | static | mypy index]** `app.py:433` — Value of type "dict[str, Any] | None" is not indexable
11. **[ERROR | static | ruff F841]** `app.py:467` — Local variable `comments` is assigned to but never used
12. **[ERROR | static | mypy index]** `app.py:495` — Value of type "dict[str, Any] | None" is not indexable
13. **[ERROR | static | ruff F841]** `app.py:541` — Local variable `sub` is assigned to but never used
14. **[ERROR | static | mypy index]** `app.py:541` — Value of type "dict[str, Any] | None" is not indexable
15. **[ERROR | static | ruff F841]** `app.py:593` — Local variable `upload_id` is assigned to but never used
16. **[ERROR | static | mypy index]** `app.py:593` — Value of type "dict[str, Any] | None" is not indexable
17. **[ERROR | static | mypy index]** `app.py:602` — Value of type "dict[str, Any] | None" is not indexable
18. **[ERROR | static | ruff F841]** `app.py:632` — Local variable `qid` is assigned to but never used
19. **[ERROR | static | mypy index]** `app.py:632` — Value of type "dict[str, Any] | None" is not indexable
20. **[ERROR | static | mypy index]** `app.py:685` — Value of type "dict[str, Any] | None" is not indexable
21. **[ERROR | static | ruff F841]** `app.py:740` — Local variable `attempt_id` is assigned to but never used
22. **[ERROR | static | mypy index]** `app.py:740` — Value of type "dict[str, Any] | None" is not indexable
23. **[ERROR | static | mypy index]** `app.py:889` — Value of type "dict[str, Any] | None" is not indexable
24. **[ERROR | static | mypy index]** `app.py:925` — Value of type "dict[str, Any] | None" is not indexable
25. **[ERROR | static | mypy index]** `app.py:973` — Value of type "dict[str, Any] | None" is not indexable
26. **[ERROR | static | mypy index]** `app.py:1016` — Value of type "dict[str, Any] | None" is not indexable
27. **[ERROR | static | mypy index]** `app.py:1030` — Value of type "dict[str, Any] | None" is not indexable
28. **[ERROR | static | mypy index]** `app.py:1045` — Value of type "dict[str, Any] | None" is not indexable
29. **[ERROR | static | mypy index]** `app.py:1081` — Value of type "dict[str, Any] | None" is not indexable
30. **[ERROR | static | mypy index]** `app.py:1131` — Value of type "dict[str, Any] | None" is not indexable
... and 16 additional lower-priority finding(s).
