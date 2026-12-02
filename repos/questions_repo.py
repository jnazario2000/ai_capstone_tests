from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from .schema import get_conn


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _maybe_json_string(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)


def create_question(
    course_id: int,
    created_by: int,
    qtype: str,
    prompt: str,
    options_json: Any,
    answer_json: Any,
) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO questions (
                course_id, created_by, qtype, prompt, options_json, answer_json, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                course_id,
                created_by,
                qtype,
                prompt,
                _maybe_json_string(options_json),
                _maybe_json_string(answer_json),
                now_iso(),
                now_iso(),
            ),
        )
        return int(cur.lastrowid)


def list_questions(course_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM questions WHERE course_id = ? ORDER BY question_id DESC",
            (course_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_question(question_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM questions WHERE question_id = ?", (question_id,)).fetchone()
    return dict(row) if row else None


def update_question(
    question_id: int,
    qtype: str,
    prompt: str,
    options_json: Any,
    answer_json: Any,
) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE questions
            SET qtype = ?, prompt = ?, options_json = ?, answer_json = ?, updated_at = ?
            WHERE question_id = ?
            """,
            (
                qtype,
                prompt,
                _maybe_json_string(options_json),
                _maybe_json_string(answer_json),
                now_iso(),
                question_id,
            ),
        )


def delete_question(question_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM questions WHERE question_id = ?", (question_id,))