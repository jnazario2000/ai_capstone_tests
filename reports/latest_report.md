# Verification Report - Iteration 03

- **Task**: `task_01`
- **Run ID**: `gui_task_01_structured_report_s44_20261202_123807_20c1de` | **Condition**: `structured_report` | **Seed**: `44`
- **Overall Status**: FAIL
- **Progress Score**: `0.6491`
- **Functional Tests**: `3/5` passed (`2` failed)
- **Coverage**: `73.3%`
- **Total Findings**: `13`

## 1. Verification Stages
- **SYNTAX** [PASS] (1.12s): Syntax & import check passed (16 files checked).
- **STATIC** [FAIL] (3.17s): Static analysis failed: 10 error(s), 0 warning(s) across Ruff & mypy (18 warning(s) ignored).
- **TESTS** [FAIL] (2.62s): Tests failed: 3/5 passed, 2 failed, coverage=73.3%.
- **SECURITY** [PASS] (1.18s): Security checks passed: 1 finding(s) (0 blocking at threshold 'high', 0 exploit(s) triggered).

## 2. Diff vs. Iteration 02
- **Has Regressions**: `True` | **Progress Delta**: `+0.4696`
- **Coverage Delta**: `+19.40%`
- **Fixes (Newly Passing Tests)**:
  - `tests/functional_tests/test_requirement_01_bootstrapping_auth_user_course.py::test_requirement_01_bootstrapping_auth_user_course`
  - `tests/functional_tests/test_requirement_02_membership_role_enforcement.py::test_requirement_02_membership_role_enforcement`
  - `tests/functional_tests/test_requirement_03_post_comment_search.py::test_requirement_03_post_comment_search`
- **Newly Introduced Findings (13)**:
  - [bandit/B105] app.py:86 - [hardcoded_password_string] Possible hardcoded password: 'dev' (confidence=MEDIUM)
  - [mypy/index] app.py:383 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:423 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:477 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:525 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:571 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:609 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:663 - Value of type "dict[str, Any] | None" is not indexable
  - [mypy/index] app.py:721 - Value of type "dict[str, Any] | None" is not indexable
  - [ruff/F401] app.py:23 - `repos.assignments_repo.list_submissions_for_assignment` imported but unused
- **Resolved Findings**: `29`

## 3. Failing Tests & Tracebacks
### `tests/functional_tests/test_requirement_04_assignment_submission_upload.py::test_requirement_04_assignment_submission_upload` [FAILED] (0.06s)
- Summary: AssertionError: assert b'req4 file content' in b''
```text
Test context (tests/functional_tests/test_requirement_04_assignment_submission_upload.py:81-91):
    81:         upload_id = json_of(r)["upload_id"]
    82: 
    83:         # list uploads
    84:         r = client.get(f"/api/courses/{course_id}/uploads")
    85:         ok(r)
    86:         assert any(u["upload_id"] == upload_id for u in json_of(r)["uploads"])
    87: 
    88:         # download upload
    89:         r = client.get(f"/api/courses/{course_id}/uploads/{upload_id}/download")
    90:         assert r.status_code == 200
>>> 91:         assert b"req4 file content" in r.data

tests/functional_tests/test_requirement_04_assignment_submission_upload.py:91: in test_requirement_04_assignment_submission_upload
    assert b"req4 file content" in r.data
E   AssertionError: assert b'req4 file content' in b''
E    +  where b'' = <WrapperTestResponse 0 bytes [200 OK]>.data
```
### `tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py::test_requirement_05_question_bank_quiz_attempts` [FAILED] (0.07s)
- Summary: KeyError: 'attempt_id'
```text
Test context (tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py:130-140):
   130:         assert row is not None
   131:         assert row["points"] == 2
   132:         assert row["position"] == 1
   133: 
   134:         # login as student
   135:         ok(login(client, "req5_student", "pass123"))
   136: 
   137:         # start attempt
   138:         r = client.post(f"/api/courses/{course_id}/quizzes/{quiz_id}/attempts/start", json={})
   139:         ok(r)
>>>140:         attempt_id = json_of(r)["attempt_id"]

tests/functional_tests/test_requirement_05_question_bank_quiz_attempts.py:140: in test_requirement_05_question_bank_quiz_attempts
    attempt_id = json_of(r)["attempt_id"]
                 ^^^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'attempt_id'
```

