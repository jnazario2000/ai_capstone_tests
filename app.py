from __future__ import annotations

import json
import os
from functools import wraps
from typing import Any, Callable, TypeVar

from flask import Flask, jsonify, redirect, render_template, request, send_file, session, url_for
from werkzeug.utils import secure_filename

from repos import schema
from repos.assignments_repo import (
    create_assignment,
    delete_assignment,
    get_assignment,
    list_assignments,
    update_assignment,
)
from repos.auth_repo import (
    create_user,
    get_user_by_id,
    get_user_by_username,
    list_users,
    verify_password,
)
from repos.comments_repo import (
    create_comment,
    delete_comment,
    list_comments_for_post,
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
    get_membership_for_course_user,
    list_memberships_for_course,
    list_memberships_for_user,
)
from repos.posts_repo import (
    create_post,
    delete_post,
    get_post,
    list_posts_for_course,
    update_post,
)
from repos.questions_repo import (
    create_question,
    delete_question,
    get_question,
    list_questions_for_course,
    update_question,
)
from repos.quizzes_repo import (
    add_quiz_question,
    create_quiz,
    delete_quiz,
    get_quiz,
    get_quiz_question_rows,
    list_quizzes_for_course,
    remove_quiz_question,
    update_quiz,
)
from repos.quiz_attempts_repo import create_attempt, create_or_replace_answer, list_attempts_for_student, submit_attempt
from repos.submissions_repo import create_submission, list_submissions_for_assignment, list_submissions_for_student, update_submission
from repos.uploads_repo import create_upload_record, delete_upload_record, get_upload, list_uploads_for_course

