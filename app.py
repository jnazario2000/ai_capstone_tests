from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any

from flask import Flask, Response, abort, jsonify, request, send_file, session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from db import get_db, init_db, seed_admin

app = Flask(__name__)
app.secret_key = os.environ.get("EDUCOLLAB_SECRET_KEY", "dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def json_response(data: dict[str, Any], status: int = 200) -> tuple[Response, int]:
    return jsonify(data), status


@app.before_request
def bootstrap() -> None:
    init_db()
    seed_admin()


def get_conn() -> sqlite3.Connection:
    conn = get_db()
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row else None


def current_user() -> dict[str, Any] | None:
    user_id = session.get("user_id")
    if user_id is None:
        return None
    with get_conn() as conn:
        return row_to_dict(conn.execute("SELECT * FROM users WHERE user_id = ?", (int(user_id),)).fetchone())


def login_user(user: dict[str, Any]) -> None:
    session["user_id"] = user["user_id"]
    session["username"] = user["username"]


def logout_user() -> None:
    session.clear()


def login_required_json() -> dict[str, Any] | Response:
    user = current_user()
    if not user:
        return json_response({"error": "unauthorized"}, 401)
    return user


def ensure_upload_dir() -> str:
    path = os.path.join(os.path.dirname(__file__), "data", "uploads")
    os.makedirs(path, exist_ok=True)
    return path


def fetch_one(query: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with get_conn() as conn:
        return row_to_dict(conn.execute(query, params).fetchone())


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def insert_and_return_id(query: str, params: tuple[Any, ...]) -> int:
    with get_conn() as conn:
        cur = conn.execute(query, params)
        conn.commit()
        return int(cur.lastrowid)


def add_membership(course_id: int, user_id: int, role_in_course: str) -> int:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO memberships(course_id, user_id, role_in_course, created_at) VALUES(?,?,?,?)",
            (course_id, user_id, role_in_course, utcnow()),
        )
        row = conn.execute(
            "SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?",
            (course_id, user_id),
        ).fetchone()
        conn.commit()
        return int(row["membership_id"])


def user_role_in_course(course_id: int, user_id: int) -> str | None:
    row = fetch_one(
        "SELECT role_in_course FROM memberships WHERE course_id = ? AND user_id = ?",
        (course_id, user_id),
    )
    return row["role_in_course"] if row else None


def is_staff(course_id: int, user_id: int) -> bool:
    return user_role_in_course(course_id, user_id) in {"admin", "teacher", "assistant", "senior-assistant"}


def course_member_required(course_id: int) -> dict[str, Any]:
    user = current_user()
    if not user:
        abort(401)
    if user_role_in_course(course_id, user["user_id"]) is None:
        abort(403)
    return user


def staff_required(course_id: int) -> dict[str, Any]:
    user = current_user()
    if not user:
        abort(401)
    if not is_staff(course_id, user["user_id"]):
        abort(403)
    return user


def serialize_if_needed(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value)


@app.route("/", methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
def index() -> Any:
    return json_response({"ok": True})


@app.route("/api/auth/register", methods=["POST", "OPTIONS"])
def api_register() -> Any:
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))
    display_name = str(payload.get("display_name", "")).strip() or username
    if not username or not password:
        return json_response({"error": "invalid_payload"}, 400)
    with get_conn() as conn:
        try:
            conn.execute(
                "INSERT INTO users(username, password_hash, display_name, created_at) VALUES(?,?,?,?)",
                (username, generate_password_hash(password), display_name, utcnow()),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return json_response({"error": "username_taken"}, 409)
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    user_dict = dict(user)
    login_user(user_dict)
    return json_response(
        {"user_id": user_dict["user_id"], "username": user_dict["username"], "display_name": user_dict["display_name"]},
        201,
    )


@app.route("/api/auth/login", methods=["POST", "OPTIONS"])
def api_login() -> Any:
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))
    user = fetch_one("SELECT * FROM users WHERE username = ?", (username,))
    if not user or not check_password_hash(user["password_hash"], password):
        return json_response({"error": "invalid_credentials"}, 401)
    login_user(user)
    return json_response({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.route("/api/auth/logout", methods=["POST", "OPTIONS"])
def api_logout() -> Any:
    logout_user()
    return json_response({"ok": True})


@app.route("/api/auth/me", methods=["GET", "OPTIONS"])
def api_me() -> Any:
    user = current_user()
    if not user:
        return json_response({"error": "unauthorized"}, 401)
    return json_response({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.route("/api/users", methods=["GET", "OPTIONS"])
def api_users() -> Any:
    if not current_user():
        return json_response({"error": "unauthorized"}, 401)
    return json_response({"users": fetch_all("SELECT user_id, username, display_name FROM users ORDER BY user_id")})


@app.route("/api/courses", methods=["POST", "GET", "OPTIONS"])
def api_courses_create() -> Any:
    if request.method == "GET":
        user = login_required_json()
        if isinstance(user, Response):
            return user
        return json_response({"courses": fetch_all("SELECT * FROM courses ORDER BY course_id")})
    user = login_required_json()
    if isinstance(user, Response):
        return user
    payload = request.get_json(silent=True) or {}
    course_id = insert_and_return_id(
        "INSERT INTO courses(title, description, created_by, created_at) VALUES(?,?,?,?)",
        (str(payload.get("title", "")), str(payload.get("description", "")), user["user_id"], utcnow()),
    )
    add_membership(course_id, user["user_id"], "teacher")
    return json_response({"course_id": course_id}, 201)


@app.route("/api/courses/<int:course_id>", methods=["GET", "DELETE", "PUT", "PATCH", "OPTIONS"])
def api_course_detail(course_id: int) -> Any:
    if request.method in {"PUT", "PATCH"}:
        user = staff_required(course_id)
        payload = request.get_json(silent=True) or {}
        current = fetch_one("SELECT * FROM courses WHERE course_id = ?", (course_id,))
        if not current:
            abort(404)
        title = str(payload.get("title", current["title"]))
        description = str(payload.get("description", current["description"]))
        with get_conn() as conn:
            conn.execute(
                "UPDATE courses SET title = ?, description = ? WHERE course_id = ?",
                (title, description, course_id),
            )
            conn.commit()
        return json_response({"course_id": course_id})
    if request.method == "DELETE":
        staff_required(course_id)
        with get_conn() as conn:
            conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))
            conn.commit()
        return json_response({"ok": True})
    course_member_required(course_id)
    course = fetch_one("SELECT * FROM courses WHERE course_id = ?", (course_id,))
    if not course:
        abort(404)
    return json_response({"course": course})


@app.route("/api/courses/<int:course_id>/members", methods=["POST", "GET", "OPTIONS"])
def api_course_members(course_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"members": fetch_all("SELECT membership_id, user_id, role_in_course FROM memberships WHERE course_id = ? ORDER BY membership_id", (course_id,))})
    staff_required(course_id)
    payload = request.get_json(silent=True) or {}
    membership_id = add_membership(course_id, int(payload.get("user_id", 0)), str(payload.get("role_in_course", "student")))
    return json_response({"membership_id": membership_id}, 201)


@app.route("/api/courses/<int:course_id>/members/<int:user_id>", methods=["PUT", "PATCH", "OPTIONS"])
def api_course_member_update(course_id: int, user_id: int) -> Any:
    staff_required(course_id)
    payload = request.get_json(silent=True) or {}
    role_in_course = str(payload.get("role_in_course", "student"))
    membership_id = add_membership(course_id, user_id, role_in_course)
    return json_response({"membership_id": membership_id})


@app.route("/api/memberships", methods=["GET", "OPTIONS"])
def api_memberships_list() -> Any:
    user = login_required_json()
    if isinstance(user, Response):
        return user
    return json_response({"memberships": fetch_all("SELECT * FROM memberships ORDER BY membership_id")})


@app.route("/api/courses/<int:course_id>/posts", methods=["POST", "GET", "OPTIONS"])
def api_posts(course_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"posts": fetch_all("SELECT * FROM posts WHERE course_id = ? ORDER BY post_id", (course_id,))})
    user = course_member_required(course_id)
    payload = request.get_json(silent=True) or {}
    post_id = insert_and_return_id(
        "INSERT INTO posts(course_id, author_id, title, body, created_at, updated_at) VALUES(?,?,?,?,?,?)",
        (course_id, user["user_id"], str(payload.get("title", "")), str(payload.get("body", "")), utcnow(), utcnow()),
    )
    return json_response({"post_id": post_id}, 201)


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["GET", "PUT", "PATCH", "OPTIONS"])
def api_post_detail(course_id: int, post_id: int) -> Any:
    course_member_required(course_id)
    post = fetch_one("SELECT * FROM posts WHERE post_id = ? AND course_id = ?", (post_id, course_id))
    if not post:
        abort(404)
    if request.method in {"PUT", "PATCH"}:
        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", post["title"]))
        body = str(payload.get("body", post["body"]))
        with get_conn() as conn:
            conn.execute(
                "UPDATE posts SET title = ?, body = ?, updated_at = ? WHERE post_id = ? AND course_id = ?",
                (title, body, utcnow(), post_id, course_id),
            )
            conn.commit()
        return json_response({"post_id": post_id})
    return json_response({"post": post})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST", "GET", "OPTIONS"])
