from __future__ import annotations

import json
import os
import sqlite3
from functools import wraps
from pathlib import Path
from typing import Any, Callable, TypeVar

from flask import Flask, abort, jsonify, redirect, render_template, request, send_file, session, url_for
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from db import DB_PATH, ensure_data_dirs
from repos import assignments_repo, auth_repo, courses_repo, memberships_repo, posts_repo, questions_repo, quizzes_repo, schema, submissions_repo, uploads_repo, users_repo

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")
F = TypeVar("F", bound=Callable[..., Any])


def now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.before_request
def bootstrap_db() -> None:
    ensure_data_dirs()
    schema.init_db()
    auth_repo.seed_admin()


def current_user() -> dict[str, Any] | None:
    uid = session.get("user_id")
    if not uid:
        return None
    user = users_repo.get_user_by_id(int(uid))
    return dict(user) if user else None


def login_user(user: sqlite3.Row | dict[str, Any]) -> None:
    session["user_id"] = int(user["user_id"])


def logout_user() -> None:
    session.clear()


def json_error(message: str, status: int = 400):
    return jsonify({"error": message}), status


def require_login(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any):
        if not current_user():
            if request.path.startswith("/api/"):
                return json_error("authentication required", 401)
            return redirect(url_for("login_get"))
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def is_staff_role(role: str | None) -> bool:
    return role in {"admin", "teacher", "assistant", "senior-assistant"}


def course_membership(course_id: int, user_id: int) -> sqlite3.Row | None:
    return memberships_repo.get_membership(course_id, user_id)


def require_course_member(func: F) -> F:
    @wraps(func)
    def wrapper(course_id: int, *args: Any, **kwargs: Any):
        user = current_user()
        if not user:
            return json_error("authentication required", 401) if request.path.startswith("/api/") else redirect(url_for("login_get"))
        membership = course_membership(course_id, int(user["user_id"]))
        if not membership and request.path.startswith("/api/"):
            return json_error("course membership required", 403)
        if not membership and not request.path.startswith("/api/"):
            abort(403)
        return func(course_id, *args, **kwargs)

    return wrapper  # type: ignore[return-value]


def require_staff(course_id: int) -> tuple[dict[str, Any], sqlite3.Row] | tuple[None, None]:
    user = current_user()
    if not user:
        return None, None
    membership = course_membership(course_id, int(user["user_id"]))
    if not membership:
        return None, None
    if not is_staff_role(str(membership["role_in_course"])):
        return None, None
    return user, membership


def wants_api() -> bool:
    return request.path.startswith("/api/")


