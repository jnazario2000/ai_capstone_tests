from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

from flask import Flask, Response, abort, g, jsonify, redirect, render_template, request, send_file, session, url_for
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

from db import ensure_data_dirs
from repos import schema
from repos.assignments_repo import (
    create_assignment,
    delete_assignment,
    get_assignment,
    list_assignments,
    update_assignment,
)
from repos.auth_repo import create_user, get_user_by_id, get_user_by_username, list_users
from repos.comments_repo import (
    create_comment,
    delete_comment,
    get_comment,
    list_comments,
    update_comment,
)
from repos.courses_repo import (
    create_course,
    delete_course,
    get_course,
    list_courses,
    update_course,
)
from repos.memberships_repo import (
    add_or_replace_membership,
    delete_membership,
    get_membership,
    get_membership_by_course_and_user,
    list_course_members,
    list_user_memberships,
)
from repos.posts_repo import (
    create_post,
    delete_post,
    get_post,
    list_posts,
    update_post,
)
from repos.questions_repo import (
    create_question,
    delete_question,
    get_question,
    list_questions,
    update_question,
)
from repos.quizzes_repo import (
    add_quiz_question,
    create_quiz,
    delete_quiz,
    get_quiz,
    list_quiz_questions,
    list_quizzes,
    remove_quiz_question,
    update_quiz,
)
from repos.quiz_attempts_repo import (
    create_attempt,
    create_or_replace_answer,
    get_attempt,
    list_my_attempts,
    submit_attempt,
)
from repos.submissions_repo import (
    create_submission,
    get_submission,
    list_assignment_submissions,
    list_my_submissions,
    update_submission,
)
from repos.uploads_repo import delete_upload, get_upload, list_uploads, save_upload