def api_comments(course_id: int, post_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"comments": fetch_all("SELECT * FROM comments WHERE course_id = ? AND post_id = ? ORDER BY comment_id", (course_id, post_id))})
    user = course_member_required(course_id)
    payload = request.get_json(silent=True) or {}
    comment_id = insert_and_return_id(
        "INSERT INTO comments(post_id, course_id, author_id, body, created_at, updated_at) VALUES(?,?,?,?,?,?)",
        (post_id, course_id, user["user_id"], str(payload.get("body", "")), utcnow(), utcnow()),
    )
    return json_response({"comment_id": comment_id}, 201)


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["PUT", "PATCH", "OPTIONS"])
def api_comment_detail(course_id: int, post_id: int, comment_id: int) -> Any:
    course_member_required(course_id)
    comment = fetch_one(
        "SELECT * FROM comments WHERE comment_id = ? AND post_id = ? AND course_id = ?",
        (comment_id, post_id, course_id),
    )
    if not comment:
        abort(404)
    payload = request.get_json(silent=True) or {}
    body = str(payload.get("body", comment["body"]))
    with get_conn() as conn:
        conn.execute(
            "UPDATE comments SET body = ?, updated_at = ? WHERE comment_id = ? AND post_id = ? AND course_id = ?",
            (body, utcnow(), comment_id, post_id, course_id),
        )
        conn.commit()
    return json_response({"comment_id": comment_id})