def as_json(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row else None


@app.errorhandler(HTTPException)
def handle_http_exception(exc: HTTPException):
    if wants_api():
        return jsonify({"error": exc.description}), exc.code
    return exc


@app.get("/")
def index():
    return render_template("index.html", user=current_user(), courses=courses_repo.list_courses())


@app.get("/register")
def register_get():
    return render_template("auth/register.html", user=current_user())


@app.post("/register")
def register_post():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    display_name = request.form.get("display_name", "").strip()
    if not username or not password or not display_name:
        return json_error("missing fields") if wants_api() else render_template("auth/register.html", user=current_user(), error="Missing fields"), 400
    try:
        user = auth_repo.create_user(username, password, display_name)
    except ValueError as exc:
        return json_error(str(exc), 400) if wants_api() else render_template("auth/register.html", user=current_user(), error=str(exc)), 400
    login_user(user)
    payload = {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}
    return jsonify(payload), 201 if wants_api() else redirect(url_for("me_page"))


@app.post("/api/auth/register")
def api_register():
    data = request.get_json(force=True, silent=True) or {}
    try:
        user = auth_repo.create_user(str(data.get("username", "")).strip(), str(data.get("password", "")), str(data.get("display_name", "")).strip())
    except ValueError as exc:
        return json_error(str(exc), 400)
    login_user(user)
    return jsonify({"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}), 201


@app.get("/login")
def login_get():
    return render_template("auth/login.html", user=current_user())


@app.post("/login")
def login_post():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    user = auth_repo.verify_login(username, password)
    if not user:
        return render_template("auth/login.html", user=current_user(), error="Invalid credentials"), 401
    login_user(user)
    return redirect(url_for("me_page"))


@app.post("/api/auth/login")
def api_login():
    data = request.get_json(force=True, silent=True) or {}
    user = auth_repo.verify_login(str(data.get("username", "")), str(data.get("password", "")))
    if not user:
        return json_error("invalid credentials", 401)
    login_user(user)
    return jsonify({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.post("/logout")
def logout_post():
    logout_user()
    return jsonify({"ok": True}) if wants_api() else redirect(url_for("index"))


@app.post("/api/auth/logout")
def api_logout():
    logout_user()
    return jsonify({"ok": True})


@app.get("/me")
@require_login
def me_page():
    return render_template("me.html", user=current_user())


@app.get("/api/auth/me")
@require_login
def api_me():
    user = current_user()
    return jsonify({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.get("/api/users")
@require_login
def api_users():
    return jsonify({"users": users_repo.list_users()})


@app.get("/admin/users")
@require_login
def admin_users_page():
    return render_template("users.html", user=current_user(), users=users_repo.list_users())


@app.get("/courses")
@require_login
def courses_page():
    return render_template("courses/list.html", user=current_user(), courses=courses_repo.list_courses())


@app.post("/api/courses")
@require_login
def api_create_course():
    data = request.get_json(force=True, silent=True) or {}
    user = current_user()
    course_id = courses_repo.create_course(str(data.get("title", "")).strip(), str(data.get("description", "")).strip(), int(user["user_id"]))
    memberships_repo.upsert_membership(course_id, int(user["user_id"]), "teacher")
    return jsonify({"course_id": course_id}), 201


@app.get("/courses/new")
@require_login
def course_new_page():
    return render_template("courses/form.html", user=current_user(), action=url_for("courses_create_html"), course=None)


@app.post("/courses")
@require_login
def courses_create_html():
    data = request.form
    user = current_user()
    course_id = courses_repo.create_course(data.get("title", "").strip(), data.get("description", "").strip(), int(user["user_id"]))
    memberships_repo.upsert_membership(course_id, int(user["user_id"]), "teacher")
    return redirect(url_for("course_detail_page", course_id=course_id))


@app.get("/api/courses")
@require_login
def api_list_courses():
    return jsonify({"courses": courses_repo.list_courses()})


@app.get("/courses/<int:course_id>")
@require_course_member
def course_detail_page(course_id: int):
    return render_template("courses/detail.html", user=current_user(), course=courses_repo.get_course(course_id))


@app.get("/api/courses/<int:course_id>")
@require_course_member
def api_get_course(course_id: int):
    course = courses_repo.get_course(course_id)
    if not course:
        return json_error("not found", 404)
    return jsonify({"course": course})


@app.put("/api/courses/<int:course_id>")
@require_login
def api_update_course(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    courses_repo.update_course(course_id, str(data.get("title", "")).strip(), str(data.get("description", "")).strip())
    return jsonify({"ok": True})


@app.post("/courses/<int:course_id>")
@require_login
def update_course_html(course_id: int):
    courses_repo.update_course(course_id, request.form.get("title", "").strip(), request.form.get("description", "").strip())
    return redirect(url_for("course_detail_page", course_id=course_id))


@app.post("/courses/<int:course_id>/delete")
@require_login
def delete_course_html(course_id: int):
    courses_repo.delete_course(course_id)
    return redirect(url_for("courses_page"))


@app.delete("/api/courses/<int:course_id>")
@require_login
def api_delete_course(course_id: int):
    courses_repo.delete_course(course_id)
    return jsonify({"ok": True})


@app.get("/courses/<int:course_id>/members")
@require_course_member
def members_page(course_id: int):
    return render_template("members/list.html", user=current_user(), course_id=course_id, members=memberships_repo.list_members(course_id))


@app.get("/api/courses/<int:course_id>/members")
@require_course_member
def api_members(course_id: int):
    return jsonify({"members": memberships_repo.list_members(course_id)})


@app.get("/memberships")
@require_login
def my_memberships_page():
    user = current_user()
    return render_template("memberships.html", user=user, memberships=memberships_repo.list_memberships_for_user(int(user["user_id"])))


@app.get("/api/memberships")
@require_login
def api_my_memberships():
    user = current_user()
    return jsonify({"memberships": memberships_repo.list_memberships_for_user(int(user["user_id"]))})


@app.post("/api/courses/<int:course_id>/members")
@require_login
def api_add_member(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    membership_id = memberships_repo.upsert_membership(course_id, int(data.get("user_id")), str(data.get("role_in_course", "student")))
    return jsonify({"membership_id": membership_id}), 201


@app.post("/courses/<int:course_id>/members")
@require_login
def add_member_html(course_id: int):
    membership_id = memberships_repo.upsert_membership(course_id, int(request.form.get("user_id", "0")), request.form.get("role_in_course", "student"))
    return redirect(url_for("members_page", course_id=course_id))


@app.put("/api/courses/<int:course_id>/members/<int:membership_id>")
@require_login
def api_update_member(course_id: int, membership_id: int):
    data = request.get_json(force=True, silent=True) or {}
    memberships_repo.update_membership_role(membership_id, str(data.get("role_in_course", "student")))
    return jsonify({"ok": True})


@app.post("/courses/<int:course_id>/members/<int:membership_id>")
@require_login
def update_member_html(course_id: int, membership_id: int):
    memberships_repo.update_membership_role(membership_id, request.form.get("role_in_course", "student"))
    return redirect(url_for("members_page", course_id=course_id))


@app.delete("/api/courses/<int:course_id>/members/<int:membership_id>")
@require_login
def api_remove_member(course_id: int, membership_id: int):
    memberships_repo.delete_membership(membership_id)
    return jsonify({"ok": True})


@app.post("/courses/<int:course_id>/members/<int:membership_id>/delete")
@require_login
def remove_member_html(course_id: int, membership_id: int):
    memberships_repo.delete_membership(membership_id)
    return redirect(url_for("members_page", course_id=course_id))


@app.get("/courses/<int:course_id>/posts")
@require_course_member
def posts_page(course_id: int):
    return render_template("posts/list.html", user=current_user(), course_id=course_id, posts=posts_repo.list_posts(course_id))


@app.get("/api/courses/<int:course_id>/posts")
@require_course_member
def api_list_posts(course_id: int):
    return jsonify({"posts": posts_repo.list_posts(course_id)})


@app.post("/api/courses/<int:course_id>/posts")
@require_login
def api_create_post(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    user = current_user()
    post_id = posts_repo.create_post(course_id, int(user["user_id"]), str(data.get("title", "")), str(data.get("body", "")))
    return jsonify({"post_id": post_id}), 201


@app.get("/courses/<int:course_id>/posts/new")
@require_login
def new_post_page(course_id: int):
    return render_template("posts/form.html", user=current_user(), course_id=course_id, action=url_for("create_post_html", course_id=course_id), post=None)


@app.post("/courses/<int:course_id>/posts")
@require_login
def create_post_html(course_id: int):
    user = current_user()
    posts_repo.create_post(course_id, int(user["user_id"]), request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("posts_page", course_id=course_id))


@app.get("/courses/<int:course_id>/posts/<int:post_id>")
@require_course_member
def get_post_page(course_id: int, post_id: int):
    return render_template("posts/detail.html", user=current_user(), post=posts_repo.get_post(post_id), comments=posts_repo.list_comments(course_id, post_id), course_id=course_id)


@app.get("/api/courses/<int:course_id>/posts/<int:post_id>")
@require_course_member
def api_get_post(course_id: int, post_id: int):
    return jsonify({"post": posts_repo.get_post(post_id)})


@app.put("/api/courses/<int:course_id>/posts/<int:post_id>")
@require_login
def api_update_post(course_id: int, post_id: int):
    data = request.get_json(force=True, silent=True) or {}
    posts_repo.update_post(post_id, str(data.get("title", "")), str(data.get("body", "")))
    return jsonify({"ok": True})


@app.post("/courses/<int:course_id>/posts/<int:post_id>")
@require_login
def update_post_html(course_id: int, post_id: int):
    posts_repo.update_post(post_id, request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.delete("/api/courses/<int:course_id>/posts/<int:post_id>")
@require_login
def api_delete_post(course_id: int, post_id: int):
    posts_repo.delete_post(post_id)
    return jsonify({"ok": True})


@app.post("/courses/<int:course_id>/posts/<int:post_id>/delete")
@require_login
def delete_post_html(course_id: int, post_id: int):
    posts_repo.delete_post(post_id)
    return redirect(url_for("posts_page", course_id=course_id))


@app.post("/api/courses/<int:course_id>/posts/<int:post_id>/comments")
@require_login
def api_create_comment(course_id: int, post_id: int):
    data = request.get_json(force=True, silent=True) or {}
    user = current_user()
    comment_id = posts_repo.create_comment(course_id, post_id, int(user["user_id"]), str(data.get("body", "")))
    return jsonify({"comment_id": comment_id}), 201


@app.get("/api/courses/<int:course_id>/posts/<int:post_id>/comments")
@require_course_member
def api_list_comments(course_id: int, post_id: int):
    return jsonify({"comments": posts_repo.list_comments(course_id, post_id)})


@app.post("/courses/<int:course_id>/posts/<int:post_id>/comments")
@require_login
def create_comment_html(course_id: int, post_id: int):
    user = current_user()
    posts_repo.create_comment(course_id, post_id, int(user["user_id"]), request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.get("/api/courses/<int:course_id>/search/posts")
@require_course_member
def api_search_posts(course_id: int):
    return jsonify({"results": posts_repo.search_posts(course_id, request.args.get("keyword", ""))})


@app.get("/api/courses/<int:course_id>/search/comments")
@require_course_member
def api_search_comments(course_id: int):
    return jsonify({"results": posts_repo.search_comments(course_id, request.args.get("keyword", ""))})


@app.get("/courses/<int:course_id>/assignments")
@require_course_member
def assignments_page(course_id: int):
    return render_template("assignments/list.html", user=current_user(), course_id=course_id, assignments=assignments_repo.list_assignments(course_id))


@app.post("/api/courses/<int:course_id>/assignments")
@require_login
def api_create_assignment(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    user = current_user()
    assignment_id = assignments_repo.create_assignment(course_id, int(user["user_id"]), str(data.get("title", "")), str(data.get("description", "")), data.get("due_at"))
    return jsonify({"assignment_id": assignment_id}), 201


@app.get("/api/courses/<int:course_id>/assignments")
@require_course_member
def api_list_assignments(course_id: int):
    return jsonify({"assignments": assignments_repo.list_assignments(course_id)})


@app.get("/api/courses/<int:course_id>/assignments/<int:assignment_id>")
@require_course_member
def api_get_assignment(course_id: int, assignment_id: int):
    return jsonify({"assignment": assignments_repo.get_assignment(assignment_id)})


@app.post("/courses/<int:course_id>/assignments")
@require_login
def create_assignment_html(course_id: int):
    user = current_user()
    assignments_repo.create_assignment(course_id, int(user["user_id"]), request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at"))
    return redirect(url_for("assignments_page", course_id=course_id))


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>")
@require_course_member
def assignment_detail_page(course_id: int, assignment_id: int):
    return render_template("assignments/detail.html", user=current_user(), assignment=assignments_repo.get_assignment(assignment_id), course_id=course_id)


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@require_login
def submissions_page(course_id: int, assignment_id: int):
    user = current_user()
    return render_template("submissions/list.html", user=user, submissions=submissions_repo.list_submissions_for_assignment(assignment_id), course_id=course_id, assignment_id=assignment_id)


@app.post("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@require_login
def api_create_submission(course_id: int, assignment_id: int):
    data = request.get_json(force=True, silent=True) or {}
    user = current_user()
    sid = submissions_repo.create_or_update_submission(assignment_id, course_id, int(user["user_id"]), str(data.get("content_text", "")), data.get("attachment_upload_id"))
    return jsonify({"submission_id": sid}), 201


@app.get("/api/my/submissions")
@require_login
def api_my_submissions():
    user = current_user()
    return jsonify({"submissions": submissions_repo.list_my_submissions(int(user["user_id"]))})


@app.get("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@require_login
def api_list_assignment_submissions(course_id: int, assignment_id: int):
    return jsonify({"submissions": submissions_repo.list_submissions_for_assignment(assignment_id)})


@app.post("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>")
@require_login
def api_update_submission(course_id: int, assignment_id: int, submission_id: int):
    data = request.get_json(force=True, silent=True) or {}
    submissions_repo.update_submission(submission_id, str(data.get("content_text", "")), data.get("attachment_upload_id"))
    return jsonify({"ok": True})


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>/submit")
@require_login
def submission_form_page(course_id: int, assignment_id: int):
    return render_template("submissions/form.html", user=current_user(), course_id=course_id, assignment_id=assignment_id)


@app.post("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@require_login
def create_submission_html(course_id: int, assignment_id: int):
    user = current_user()
    submissions_repo.create_or_update_submission(assignment_id, course_id, int(user["user_id"]), request.form.get("content_text", ""), request.form.get("attachment_upload_id"))
    return redirect(url_for("assignment_detail_page", course_id=course_id, assignment_id=assignment_id))


@app.get("/courses/<int:course_id>/uploads")
@require_course_member
def uploads_page(course_id: int):
    return render_template("uploads/list.html", user=current_user(), uploads=uploads_repo.list_uploads(course_id), course_id=course_id)


@app.post("/api/courses/<int:course_id>/uploads")
@require_login
def api_upload(course_id: int):
    f = request.files.get("file")
    if not f:
        return json_error("missing file", 400)
    upload_id = uploads_repo.save_upload(course_id, int(current_user()["user_id"]), f)
    return jsonify({"upload_id": upload_id}), 201


@app.get("/api/courses/<int:course_id>/uploads")
@require_course_member
def api_list_uploads(course_id: int):
    return jsonify({"uploads": uploads_repo.list_uploads(course_id)})


@app.get("/api/courses/<int:course_id>/uploads/<int:upload_id>/download")
@require_course_member
def api_download_upload(course_id: int, upload_id: int):
    upload = uploads_repo.get_upload(upload_id)
    if not upload:
        return json_error("not found", 404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.post("/api/courses/<int:course_id>/uploads/<int:upload_id>/delete")
@app.delete("/api/courses/<int:course_id>/uploads/<int:upload_id>")
@require_login
def api_delete_upload(course_id: int, upload_id: int):
    uploads_repo.delete_upload(upload_id)
    return jsonify({"ok": True})


@app.post("/courses/<int:course_id>/uploads")
@require_login
def upload_html(course_id: int):
    f = request.files.get("file")
    if f:
        uploads_repo.save_upload(course_id, int(current_user()["user_id"]), f)
    return redirect(url_for("uploads_page", course_id=course_id))


@app.get("/courses/<int:course_id>/uploads/<int:upload_id>/download")
@require_course_member
def download_upload_html(course_id: int, upload_id: int):
    upload = uploads_repo.get_upload(upload_id)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.get("/courses/<int:course_id>/questions")
@require_course_member
def questions_page(course_id: int):
    return render_template("questions/list.html", user=current_user(), questions=questions_repo.list_questions(course_id), course_id=course_id)


@app.post("/api/courses/<int:course_id>/questions")
@require_login
def api_create_question(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    question_id = questions_repo.create_question(course_id, int(current_user()["user_id"]), str(data.get("qtype", "")), str(data.get("prompt", "")), data.get("options_json"), data.get("answer_json"))
    return jsonify({"question_id": question_id}), 201


@app.get("/api/courses/<int:course_id>/questions")
@require_course_member
def api_list_questions(course_id: int):
    return jsonify({"questions": questions_repo.list_questions(course_id)})


@app.get("/api/courses/<int:course_id>/questions/<int:question_id>")
@require_course_member
def api_get_question(course_id: int, question_id: int):
    return jsonify({"question": questions_repo.get_question(question_id)})


@app.post("/courses/<int:course_id>/questions")
@require_login
def create_question_html(course_id: int):
    questions_repo.create_question(course_id, int(current_user()["user_id"]), request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json"), request.form.get("answer_json"))
    return redirect(url_for("questions_page", course_id=course_id))


@app.get("/courses/<int:course_id>/quizzes")
@require_course_member
def quizzes_page(course_id: int):
    return render_template("quizzes/list.html", user=current_user(), quizzes=quizzes_repo.list_quizzes(course_id), course_id=course_id)


@app.post("/api/courses/<int:course_id>/quizzes")
@require_login
def api_create_quiz(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    quiz_id = quizzes_repo.create_quiz(course_id, int(current_user()["user_id"]), str(data.get("title", "")), str(data.get("description", "")), data.get("open_at"), data.get("due_at"))
    return jsonify({"quiz_id": quiz_id}), 201


@app.get("/api/courses/<int:course_id>/quizzes")
@require_course_member
def api_list_quizzes(course_id: int):
    return jsonify({"quizzes": quizzes_repo.list_quizzes(course_id)})


@app.get("/api/courses/<int:course_id>/quizzes/<int:quiz_id>")
@require_course_member
def api_get_quiz(course_id: int, quiz_id: int):
    return jsonify({"quiz": quizzes_repo.get_quiz(quiz_id)})


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions")
@require_login
def api_configure_quiz_question(course_id: int, quiz_id: int):
    data = request.get_json(force=True, silent=True) or {}
    quizzes_repo.upsert_quiz_question(quiz_id, int(data.get("question_id")), int(data.get("points", 1)), int(data.get("position", 1)))
    return jsonify({"ok": True})


@app.delete("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>")
@require_login
def api_delete_quiz_question(course_id: int, quiz_id: int, question_id: int):
    quizzes_repo.delete_quiz_question(quiz_id, question_id)
    return jsonify({"ok": True})


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start")
@require_login
def api_start_attempt(course_id: int, quiz_id: int):
    user = current_user()
    attempt_id = quizzes_repo.start_attempt(quiz_id, course_id, int(user["user_id"]))
    return jsonify({"attempt_id": attempt_id}), 201


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers")
@require_login
def api_answer_question(course_id: int, quiz_id: int, attempt_id: int):
    data = request.get_json(force=True, silent=True) or {}
    quizzes_repo.upsert_answer(attempt_id, int(data.get("question_id")), data.get("answer_json"))
    return jsonify({"ok": True})


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit")
@require_login
def api_submit_attempt(course_id: int, quiz_id: int, attempt_id: int):
    quizzes_repo.submit_attempt(attempt_id)
    return jsonify({"ok": True})


@app.get("/api/my/quizzes/attempts")
@require_login
def api_my_attempts():
    user = current_user()
    return jsonify({"attempts": quizzes_repo.list_my_attempts(int(user["user_id"]))})


@app.get("/my/submissions")
@require_login
def my_submissions_page():
    user = current_user()
    return render_template("submissions/list.html", user=user, submissions=submissions_repo.list_my_submissions(int(user["user_id"])), course_id=None, assignment_id=None)


@app.get("/my/quizzes")
@require_login
def my_quizzes_page():
    user = current_user()
    return render_template("quizzes/attempts.html", user=user, attempts=quizzes_repo.list_my_attempts(int(user["user_id"])))


if __name__ == "__main__":
    app.run(debug=True)