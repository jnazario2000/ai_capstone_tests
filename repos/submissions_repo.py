from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .schema import get_conn


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_or_update_submission(
    assignment_id: int,
    course_id: int,
    student_id: int,
    content_text: str,
    attachment_upload_id: Any,
) -> int:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO submissions (
                assignment_id, course_id, student_id, content_text, attachment_upload_id, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(assignment_id, student_id) DO UPDATE SET
                course_id = excluded.course_id,
                content_text = excluded.content_text,
                attachment_upload_id = excluded.attachment_upload_id,
                updated_at = excluded.updated_at
            """,
            (
                assignment_id,
                course_id,
                student_id,
                content_text,
                attachment_upload_id,
                now_iso(),
                now_iso(),
            ),
        )
        row = conn.execute(
            "SELECT submission_id FROM submissions WHERE assignment_id = ? AND student_id = ?",
            (assignment_id, student_id),
        ).fetchone()
    return int(row["submission_id"]) if row else 0


def update_submission(submission_id: int, content_text: str, attachment_upload_id: Any) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE submissions
            SET content_text = ?, attachment_upload_id = ?, updated_at = ?
            WHERE submission_id = ?
            """,
            (content_text, attachment_upload_id, now_iso(), submission_id),
        )


def list_submissions_for_assignment(assignment_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM submissions WHERE assignment_id = ? ORDER BY submission_id DESC",
            (assignment_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def list_my_submissions(student_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM submissions WHERE student_id = ? ORDER BY submission_id DESC",
            (student_id,),
        ).fetchall()
    return [dict(r) for r in rows]