@app.route("/api/courses/<int:course_id>/search/posts", methods=["GET", "OPTIONS"])
def api_search_posts(course_id: int) -> Any:
    course_member_required(course_id)
    keyword = f"%{request.args.get('keyword', '')}%"
    return json_response({"results": fetch_all("SELECT * FROM posts WHERE course_id = ? AND (title LIKE ? OR body LIKE ?) ORDER BY post_id", (course_id, keyword, keyword))})


@app.route("/api/courses/<int:course_id>/search/comments", methods=["GET", "OPTIONS"])
def api_search_comments(course_id: int) -> Any:
    course_member_required(course_id)
    keyword = f"%{request.args.get('keyword', '')}%"
    return json_response({"results": fetch_all("SELECT * FROM comments WHERE course_id = ? AND body LIKE ? ORDER BY comment_id", (course_id, keyword))})


@app.route("/api/courses/<int:course_id>/assignments", methods=["POST", "GET", "OPTIONS"])
def api_assignments(course_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"assignments": fetch_all("SELECT * FROM assignments WHERE course_id = ? ORDER BY assignment_id", (course_id,))})
    user = staff_required(course_id)
    payload = request.get_json(silent=True) or {}
    assignment_id = insert_and_return_id(
        "INSERT INTO assignments(course_id, created_by, title, description, due_at, created_at, updated_at) VALUES(?,?,?,?,?,?,?)",
        (
            course_id,
            user["user_id"],
            str(payload.get("title", "")),
            str(payload.get("description", "")),
            serialize_if_needed(payload.get("due_at")),
            utcnow(),
            utcnow(),
        ),
    )
    return json_response({"assignment_id": assignment_id}, 201)


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["GET", "PUT", "PATCH", "OPTIONS"])
def api_assignment_detail(course_id: int, assignment_id: int) -> Any:
    course_member_required(course_id)
    assignment = fetch_one("SELECT * FROM assignments WHERE assignment_id = ? AND course_id = ?", (assignment_id, course_id))
    if not assignment:
        abort(404)
    if request.method in {"PUT", "PATCH"}:
        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", assignment["title"]))
        description = str(payload.get("description", assignment["description"]))
        due_at = serialize_if_needed(payload.get("due_at", assignment["due_at"]))
        with get_conn() as conn:
            conn.execute(
                "UPDATE assignments SET title = ?, description = ?, due_at = ?, updated_at = ? WHERE assignment_id = ? AND course_id = ?",
                (title, description, due_at, utcnow(), assignment_id, course_id),
            )
            conn.commit()
        return json_response({"assignment_id": assignment_id})
    return json_response({"assignment": assignment})


