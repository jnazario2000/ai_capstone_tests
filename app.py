from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from typing import Any, Callable, TypeVar

from flask import Flask, Response, flash, g, jsonify, redirect, render_template, request, send_file, session, url_for
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from db import DB_PATH, ensure_data_dirs, get_connection
from repos import assignments_repo, auth_repo, courses_repo, memberships_repo, posts_repo, questions_repo, quizzes_repo, schema, submissions_repo, uploads_repo, users_repo

app = Flask(__name__)
app.secret_key = os.environ.get("EDUCOLLAB_SECRET_KEY", "dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024

STUDENT_ROLES = {"student"}
STAFF_ROLES = {"admin", "teacher", "assistant", "senior-assistant"}
ALL_ROLES = STAFF_ROLES | STUDENT_ROLES
T = TypeVar("T", bound=Callable[..., Any])


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def init_db() -> None:
    ensure_data_dirs()
    schema.init_db()


def seed_admin() -> None:
    auth_repo.seed_default_admin()


@app.before_request
def _bootstrap_and_load_user() -> None:
    init_db()
    seed_admin()
    g.user = get_current_user()


def get_current_user() -> dict[str, Any] | None:
    user_id = session.get("user_id")
    if not user_id:
        return None
    return users_repo.get_user_by_id(int(user_id))


def login_user(user: dict[str, Any]) -> None:
    session["user_id"] = user["user_id"]
    session["username"] = user["username"]


def logout_user() -> None:
    session.clear()


def wants_json() -> bool:
    return request.path.startswith("/api/") or request.accept_mimetypes.best == "application/json"


def json_or_html(template: str, **context: Any):
    if wants_json():
        return jsonify(context)
    return render_template(template, **context)


def api_error(message: str, status: int = 400):
    return jsonify({"error": message}), status


def html_redirect(location: str, message: str | None = None):
    if message:
        flash(message)
    return redirect(location)


def login_required(fn: T) -> T:
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        if g.user is None:
            if request.path.startswith("/api/"):
                return api_error("unauthorized", 401)
            return redirect(url_for("login"))
        return fn(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def course_member_required(fn: T) -> T:
    @wraps(fn)
    def wrapper(course_id: int, *args: Any, **kwargs: Any):
        if g.user is None:
            return api_error("unauthorized", 401) if request.path.startswith("/api/") else redirect(url_for("login"))
        if not memberships_repo.is_member(course_id, g.user["user_id"]):
            return api_error("forbidden", 403)
        return fn(course_id, *args, **kwargs)

    return wrapper  # type: ignore[return-value]


def staff_required(course_id: int) -> bool:
    if g.user is None:
        return False
    role = memberships_repo.get_role(course_id, g.user["user_id"])
    return role in STAFF_ROLES


def can_manage_course(course_id: int) -> bool:
    return staff_required(course_id)


def can_manage_members(course_id: int) -> bool:
    return g.user is not None and memberships_repo.get_role(course_id, g.user["user_id"]) in {"admin", "teacher"}


def can_manage_posts(course_id: int) -> bool:
    return g.user is not None and memberships_repo.get_role(course_id, g.user["user_id"]) in ALL_ROLES


def can_manage_staff(course_id: int) -> bool:
    return g.user is not None and memberships_repo.get_role(course_id, g.user["user_id"]) in STAFF_ROLES


@app.route("/")
def index():
    if g.user:
        return redirect(url_for("courses_page"))
    return render_template("index.html", user=g.user)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip()
        if not username or not password or not display_name:
            return html_redirect(url_for("register"), "All fields required")
        try:
            user_id = auth_repo.register_user(username, password, display_name)
        except ValueError as exc:
            return html_redirect(url_for("register"), str(exc))
        user = users_repo.get_user_by_id(user_id)
        if user:
            login_user(user)
        return redirect(url_for("me"))
    return render_template("register.html", user=g.user)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = auth_repo.authenticate(username, password)
        if not user:
            return html_redirect(url_for("login"), "Invalid credentials")
        login_user(user)
        return redirect(url_for("me"))
    return render_template("login.html", user=g.user)


@app.route("/logout", methods=["POST"])
def logout():
    logout_user()
    if wants_json():
        return jsonify({"ok": True})
    return redirect(url_for("index"))


@app.route("/me")
@login_required
def me():
    return render_template("me.html", user=g.user)


@app.route("/memberships")
@login_required
def memberships_page():
    memberships = memberships_repo.list_memberships_for_user(g.user["user_id"])
    return render_template("memberships.html", user=g.user, memberships=memberships)


@app.route("/admin/users")
@login_required
def admin_users():
    return render_template("users.html", user=g.user, users=users_repo.list_users())


@app.route("/courses")
@login_required
def courses_page():
    return render_template("courses.html", user=g.user, courses=courses_repo.list_courses_visible_to_user(g.user["user_id"]))


@app.route("/courses/new", methods=["GET", "POST"])
@login_required
def create_course_page():
    if request.method == "POST":
        course_id = courses_repo.create_course(request.form.get("title", ""), request.form.get("description", ""), g.user["user_id"])
        memberships_repo.upsert_membership(course_id, g.user["user_id"], "teacher")
        return redirect(url_for("get_course_page", course_id=course_id))
    return render_template("course_form.html", user=g.user, course=None)


@app.route("/courses/<int:course_id>")
@login_required
@course_member_required
def get_course_page(course_id: int):
    return render_template("course_detail.html", user=g.user, course=courses_repo.get_course(course_id))


@app.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
@course_member_required
def update_course_page(course_id: int):
    if not can_manage_course(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        courses_repo.update_course(course_id, request.form.get("title", ""), request.form.get("description", ""))
        return redirect(url_for("get_course_page", course_id=course_id))
    return render_template("course_form.html", user=g.user, course=courses_repo.get_course(course_id))


@app.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
@course_member_required
def delete_course_page(course_id: int):
    if not can_manage_course(course_id):
        return api_error("forbidden", 403)
    courses_repo.delete_course(course_id)
    return redirect(url_for("courses_page"))


@app.route("/courses/<int:course_id>/members")
@login_required
@course_member_required
def list_members_page(course_id: int):
    return render_template("members.html", user=g.user, course=courses_repo.get_course(course_id), members=memberships_repo.list_members(course_id), users=users_repo.list_users())


@app.route("/courses/<int:course_id>/members/new", methods=["GET", "POST"])
@login_required
@course_member_required
def add_member_page(course_id: int):
    if not can_manage_members(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        memberships_repo.upsert_membership(course_id, int(request.form["user_id"]), request.form["role_in_course"])
        return redirect(url_for("list_members_page", course_id=course_id))
    return render_template("member_form.html", user=g.user, course=courses_repo.get_course(course_id), users=users_repo.list_users())


@app.route("/courses/<int:course_id>/members/<int:membership_id>", methods=["POST"])
@login_required
@course_member_required
def update_member_role_page(course_id: int, membership_id: int):
    if not can_manage_members(course_id):
        return api_error("forbidden", 403)
    memberships_repo.update_role(course_id, membership_id, request.form["role_in_course"])
    return redirect(url_for("list_members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>/delete", methods=["POST"])
@login_required
@course_member_required
def remove_member_page(course_id: int, membership_id: int):
    if not can_manage_members(course_id):
        return api_error("forbidden", 403)
    memberships_repo.delete_membership(course_id, membership_id)
    return redirect(url_for("list_members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts")
@login_required
@course_member_required
def list_posts_page(course_id: int):
    return render_template("posts.html", user=g.user, course=courses_repo.get_course(course_id), posts=posts_repo.list_posts(course_id))


@app.route("/courses/<int:course_id>/posts/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_post_page(course_id: int):
    if request.method == "POST":
        post_id = posts_repo.create_post(course_id, g.user["user_id"], request.form.get("title", ""), request.form.get("body", ""))
        return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))
    return render_template("post_form.html", user=g.user, course=courses_repo.get_course(course_id), post=None)


@app.route("/courses/<int:course_id>/posts/<int:post_id>")
@login_required
@course_member_required
def get_post_page(course_id: int, post_id: int):
    return render_template("post_detail.html", user=g.user, course=courses_repo.get_course(course_id), post=posts_repo.get_post(post_id), comments=posts_repo.list_comments(post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
@course_member_required
def update_post_page(course_id: int, post_id: int):
    post = posts_repo.get_post(post_id)
    if post["author_id"] != g.user["user_id"] and not can_manage_posts(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        posts_repo.update_post(post_id, request.form.get("title", ""), request.form.get("body", ""))
        return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))
    return render_template("post_form.html", user=g.user, course=courses_repo.get_course(course_id), post=post)


@app.route("/courses/<int:course_id>/posts/<int:post_id>/delete", methods=["POST"])
@login_required
@course_member_required
def delete_post_page(course_id: int, post_id: int):
    post = posts_repo.get_post(post_id)
    if post["author_id"] != g.user["user_id"] and not can_manage_posts(course_id):
        return api_error("forbidden", 403)
    posts_repo.delete_post(post_id)
    return redirect(url_for("list_posts_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST"])
@login_required
@course_member_required
def create_comment_page(course_id: int, post_id: int):
    comment_id = posts_repo.create_comment(post_id, course_id, g.user["user_id"], request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id) + f"#comment-{comment_id}")


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["POST"])
@login_required
@course_member_required
def update_comment_page(course_id: int, post_id: int, comment_id: int):
    comment = posts_repo.get_comment(comment_id)
    if comment["author_id"] != g.user["user_id"] and not can_manage_posts(course_id):
        return api_error("forbidden", 403)
    posts_repo.update_comment(comment_id, request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>/delete", methods=["POST"])
@login_required
@course_member_required
def delete_comment_page(course_id: int, post_id: int, comment_id: int):
    comment = posts_repo.get_comment(comment_id)
    if comment["author_id"] != g.user["user_id"] and not can_manage_posts(course_id):
        return api_error("forbidden", 403)
    posts_repo.delete_comment(comment_id)
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/search")
@app.route("/courses/<int:course_id>/search/posts")
@login_required
@course_member_required
def search_posts_page(course_id: int):
    keyword = request.args.get("keyword", "")
    return render_template("search.html", user=g.user, course=courses_repo.get_course(course_id), results=posts_repo.search_posts(course_id, keyword), kind="posts", keyword=keyword)


@app.route("/courses/<int:course_id>/search/comments")
@login_required
@course_member_required
def search_comments_page(course_id: int):
    keyword = request.args.get("keyword", "")
    return render_template("search.html", user=g.user, course=courses_repo.get_course(course_id), results=posts_repo.search_comments(course_id, keyword), kind="comments", keyword=keyword)


@app.route("/courses/<int:course_id>/assignments")
@login_required
@course_member_required
def list_assignments_page(course_id: int):
    return render_template("assignments.html", user=g.user, course=courses_repo.get_course(course_id), assignments=assignments_repo.list_assignments(course_id))


@app.route("/courses/<int:course_id>/assignments/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_assignment_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        assignment_id = assignments_repo.create_assignment(course_id, g.user["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
        return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))
    return render_template("assignment_form.html", user=g.user, course=courses_repo.get_course(course_id), assignment=None)


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
@course_member_required
def get_assignment_page(course_id: int, assignment_id: int):
    return render_template("assignment_detail.html", user=g.user, course=courses_repo.get_course(course_id), assignment=assignments_repo.get_assignment(assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/edit", methods=["GET", "POST"])
@login_required
@course_member_required
def update_assignment_page(course_id: int, assignment_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        assignments_repo.update_assignment(assignment_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
        return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))
    return render_template("assignment_form.html", user=g.user, course=courses_repo.get_course(course_id), assignment=assignments_repo.get_assignment(assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/delete", methods=["POST"])
@login_required
@course_member_required
def delete_assignment_page(course_id: int, assignment_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    assignments_repo.delete_assignment(assignment_id)
    return redirect(url_for("list_assignments_page", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submit", methods=["GET", "POST"])
@login_required
@course_member_required
def submit_assignment_page(course_id: int, assignment_id: int):
    if request.method == "POST":
        submissions_repo.upsert_submission(assignment_id, course_id, g.user["user_id"], request.form.get("content_text", ""), request.form.get("attachment_upload_id") or None)
        return redirect(url_for("my_submissions_page"))
    return render_template("submission_form.html", user=g.user, course=courses_repo.get_course(course_id), assignment=assignments_repo.get_assignment(assignment_id), submission=submissions_repo.get_my_submission(assignment_id, g.user["user_id"]))


@app.route("/my/submissions")
@login_required
def my_submissions_page():
    return render_template("submissions.html", user=g.user, submissions=submissions_repo.list_my_submissions(g.user["user_id"]))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
@course_member_required
def list_assignment_submissions_page(course_id: int, assignment_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    return render_template("submissions.html", user=g.user, submissions=submissions_repo.list_submissions_for_assignment(assignment_id))


@app.route("/courses/<int:course_id>/uploads")
@login_required
@course_member_required
def list_uploads_page(course_id: int):
    return render_template("uploads.html", user=g.user, course=courses_repo.get_course(course_id), uploads=uploads_repo.list_uploads(course_id))


@app.route("/courses/<int:course_id>/uploads/new", methods=["GET", "POST"])
@login_required
@course_member_required
def upload_file_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        file = request.files.get("file")
        if not file or not file.filename:
            return html_redirect(url_for("upload_file_page", course_id=course_id), "File required")
        upload_id = uploads_repo.save_upload(course_id, g.user["user_id"], file)
        return redirect(url_for("list_uploads_page", course_id=course_id))
    return render_template("upload_form.html", user=g.user, course=courses_repo.get_course(course_id))


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/download")
@login_required
@course_member_required
def download_upload_page(course_id: int, upload_id: int):
    upload = uploads_repo.get_upload(upload_id)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/delete", methods=["POST"])
@login_required
@course_member_required
def delete_upload_page(course_id: int, upload_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    uploads_repo.delete_upload(upload_id)
    return redirect(url_for("list_uploads_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions")
@login_required
@course_member_required
def list_questions_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    return render_template("questions.html", user=g.user, course=courses_repo.get_course(course_id), questions=questions_repo.list_questions(course_id))


@app.route("/courses/<int:course_id>/questions/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_question_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        qid = questions_repo.create_question(course_id, g.user["user_id"], request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json") or None, request.form.get("answer_json") or None)
        return redirect(url_for("get_question_page", course_id=course_id, question_id=qid))
    return render_template("question_form.html", user=g.user, course=courses_repo.get_course(course_id), question=None)


@app.route("/courses/<int:course_id>/questions/<int:question_id>")
@login_required
@course_member_required
def get_question_page(course_id: int, question_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    return render_template("question_detail.html", user=g.user, course=courses_repo.get_course(course_id), question=questions_repo.get_question(question_id))


@app.route("/courses/<int:course_id>/quizzes")
@login_required
@course_member_required
def list_quizzes_page(course_id: int):
    return render_template("quizzes.html", user=g.user, course=courses_repo.get_course(course_id), quizzes=quizzes_repo.list_quizzes(course_id))


@app.route("/courses/<int:course_id>/quizzes/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_quiz_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        quiz_id = quizzes_repo.create_quiz(course_id, g.user["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
        return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))
    return render_template("quiz_form.html", user=g.user, course=courses_repo.get_course(course_id), quiz=None)


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
@course_member_required
def get_quiz_page(course_id: int, quiz_id: int):
    return render_template("quiz_detail.html", user=g.user, course=courses_repo.get_course(course_id), quiz=quizzes_repo.get_quiz(quiz_id), quiz_questions=quizzes_repo.list_quiz_questions(quiz_id), questions=questions_repo.list_questions(course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["GET", "POST"])
@login_required
@course_member_required
def configure_quiz_questions_page(course_id: int, quiz_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        quizzes_repo.upsert_quiz_question(quiz_id, int(request.form["question_id"]), int(request.form["points"]), int(request.form["position"]))
        return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))
    return render_template("quiz_questions.html", user=g.user, course=courses_repo.get_course(course_id), quiz=quizzes_repo.get_quiz(quiz_id), quiz_questions=quizzes_repo.list_quiz_questions(quiz_id), questions=questions_repo.list_questions(course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/start", methods=["POST"])
@login_required
@course_member_required
def start_attempt_page(course_id: int, quiz_id: int):
    attempt_id = quizzes_repo.start_attempt(quiz_id, course_id, g.user["user_id"])
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id) + f"?attempt_id={attempt_id}")


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
@login_required
@course_member_required
def answer_question_page(course_id: int, quiz_id: int, attempt_id: int):
    quizzes_repo.save_answer(attempt_id, int(request.form["question_id"]), request.form.get("answer_json", "null"))
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
@login_required
@course_member_required
def submit_attempt_page(course_id: int, quiz_id: int, attempt_id: int):
    quizzes_repo.submit_attempt(attempt_id)
    return redirect(url_for("my_quiz_attempts_page"))


@app.route("/my/quizzes")
@login_required
def my_quiz_attempts_page():
    return render_template("attempts.html", user=g.user, attempts=quizzes_repo.list_my_attempts(g.user["user_id"]))


@app.errorhandler(404)
def not_found(_: Exception):
    if wants_json():
        return api_error("not found", 404)
    return render_template("404.html", user=g.user), 404


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(force=True, silent=True) or request.form
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    display_name = str(data.get("display_name", "")).strip()
    try:
        user_id = auth_repo.register_user(username, password, display_name)
    except ValueError as exc:
        return api_error(str(exc), 400)
    user = users_repo.get_user_by_id(user_id)
    if user:
        login_user(user)
    return jsonify({"user_id": user_id, "username": username, "display_name": display_name}), 201


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True, silent=True) or request.form
    user = auth_repo.authenticate(str(data.get("username", "")), str(data.get("password", "")))
    if not user:
        return api_error("invalid credentials", 401)
    login_user(user)
    return jsonify({"user": user})


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    logout_user()
    return jsonify({"ok": True})


@app.route("/api/auth/me")
@login_required
def api_me():
    return jsonify({"user": g.user})


@app.route("/api/users")
@login_required
def api_users():
    return jsonify({"users": users_repo.list_users()})


@app.route("/api/courses", methods=["GET", "POST"])
@login_required
def api_courses():
    if request.method == "POST":
        data = request.get_json(force=True, silent=True) or {}
        course_id = courses_repo.create_course(str(data.get("title", "")), str(data.get("description", "")), g.user["user_id"])
        memberships_repo.upsert_membership(course_id, g.user["user_id"], "teacher")
        return jsonify({"course_id": course_id}), 201
    return jsonify({"courses": courses_repo.list_courses_visible_to_user(g.user["user_id"])})


@app.route("/api/courses/<int:course_id>", methods=["GET", "PUT", "DELETE"])
@login_required
@course_member_required
def api_course(course_id: int):
    if request.method == "GET":
        return jsonify({"course": courses_repo.get_course(course_id)})
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        courses_repo.update_course(course_id, str(data.get("title", "")), str(data.get("description", "")))
        return jsonify({"ok": True})
    courses_repo.delete_course(course_id)
    return jsonify({"ok": True})


def _api_member_check(course_id: int, allow_staff: bool = False) -> bool:
    role = memberships_repo.get_role(course_id, g.user["user_id"])
    if allow_staff:
        return role in STAFF_ROLES
    return role in ALL_ROLES


@app.route("/api/courses/<int:course_id>/members", methods=["GET", "POST"])
@login_required
def api_members(course_id: int):
    if not memberships_repo.is_member(course_id, g.user["user_id"]):
        return api_error("forbidden", 403)
    if request.method == "POST":
        data = request.get_json(force=True, silent=True) or {}
        membership_id = memberships_repo.upsert_membership(course_id, int(data["user_id"]), str(data["role_in_course"]))
        return jsonify({"membership_id": membership_id}), 201
    return jsonify({"members": memberships_repo.list_members(course_id)})


@app.route("/api/courses/<int:course_id>/members/<int:membership_id>", methods=["PUT", "DELETE"])
@login_required
def api_member_detail(course_id: int, membership_id: int):
    if not can_manage_members(course_id):
        return api_error("forbidden", 403)
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        memberships_repo.update_role(course_id, membership_id, str(data["role_in_course"]))
        return jsonify({"ok": True})
    memberships_repo.delete_membership(course_id, membership_id)
    return jsonify({"ok": True})


@app.route("/api/memberships")
@login_required
def api_my_memberships():
    return jsonify({"memberships": memberships_repo.list_memberships_for_user(g.user["user_id"])})


@app.route("/api/courses/<int:course_id>/posts", methods=["GET", "POST"])
@login_required
@course_member_required
def api_posts(course_id: int):
    if request.method == "POST":
        data = request.get_json(force=True, silent=True) or {}
        post_id = posts_repo.create_post(course_id, g.user["user_id"], str(data.get("title", "")), str(data.get("body", "")))
        return jsonify({"post_id": post_id}), 201
    return jsonify({"posts": posts_repo.list_posts(course_id)})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["GET", "PUT", "DELETE"])
@login_required
@course_member_required
def api_post_detail(course_id: int, post_id: int):
    post = posts_repo.get_post(post_id)
    if request.method == "GET":
        return jsonify({"post": post})
    if post["author_id"] != g.user["user_id"] and not can_manage_posts(course_id):
        return api_error("forbidden", 403)
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        posts_repo.update_post(post_id, str(data.get("title", "")), str(data.get("body", "")))
        return jsonify({"ok": True})
    posts_repo.delete_post(post_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["GET", "POST"])
@login_required
@course_member_required
def api_comments(course_id: int, post_id: int):
    if request.method == "POST":
        data = request.get_json(force=True, silent=True) or {}
        comment_id = posts_repo.create_comment(post_id, course_id, g.user["user_id"], str(data.get("body", "")))
        return jsonify({"comment_id": comment_id}), 201
    return jsonify({"comments": posts_repo.list_comments(post_id)})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["PUT", "DELETE"])
@login_required
@course_member_required
def api_comment_detail(course_id: int, post_id: int, comment_id: int):
    comment = posts_repo.get_comment(comment_id)
    if comment["author_id"] != g.user["user_id"] and not can_manage_posts(course_id):
        return api_error("forbidden", 403)
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        posts_repo.update_comment(comment_id, str(data.get("body", "")))
        return jsonify({"ok": True})
    posts_repo.delete_comment(comment_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/search/posts")
@login_required
@course_member_required
def api_search_posts(course_id: int):
    return jsonify({"results": posts_repo.search_posts(course_id, request.args.get("keyword", ""))})


@app.route("/api/courses/<int:course_id>/search/comments")
@login_required
@course_member_required
def api_search_comments(course_id: int):
    return jsonify({"results": posts_repo.search_comments(course_id, request.args.get("keyword", ""))})


@app.route("/api/courses/<int:course_id>/assignments", methods=["GET", "POST"])
@login_required
@course_member_required
def api_assignments(course_id: int):
    if request.method == "POST":
        if not can_manage_staff(course_id):
            return api_error("forbidden", 403)
        data = request.get_json(force=True, silent=True) or {}
        assignment_id = assignments_repo.create_assignment(course_id, g.user["user_id"], str(data.get("title", "")), str(data.get("description", "")), data.get("due_at"))
        return jsonify({"assignment_id": assignment_id}), 201
    return jsonify({"assignments": assignments_repo.list_assignments(course_id)})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["GET", "PUT", "DELETE"])
@login_required
@course_member_required
def api_assignment_detail(course_id: int, assignment_id: int):
    if request.method == "GET":
        return jsonify({"assignment": assignments_repo.get_assignment(assignment_id)})
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        assignments_repo.update_assignment(assignment_id, str(data.get("title", "")), str(data.get("description", "")), data.get("due_at"))
        return jsonify({"ok": True})
    assignments_repo.delete_assignment(assignment_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/uploads", methods=["GET", "POST"])
@login_required
@course_member_required
def api_uploads(course_id: int):
    if request.method == "POST":
        if not can_manage_staff(course_id):
            return api_error("forbidden", 403)
        file: FileStorage | None = request.files.get("file")
        if not file or not file.filename:
            return api_error("file required", 400)
        upload_id = uploads_repo.save_upload(course_id, g.user["user_id"], file)
        return jsonify({"upload_id": upload_id}), 201
    return jsonify({"uploads": uploads_repo.list_uploads(course_id)})


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>/download")
@login_required
@course_member_required
def api_download_upload(course_id: int, upload_id: int):
    upload = uploads_repo.get_upload(upload_id)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>", methods=["DELETE"])
@login_required
@course_member_required
def api_delete_upload(course_id: int, upload_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    uploads_repo.delete_upload(upload_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/questions", methods=["GET", "POST"])
@login_required
@course_member_required
def api_questions(course_id: int):
    if request.method == "POST":
        if not can_manage_staff(course_id):
            return api_error("forbidden", 403)
        data = request.get_json(force=True, silent=True) or {}
        question_id = questions_repo.create_question(course_id, g.user["user_id"], str(data.get("qtype", "")), str(data.get("prompt", "")), data.get("options_json"), data.get("answer_json"))
        return jsonify({"question_id": question_id}), 201
    return jsonify({"questions": questions_repo.list_questions(course_id)})


@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["GET", "PUT", "DELETE"])
@login_required
@course_member_required
def api_question_detail(course_id: int, question_id: int):
    if request.method == "GET":
        return jsonify({"question": questions_repo.get_question(question_id)})
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        questions_repo.update_question(course_id, question_id, str(data.get("qtype", "")), str(data.get("prompt", "")), data.get("options_json"), data.get("answer_json"))
        return jsonify({"ok": True})
    questions_repo.delete_question(question_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes", methods=["GET", "POST"])
@login_required
@course_member_required
def api_quizzes(course_id: int):
    if request.method == "POST":
        if not can_manage_staff(course_id):
            return api_error("forbidden", 403)
        data = request.get_json(force=True, silent=True) or {}
        quiz_id = quizzes_repo.create_quiz(course_id, g.user["user_id"], str(data.get("title", "")), str(data.get("description", "")), data.get("open_at"), data.get("due_at"))
        return jsonify({"quiz_id": quiz_id}), 201
    return jsonify({"quizzes": quizzes_repo.list_quizzes(course_id)})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["GET", "PUT", "DELETE"])
@login_required
@course_member_required
def api_quiz_detail(course_id: int, quiz_id: int):
    if request.method == "GET":
        return jsonify({"quiz": quizzes_repo.get_quiz(quiz_id)})
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "PUT":
        data = request.get_json(force=True, silent=True) or {}
        quizzes_repo.update_quiz(quiz_id, str(data.get("title", "")), str(data.get("description", "")), data.get("open_at"), data.get("due_at"))
        return jsonify({"ok": True})
    quizzes_repo.delete_quiz(quiz_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST"])
@login_required
@course_member_required
def api_quiz_questions(course_id: int, quiz_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    data = request.get_json(force=True, silent=True) or {}
    quizzes_repo.upsert_quiz_question(quiz_id, int(data["question_id"]), int(data["points"]), int(data["position"]))
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>", methods=["DELETE"])
@login_required
@course_member_required
def api_quiz_question_delete(course_id: int, quiz_id: int, question_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    quizzes_repo.delete_quiz_question(quiz_id, question_id)
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start", methods=["POST"])
@login_required
@course_member_required
def api_start_attempt(course_id: int, quiz_id: int):
    attempt_id = quizzes_repo.start_attempt(quiz_id, course_id, g.user["user_id"])
    return jsonify({"attempt_id": attempt_id}), 201


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
@login_required
@course_member_required
def api_answer(course_id: int, quiz_id: int, attempt_id: int):
    data = request.get_json(force=True, silent=True) or {}
    quizzes_repo.save_answer(attempt_id, int(data["question_id"]), data.get("answer_json"))
    return jsonify({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
@login_required
@course_member_required
def api_submit_attempt(course_id: int, quiz_id: int, attempt_id: int):
    quizzes_repo.submit_attempt(attempt_id)
    return jsonify({"ok": True})


@app.route("/api/my/submissions")
@login_required
def api_my_submissions():
    return jsonify({"submissions": submissions_repo.list_my_submissions(g.user["user_id"])})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
@course_member_required
def api_assignment_submissions(course_id: int, assignment_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    return jsonify({"submissions": submissions_repo.list_submissions_for_assignment(assignment_id)})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST"])
@login_required
@course_member_required
def api_create_submission(course_id: int, assignment_id: int):
    data = request.get_json(force=True, silent=True) or {}
    submission_id = submissions_repo.upsert_submission(assignment_id, course_id, g.user["user_id"], str(data.get("content_text", "")), data.get("attachment_upload_id"))
    return jsonify({"submission_id": submission_id}), 201


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>", methods=["PUT"])
@login_required
@course_member_required
def api_update_submission(course_id: int, assignment_id: int, submission_id: int):
    data = request.get_json(force=True, silent=True) or {}
    submission = submissions_repo.get_submission(submission_id)
    if submission["student_id"] != g.user["user_id"]:
        return api_error("forbidden", 403)
    submissions_repo.update_submission(submission_id, str(data.get("content_text", "")), data.get("attachment_upload_id"))
    return jsonify({"ok": True})


@app.route("/api/my/quizzes/attempts")
@login_required
def api_my_quiz_attempts():
    return jsonify({"attempts": quizzes_repo.list_my_attempts(g.user["user_id"])})


if __name__ == "__main__":
    app.run(debug=True)