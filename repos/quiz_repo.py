from __future__ import annotations

import json
from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_quiz(course_id: int, created_by: int, title: str, description: str, open_at, due_at):
    quiz_id = execute(
        "INSERT INTO quizzes (course_id, created_by, title, description, open_at, due_at, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (course_id, created_by, title, description, open_at, due_at, now_iso(), now_iso()),
    )
    return get_quiz(quiz_id)


def get_quiz(quiz_id: int):
    return fetchone("SELECT * FROM quizzes WHERE quiz_id = ?", (quiz_id,))


def list_quizzes_for_course(course_id: int):
    return fetchall("SELECT * FROM quizzes WHERE course_id = ? ORDER BY quiz_id DESC", (course_id,))


def update_quiz(quiz_id: int, title: str, description: str, open_at, due_at):
    execute(
        "UPDATE quizzes SET title = ?, description = ?, open_at = ?, due_at = ?, updated_at = ? WHERE quiz_id = ?",
        (title, description, open_at, due_at, now_iso(), quiz_id),
    )


def delete_quiz(quiz_id: int):
    execute("DELETE FROM quizzes WHERE quiz_id = ?", (quiz_id,))


def add_or_replace_quiz_question(quiz_id: int, question_id: int, points: int, position: int):
    execute(
        "INSERT OR REPLACE INTO quiz_questions (quiz_id, question_id, points, position) VALUES (?, ?, ?, ?)",
        (quiz_id, question_id, points, position),
    )


def remove_quiz_question(quiz_id: int, question_id: int):
    execute("DELETE FROM quiz_questions WHERE quiz_id = ? AND question_id = ?", (quiz_id, question_id))


def list_quiz_questions_for_quiz(quiz_id: int):
    return fetchall("SELECT * FROM quiz_questions WHERE quiz_id = ? ORDER BY position ASC", (quiz_id,))


def create_quiz_attempt(quiz_id: int, course_id: int, student_id: int):
    attempt_id = execute(
        "INSERT INTO quiz_attempts (quiz_id, course_id, student_id, started_at, submitted_at) VALUES (?, ?, ?, ?, NULL)",
        (quiz_id, course_id, student_id, now_iso()),
    )
    return get_quiz_attempt(attempt_id)


def get_quiz_attempt(attempt_id: int):
    return fetchone("SELECT * FROM quiz_attempts WHERE attempt_id = ?", (attempt_id,))


def submit_quiz_attempt(attempt_id: int):
    execute("UPDATE quiz_attempts SET submitted_at = ? WHERE attempt_id = ?", (now_iso(), attempt_id))


def create_quiz_answer(attempt_id: int, question_id: int, answer_json):
    if answer_json is not None and not isinstance(answer_json, str):
        answer_json = json.dumps(answer_json)
    if answer_json is None:
        answer_json = "null"
    execute(
        "INSERT OR REPLACE INTO quiz_answers (answer_id, attempt_id, question_id, answer_json, created_at) "
        "VALUES ((SELECT answer_id FROM quiz_answers WHERE attempt_id = ? AND question_id = ?), ?, ?, ?, ?)",
        (attempt_id, question_id, attempt_id, question_id, answer_json, now_iso()),
    )


def list_quiz_attempts_for_student(student_id: int):
    return fetchall("SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY attempt_id DESC", (student_id,))