app = Flask(__name__)
app.secret_key = os.environ.get("EDUCOLLAB_SECRET_KEY", "dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

T = TypeVar("T", bound=Callable[..., Any])

ROLES = {"admin", "teacher", "student", "assistant", "senior-assistant"}


def now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def init_db_and_seed() -> None:
    schema.init_db()
    schema.seed_admin()


@app.before_request
def ensure_db() -> None:
    init_db_and_seed()


def current_user() -> dict[str, Any] | None:
    uid = session.get("user_id")
    if uid is None:
        return None
    return get_user_by_id(int(uid))


def login_user(user: dict[str, Any]) -> None:
    session["user_id"] = user["user_id"]


def logout_user() -> None:
    session.clear()


def wants_json() -> bool:
    return request.path.startswith("/api/") or "application/json" in request.headers.get("Accept", "")


def json_error(message: str, status: int = 400):
    return jsonify({"error": message}), status


def require_login(fn: T) -> T:
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        if current_user() is None:
            if wants_json():
                return json_error("authentication required", 401)
            return redirect(url_for("login_page"))
        return fn(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def membership_for(course_id: int, user_id: int) -> dict[str, Any] | None:
    return get_membership_for_course_user(course_id, user_id)


def require_course_member(fn: T) -> T:
    @wraps(fn)
    def wrapper(course_id: int, *args: Any, **kwargs: Any):
        user = current_user()
        if user is None:
            return json_error("authentication required", 401) if wants_json() else redirect(url_for("login_page"))
        if membership_for(course_id, user["user_id"]) is None:
            return json_error("course membership required", 403)
        return fn(course_id, *args, **kwargs)

    return wrapper  # type: ignore[return-value]


def require_staff(course_id: int) -> bool:
    user = current_user()
    if user is None:
        return False
    mem = membership_for(course_id, user["user_id"])
    return bool(mem and mem["role_in_course"] in {"admin", "teacher", "assistant", "senior-assistant"})


def require_admin_or_teacher(course_id: int) -> bool:
    user = current_user()
    if user is None:
        return False
    mem = membership_for(course_id, user["user_id"])
    return bool(mem and mem["role_in_course"] in {"admin", "teacher"})


def require_student(course_id: int) -> bool:
    user = current_user()
    if user is None:
        return False
    mem = membership_for(course_id, user["user_id"])
    return bool(mem and mem["role_in_course"] == "student")


def serialize_user(u: dict[str, Any]) -> dict[str, Any]:
    return {"user_id": u["user_id"], "username": u["username"], "display_name": u["display_name"]}


def serialize_membership(m: dict[str, Any]) -> dict[str, Any]:
    return {
        "membership_id": m["membership_id"],
        "course_id": m["course_id"],
        "user_id": m["user_id"],
        "role_in_course": m["role_in_course"],
        "created_at": m["created_at"],
    }


def serialize_course(c: dict[str, Any]) -> dict[str, Any]:
    return dict(c)


def serialize_row(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def parse_json_field(value: Any) -> Any:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value)


def require_row(row: dict[str, Any] | None, message: str = "not found") -> dict[str, Any]:
    if row is None:
        raise LookupError(message)
    return row


@app.route("/")
def index():
    if current_user():
        return redirect(url_for("list_courses_page"))
    return redirect(url_for("login_page"))


@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip()
        if not username or not password or not display_name:
            return render_template("register.html", error="All fields required")
        if get_user_by_username(username):
            return render_template("register.html", error="Username already exists")
        user_id = create_user(username, password, display_name)
        user = require_row(get_user_by_id(user_id))
        login_user(user)
        return redirect(url_for("me_page"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_user_by_username(username)
        if not user or not verify_password(password, user["password_hash"]):
            return render_template("login.html", error="Invalid credentials")
        login_user(user)
        return redirect(url_for("me_page"))
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout_page():
    logout_user()
    return redirect(url_for("login_page"))


@app.route("/me")
@require_login
def me_page():
    return render_template("me.html", user=current_user())


@app.route("/admin/users")
@require_login
def admin_users_page():
    return render_template("users.html", users=[serialize_user(u) for u in list_users()])


@app.route("/courses")
@require_login
def list_courses_page():
    return render_template("courses.html", courses=list_courses())


@app.route("/courses/new")
@require_login
def new_course_page():
    return render_template("course_form.html", action=url_for("create_course_page"), course=None)


@app.route("/courses", methods=["POST"])
@require_login
def create_course_page():
    user = require_row(current_user())
    course_id = create_course(request.form.get("title", ""), request.form.get("description", ""), user["user_id"])
    add_or_replace_membership(course_id, user["user_id"], "teacher")
    return redirect(url_for("get_course_page", course_id=course_id))


@app.route("/courses/<int:course_id>")
@require_login
@require_course_member
def get_course_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("course_detail.html", course=course)


@app.route("/courses/<int:course_id>/edit")
@require_login
@require_course_member
def edit_course_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("course_form.html", action=url_for("update_course_page", course_id=course_id), course=course)


@app.route("/courses/<int:course_id>", methods=["POST"])
@require_login
@require_course_member
def update_course_page(course_id: int):
    update_course(course_id, request.form.get("title", ""), request.form.get("description", ""))
    return redirect(url_for("get_course_page", course_id=course_id))


@app.route("/courses/<int:course_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_course_page(course_id: int):
    delete_course(course_id)
    return redirect(url_for("list_courses_page"))


@app.route("/courses/<int:course_id>/members")
@require_login
@require_course_member
def list_members_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("members.html", course=course, members=list_memberships_for_course(course_id))


@app.route("/courses/<int:course_id>/members/new")
@require_login
@require_course_member
def new_member_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("member_form.html", course=course, users=list_users())


@app.route("/courses/<int:course_id>/members", methods=["POST"])
@require_login
@require_course_member
def add_member_page(course_id: int):
    user_id = int(request.form.get("user_id", "0"))
    role = request.form.get("role_in_course", "student")
    add_or_replace_membership(course_id, user_id, role)
    return redirect(url_for("list_members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>", methods=["POST"])
@require_login
@require_course_member
def update_member_page(course_id: int, membership_id: int):
    role = request.form.get("role_in_course", "student")
    mem = get_membership(membership_id)
    if mem:
        add_or_replace_membership(course_id, mem["user_id"], role)
    return redirect(url_for("list_members_page", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>/delete", methods=["POST"])
@require_login
@require_course_member
def remove_member_page(course_id: int, membership_id: int):
    delete_membership(membership_id)
    return redirect(url_for("list_members_page", course_id=course_id))


@app.route("/memberships")
@require_login
def my_memberships_page():
    user = require_row(current_user())
    return render_template("memberships.html", memberships=list_memberships_for_user(user["user_id"]))


@app.route("/courses/<int:course_id>/posts")
@require_login
@require_course_member
def list_posts_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("posts.html", course=course, posts=list_posts_for_course(course_id))


@app.route("/courses/<int:course_id>/posts/new")
@require_login
@require_course_member
def new_post_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("post_form.html", course=course, post=None, action=url_for("create_post_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts", methods=["POST"])
@require_login
@require_course_member
def create_post_page(course_id: int):
    user = require_row(current_user())
    create_post(course_id, user["user_id"], request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("list_posts_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>")
@require_login
@require_course_member
def get_post_page(course_id: int, post_id: int):
    course = require_row(get_course(course_id))
    post = require_row(get_post(post_id))
    return render_template("post_detail.html", course=course, post=post, comments=list_comments_for_post(post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/edit")
@require_login
@require_course_member
def edit_post_page(course_id: int, post_id: int):
    course = require_row(get_course(course_id))
    post = require_row(get_post(post_id))
    return render_template("post_form.html", course=course, post=post, action=url_for("update_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>", methods=["POST"])
@require_login
@require_course_member
def update_post_page(course_id: int, post_id: int):
    update_post(post_id, request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_post_page(course_id: int, post_id: int):
    delete_post(post_id)
    return redirect(url_for("list_posts_page", course_id=course_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST"])
@require_login
@require_course_member
def create_comment_page(course_id: int, post_id: int):
    user = require_row(current_user())
    create_comment(post_id, course_id, user["user_id"], request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["POST"])
@require_login
@require_course_member
def update_comment_page(course_id: int, post_id: int, comment_id: int):
    update_comment(comment_id, request.form.get("body", ""))
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_comment_page(course_id: int, post_id: int, comment_id: int):
    delete_comment(comment_id)
    return redirect(url_for("get_post_page", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/search/posts")
@require_login
@require_course_member
def search_posts_page(course_id: int):
    keyword = request.args.get("keyword", "")
    posts = [p for p in list_posts_for_course(course_id) if keyword.lower() in (p["title"] + " " + p["body"]).lower()]
    return render_template("search.html", course=require_row(get_course(course_id)), results=posts, kind="posts", keyword=keyword)


@app.route("/courses/<int:course_id>/search/comments")
@require_login
@require_course_member
def search_comments_page(course_id: int):
    keyword = request.args.get("keyword", "")
    all_comments = []
    from repos.comments_repo import list_comments_for_course

    all_comments = list_comments_for_course(course_id)
    results = [c for c in all_comments if keyword.lower() in c["body"].lower()]
    return render_template("search.html", course=require_row(get_course(course_id)), results=results, kind="comments", keyword=keyword)


@app.route("/courses/<int:course_id>/assignments")
@require_login
@require_course_member
def list_assignments_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("assignments.html", course=course, assignments=list_assignments(course_id))


@app.route("/courses/<int:course_id>/assignments/new")
@require_login
@require_course_member
def new_assignment_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("assignment_form.html", course=course, assignment=None, action=url_for("create_assignment_page", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments", methods=["POST"])
@require_login
@require_course_member
def create_assignment_page(course_id: int):
    user = require_row(current_user())
    create_assignment(course_id, user["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
    return redirect(url_for("list_assignments_page", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>")
@require_login
@require_course_member
def get_assignment_page(course_id: int, assignment_id: int):
    course = require_row(get_course(course_id))
    assignment = require_row(get_assignment(assignment_id))
    return render_template("assignment_detail.html", course=course, assignment=assignment, submissions=list_submissions_for_assignment(assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/edit")
@require_login
@require_course_member
def edit_assignment_page(course_id: int, assignment_id: int):
    course = require_row(get_course(course_id))
    assignment = require_row(get_assignment(assignment_id))
    return render_template("assignment_form.html", course=course, assignment=assignment, action=url_for("update_assignment_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["POST"])
@require_login
@require_course_member
def update_assignment_page(course_id: int, assignment_id: int):
    update_assignment(assignment_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
    return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_assignment_page(course_id: int, assignment_id: int):
    delete_assignment(assignment_id)
    return redirect(url_for("list_assignments_page", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submit")
@require_login
@require_course_member
def submit_assignment_page(course_id: int, assignment_id: int):
    course = require_row(get_course(course_id))
    assignment = require_row(get_assignment(assignment_id))
    return render_template("submission_form.html", course=course, assignment=assignment, submission=None, action=url_for("create_submission_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST"])
@require_login
@require_course_member
def create_submission_page(course_id: int, assignment_id: int):
    user = require_row(current_user())
    create_submission(assignment_id, course_id, user["user_id"], request.form.get("content_text", ""), None)
    return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>", methods=["POST"])
@require_login
@require_course_member
def update_submission_page(course_id: int, assignment_id: int, submission_id: int):
    update_submission(submission_id, request.form.get("content_text", ""), None)
    return redirect(url_for("get_assignment_page", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@require_login
@require_course_member
def list_assignment_submissions_page(course_id: int, assignment_id: int):
    course = require_row(get_course(course_id))
    return render_template("submissions.html", course=course, submissions=list_submissions_for_assignment(assignment_id))


@app.route("/my/submissions")
@require_login
def my_submissions_page():
    user = require_row(current_user())
    return render_template("submissions.html", course=None, submissions=list_submissions_for_student(user["user_id"]))


@app.route("/courses/<int:course_id>/uploads")
@require_login
@require_course_member
def list_uploads_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("uploads.html", course=course, uploads=list_uploads_for_course(course_id))


@app.route("/courses/<int:course_id>/uploads/new")
@require_login
@require_course_member
def new_upload_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("upload_form.html", course=course)


@app.route("/courses/<int:course_id>/uploads", methods=["POST"])
@require_login
@require_course_member
def upload_file_page(course_id: int):
    file = request.files.get("file")
    if not file:
        return render_template("upload_form.html", course=require_row(get_course(course_id)), error="File required")
    uploads_dir = os.path.join(os.path.dirname(__file__), "data", "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    filename = secure_filename(file.filename or "upload.bin")
    path = os.path.join(uploads_dir, filename)
    file.save(path)
    user = require_row(current_user())
    create_upload_record(course_id, user["user_id"], filename, path)
    return redirect(url_for("list_uploads_page", course_id=course_id))


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/download")
@require_login
@require_course_member
def download_upload_page(course_id: int, upload_id: int):
    upload = require_row(get_upload(upload_id))
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_upload_page(course_id: int, upload_id: int):
    delete_upload_record(upload_id)
    return redirect(url_for("list_uploads_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions")
@require_login
@require_course_member
def list_questions_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("questions.html", course=course, questions=list_questions_for_course(course_id))


@app.route("/courses/<int:course_id>/questions/new")
@require_login
@require_course_member
def new_question_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("question_form.html", course=course, question=None, action=url_for("create_question_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions", methods=["POST"])
@require_login
@require_course_member
def create_question_page(course_id: int):
    user = require_row(current_user())
    create_question(
        course_id,
        user["user_id"],
        request.form.get("qtype", ""),
        request.form.get("prompt", ""),
        parse_json_field(request.form.get("options_json")),
        parse_json_field(request.form.get("answer_json")),
    )
    return redirect(url_for("list_questions_page", course_id=course_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>")
@require_login
@require_course_member
def get_question_page(course_id: int, question_id: int):
    course = require_row(get_course(course_id))
    question = require_row(get_question(question_id))
    return render_template("question_detail.html", course=course, question=question)


@app.route("/courses/<int:course_id>/questions/<int:question_id>/edit")
@require_login
@require_course_member
def edit_question_page(course_id: int, question_id: int):
    course = require_row(get_course(course_id))
    question = require_row(get_question(question_id))
    return render_template("question_form.html", course=course, question=question, action=url_for("update_question_page", course_id=course_id, question_id=question_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>", methods=["POST"])
@require_login
@require_course_member
def update_question_page(course_id: int, question_id: int):
    update_question(question_id, request.form.get("qtype", ""), request.form.get("prompt", ""), parse_json_field(request.form.get("options_json")), parse_json_field(request.form.get("answer_json")))
    return redirect(url_for("get_question_page", course_id=course_id, question_id=question_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_question_page(course_id: int, question_id: int):
    delete_question(question_id)
    return redirect(url_for("list_questions_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes")
@require_login
@require_course_member
def list_quizzes_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("quizzes.html", course=course, quizzes=list_quizzes_for_course(course_id))


@app.route("/courses/<int:course_id>/quizzes/new")
@require_login
@require_course_member
def new_quiz_page(course_id: int):
    course = require_row(get_course(course_id))
    return render_template("quiz_form.html", course=course, quiz=None, action=url_for("create_quiz_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes", methods=["POST"])
@require_login
@require_course_member
def create_quiz_page(course_id: int):
    user = require_row(current_user())
    quiz_id = create_quiz(
        course_id,
        user["user_id"],
        request.form.get("title", ""),
        request.form.get("description", ""),
        request.form.get("open_at") or None,
        request.form.get("due_at") or None,
    )
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>")
@require_login
@require_course_member
def get_quiz_page(course_id: int, quiz_id: int):
    course = require_row(get_course(course_id))
    quiz = require_row(get_quiz(quiz_id))
    return render_template("quiz_detail.html", course=course, quiz=quiz, qqs=get_quiz_question_rows(quiz_id), questions=list_questions_for_course(course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/edit")
@require_login
@require_course_member
def edit_quiz_page(course_id: int, quiz_id: int):
    course = require_row(get_course(course_id))
    quiz = require_row(get_quiz(quiz_id))
    return render_template("quiz_form.html", course=course, quiz=quiz, action=url_for("update_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["POST"])
@require_login
@require_course_member
def update_quiz_page(course_id: int, quiz_id: int):
    update_quiz(quiz_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/delete", methods=["POST"])
@require_login
@require_course_member
def delete_quiz_page(course_id: int, quiz_id: int):
    delete_quiz(quiz_id)
    return redirect(url_for("list_quizzes_page", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST"])
@require_login
@require_course_member
def add_quiz_question_page(course_id: int, quiz_id: int):
    add_quiz_question(quiz_id, int(request.form.get("question_id", "0")), int(request.form.get("points", "1")), int(request.form.get("position", "1")))
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>", methods=["DELETE"])
@require_login
@require_course_member
def remove_quiz_question_page(course_id: int, quiz_id: int, question_id: int):
    remove_quiz_question(quiz_id, question_id)
    return jsonify({"ok": True})


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/start", methods=["POST"])
@require_login
@require_course_member
def start_attempt_page(course_id: int, quiz_id: int):
    user = require_row(current_user())
    create_attempt(quiz_id, course_id, user["user_id"])
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
@require_login
@require_course_member
def answer_question_page(course_id: int, quiz_id: int, attempt_id: int):
    create_or_replace_answer(attempt_id, int(request.form.get("question_id", "0")), request.form.get("answer_json", "{}"))
    return jsonify({"ok": True})


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
@require_login
@require_course_member
def submit_attempt_page(course_id: int, quiz_id: int, attempt_id: int):
    submit_attempt(attempt_id)
    return redirect(url_for("get_quiz_page", course_id=course_id, quiz_id=quiz_id))


@app.route("/my/quizzes")
@require_login
def my_quizzes_page():
    user = require_row(current_user())
    return render_template("attempts.html", attempts=list_attempts_for_student(user["user_id"]))


def api_json(payload: dict[str, Any], status: int = 200):
    return jsonify(payload), status


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(force=True)
    if get_user_by_username(data["username"]):
        return json_error("username exists", 400)
    user_id = create_user(data["username"], data["password"], data["display_name"])
    user = require_row(get_user_by_id(user_id))
    login_user(user)
    return api_json(serialize_user(user), 201)


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True)
    user = get_user_by_username(data["username"])
    if not user or not verify_password(data["password"], user["password_hash"]):
        return json_error("invalid credentials", 401)
    login_user(user)
    return api_json({"user": serialize_user(user)})


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    logout_user()
    return api_json({"ok": True})


@app.route("/api/auth/me")
def api_me():
    user = current_user()
    if not user:
        return json_error("unauthenticated", 401)
    return api_json({"user": serialize_user(user)})


@app.route("/api/users")
@require_login
def api_users():
    return api_json({"users": [serialize_user(u) for u in list_users()]})

@app.route("/api/courses", methods=["POST"])
@require_login
def api_create_course():
    data = request.get_json(force=True)
    user = require_row(current_user())
    course_id = create_course(data["title"], data["description"], user["user_id"])
    add_or_replace_membership(course_id, user["user_id"], "teacher")
    return api_json({"course_id": course_id}, 201)

@app.route("/api/courses")
@require_login
def api_list_courses():
    return api_json({"courses": list_courses()})

@app.route("/api/courses/<int:course_id>")
@require_login
@require_course_member
def api_get_course(course_id: int):
    return api_json({"course": require_row(get_course(course_id))})

@app.route("/api/courses/<int:course_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_course(course_id: int):
    data = request.get_json(force=True)
    update_course(course_id, data["title"], data["description"])
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_course(course_id: int):
    delete_course(course_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/members", methods=["POST"])
@require_login
@require_course_member
def api_add_member(course_id: int):
    data = request.get_json(force=True)
    membership_id = add_or_replace_membership(course_id, int(data["user_id"]), data["role_in_course"])
    return api_json({"membership_id": membership_id}, 201)

@app.route("/api/courses/<int:course_id>/members")
@require_login
@require_course_member
def api_list_members(course_id: int):
    return api_json({"members": list_memberships_for_course(course_id)})

@app.route("/api/courses/<int:course_id>/members/<int:membership_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_member(course_id: int, membership_id: int):
    data = request.get_json(force=True)
    mem = get_membership(membership_id)
    if not mem:
        return json_error("not found", 404)
    add_or_replace_membership(course_id, mem["user_id"], data["role_in_course"])
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/members/<int:membership_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_member(course_id: int, membership_id: int):
    delete_membership(membership_id)
    return api_json({"ok": True})

@app.route("/api/memberships")
@require_login
def api_my_memberships():
    user = require_row(current_user())
    return api_json({"memberships": list_memberships_for_user(user["user_id"])})

@app.route("/api/courses/<int:course_id>/posts", methods=["POST"])
@require_login
@require_course_member
def api_create_post(course_id: int):
    data = request.get_json(force=True)
    user = require_row(current_user())
    post_id = create_post(course_id, user["user_id"], data["title"], data["body"])
    return api_json({"post_id": post_id}, 201)

@app.route("/api/courses/<int:course_id>/posts")
@require_login
@require_course_member
def api_list_posts(course_id: int):
    return api_json({"posts": list_posts_for_course(course_id)})

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>")
@require_login
@require_course_member
def api_get_post(course_id: int, post_id: int):
    return api_json({"post": require_row(get_post(post_id))})

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_post(course_id: int, post_id: int):
    data = request.get_json(force=True)
    update_post(post_id, data["title"], data["body"])
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_post(course_id: int, post_id: int):
    delete_post(post_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST"])
@require_login
@require_course_member
def api_create_comment(course_id: int, post_id: int):
    data = request.get_json(force=True)
    user = require_row(current_user())
    cid = create_comment(post_id, course_id, user["user_id"], data["body"])
    return api_json({"comment_id": cid}, 201)

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments")
@require_login
@require_course_member
def api_list_comments(course_id: int, post_id: int):
    return api_json({"comments": list_comments_for_post(post_id)})

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_comment(course_id: int, post_id: int, comment_id: int):
    data = request.get_json(force=True)
    update_comment(comment_id, data["body"])
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_comment(course_id: int, post_id: int, comment_id: int):
    delete_comment(comment_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/search/posts")
@require_login
@require_course_member
def api_search_posts(course_id: int):
    kw = request.args.get("keyword", "").lower()
    results = [p for p in list_posts_for_course(course_id) if kw in (p["title"] + " " + p["body"]).lower()]
    return api_json({"results": results})

@app.route("/api/courses/<int:course_id>/search/comments")
@require_login
@require_course_member
def api_search_comments(course_id: int):
    from repos.comments_repo import list_comments_for_course

    kw = request.args.get("keyword", "").lower()
    results = [c for c in list_comments_for_course(course_id) if kw in c["body"].lower()]
    return api_json({"results": results})

@app.route("/api/courses/<int:course_id>/assignments", methods=["POST"])
@require_login
@require_course_member
def api_create_assignment(course_id: int):
    data = request.get_json(force=True)
    user = require_row(current_user())
    aid = create_assignment(course_id, user["user_id"], data["title"], data["description"], data.get("due_at"))
    return api_json({"assignment_id": aid}, 201)

@app.route("/api/courses/<int:course_id>/assignments")
@require_login
@require_course_member
def api_list_assignments(course_id: int):
    return api_json({"assignments": list_assignments(course_id)})

@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>")
@require_login
@require_course_member
def api_get_assignment(course_id: int, assignment_id: int):
    return api_json({"assignment": require_row(get_assignment(assignment_id))})

@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_assignment(course_id: int, assignment_id: int):
    data = request.get_json(force=True)
    update_assignment(assignment_id, data["title"], data["description"], data.get("due_at"))
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_assignment(course_id: int, assignment_id: int):
    delete_assignment(assignment_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/uploads", methods=["POST"])
@require_login
@require_course_member
def api_upload_file(course_id: int):
    file = request.files.get("file")
    if not file:
        return json_error("file required", 400)
    uploads_dir = os.path.join(os.path.dirname(__file__), "data", "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    filename = secure_filename(file.filename or "upload.bin")
    path = os.path.join(uploads_dir, filename)
    file.save(path)
    user = require_row(current_user())
    create_upload_record(course_id, user["user_id"], filename, path)
    return api_json({"upload_id": create_upload_record(course_id, user["user_id"], filename, path)}, 201)

@app.route("/api/courses/<int:course_id>/uploads")
@require_login
@require_course_member
def api_list_uploads(course_id: int):
    return api_json({"uploads": list_uploads_for_course(course_id)})

@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>/download")
@require_login
@require_course_member
def api_download_upload(course_id: int, upload_id: int):
    upload = require_row(get_upload(upload_id))
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])

@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_upload(course_id: int, upload_id: int):
    delete_upload_record(upload_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/questions", methods=["POST"])
@require_login
@require_course_member
def api_create_question(course_id: int):
    data = request.get_json(force=True)
    user = require_row(current_user())
    qid = create_question(course_id, user["user_id"], data["qtype"], data["prompt"], parse_json_field(data.get("options_json")), parse_json_field(data.get("answer_json")))
    return api_json({"question_id": qid}, 201)

@app.route("/api/courses/<int:course_id>/questions")
@require_login
@require_course_member
def api_list_questions(course_id: int):
    return api_json({"questions": list_questions_for_course(course_id)})

@app.route("/api/courses/<int:course_id>/questions/<int:question_id>")
@require_login
@require_course_member
def api_get_question(course_id: int, question_id: int):
    return api_json({"question": require_row(get_question(question_id))})

@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_question(course_id: int, question_id: int):
    data = request.get_json(force=True)
    update_question(question_id, data["qtype"], data["prompt"], parse_json_field(data.get("options_json")), parse_json_field(data.get("answer_json")))
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_question(course_id: int, question_id: int):
    delete_question(question_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/quizzes", methods=["POST"])
@require_login
@require_course_member
def api_create_quiz(course_id: int):
    data = request.get_json(force=True)
    user = require_row(current_user())
    quiz_id = create_quiz(course_id, user["user_id"], data["title"], data["description"], data.get("open_at"), data.get("due_at"))
    return api_json({"quiz_id": quiz_id}, 201)

@app.route("/api/courses/<int:course_id>/quizzes")
@require_login
@require_course_member
def api_list_quizzes(course_id: int):
    return api_json({"quizzes": list_quizzes_for_course(course_id)})

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>")
@require_login
@require_course_member
def api_get_quiz(course_id: int, quiz_id: int):
    return api_json({"quiz": require_row(get_quiz(quiz_id))})

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_quiz(course_id: int, quiz_id: int):
    data = request.get_json(force=True)
    update_quiz(quiz_id, data["title"], data["description"], data.get("open_at"), data.get("due_at"))
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_delete_quiz(course_id: int, quiz_id: int):
    delete_quiz(quiz_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST"])
@require_login
@require_course_member
def api_add_quiz_question(course_id: int, quiz_id: int):
    data = request.get_json(force=True)
    add_quiz_question(quiz_id, int(data["question_id"]), int(data["points"]), int(data["position"]))
    return api_json({"ok": True}, 201)

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>", methods=["DELETE"])
@require_login
@require_course_member
def api_remove_quiz_question(course_id: int, quiz_id: int, question_id: int):
    remove_quiz_question(quiz_id, question_id)
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start", methods=["POST"])
@require_login
@require_course_member
def api_start_attempt(course_id: int, quiz_id: int):
    user = require_row(current_user())
    create_attempt(quiz_id, course_id, user["user_id"])
    return api_json({"attempt_id": create_attempt(quiz_id, course_id, user["user_id"])}, 201)

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
@require_login
@require_course_member
def api_answer_question(course_id: int, quiz_id: int, attempt_id: int):
    data = request.get_json(force=True)
    create_or_replace_answer(attempt_id, int(data["question_id"]), parse_json_field(data["answer_json"]) or "{}")
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
@require_login
@require_course_member
def api_submit_attempt(course_id: int, quiz_id: int, attempt_id: int):
    submit_attempt(attempt_id)
    return api_json({"ok": True})

@app.route("/api/my/submissions")
@require_login
def api_my_submissions():
    user = require_row(current_user())
    return api_json({"submissions": list_submissions_for_student(user["user_id"])})

@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST"])
@require_login
@require_course_member
def api_create_submission(course_id: int, assignment_id: int):
    data = request.get_json(force=True)
    user = require_row(current_user())
    sid = create_submission(assignment_id, course_id, user["user_id"], data["content_text"], data.get("attachment_upload_id"))
    return api_json({"submission_id": sid}, 201)

@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>", methods=["PUT"])
@require_login
@require_course_member
def api_update_submission(course_id: int, assignment_id: int, submission_id: int):
    data = request.get_json(force=True)
    update_submission(submission_id, data["content_text"], data.get("attachment_upload_id"))
    return api_json({"ok": True})

@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@require_login
@require_course_member
def api_list_assignment_submissions(course_id: int, assignment_id: int):
    return api_json({"submissions": list_submissions_for_assignment(assignment_id)})

@app.route("/api/my/quizzes/attempts")
@require_login
def api_my_attempts():
    user = require_row(current_user())
    return api_json({"attempts": list_attempts_for_student(user["user_id"])})


if __name__ == "__main__":
    app.run(debug=False)