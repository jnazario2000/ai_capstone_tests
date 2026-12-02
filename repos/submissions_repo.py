from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def upsert_submission(assignment_id: int, course_id: int, student_id: int, content_text: str, attachment_upload_id: Any = None) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT OR REPLACE INTO submissions (submission_id, assignment_id, course_id, student_id, content_text, attachment_upload_id, created_at, updated_at) VALUES ((SELECT submission_id FROM submissions WHERE assignment_id = ? AND student_id = ?), ?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM submissions WHERE assignment_id = ? AND student_id = ?), ?), ?)",
            (assignment_id, student_id, assignment_id, course_id, student_id, content_text, attachment_upload_id, assignment_id, student_id, now_iso(), now_iso()),
        )
        conn.commit()
        row = conn.execute("SELECT submission_id FROM submissions WHERE assignment_id = ? AND student_id = ?", (assignment_id, student_id)).fetchone()
        return int(row["submission_id"]) if row else int(cur.lastrowid)


def list_my_submissions(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM submissions WHERE student_id = ? ORDER BY submission_id DESC", (user_id,)).fetchall()
        return [dict(r) for r in rows]


def list_submissions_for_assignment(assignment_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM submissions WHERE assignment_id = ? ORDER BY submission_id DESC", (assignment_id,)).fetchall()
        return [dict(r) for r in rows]


def get_my_submission(assignment_id: int, student_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?", (assignment_id, student_id)).fetchone()
        return dict(row) if row else {}


def get_submission(submission_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE submission_id = ?", (submission_id,)).fetchone()
        return dict(row) if row else {}


def update_submission(submission_id: int, content_text: str, attachment_upload_id: Any = None) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE submissions SET content_text = ?, attachment_upload_id = ?, updated_at = ? WHERE submission_id = ?",
            (content_text, attachment_upload_id, now_iso(), submission_id),
        )
        conn.commit()