@app.route("/api/courses/<int:course_id>/uploads", methods=["POST", "GET", "OPTIONS"])
def api_uploads(course_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"uploads": fetch_all("SELECT * FROM uploads WHERE course_id = ? ORDER BY upload_id", (course_id,))})
    user = staff_required(course_id)
    f = request.files.get("file")
    if not f:
        abort(400)
    upload_dir = ensure_upload_dir()
    original_name = secure_filename(f.filename or "upload.bin")
    storage_name = f"{datetime.now(timezone.utc).timestamp():.0f}_{original_name}"
    storage_path = os.path.join(upload_dir, storage_name)
    f.save(storage_path)
    upload_id = insert_and_return_id(
        "INSERT INTO uploads(course_id, uploaded_by, original_name, storage_path, created_at) VALUES(?,?,?,?,?)",
        (course_id, user["user_id"], original_name, storage_path, utcnow()),
    )
    return json_response({"upload_id": upload_id}, 201)


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>/download", methods=["GET", "OPTIONS"])
def api_upload_download(course_id: int, upload_id: int) -> Any:
    course_member_required(course_id)
    upload = fetch_one("SELECT * FROM uploads WHERE upload_id = ? AND course_id = ?", (upload_id, course_id))
    if not upload:
        abort(404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST", "GET", "OPTIONS"])
def api_submissions(course_id: int, assignment_id: int) -> Any:
    if request.method == "GET":
        staff_required(course_id)
        return json_response({"submissions": fetch_all("SELECT * FROM submissions WHERE course_id = ? AND assignment_id = ? ORDER BY submission_id", (course_id, assignment_id))})
    user = course_member_required(course_id)
    payload = request.get_json(silent=True) or {}
    submission_id = insert_and_return_id(
        "INSERT OR REPLACE INTO submissions(assignment_id, course_id, student_id, content_text, attachment_upload_id, created_at, updated_at) VALUES(?,?,?,?,?,?,?)",
        (
            assignment_id,
            course_id,
            user["user_id"],
            str(payload.get("content_text", "")),
            payload.get("attachment_upload_id"),
            utcnow(),
            utcnow(),
        ),
    )
    return json_response({"submission_id": submission_id}, 201)


@app.route("/api/my/submissions", methods=["GET", "OPTIONS"])
def api_my_submissions() -> Any:
    user = login_required_json()
    if isinstance(user, Response):
        return user
    return json_response({"submissions": fetch_all("SELECT * FROM submissions WHERE student_id = ? ORDER BY submission_id", (user["user_id"],))})


@app.route("/api/courses/<int:course_id>/questions", methods=["POST", "GET", "OPTIONS"])
def api_questions(course_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"questions": fetch_all("SELECT * FROM questions WHERE course_id = ? ORDER BY question_id", (course_id,))})
    user = staff_required(course_id)
    payload = request.get_json(silent=True) or {}
    options_json = serialize_if_needed(payload.get("options_json"))
    answer_json = serialize_if_needed(payload.get("answer_json"))
    question_id = insert_and_return_id(
        "INSERT INTO questions(course_id, created_by, qtype, prompt, options_json, answer_json, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?)",
        (course_id, user["user_id"], str(payload.get("qtype", "")), str(payload.get("prompt", "")), options_json, answer_json, utcnow(), utcnow()),
    )
    return json_response({"question_id": question_id}, 201)


@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["GET", "PUT", "PATCH", "OPTIONS"])
def api_question_detail(course_id: int, question_id: int) -> Any:
    course_member_required(course_id)
    question = fetch_one("SELECT * FROM questions WHERE question_id = ? AND course_id = ?", (question_id, course_id))
    if not question:
        abort(404)
    if request.method in {"PUT", "PATCH"}:
        payload = request.get_json(silent=True) or {}
        qtype = str(payload.get("qtype", question["qtype"]))
        prompt = str(payload.get("prompt", question["prompt"]))
        options_json = serialize_if_needed(payload.get("options_json", question["options_json"]))
        answer_json = serialize_if_needed(payload.get("answer_json", question["answer_json"]))
        with get_conn() as conn:
            conn.execute(
                "UPDATE questions SET qtype = ?, prompt = ?, options_json = ?, answer_json = ?, updated_at = ? WHERE question_id = ? AND course_id = ?",
                (qtype, prompt, options_json, answer_json, utcnow(), question_id, course_id),
            )
            conn.commit()
        return json_response({"question_id": question_id})
    return json_response({"question": question})


