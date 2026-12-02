from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def create_submission(
    assignment_id: int,
    course_id: int,
    student_id: int,
    content_text: str,
    attachment_upload_id: int | None,
) -> int:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO submissions
            (submission_id, assignment_id, course_id, student_id, content_text, attachment_upload_id, created_at, updated_at)
            VALUES (
                COALESCE((SELECT submission_id FROM submissions WHERE assignment_id = ? AND student_id = ?), NULL),
                ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (assignment_id, student_id, assignment_id, course_id, student_id, content_text, attachment_upload_id, now_iso(), now_iso()),
        )
        conn.commit()
        row = conn.execute(
            "SELECT submission_id FROM submissions WHERE assignment_id = ? AND student_id = ?",
            (assignment_id, student_id),
        ).fetchone()
        if row is None:
            raise RuntimeError("submission upsert failed")
        return int(row["submission_id"])


def get_submission(submission_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE submission_id = ?", (submission_id,)).fetchone()
        return dict(row) if row else None


def get_submission_by_assignment_and_student(assignment_id: int, student_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?",
            (assignment_id, student_id),
        ).fetchone()
        return dict(row) if row else None


def list_assignment_submissions(assignment_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM submissions WHERE assignment_id = ? ORDER BY submission_id",
            (assignment_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def list_my_submissions(student_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM submissions WHERE student_id = ? ORDER BY submission_id",
            (student_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def update_submission(submission_id: int, content_text: str, attachment_upload_id: int | None) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE submissions
            SET content_text = ?, attachment_upload_id = ?, updated_at = ?
            WHERE submission_id = ?
            """,
            (content_text, attachment_upload_id, now_iso(), submission_id),
        )
        conn.commit()