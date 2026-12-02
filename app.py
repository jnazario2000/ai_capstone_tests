from __future__ import annotations

import os
from datetime import datetime, timezone
from functools import wraps
from typing import Any, Callable, TypeVar

from flask import Flask, Response, g, jsonify, redirect, request, send_file, session, url_for
from werkzeug.datastructures import FileStorage

from db import ensure_data_dirs
from repos import (
    assignments_repo,
    auth_repo,
    courses_repo,
    memberships_repo,
    posts_repo,
    questions_repo,
    quizzes_repo,
    schema,
    submissions_repo,
    uploads_repo,
    users_repo,
)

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


def html_page(title: str, body: str) -> Response:
    return Response(
        f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title></head>"
        f"<body>{body}</body></html>",
        mimetype="text/html",
    )


def html_list_page(title: str, heading: str, items: list[str]) -> Response:
    lis = "".join(f"<li>{item}</li>" for item in items) or "<li>(empty)</li>"
    return html_page(title, f"<h1>{heading}</h1><ul>{lis}</ul>")


def api_error(message: str, status: int = 400):
    return jsonify({"error": message}), status


def html_redirect(location: str):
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
    return html_page("EduCollab", "<h1>EduCollab</h1>")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip()
        if not username or not password or not display_name:
            return html_redirect(url_for("register"))
        try:
            user_id = auth_repo.register_user(username, password, display_name)
        except ValueError:
            return html_redirect(url_for("register"))
        user = users_repo.get_user_by_id(user_id)
        if user:
            login_user(user)
        return redirect(url_for("me"))
    return html_page("Register", "<h1>Register</h1>")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = auth_repo.authenticate(username, password)
        if not user:
            return html_redirect(url_for("login"))
        login_user(user)
        return redirect(url_for("me"))
    return html_page("Login", "<h1>Login</h1>")


@app.route("/logout", methods=["POST"])
def logout():
    logout_user()
    if wants_json():
        return jsonify({"ok": True})
    return redirect(url_for("index"))


@app.route("/me")
@login_required
def me():
    return html_page("Me", f"<h1>{g.user['display_name']}</h1>")


@app.route("/memberships")
@login_required
def memberships_page():
    memberships = memberships_repo.list_memberships_for_user(g.user["user_id"])
    return html_list_page("Memberships", "Memberships", [f"{m['course_id']}:{m['role_in_course']}" for m in memberships])


@app.route("/admin/users")
@login_required
def admin_users():
    return html_list_page("Users", "Users", [f"{u['username']} ({u['display_name']})" for u in users_repo.list_users()])


@app.route("/courses")
@login_required
def courses_page():
    return html_list_page("Courses", "Courses", [f"{c['title']}" for c in courses_repo.list_courses_visible_to_user(g.user["user_id"])])


@app.route("/courses/new", methods=["GET", "POST"])
@login_required
def create_course_page():
    if request.method == "POST":
        course_id = courses_repo.create_course(request.form.get("title", ""), request.form.get("description", ""), g.user["user_id"])
        memberships_repo.upsert_membership(course_id, g.user["user_id"], "teacher")
        return redirect(url_for("get_course_page", course_id=course_id))
    return html_page("New Course", "<h1>New Course</h1>")


@app.route("/courses/<int:course_id>")
@login_required
@course_member_required
def get_course_page(course_id: int):
    course = courses_repo.get_course(course_id)
    return html_page("Course", f"<h1>{course.get('title', '')}</h1>")


@app.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
@course_member_required
def update_course_page(course_id: int):
    if not can_manage_course(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        courses_repo.update_course(course_id, request.form.get("title", ""), request.form.get("description", ""))
        return redirect(url_for("get_course_page", course_id=course_id))
    return html_page("Edit Course", "<h1>Edit Course</h1>")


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
    return html_list_page("Members", "Members", [str(m["user_id"]) for m in memberships_repo.list_members(course_id)])


@app.route("/courses/<int:course_id>/members/new", methods=["GET", "POST"])
@login_required
@course_member_required
def add_member_page(course_id: int):
    if not can_manage_members(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        memberships_repo.upsert_membership(course_id, int(request.form["user_id"]), request.form["role_in_course"])
        return redirect(url_for("list_members_page", course_id=course_id))
    return html_page("Add Member", "<h1>Add Member</h1>")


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
    return html_list_page("Posts", "Posts", [p["title"] for p in posts_repo.list_posts(course_id)])


@app.route("/courses/<int:course_id>/posts/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_post_page(course_id: int):
    if request.method == "POST":
        post_id = posts_repo.create_post(course_id, g.user["user_id"], request.form.get("title", ""), request.form.get("body", ""))
        return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))
    return html_page("New Post", "<h1>New Post</h1>")


@app.route("/courses/<int:course_id>/posts/<int:post_id>")
@login_required
@course_member_required
def get_post_page(course_id: int, post_id: int):
    post = posts_repo.get_post(post_id)
    return html_page("Post", f"<h1>{post.get('title', '')}</h1>")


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
    return html_page("Edit Post", "<h1>Edit Post</h1>")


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
    return html_list_page("Search Posts", "Search Posts", [r.get("title", "") for r in posts_repo.search_posts(course_id, keyword)])


@app.route("/courses/<int:course_id>/search/comments")
@login_required
@course_member_required
def search_comments_page(course_id: int):
    keyword = request.args.get("keyword", "")
    return html_list_page("Search Comments", "Search Comments", [r.get("body", "") for r in posts_repo.search_comments(course_id, keyword)])


@app.route("/courses/<int:course_id>/assignments")
@login_required
@course_member_required
def list_assignments_page(course_id: int):
    return html_list_page("Assignments", "Assignments", [a["title"] for a in assignments_repo.list_assignments(course_id)])


@app.route("/courses/<int:course_id>/assignments/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_assignment_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        assignment_id = assignments_repo.create_assignment(course_id, g.user["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
        return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))
    return html_page("New Assignment", "<h1>New Assignment</h1>")


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
@course_member_required
def get_assignment_page(course_id: int, assignment_id: int):
    assignment = assignments_repo.get_assignment(assignment_id)
    return html_page("Assignment", f"<h1>{assignment.get('title', '')}</h1>")


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/edit", methods=["GET", "POST"])
@login_required
@course_member_required
def update_assignment_page(course_id: int, assignment_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        assignments_repo.update_assignment(assignment_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
        return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))
    return html_page("Edit Assignment", "<h1>Edit Assignment</h1>")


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
    return html_page("Submit Assignment", "<h1>Submit Assignment</h1>")