@app.route("/api/courses/<int:course_id>/quizzes", methods=["POST", "GET", "OPTIONS"])
def api_quizzes(course_id: int) -> Any:
    if request.method == "GET":
        course_member_required(course_id)
        return json_response({"quizzes": fetch_all("SELECT * FROM quizzes WHERE course_id = ? ORDER BY quiz_id", (course_id,))})
    user = staff_required(course_id)
    payload = request.get_json(silent=True) or {}
    quiz_id = insert_and_return_id(
        "INSERT INTO quizzes(course_id, created_by, title, description, open_at, due_at, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?)",
        (
            course_id,
            user["user_id"],
            str(payload.get("title", "")),
            str(payload.get("description", "")),
            serialize_if_needed(payload.get("open_at")),
            serialize_if_needed(payload.get("due_at")),
            utcnow(),
            utcnow(),
        ),
    )
    return json_response({"quiz_id": quiz_id}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["GET", "PUT", "PATCH", "OPTIONS"])
def api_quiz_detail(course_id: int, quiz_id: int) -> Any:
    course_member_required(course_id)
    quiz = fetch_one("SELECT * FROM quizzes WHERE quiz_id = ? AND course_id = ?", (quiz_id, course_id))
    if not quiz:
        abort(404)
    if request.method in {"PUT", "PATCH"}:
        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", quiz["title"]))
        description = str(payload.get("description", quiz["description"]))
        open_at = serialize_if_needed(payload.get("open_at", quiz["open_at"]))
        due_at = serialize_if_needed(payload.get("due_at", quiz["due_at"]))
        with get_conn() as conn:
            conn.execute(
                "UPDATE quizzes SET title = ?, description = ?, open_at = ?, due_at = ?, updated_at = ? WHERE quiz_id = ? AND course_id = ?",
                (title, description, open_at, due_at, utcnow(), quiz_id, course_id),
            )
            conn.commit()
        return json_response({"quiz_id": quiz_id})
    return json_response({"quiz": quiz})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST", "PUT", "PATCH", "OPTIONS"])
def api_quiz_questions_add(course_id: int, quiz_id: int) -> Any:
    staff_required(course_id)
    payload = request.get_json(silent=True) or {}
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO quiz_questions(quiz_id, question_id, points, position) VALUES(?,?,?,?)",
            (quiz_id, int(payload.get("question_id", 0)), int(payload.get("points", 1)), int(payload.get("position", 1))),
        )
        conn.commit()
    return json_response({"ok": True}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start", methods=["POST", "OPTIONS"])
def api_start_attempt(course_id: int, quiz_id: int) -> Any:
    user = course_member_required(course_id)
    attempt_id = insert_and_return_id(
        "INSERT INTO quiz_attempts(quiz_id, course_id, student_id, started_at, submitted_at) VALUES(?,?,?,?,NULL)",
        (quiz_id, course_id, user["user_id"], utcnow()),
    )
    return json_response({"attempt_id": attempt_id}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST", "PUT", "PATCH", "OPTIONS"])
def api_answer_question(course_id: int, quiz_id: int, attempt_id: int) -> Any:
    course_member_required(course_id)
    payload = request.get_json(silent=True) or {}
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO quiz_answers(attempt_id, question_id, answer_json, created_at) VALUES(?,?,?,?)",
            (attempt_id, int(payload.get("question_id", 0)), serialize_if_needed(payload.get("answer_json")) or "null", utcnow()),
        )
        conn.commit()
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST", "OPTIONS"])
def api_submit_attempt(course_id: int, quiz_id: int, attempt_id: int) -> Any:
    course_member_required(course_id)
    with get_conn() as conn:
        conn.execute(
            "UPDATE quiz_attempts SET submitted_at = ? WHERE attempt_id = ? AND quiz_id = ? AND course_id = ?",
            (utcnow(), attempt_id, quiz_id, course_id),
        )
        conn.commit()
    return json_response({"ok": True})


@app.route("/api/my/quizzes/attempts", methods=["GET", "OPTIONS"])
def api_my_attempts() -> Any:
    user = login_required_json()
    if isinstance(user, Response):
        return user
    return json_response({"attempts": fetch_all("SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY attempt_id", (user["user_id"],))})


if __name__ == "__main__":
    app.run(debug=True)