app = Flask(__name__)
app.secret_key = os.environ.get("EDUCOLLAB_SECRET_KEY", "dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def jsonable(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


@app.before_request
def bootstrap() -> None:
    ensure_data_dirs()
    schema.init_db()
    schema.seed_admin()
    g.user = current_user()


@app.context_processor
def inject_user() -> dict[str, Any]:
    return {"current_user": getattr(g, "user", None)}


def current_user() -> dict[str, Any] | None:
    uid = session.get("user_id")
    if not uid:
        return None
    return get_user_by_id(int(uid))


def login_user(user: dict[str, Any]) -> None:
    session["user_id"] = user["user_id"]


def logout_user() -> None:
    session.clear()


def wants_json() -> bool:
    return request.path.startswith("/api/") or "application/json" in request.headers.get("Accept", "")


def api_error(message: str, status: int = 400) -> Response:
    resp = jsonify({"error": message})
    resp.status_code = status
    return resp


def require_login() -> dict[str, Any] | Response:
    user = current_user()
    if not user:
        if wants_json():
            return api_error("authentication required", 401)
        return redirect(url_for("login"))
    return user


def course_member_role(course_id: int, user_id: int) -> str | None:
    member = get_membership_by_course_and_user(course_id, user_id)
    return member["role_in_course"] if member else None


def require_course_member(course_id: int) -> dict[str, Any] | Response:
    user = require_login()
    if isinstance(user, Response):
        return user
    if course_member_role(course_id, user["user_id"]) is None and user["username"] != "admin":
        return api_error("course membership required", 403) if wants_json() else abort(403)
    return user


def require_staff(course_id: int) -> dict[str, Any] | Response:
    user = require_login()
    if isinstance(user, Response):
        return user
    role = course_member_role(course_id, user["user_id"])
    if user["username"] != "admin" and role not in {"teacher", "assistant", "senior-assistant"}:
        return api_error("staff role required", 403) if wants_json() else abort(403)
    return user


def require_owner_or_staff_for_post(post_id: int, course_id: int) -> dict[str, Any] | Response:
    user = require_login()
    if isinstance(user, Response):
        return user
    post = get_post(post_id)
    if not post or post["course_id"] != course_id:
        return api_error("not found", 404) if wants_json() else abort(404)
    role = course_member_role(course_id, user["user_id"])
    if user["user_id"] != post["author_id"] and user["username"] != "admin" and role not in {
        "teacher",
        "assistant",
        "senior-assistant",
    }:
        return api_error("forbidden", 403) if wants_json() else abort(403)
    return user


def require_owner_or_staff_for_comment(comment_id: int, course_id: int) -> dict[str, Any] | Response:
    user = require_login()
    if isinstance(user, Response):
        return user
    comment = get_comment(comment_id)
    if not comment or comment["course_id"] != course_id:
        return api_error("not found", 404) if wants_json() else abort(404)
    role = course_member_role(course_id, user["user_id"])
    if user["user_id"] != comment["author_id"] and user["username"] != "admin" and role not in {
        "teacher",
        "assistant",
        "senior-assistant",
    }:
        return api_error("forbidden", 403) if wants_json() else abort(403)
    return user


def require_submission_owner_or_staff(course_id: int, submission_id: int) -> dict[str, Any] | Response:
    user = require_login()
    if isinstance(user, Response):
        return user
    submission = get_submission(submission_id)
    if not submission or submission["course_id"] != course_id:
        return api_error("not found", 404) if wants_json() else abort(404)
    role = course_member_role(course_id, user["user_id"])
    if user["user_id"] != submission["student_id"] and user["username"] != "admin" and role not in {
        "teacher",
        "assistant",
        "senior-assistant",
    }:
        return api_error("forbidden", 403) if wants_json() else abort(403)
    return user


def require_attempt_owner(course_id: int, attempt_id: int) -> dict[str, Any] | Response:
    user = require_login()
    if isinstance(user, Response):
        return user
    attempt = get_attempt(attempt_id)
    if not attempt or attempt["course_id"] != course_id:
        return api_error("not found", 404) if wants_json() else abort(404)
    if attempt["student_id"] != user["user_id"]:
        return api_error("forbidden", 403) if wants_json() else abort(403)
    return user


def parse_json_body() -> dict[str, Any]:
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form.to_dict()


def serialize_maybe_json(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value)


def response_payload(data: dict[str, Any], status: int = 200):
    return jsonify(data), status


def render_or_json(template_name: str, **context: Any):
    if wants_json():
        return jsonify(context)
    return render_template(template_name, **context)


@app.errorhandler(HTTPException)
def handle_http_exception(exc: HTTPException) -> Response:
    if wants_json():
        resp = jsonify({"error": exc.description})
        resp.status_code = exc.code or 500
        return resp
    response = exc.get_response()
    flask_response = app.response_class(
        response=response.get_data(),
        status=response.status_code,
        headers=response.headers,
    )
    return flask_response


@app.route("/")
def index():
    if current_user():
        return redirect(url_for("courses_page"))
    return "<!doctype html><html><body><h1>EduCollab</h1></body></html>"


@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip()
        if not username or not password or not display_name:
            return render_template("register.html", error="All fields are required.")
        if get_user_by_username(username):
            return render_template("register.html", error="Username already exists.")
        user_id = create_user(username, generate_password_hash(password), display_name)
        login_user(get_user_by_id(user_id))
        return redirect(url_for("me_page"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_user_by_username(username)
        if not user or not check_password_hash(user["password_hash"], password):
            return render_template("login.html", error="Invalid credentials.")
        login_user(user)
        return redirect(url_for("me_page"))
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout_page():
    logout_user()
    return redirect(url_for("index"))


@app.route("/me")
def me_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    memberships = list_user_memberships(user["user_id"])
    return render_template("me.html", user=user, memberships=memberships)


@app.route("/admin/users")
def admin_users_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    return render_template("users.html", users=list_users())


@app.route("/memberships")
def memberships_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    return render_template("memberships.html", memberships=list_user_memberships(user["user_id"]))


@app.route("/courses")
def courses_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    return render_template("courses.html", courses=list_courses(), user=user)


@app.route("/courses/new")
def new_course_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    return render_template("course_form.html", action=url_for("create_course_page"), course=None)


@app.route("/courses/<int:course_id>")
def course_detail_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    course = get_course(course_id)
    if not course:
        abort(404)
    return render_template("course_detail.html", course=course, user=user)


@app.route("/courses/<int:course_id>/edit")
def edit_course_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    course = get_course(course_id)
    if not course:
        abort(404)
    return render_template("course_form.html", action=url_for("update_course_page", course_id=course_id), course=course)


@app.route("/courses", methods=["POST"])
def create_course_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    cid = create_course(title, description, user["user_id"])
    return redirect(url_for("course_detail_page", course_id=cid))


@app.route("/courses/<int:course_id>", methods=["POST"])
def update_course_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    update_course(course_id, request.form.get("title", "").strip(), request.form.get("description", "").strip())
    return redirect(url_for("course_detail_page", course_id=course_id))


@app.route("/courses/<int:course_id>/delete", methods=["POST"])
def delete_course_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_course(course_id)
    return redirect(url_for("courses_page"))


@app.route("/courses/<int:course_id>/members")
def members_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("members.html", course_id=course_id, members=list_course_members(course_id))


@app.route("/courses/<int:course_id>/members/new")
def new_member_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("member_form.html", course_id=course_id, users=list_users())


@app.route("/courses/<int:course_id>/members", methods=["POST"])
def add_member_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    add_or_replace_membership(course_id, int(request.form.get("user_id", "0")), request.form.get("role_in_course", "student"))
    return redirect(url_for("members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>", methods=["POST"])
def update_member_page(course_id: int, membership_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    membership = get_membership(membership_id)
    if not membership or membership["course_id"] != course_id:
        abort(404)
    add_or_replace_membership(course_id, membership["user_id"], request.form.get("role_in_course", "student"))
    return redirect(url_for("members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>/delete", methods=["POST"])
def delete_member_page(course_id: int, membership_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_membership(membership_id)
    return redirect(url_for("members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts")
def posts_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("posts.html", course_id=course_id, posts=list_posts(course_id))


@app.route("/courses/<int:course_id>/posts/new")
def new_post_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("post_form.html", course_id=course_id, post=None, action=url_for("create_post_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts", methods=["POST"])
def create_post_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    pid = create_post(course_id, user["user_id"], request.form.get("title", "").strip(), request.form.get("body", "").strip())
    return redirect(url_for("get_post_page", course_id=course_id, post_id=pid))


@app.route("/courses/<int:course_id>/posts/<int:post_id>")
def get_post_page(course_id: int, post_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    post = get_post(post_id)
    if not post or post["course_id"] != course_id:
        abort(404)
    return render_template("post_detail.html", post=post, comments=list_comments(post_id), course_id=course_id)


@app.route("/courses/<int:course_id>/posts/<int:post_id>/edit")
def edit_post_page(course_id: int, post_id: int):
    user = require_owner_or_staff_for_post(post_id, course_id)
    if isinstance(user, Response):
        return user
    return render_template("post_form.html", course_id=course_id, post=get_post(post_id), action=url_for("update_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>", methods=["POST"])
def update_post_page(course_id: int, post_id: int):
    user = require_owner_or_staff_for_post(post_id, course_id)
    if isinstance(user, Response):
        return user
    update_post(post_id, request.form.get("title", "").strip(), request.form.get("body", "").strip())
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/delete", methods=["POST"])
def delete_post_page(course_id: int, post_id: int):
    user = require_owner_or_staff_for_post(post_id, course_id)
    if isinstance(user, Response):
        return user
    delete_post(post_id)
    return redirect(url_for("posts_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST"])
def create_comment_page(course_id: int, post_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    create_comment(post_id, course_id, user["user_id"], request.form.get("body", "").strip())
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["POST"])
def update_comment_page(course_id: int, post_id: int, comment_id: int):
    user = require_owner_or_staff_for_comment(comment_id, course_id)
    if isinstance(user, Response):
        return user
    update_comment(comment_id, request.form.get("body", "").strip())
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>/delete", methods=["POST"])
def delete_comment_page(course_id: int, post_id: int, comment_id: int):
    user = require_owner_or_staff_for_comment(comment_id, course_id)
    if isinstance(user, Response):
        return user
    delete_comment(comment_id)
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/search")
def search_posts_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    kw = request.args.get("keyword", "").strip().lower()
    results = [p for p in list_posts(course_id) if kw in p["title"].lower() or kw in p["body"].lower()]
    return render_template("search.html", course_id=course_id, results=results, kind="posts", keyword=kw)


@app.route("/courses/<int:course_id>/search/comments")
def search_comments_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    kw = request.args.get("keyword", "").strip().lower()
    results = [c for c in list_comments(None, course_id=course_id) if kw in c["body"].lower()]
    return render_template("search.html", course_id=course_id, results=results, kind="comments", keyword=kw)


@app.route("/courses/<int:course_id>/assignments")
def assignments_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("assignments.html", course_id=course_id, assignments=list_assignments(course_id))


@app.route("/courses/<int:course_id>/assignments/new")
def new_assignment_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("assignment_form.html", course_id=course_id, assignment=None, action=url_for("create_assignment_page", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments", methods=["POST"])
def create_assignment_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    aid = create_assignment(course_id, user["user_id"], request.form.get("title", "").strip(), request.form.get("description", "").strip(), request.form.get("due_at", "").strip() or None)
    return redirect(url_for("assignment_detail_page", course_id=course_id, assignment_id=aid))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>")
def assignment_detail_page(course_id: int, assignment_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    assignment = get_assignment(assignment_id)
    if not assignment or assignment["course_id"] != course_id:
        abort(404)
    return render_template("assignment_detail.html", assignment=assignment, course_id=course_id)


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/edit")
def edit_assignment_page(course_id: int, assignment_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("assignment_form.html", course_id=course_id, assignment=get_assignment(assignment_id), action=url_for("update_assignment_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["POST"])
def update_assignment_page(course_id: int, assignment_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    update_assignment(assignment_id, request.form.get("title", "").strip(), request.form.get("description", "").strip(), request.form.get("due_at", "").strip() or None)
    return redirect(url_for("assignment_detail_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/delete", methods=["POST"])
def delete_assignment_page(course_id: int, assignment_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_assignment(assignment_id)
    return redirect(url_for("assignments_page", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submit")
def submit_assignment_page(course_id: int, assignment_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("submission_form.html", course_id=course_id, assignment_id=assignment_id, action=url_for("create_submission_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST"])
def create_submission_page(course_id: int, assignment_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    attachment_raw = request.form.get("attachment_upload_id")
    attachment_upload_id = int(attachment_raw) if attachment_raw not in (None, "") else None
    sid = create_submission(
        assignment_id,
        course_id,
        user["user_id"],
        request.form.get("content_text", "").strip(),
        attachment_upload_id,
    )
    return redirect(url_for("my_submissions_page")) if not wants_json() else response_payload({"submission_id": sid}, 201)


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
def assignment_submissions_page(course_id: int, assignment_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("submissions.html", submissions=list_assignment_submissions(assignment_id), course_id=course_id)


@app.route("/my/submissions")
def my_submissions_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    return render_template("submissions.html", submissions=list_my_submissions(user["user_id"]), course_id=None)


@app.route("/courses/<int:course_id>/uploads")
def uploads_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("uploads.html", course_id=course_id, uploads=list_uploads(course_id))


@app.route("/courses/<int:course_id>/uploads/new")
def new_upload_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("upload_form.html", course_id=course_id)


@app.route("/courses/<int:course_id>/uploads", methods=["POST"])
def upload_file_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    upload = request.files.get("file")
    if not upload:
        return api_error("file required", 400) if wants_json() else abort(400)
    upload_id = save_upload(course_id, user["user_id"], upload)
    return response_payload({"upload_id": upload_id}, 201) if wants_json() else redirect(url_for("uploads_page", course_id=course_id))


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/download")
def download_upload_page(course_id: int, upload_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    upload = get_upload(upload_id)
    if not upload or upload["course_id"] != course_id:
        abort(404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/delete", methods=["POST"])
def delete_upload_page(course_id: int, upload_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_upload(upload_id)
    return redirect(url_for("uploads_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions")
def questions_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("questions.html", course_id=course_id, questions=list_questions(course_id))


@app.route("/courses/<int:course_id>/questions/new")
def new_question_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("question_form.html", course_id=course_id, question=None, action=url_for("create_question_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions", methods=["POST"])
def create_question_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    qid = create_question(course_id, user["user_id"], request.form.get("qtype", "").strip(), request.form.get("prompt", "").strip(), serialize_maybe_json(request.form.get("options_json")), serialize_maybe_json(request.form.get("answer_json")))
    return response_payload({"question_id": qid}, 201) if wants_json() else redirect(url_for("questions_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>")
def get_question_page(course_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    question = get_question(question_id)
    if not question or question["course_id"] != course_id:
        abort(404)
    return render_template("question_detail.html", question=question, course_id=course_id)


@app.route("/courses/<int:course_id>/questions/<int:question_id>/edit")
def edit_question_page(course_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("question_form.html", course_id=course_id, question=get_question(question_id), action=url_for("update_question_page", course_id=course_id, question_id=question_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>", methods=["POST"])
def update_question_page(course_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    update_question(question_id, request.form.get("qtype", "").strip(), request.form.get("prompt", "").strip(), serialize_maybe_json(request.form.get("options_json")), serialize_maybe_json(request.form.get("answer_json")))
    return redirect(url_for("get_question_page", course_id=course_id, question_id=question_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>/delete", methods=["POST"])
def delete_question_page(course_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_question(question_id)
    return redirect(url_for("questions_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes")
def quizzes_page(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    return render_template("quizzes.html", course_id=course_id, quizzes=list_quizzes(course_id))


@app.route("/courses/<int:course_id>/quizzes/new")
def new_quiz_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("quiz_form.html", course_id=course_id, quiz=None, action=url_for("create_quiz_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes", methods=["POST"])
def create_quiz_page(course_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    qzid = create_quiz(course_id, user["user_id"], request.form.get("title", "").strip(), request.form.get("description", "").strip(), request.form.get("open_at", "").strip() or None, request.form.get("due_at", "").strip() or None)
    return response_payload({"quiz_id": qzid}, 201) if wants_json() else redirect(url_for("quizzes_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>")
def get_quiz_page(course_id: int, quiz_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    quiz = get_quiz(quiz_id)
    if not quiz or quiz["course_id"] != course_id:
        abort(404)
    return render_template("quiz_detail.html", quiz=quiz, course_id=course_id, questions=list_quiz_questions(quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/edit")
def edit_quiz_page(course_id: int, quiz_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    return render_template("quiz_form.html", course_id=course_id, quiz=get_quiz(quiz_id), action=url_for("update_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["POST"])
def update_quiz_page(course_id: int, quiz_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    update_quiz(quiz_id, request.form.get("title", "").strip(), request.form.get("description", "").strip(), request.form.get("open_at", "").strip() or None, request.form.get("due_at", "").strip() or None)
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/delete", methods=["POST"])
def delete_quiz_page(course_id: int, quiz_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_quiz(quiz_id)
    return redirect(url_for("quizzes_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST"])
def add_quiz_question_page(course_id: int, quiz_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    add_quiz_question(quiz_id, int(request.form.get("question_id", "0")), int(request.form.get("points", "1")), int(request.form.get("position", "1")))
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>/delete", methods=["POST"])
def remove_quiz_question_page(course_id: int, quiz_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    remove_quiz_question(quiz_id, question_id)
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/start", methods=["POST"])
def start_attempt_page(course_id: int, quiz_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    attempt_id = create_attempt(quiz_id, course_id, user["user_id"])
    return response_payload({"attempt_id": attempt_id}, 201) if wants_json() else redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
def answer_question_page(course_id: int, quiz_id: int, attempt_id: int):
    user = require_attempt_owner(course_id, attempt_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    create_or_replace_answer(attempt_id, int(payload.get("question_id", 0)), serialize_maybe_json(payload.get("answer_json")) or "null")
    return response_payload({"ok": True})


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
def submit_attempt_page(course_id: int, quiz_id: int, attempt_id: int):
    user = require_attempt_owner(course_id, attempt_id)
    if isinstance(user, Response):
        return user
    submit_attempt(attempt_id)
    return response_payload({"ok": True})


@app.route("/my/quizzes")
def my_quizzes_page():
    user = require_login()
    if isinstance(user, Response):
        return user
    return render_template("attempts.html", attempts=list_my_attempts(user["user_id"]))


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    payload = parse_json_body()
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))
    display_name = str(payload.get("display_name", "")).strip()
    if not username or not password or not display_name:
        return api_error("missing fields", 400)
    if get_user_by_username(username):
        return api_error("username exists", 409)
    user_id = create_user(username, generate_password_hash(password), display_name)
    user = get_user_by_id(user_id)
    login_user(user)
    return response_payload({"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}, 201)


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    payload = parse_json_body()
    user = get_user_by_username(str(payload.get("username", "")).strip())
    if not user or not check_password_hash(user["password_hash"], str(payload.get("password", ""))):
        return api_error("invalid credentials", 401)
    login_user(user)
    return response_payload({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    logout_user()
    return response_payload({"ok": True})


@app.route("/api/auth/me")
def api_me():
    user = current_user()
    if not user:
        return api_error("authentication required", 401)
    return response_payload({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.route("/api/users")
def api_users():
    return response_payload({"users": [{"user_id": u["user_id"], "username": u["username"], "display_name": u["display_name"]} for u in list_users()]})


@app.route("/api/courses", methods=["GET", "POST"])
def api_courses():
    if request.method == "POST":
        user = require_login()
        if isinstance(user, Response):
            return user
        payload = parse_json_body()
        cid = create_course(str(payload.get("title", "")).strip(), str(payload.get("description", "")).strip(), user["user_id"])
        return response_payload({"course_id": cid}, 201)
    return response_payload({"courses": [dict(c) for c in list_courses()]})


@app.route("/api/courses/<int:course_id>", methods=["GET", "PUT", "DELETE"])
def api_course_detail(course_id: int):
    if request.method == "GET":
        course = get_course(course_id)
        return response_payload({"course": course}) if course else api_error("not found", 404)
    if request.method == "PUT":
        user = require_staff(course_id)
        if isinstance(user, Response):
            return user
        payload = parse_json_body()
        update_course(course_id, str(payload.get("title", "")).strip(), str(payload.get("description", "")).strip())
        return response_payload({"ok": True})
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_course(course_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/members", methods=["GET", "POST"])
def api_members(course_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"members": [{"membership_id": m["membership_id"], "user_id": m["user_id"], "role_in_course": m["role_in_course"]} for m in list_course_members(course_id)]})
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    mid = add_or_replace_membership(course_id, int(payload.get("user_id", 0)), str(payload.get("role_in_course", "student")))
    return response_payload({"membership_id": mid}, 201)


@app.route("/api/courses/<int:course_id>/members/<int:membership_id>", methods=["PUT", "DELETE"])
def api_member_detail(course_id: int, membership_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    if request.method == "PUT":
        payload = parse_json_body()
        membership = get_membership(membership_id)
        if not membership or membership["course_id"] != course_id:
            return api_error("not found", 404)
        add_or_replace_membership(course_id, membership["user_id"], str(payload.get("role_in_course", "student")))
        return response_payload({"ok": True})
    delete_membership(membership_id)
    return response_payload({"ok": True})


@app.route("/api/memberships")
def api_memberships():
    user = require_login()
    if isinstance(user, Response):
        return user
    return response_payload({"memberships": [dict(m) for m in list_user_memberships(user["user_id"])]})


@app.route("/api/courses/<int:course_id>/posts", methods=["GET", "POST"])
def api_posts(course_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"posts": [dict(p) for p in list_posts(course_id)]})
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    pid = create_post(course_id, user["user_id"], str(payload.get("title", "")).strip(), str(payload.get("body", "")).strip())
    return response_payload({"post_id": pid}, 201)


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["GET", "PUT", "DELETE"])
def api_post_detail(course_id: int, post_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        post = get_post(post_id)
        return response_payload({"post": post}) if post and post["course_id"] == course_id else api_error("not found", 404)
    user = require_owner_or_staff_for_post(post_id, course_id)
    if isinstance(user, Response):
        return user
    if request.method == "PUT":
        payload = parse_json_body()
        update_post(post_id, str(payload.get("title", "")).strip(), str(payload.get("body", "")).strip())
        return response_payload({"ok": True})
    delete_post(post_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["GET", "POST"])
def api_comments(course_id: int, post_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"comments": [dict(c) for c in list_comments(post_id)]})
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    cid = create_comment(post_id, course_id, user["user_id"], str(payload.get("body", "")).strip())
    return response_payload({"comment_id": cid}, 201)


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["PUT", "DELETE"])
def api_comment_detail(course_id: int, post_id: int, comment_id: int):
    user = require_owner_or_staff_for_comment(comment_id, course_id)
    if isinstance(user, Response):
        return user
    if request.method == "PUT":
        payload = parse_json_body()
        update_comment(comment_id, str(payload.get("body", "")).strip())
        return response_payload({"ok": True})
    delete_comment(comment_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/search/posts")
def api_search_posts(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    kw = request.args.get("keyword", "").strip().lower()
    results = [dict(p) for p in list_posts(course_id) if kw in p["title"].lower() or kw in p["body"].lower()]
    return response_payload({"results": results})


@app.route("/api/courses/<int:course_id>/search/comments")
def api_search_comments(course_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    kw = request.args.get("keyword", "").strip().lower()
    results = [dict(c) for c in list_comments(None, course_id=course_id) if kw in c["body"].lower()]
    return response_payload({"results": results})


@app.route("/api/courses/<int:course_id>/assignments", methods=["GET", "POST"])
def api_assignments(course_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"assignments": [dict(a) for a in list_assignments(course_id)]})
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    aid = create_assignment(course_id, user["user_id"], str(payload.get("title", "")).strip(), str(payload.get("description", "")).strip(), payload.get("due_at"))
    return response_payload({"assignment_id": aid}, 201)


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["GET", "PUT", "DELETE"])
def api_assignment_detail(course_id: int, assignment_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        assignment = get_assignment(assignment_id)
        return response_payload({"assignment": assignment}) if assignment and assignment["course_id"] == course_id else api_error("not found", 404)
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    if request.method == "PUT":
        payload = parse_json_body()
        update_assignment(assignment_id, str(payload.get("title", "")).strip(), str(payload.get("description", "")).strip(), payload.get("due_at"))
        return response_payload({"ok": True})
    delete_assignment(assignment_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/uploads", methods=["GET", "POST"])
def api_uploads(course_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"uploads": [dict(u) for u in list_uploads(course_id)]})
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    upload = request.files.get("file")
    if not upload:
        return api_error("file required", 400)
    upload_id = save_upload(course_id, user["user_id"], upload)
    return response_payload({"upload_id": upload_id}, 201)


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>/download")
def api_download_upload(course_id: int, upload_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    upload = get_upload(upload_id)
    if not upload or upload["course_id"] != course_id:
        return api_error("not found", 404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>", methods=["DELETE"])
def api_delete_upload(course_id: int, upload_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    delete_upload(upload_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["GET", "POST"])
def api_assignment_submissions(course_id: int, assignment_id: int):
    if request.method == "GET":
        user = require_staff(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"submissions": [dict(s) for s in list_assignment_submissions(assignment_id)]})
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    sid = create_submission(assignment_id, course_id, user["user_id"], str(payload.get("content_text", "")).strip(), payload.get("attachment_upload_id"))
    return response_payload({"submission_id": sid}, 201)


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>", methods=["PUT"])
def api_submission_update(course_id: int, assignment_id: int, submission_id: int):
    user = require_submission_owner_or_staff(course_id, submission_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    update_submission(submission_id, str(payload.get("content_text", "")).strip(), payload.get("attachment_upload_id"))
    return response_payload({"ok": True})


@app.route("/api/my/submissions")
def api_my_submissions():
    user = require_login()
    if isinstance(user, Response):
        return user
    return response_payload({"submissions": [dict(s) for s in list_my_submissions(user["user_id"])]})


@app.route("/api/courses/<int:course_id>/questions", methods=["GET", "POST"])
def api_questions(course_id: int):
    if request.method == "GET":
        user = require_staff(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"questions": [dict(q) for q in list_questions(course_id)]})
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    qid = create_question(course_id, user["user_id"], str(payload.get("qtype", "")).strip(), str(payload.get("prompt", "")).strip(), serialize_maybe_json(payload.get("options_json")), serialize_maybe_json(payload.get("answer_json")))
    return response_payload({"question_id": qid}, 201)


@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["GET", "PUT", "DELETE"])
def api_question_detail(course_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    if request.method == "GET":
        question = get_question(question_id)
        return response_payload({"question": question}) if question and question["course_id"] == course_id else api_error("not found", 404)
    if request.method == "PUT":
        payload = parse_json_body()
        update_question(question_id, str(payload.get("qtype", "")).strip(), str(payload.get("prompt", "")).strip(), serialize_maybe_json(payload.get("options_json")), serialize_maybe_json(payload.get("answer_json")))
        return response_payload({"ok": True})
    delete_question(question_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes", methods=["GET", "POST"])
def api_quizzes(course_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        return response_payload({"quizzes": [dict(q) for q in list_quizzes(course_id)]})
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    qzid = create_quiz(course_id, user["user_id"], str(payload.get("title", "")).strip(), str(payload.get("description", "")).strip(), payload.get("open_at"), payload.get("due_at"))
    return response_payload({"quiz_id": qzid}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["GET", "PUT", "DELETE"])
def api_quiz_detail(course_id: int, quiz_id: int):
    if request.method == "GET":
        user = require_course_member(course_id)
        if isinstance(user, Response):
            return user
        quiz = get_quiz(quiz_id)
        return response_payload({"quiz": quiz}) if quiz and quiz["course_id"] == course_id else api_error("not found", 404)
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    if request.method == "PUT":
        payload = parse_json_body()
        update_quiz(quiz_id, str(payload.get("title", "")).strip(), str(payload.get("description", "")).strip(), payload.get("open_at"), payload.get("due_at"))
        return response_payload({"ok": True})
    delete_quiz(quiz_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST"])
def api_quiz_questions(course_id: int, quiz_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    add_quiz_question(quiz_id, int(payload.get("question_id", 0)), int(payload.get("points", 1)), int(payload.get("position", 1)))
    return response_payload({"ok": True}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>", methods=["DELETE"])
def api_quiz_questions_delete(course_id: int, quiz_id: int, question_id: int):
    user = require_staff(course_id)
    if isinstance(user, Response):
        return user
    remove_quiz_question(quiz_id, question_id)
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start", methods=["POST"])
def api_start_attempt(course_id: int, quiz_id: int):
    user = require_course_member(course_id)
    if isinstance(user, Response):
        return user
    attempt_id = create_attempt(quiz_id, course_id, user["user_id"])
    return response_payload({"attempt_id": attempt_id}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
def api_attempt_answer(course_id: int, quiz_id: int, attempt_id: int):
    user = require_attempt_owner(course_id, attempt_id)
    if isinstance(user, Response):
        return user
    payload = parse_json_body()
    create_or_replace_answer(attempt_id, int(payload.get("question_id", 0)), serialize_maybe_json(payload.get("answer_json")) or "null")
    return response_payload({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
def api_attempt_submit(course_id: int, quiz_id: int, attempt_id: int):
    user = require_attempt_owner(course_id, attempt_id)
    if isinstance(user, Response):
        return user
    submit_attempt(attempt_id)
    return response_payload({"ok": True})


@app.route("/api/my/quizzes/attempts")
def api_my_attempts():
    user = require_login()
    if isinstance(user, Response):
        return user
    return response_payload({"attempts": [dict(a) for a in list_my_attempts(user["user_id"])]})


if __name__ == "__main__":
    app.run(debug=False)