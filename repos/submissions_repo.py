from __future__ import annotations

from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_submission(assignment_id: int, course_id: int, student_id: int, content_text: str, attachment_upload_id):
    submission_id = execute(
        "INSERT OR REPLACE INTO submissions (submission_id, assignment_id, course_id, student_id, content_text, attachment_upload_id, created_at, updated_at) "
        "VALUES ((SELECT submission_id FROM submissions WHERE assignment_id = ? AND student_id = ?), ?, ?, ?, ?, ?, ?, ?)",
        (assignment_id, student_id, assignment_id, course_id, student_id, content_text, attachment_upload_id, now_iso(), now_iso()),
    )
    return get_submission(submission_id)


def get_submission(submission_id: int):
    return fetchone("SELECT * FROM submissions WHERE submission_id = ?", (submission_id,))


def list_my_submissions(student_id: int):
    return fetchall("SELECT * FROM submissions WHERE student_id = ? ORDER BY submission_id DESC", (student_id,))


def list_submissions_for_assignment(assignment_id: int):
    return fetchall("SELECT * FROM submissions WHERE assignment_id = ? ORDER BY submission_id DESC", (assignment_id,))


def update_submission(submission_id: int, content_text: str, attachment_upload_id):
    execute(
        "UPDATE submissions SET content_text = ?, attachment_upload_id = ?, updated_at = ? WHERE submission_id = ?",
        (content_text, attachment_upload_id, now_iso(), submission_id),
    )