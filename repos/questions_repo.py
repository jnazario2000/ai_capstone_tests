from __future__ import annotations

import json
from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _json_or_none(value):
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value)


def create_question(course_id: int, created_by: int, qtype: str, prompt: str, options_json, answer_json):
    question_id = execute(
        "INSERT INTO questions (course_id, created_by, qtype, prompt, options_json, answer_json, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (course_id, created_by, qtype, prompt, _json_or_none(options_json), _json_or_none(answer_json), now_iso(), now_iso()),
    )
    return get_question(question_id)


def get_question(question_id: int):
    return fetchone("SELECT * FROM questions WHERE question_id = ?", (question_id,))


def list_questions_for_course(course_id: int):
    return fetchall("SELECT * FROM questions WHERE course_id = ? ORDER BY question_id DESC", (course_id,))


def update_question(question_id: int, qtype: str, prompt: str, options_json, answer_json):
    execute(
        "UPDATE questions SET qtype = ?, prompt = ?, options_json = ?, answer_json = ?, updated_at = ? WHERE question_id = ?",
        (qtype, prompt, _json_or_none(options_json), _json_or_none(answer_json), now_iso(), question_id),
    )


def delete_question(question_id: int):
    execute("DELETE FROM questions WHERE question_id = ?", (question_id,))