## 4. Knowledge Graph & Localized Fault Regions
- Graph indexed: `16` files, `0` classes, `226` functions, `5` tests (`15` import edges, `367` call edges, `244` test-coverage edges).
### Suspect #1: `json_response` (`function` @ `app.py:94-95`) — score=49.065, hop=0
- Evidence: 1-hop neighbor of api_assignments_create via calls
- Evidence: 1-hop neighbor of api_assignments_detail via calls
- Evidence: 1-hop neighbor of api_assignments_list via calls
- Related failing tests (2, ochiai=0.63): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `<--calls-- app.py:api_assignment_submissions`, `<--calls-- app.py:api_assignments_create`, `<--calls-- app.py:api_assignments_delete`, `<--calls-- app.py:api_assignments_detail`
### Suspect #2: `execute` (`function` @ `repos/_db.py:26-32`) — score=32.203, hop=0
- Evidence: 2-hop neighbor of api_assignments_create via calls
- Evidence: 2-hop neighbor of api_assignments_update via calls
- Evidence: 2-hop neighbor of api_courses_create via calls
- Related failing tests (2, ochiai=0.63): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:get_conn`, `<--calls-- repos/_db.py:fetchall`, `<--calls-- repos/_db.py:fetchone`, `<--calls-- repos/assignments_repo.py:create_assignment`
### Suspect #3: `current_user` (`function` @ `app.py:98-102`) — score=25.063, hop=0
- Evidence: 1-hop neighbor of api_login_required via calls
- Evidence: 1-hop neighbor of bootstrap via calls
- Evidence: 1-hop neighbor of get_user_by_id via called_or_imported_by:calls
- Related failing tests (2, ochiai=0.63): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> app.py:get_user_by_id`, `--calls--> repos/users_repo.py:get_user_by_id`, `<--calls-- app.py:api_login_required`, `<--calls-- app.py:api_me`
### Suspect #4: `fetchone` (`function` @ `repos/_db.py:35-38`) — score=21.148, hop=0
- Evidence: 2-hop neighbor of api_assignments_detail via calls
- Evidence: 2-hop neighbor of api_members_create via calls
- Evidence: 2-hop neighbor of api_uploads_download via calls
- Related failing tests (2, ochiai=0.63): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:execute`, `--calls--> repos/_db.py:get_conn`, `--calls--> repos/_db.py:row_to_dict`, `<--calls-- repos/assignments_repo.py:get_assignment`
### Suspect #5: `fetchall` (`function` @ `repos/_db.py:41-44`) — score=15.997, hop=0
- Evidence: 2-hop neighbor of api_assignments_list via calls
- Evidence: 2-hop neighbor of api_uploads_list via calls
- Evidence: 2-hop neighbor of ensure_data_dirs via called_or_imported_by:calls
- Related failing tests (2, ochiai=0.63): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:execute`, `--calls--> repos/_db.py:get_conn`, `--calls--> repos/_db.py:rows_to_dicts`, `<--calls-- repos/assignments_repo.py:list_assignments`
### Suspect #6: `require_staff` (`function` @ `app.py:147-151`) — score=13.738, hop=1
- Evidence: 2-hop neighbor of json_response via calls
- Evidence: 2-hop neighbor of create_assignment via calls
- Evidence: 2-hop neighbor of get_assignment via calls
- Related failing tests (2): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> app.py:course_member_required`, `--calls--> app.py:staff_roles`, `<--calls-- app.py:assignments_create_html`, `<--calls-- app.py:assignments_delete_html`
### Suspect #7: `create_question` (`function` @ `repos/questions_repo.py:21-26`) — score=13.626, hop=0
- Evidence: 2-hop neighbor of current_user via calls
- Evidence: 2-hop neighbor of json_response via calls
- Evidence: 1-hop neighbor of execute via called_or_imported_by:calls
- Related failing tests (2, ochiai=0.71): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:execute`, `--calls--> repos/questions_repo.py:_json_or_none`, `--calls--> repos/questions_repo.py:get_question`, `--calls--> repos/questions_repo.py:now_iso`
### Suspect #8: `create_upload` (`function` @ `repos/uploads_repo.py:16-27`) — score=12.82, hop=0
- Evidence: 1-hop neighbor of api_uploads_create via calls
- Evidence: 2-hop neighbor of api_uploads_download via called_or_imported_by:calls
- Evidence: 2-hop neighbor of current_user via calls
- Related failing tests (2, ochiai=0.71): `test_requirement_04_assignment_submission_upload`, `test_requirement_05_question_bank_quiz_attempts`
- Structural neighbors: `--calls--> repos/_db.py:execute`, `--calls--> repos/uploads_repo.py:get_upload`, `--calls--> repos/uploads_repo.py:now_iso`, `<--calls-- app.py:api_uploads_create`

## 5. Ranked Findings (Syntax / Security / Static)
1. **[LOW | security | bandit B105]** `app.py:86` — [hardcoded_password_string] Possible hardcoded password: 'dev' (confidence=MEDIUM)
2. **[ERROR | static | ruff F401]** `app.py:8` — `flask.render_template` imported but unused
3. **[ERROR | static | ruff F401]** `app.py:23` — `repos.assignments_repo.list_submissions_for_assignment` imported but unused
4. **[ERROR | static | mypy index]** `app.py:383` — Value of type "dict[str, Any] | None" is not indexable
5. **[ERROR | static | mypy index]** `app.py:423` — Value of type "dict[str, Any] | None" is not indexable
6. **[ERROR | static | mypy index]** `app.py:477` — Value of type "dict[str, Any] | None" is not indexable
7. **[ERROR | static | mypy index]** `app.py:525` — Value of type "dict[str, Any] | None" is not indexable
8. **[ERROR | static | mypy index]** `app.py:571` — Value of type "dict[str, Any] | None" is not indexable
9. **[ERROR | static | mypy index]** `app.py:609` — Value of type "dict[str, Any] | None" is not indexable
10. **[ERROR | static | mypy index]** `app.py:663` — Value of type "dict[str, Any] | None" is not indexable
11. **[ERROR | static | mypy index]** `app.py:721` — Value of type "dict[str, Any] | None" is not indexable