@app.route("/my/submissions")
@login_required
def my_submissions_page():
    return html_list_page("Submissions", "Submissions", [str(s["submission_id"]) for s in submissions_repo.list_my_submissions(g.user["user_id"])])


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
@course_member_required
def list_assignment_submissions_page(course_id: int, assignment_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    return html_list_page("Assignment Submissions", "Assignment Submissions", [str(s["submission_id"]) for s in submissions_repo.list_submissions_for_assignment(assignment_id)])


@app.route("/courses/<int:course_id>/uploads")
@login_required
@course_member_required
def list_uploads_page(course_id: int):
    return html_list_page("Uploads", "Uploads", [u["original_name"] for u in uploads_repo.list_uploads(course_id)])


@app.route("/courses/<int:course_id>/uploads/new", methods=["GET", "POST"])
@login_required
@course_member_required
def upload_file_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        file = request.files.get("file")
        if not file or not file.filename:
            return html_redirect(url_for("upload_file_page", course_id=course_id))
        uploads_repo.save_upload(course_id, g.user["user_id"], file)
        return redirect(url_for("list_uploads_page", course_id=course_id))
    return html_page("Upload File", "<h1>Upload File</h1>")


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
    return html_list_page("Questions", "Questions", [q["prompt"] for q in questions_repo.list_questions(course_id)])


@app.route("/courses/<int:course_id>/questions/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_question_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        qid = questions_repo.create_question(course_id, g.user["user_id"], request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json") or None, request.form.get("answer_json") or None)
        return redirect(url_for("get_question_page", course_id=course_id, question_id=qid))
    return html_page("New Question", "<h1>New Question</h1>")


@app.route("/courses/<int:course_id>/questions/<int:question_id>")
@login_required
@course_member_required
def get_question_page(course_id: int, question_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    question = questions_repo.get_question(question_id)
    return html_page("Question", f"<h1>{question.get('prompt', '')}</h1>")


@app.route("/courses/<int:course_id>/quizzes")
@login_required
@course_member_required
def list_quizzes_page(course_id: int):
    return html_list_page("Quizzes", "Quizzes", [q["title"] for q in quizzes_repo.list_quizzes(course_id)])


@app.route("/courses/<int:course_id>/quizzes/new", methods=["GET", "POST"])
@login_required
@course_member_required
def create_quiz_page(course_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        quiz_id = quizzes_repo.create_quiz(course_id, g.user["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
        return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))
    return html_page("New Quiz", "<h1>New Quiz</h1>")


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
@course_member_required
def get_quiz_page(course_id: int, quiz_id: int):
    quiz = quizzes_repo.get_quiz(quiz_id)
    return html_page("Quiz", f"<h1>{quiz.get('title', '')}</h1>")


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["GET", "POST"])
@login_required
@course_member_required
def configure_quiz_questions_page(course_id: int, quiz_id: int):
    if not can_manage_staff(course_id):
        return api_error("forbidden", 403)
    if request.method == "POST":
        quizzes_repo.upsert_quiz_question(quiz_id, int(request.form["question_id"]), int(request.form["points"]), int(request.form["position"]))
        return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))
    return html_page("Quiz Questions", "<h1>Quiz Questions</h1>")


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
    return html_list_page("Attempts", "Attempts", [str(a["attempt_id"]) for a in quizzes_repo.list_my_attempts(g.user["user_id"])])


@app.errorhandler(404)
def not_found(_: Exception):
    if wants_json():
        return api_error("not found", 404)
    return html_page("404", "<h1>Not Found</h1>"), 404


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