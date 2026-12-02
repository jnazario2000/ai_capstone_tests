from __future__ import annotations

from typing import Any

from .schema import connect, now_iso


def create_submission(assignment_id: int, course_id: int, student_id: int, content_text: str, attachment_upload_id: int | None) -> int:
    with connect() as conn:
        existing = conn.execute(
            "SELECT submission_id, created_at FROM submissions WHERE assignment_id = ? AND student_id = ?",
            (assignment_id, student_id),
        ).fetchone()
        if existing is None:
            cur = conn.execute(
                """
                INSERT INTO submissions(
                    assignment_id, course_id, student_id, content_text,
                    attachment_upload_id, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (assignment_id, course_id, student_id, content_text, attachment_upload_id, now_iso(), now_iso()),
            )
            conn.commit()
            lastrowid = cur.lastrowid
            if lastrowid is None:
                raise RuntimeError("failed to create submission")
            return int(lastrowid)

        submission_id = int(existing["submission_id"])
        created_at = str(existing["created_at"])
        conn.execute(
            """
            UPDATE submissions
            SET course_id = ?, content_text = ?, attachment_upload_id = ?, created_at = ?, updated_at = ?
            WHERE submission_id = ?
            """,
            (course_id, content_text, attachment_upload_id, created_at, now_iso(), submission_id),
        )
        conn.commit()
        return submission_id


def get_submission(submission_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE submission_id = ?", (submission_id,)).fetchone()
        return dict(row) if row else None


def list_submissions_for_assignment(assignment_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM submissions WHERE assignment_id = ? ORDER BY submission_id ASC", (assignment_id,)).fetchall()
        return [dict(r) for r in rows]


def list_submissions_for_student(student_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM submissions WHERE student_id = ? ORDER BY submission_id ASC", (student_id,)).fetchall()
        return [dict(r) for r in rows]


def update_submission(submission_id: int, content_text: str, attachment_upload_id: int | None) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE submissions SET content_text = ?, attachment_upload_id = ?, updated_at = ? WHERE submission_id = ?",
            (content_text, attachment_upload_id, now_iso(), submission_id),
        )
        conn.commit()