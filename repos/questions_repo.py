from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _json_or_none(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value)


def create_question(course_id: int, created_by: int, qtype: str, prompt: str, options_json: Any = None, answer_json: Any = None) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO questions (course_id, created_by, qtype, prompt, options_json, answer_json, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (course_id, created_by, qtype, prompt, _json_or_none(options_json), _json_or_none(answer_json), now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_questions(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM questions WHERE course_id = ? ORDER BY question_id DESC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def get_question(question_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM questions WHERE question_id = ?", (question_id,)).fetchone()
        return dict(row) if row else {}


def update_question(course_id: int, question_id: int, qtype: str, prompt: str, options_json: Any = None, answer_json: Any = None) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE questions SET course_id = ?, qtype = ?, prompt = ?, options_json = ?, answer_json = ?, updated_at = ? WHERE question_id = ?",
            (course_id, qtype, prompt, _json_or_none(options_json), _json_or_none(answer_json), now_iso(), question_id),
        )
        conn.commit()


def delete_question(question_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM quiz_questions WHERE question_id = ?", (question_id,))
        conn.execute("DELETE FROM quiz_answers WHERE question_id = ?", (question_id,))
        conn.execute("DELETE FROM questions WHERE question_id = ?", (question_id,))
        conn.commit()