from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from functools import wraps
from typing import Any, Callable, TypeVar

from flask import Flask, Response, abort, flash, g, jsonify, redirect, render_template, request, send_file, session, url_for
from werkzeug.utils import secure_filename

from db import DB_PATH, get_db, init_db, seed_admin
from repos.assignments_repo import (
    create_assignment,
    delete_assignment,
    get_assignment,
    list_assignments,
    update_assignment,
)
from repos.auth_repo import authenticate_user, create_user, get_user_by_id, get_user_by_username, list_users
from repos.comments_repo import (
    create_comment,
    delete_comment,
    get_comment,
    list_comments,
    search_comments,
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
    get_membership_by_course_user,
    list_memberships_for_course,
    list_memberships_for_user,
    list_memberships,
)
from repos.posts_repo import (
    create_post,
    delete_post,
    get_post,
    list_posts,
    search_posts,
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
    get_quiz_question_map,
    list_quizzes,
    remove_quiz_question,
    update_quiz,
)
from repos.submissions_repo import (
    create_submission,
    get_submission,
    list_submissions_for_assignment,
    list_submissions_for_student,
    update_submission,
)
from repos.uploads_repo import (
    create_upload_record,
    delete_upload_record,
    get_upload,
    list_uploads,
)
from repos.quiz_attempts_repo import (
    create_attempt,
    create_or_replace_answer,
    get_attempt,
    list_attempts_for_student,
    submit_attempt,
)

app = Flask(__name__)
app.secret_key = os.environ.get("EDUCOLLAB_SECRET_KEY", "dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

T = TypeVar("T")


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def json_response(data: dict[str, Any], status: int = 200) -> Response:
    return jsonify(data), status


@app.before_request
def bootstrap() -> None:
    init_db()
    seed_admin()
    g.db = get_db()


@app.teardown_request
def teardown_request(_: BaseException | None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def current_user() -> dict[str, Any] | None:
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return get_user_by_id(int(user_id))


def login_user(user: dict[str, Any]) -> None:
    session["user_id"] = user["user_id"]
    session["username"] = user["username"]


def logout_user() -> None:
    session.clear()


def login_required(func: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if current_user() is None:
            if request.path.startswith("/api/"):
                return json_response({"error": "unauthorized"}, 401)
            return redirect(url_for("login_view"))
        return func(*args, **kwargs)

    return wrapper


def get_json() -> dict[str, Any]:
    payload = request.get_json(silent=True)
    return payload if isinstance(payload, dict) else {}


def parse_dt(value: str | None) -> str | None:
    if value is None or value == "":
        return None
    return value


def user_role_in_course(course_id: int, user_id: int) -> str | None:
    membership = get_membership_by_course_user(course_id, user_id)
    return membership["role_in_course"] if membership else None


def course_member_required(course_id: int) -> dict[str, Any]:
    user = current_user()
    if not user:
        abort(401)
    role = user_role_in_course(course_id, user["user_id"])
    if role is None:
        abort(403)
    return user


def staff_roles() -> set[str]:
    return {"admin", "teacher", "assistant", "senior-assistant"}


def is_staff(course_id: int, user_id: int) -> bool:
    role = user_role_in_course(course_id, user_id)
    return role in staff_roles()


def is_teacher_or_admin(course_id: int, user_id: int) -> bool:
    role = user_role_in_course(course_id, user_id)
    return role in {"admin", "teacher"}


def ensure_upload_dir() -> str:
    path = os.path.join(os.path.dirname(__file__), "data", "uploads")
    os.makedirs(path, exist_ok=True)
    return path


def dictify_course(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def list_json_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [dict(r) for r in rows]


@app.get("/")
def index() -> Any:
    return redirect(url_for("courses_view") if current_user() else url_for("login_view"))


@app.get("/register")
def register_view() -> Any:
    return render_template("register.html")


@app.post("/register")
def register_post() -> Any:
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    display_name = request.form.get("display_name", "").strip() or username
    user = create_user(username, password, display_name)
    login_user(user)
    flash("Registered successfully")
    return redirect(url_for("me_view"))


@app.get("/login")
def login_view() -> Any:
    return render_template("login.html")


@app.post("/login")
def login_post() -> Any:
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    user = authenticate_user(username, password)
    if not user:
        flash("Invalid credentials")
        return render_template("login.html"), 401
    login_user(user)
    return redirect(url_for("me_view"))


@app.post("/logout")
def logout_post() -> Any:
    logout_user()
    if request.path.startswith("/api/"):
        return json_response({"ok": True})
    return redirect(url_for("login_view"))


@app.get("/me")
@login_required
def me_view() -> Any:
    return render_template("me.html", user=current_user())


@app.get("/api/auth/me")
def api_me() -> Any:
    user = current_user()
    if not user:
        return json_response({"error": "unauthorized"}, 401)
    return json_response({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.post("/api/auth/register")
def api_register() -> Any:
    payload = get_json()
    user = create_user(payload.get("username", ""), payload.get("password", ""), payload.get("display_name", "") or payload.get("username", ""))
    login_user(user)
    return json_response({"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}, 201)


@app.post("/api/auth/login")
def api_login() -> Any:
    payload = get_json()
    user = authenticate_user(payload.get("username", ""), payload.get("password", ""))
    if not user:
        return json_response({"error": "invalid_credentials"}, 401)
    login_user(user)
    return json_response({"user": {"user_id": user["user_id"], "username": user["username"], "display_name": user["display_name"]}})


@app.post("/api/auth/logout")
def api_logout() -> Any:
    logout_user()
    return json_response({"ok": True})


@app.get("/api/users")
@login_required
def api_users() -> Any:
    return json_response({"users": list_json_rows(list_users())})


@app.get("/admin/users")
@login_required
def admin_users() -> Any:
    return render_template("users.html", users=list_users())


@app.get("/courses")
@login_required
def courses_view() -> Any:
    return render_template("courses.html", courses=list_courses())


@app.post("/courses")
@login_required
def courses_create_html() -> Any:
    user = current_user()
    course_id = create_course(request.form.get("title", ""), request.form.get("description", ""), user["user_id"])
    add_or_replace_membership(course_id, user["user_id"], "teacher")
    return redirect(url_for("course_detail_view", course_id=course_id))


@app.get("/courses/new")
@login_required
def courses_new_view() -> Any:
    return render_template("course_form.html", course=None, action=url_for("courses_create_html"))


@app.get("/courses/<int:course_id>")
@login_required
def course_detail_view(course_id: int) -> Any:
    course = get_course(course_id)
    if not course:
        abort(404)
    course_member_required(course_id)
    return render_template("course_detail.html", course=course)


@app.get("/courses/<int:course_id>/edit")
@login_required
def course_edit_view(course_id: int) -> Any:
    course = get_course(course_id)
    if not course:
        abort(404)
    course_member_required(course_id)
    return render_template("course_form.html", course=course, action=url_for("course_update_html", course_id=course_id))


@app.post("/courses/<int:course_id>")
@login_required
def course_update_html(course_id: int) -> Any:
    course_member_required(course_id)
    update_course(course_id, request.form.get("title", ""), request.form.get("description", ""))
    return redirect(url_for("course_detail_view", course_id=course_id))


@app.post("/courses/<int:course_id>/delete")
@login_required
def course_delete_html(course_id: int) -> Any:
    course_member_required(course_id)
    delete_course(course_id)
    return redirect(url_for("courses_view"))


@app.get("/api/courses")
@login_required
def api_courses_list() -> Any:
    return json_response({"courses": list_json_rows(list_courses())})


@app.post("/api/courses")
@login_required
def api_courses_create() -> Any:
    user = current_user()
    payload = get_json()
    course_id = create_course(payload.get("title", ""), payload.get("description", ""), user["user_id"])
    add_or_replace_membership(course_id, user["user_id"], "teacher")
    return json_response({"course_id": course_id}, 201)


@app.get("/api/courses/<int:course_id>")
@login_required
def api_course_detail(course_id: int) -> Any:
    course = get_course(course_id)
    if not course:
        abort(404)
    course_member_required(course_id)
    return json_response({"course": dict(course)})


@app.put("/api/courses/<int:course_id>")
@login_required
def api_course_update(course_id: int) -> Any:
    course_member_required(course_id)
    payload = get_json()
    update_course(course_id, payload.get("title", ""), payload.get("description", ""))
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>")
@login_required
def api_course_delete(course_id: int) -> Any:
    course_member_required(course_id)
    delete_course(course_id)
    return json_response({"ok": True})


@app.get("/courses/<int:course_id>/members")
@login_required
def members_list_view(course_id: int) -> Any:
    course_member_required(course_id)
    return render_template("members.html", course=get_course(course_id), members=list_memberships_for_course(course_id))


@app.get("/courses/<int:course_id>/members/new")
@login_required
def members_new_view(course_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("member_form.html", course=get_course(course_id), action=url_for("members_create_html", course_id=course_id))


@app.post("/courses/<int:course_id>/members")
@login_required
def members_create_html(course_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    membership_id = add_or_replace_membership(course_id, int(request.form.get("user_id", "0")), request.form.get("role_in_course", "student"))
    return redirect(url_for("members_list_view", course_id=course_id))


@app.post("/courses/<int:course_id>/members/<int:membership_id>")
@login_required
def member_update_html(course_id: int, membership_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    membership = get_membership(membership_id)
    if not membership:
        abort(404)
    add_or_replace_membership(course_id, membership["user_id"], request.form.get("role_in_course", "student"))
    return redirect(url_for("members_list_view", course_id=course_id))


@app.post("/courses/<int:course_id>/members/<int:membership_id>/delete")
@login_required
def member_delete_html(course_id: int, membership_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    delete_membership(membership_id)
    return redirect(url_for("members_list_view", course_id=course_id))


@app.get("/memberships")
@login_required
def my_memberships_view() -> Any:
    return render_template("memberships.html", memberships=list_memberships_for_user(current_user()["user_id"]))


@app.get("/api/courses/<int:course_id>/members")
@login_required
def api_members_list(course_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"members": list_json_rows(list_memberships_for_course(course_id))})


@app.post("/api/courses/<int:course_id>/members")
@login_required
def api_members_create(course_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    payload = get_json()
    membership_id = add_or_replace_membership(course_id, int(payload.get("user_id", 0)), payload.get("role_in_course", "student"))
    return json_response({"membership_id": membership_id}, 201)


@app.put("/api/courses/<int:course_id>/members/<int:membership_id>")
@login_required
def api_members_update(course_id: int, membership_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    membership = get_membership(membership_id)
    if not membership:
        abort(404)
    payload = get_json()
    add_or_replace_membership(course_id, membership["user_id"], payload.get("role_in_course", "student"))
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>/members/<int:membership_id>")
@login_required
def api_members_delete(course_id: int, membership_id: int) -> Any:
    if not is_teacher_or_admin(course_id, current_user()["user_id"]):
        abort(403)
    delete_membership(membership_id)
    return json_response({"ok": True})


@app.get("/api/memberships")
@login_required
def api_my_memberships() -> Any:
    return json_response({"memberships": list_json_rows(list_memberships_for_user(current_user()["user_id"]))})


def posts_common(course_id: int) -> None:
    course_member_required(course_id)


@app.get("/courses/<int:course_id>/posts")
@login_required
def posts_list_view(course_id: int) -> Any:
    posts_common(course_id)
    return render_template("posts.html", course=get_course(course_id), posts=list_posts(course_id))


@app.get("/courses/<int:course_id>/posts/new")
@login_required
def post_new_view(course_id: int) -> Any:
    posts_common(course_id)
    return render_template("post_form.html", course=get_course(course_id), post=None, action=url_for("posts_create_html", course_id=course_id))


@app.post("/courses/<int:course_id>/posts")
@login_required
def posts_create_html(course_id: int) -> Any:
    user = course_member_required(course_id)
    post_id = create_post(course_id, user["user_id"], request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("post_detail_view", course_id=course_id, post_id=post_id))


@app.get("/courses/<int:course_id>/posts/<int:post_id>")
@login_required
def post_detail_view(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    post = get_post(post_id)
    if not post:
        abort(404)
    comments = list_comments(post_id)
    return render_template("post_detail.html", course=get_course(course_id), post=post, comments=comments)


@app.get("/courses/<int:course_id>/posts/<int:post_id>/edit")
@login_required
def post_edit_view(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    post = get_post(post_id)
    if not post:
        abort(404)
    return render_template("post_form.html", course=get_course(course_id), post=post, action=url_for("post_update_html", course_id=course_id, post_id=post_id))


@app.post("/courses/<int:course_id>/posts/<int:post_id>")
@login_required
def post_update_html(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    update_post(post_id, request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("post_detail_view", course_id=course_id, post_id=post_id))


@app.post("/courses/<int:course_id>/posts/<int:post_id>/delete")
@login_required
def post_delete_html(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    delete_post(post_id)
    return redirect(url_for("posts_list_view", course_id=course_id))


@app.post("/courses/<int:course_id>/posts/<int:post_id>/comments")
@login_required
def comment_create_html(course_id: int, post_id: int) -> Any:
    user = course_member_required(course_id)
    create_comment(post_id, course_id, user["user_id"], request.form.get("body", ""))
    return redirect(url_for("post_detail_view", course_id=course_id, post_id=post_id))


@app.get("/api/courses/<int:course_id>/posts")
@login_required
def api_posts_list(course_id: int) -> Any:
    posts_common(course_id)
    return json_response({"posts": list_json_rows(list_posts(course_id))})


@app.post("/api/courses/<int:course_id>/posts")
@login_required
def api_posts_create(course_id: int) -> Any:
    user = course_member_required(course_id)
    payload = get_json()
    post_id = create_post(course_id, user["user_id"], payload.get("title", ""), payload.get("body", ""))
    return json_response({"post_id": post_id}, 201)


@app.get("/api/courses/<int:course_id>/posts/<int:post_id>")
@login_required
def api_post_detail(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    post = get_post(post_id)
    if not post:
        abort(404)
    return json_response({"post": dict(post)})


@app.put("/api/courses/<int:course_id>/posts/<int:post_id>")
@login_required
def api_post_update(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    payload = get_json()
    update_post(post_id, payload.get("title", ""), payload.get("body", ""))
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>/posts/<int:post_id>")
@login_required
def api_post_delete(course_id: int, post_id: int) -> Any:
    posts_common(course_id)
    delete_post(post_id)
    return json_response({"ok": True})


@app.post("/api/courses/<int:course_id>/posts/<int:post_id>/comments")
@login_required
def api_comment_create(course_id: int, post_id: int) -> Any:
    user = course_member_required(course_id)
    payload = get_json()
    comment_id = create_comment(post_id, course_id, user["user_id"], payload.get("body", ""))
    return json_response({"comment_id": comment_id}, 201)


@app.get("/api/courses/<int:course_id>/posts/<int:post_id>/comments")
@login_required
def api_comment_list(course_id: int, post_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"comments": list_json_rows(list_comments(post_id))})


@app.put("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>")
@login_required
def api_comment_update(course_id: int, post_id: int, comment_id: int) -> Any:
    course_member_required(course_id)
    payload = get_json()
    update_comment(comment_id, payload.get("body", ""))
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>")
@login_required
def api_comment_delete(course_id: int, post_id: int, comment_id: int) -> Any:
    course_member_required(course_id)
    delete_comment(comment_id)
    return json_response({"ok": True})


@app.get("/api/courses/<int:course_id>/search/posts")
@login_required
def api_search_posts(course_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"results": list_json_rows(search_posts(course_id, request.args.get("keyword", "")))})


@app.get("/api/courses/<int:course_id>/search/comments")
@login_required
def api_search_comments(course_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"results": list_json_rows(search_comments(course_id, request.args.get("keyword", "")))})


@app.get("/courses/<int:course_id>/search")
@login_required
def search_posts_html(course_id: int) -> Any:
    course_member_required(course_id)
    return render_template("search.html", course=get_course(course_id), results=search_posts(course_id, request.args.get("keyword", "")), kind="posts")


@app.get("/courses/<int:course_id>/search/comments")
@login_required
def search_comments_html(course_id: int) -> Any:
    course_member_required(course_id)
    return render_template("search.html", course=get_course(course_id), results=search_comments(course_id, request.args.get("keyword", "")), kind="comments")


def assignment_allowed(course_id: int) -> None:
    user = current_user()
    if not user or not is_staff(course_id, user["user_id"]):
        abort(403)


@app.get("/courses/<int:course_id>/assignments")
@login_required
def assignments_list_view(course_id: int) -> Any:
    course_member_required(course_id)
    return render_template("assignments.html", course=get_course(course_id), assignments=list_assignments(course_id))


@app.get("/courses/<int:course_id>/assignments/new")
@login_required
def assignment_new_view(course_id: int) -> Any:
    assignment_allowed(course_id)
    return render_template("assignment_form.html", course=get_course(course_id), assignment=None, action=url_for("assignments_create_html", course_id=course_id))


@app.post("/courses/<int:course_id>/assignments")
@login_required
def assignments_create_html(course_id: int) -> Any:
    assignment_allowed(course_id)
    user = current_user()
    assignment_id = create_assignment(course_id, user["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
    return redirect(url_for("assignment_detail_view", course_id=course_id, assignment_id=assignment_id))


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
def assignment_detail_view(course_id: int, assignment_id: int) -> Any:
    course_member_required(course_id)
    assignment = get_assignment(assignment_id)
    if not assignment:
        abort(404)
    return render_template("assignment_detail.html", course=get_course(course_id), assignment=assignment)


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>/edit")
@login_required
def assignment_edit_view(course_id: int, assignment_id: int) -> Any:
    assignment_allowed(course_id)
    assignment = get_assignment(assignment_id)
    if not assignment:
        abort(404)
    return render_template("assignment_form.html", course=get_course(course_id), assignment=assignment, action=url_for("assignment_update_html", course_id=course_id, assignment_id=assignment_id))


@app.post("/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
def assignment_update_html(course_id: int, assignment_id: int) -> Any:
    assignment_allowed(course_id)
    update_assignment(assignment_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
    return redirect(url_for("assignment_detail_view", course_id=course_id, assignment_id=assignment_id))


@app.post("/courses/<int:course_id>/assignments/<int:assignment_id>/delete")
@login_required
def assignment_delete_html(course_id: int, assignment_id: int) -> Any:
    assignment_allowed(course_id)
    delete_assignment(assignment_id)
    return redirect(url_for("assignments_list_view", course_id=course_id))


@app.get("/api/courses/<int:course_id>/assignments")
@login_required
def api_assignments_list(course_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"assignments": list_json_rows(list_assignments(course_id))})


@app.post("/api/courses/<int:course_id>/assignments")
@login_required
def api_assignments_create(course_id: int) -> Any:
    assignment_allowed(course_id)
    payload = get_json()
    user = current_user()
    assignment_id = create_assignment(course_id, user["user_id"], payload.get("title", ""), payload.get("description", ""), payload.get("due_at") or None)
    return json_response({"assignment_id": assignment_id}, 201)


@app.get("/api/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
def api_assignment_detail(course_id: int, assignment_id: int) -> Any:
    course_member_required(course_id)
    assignment = get_assignment(assignment_id)
    if not assignment:
        abort(404)
    return json_response({"assignment": dict(assignment)})


@app.put("/api/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
def api_assignment_update(course_id: int, assignment_id: int) -> Any:
    assignment_allowed(course_id)
    payload = get_json()
    update_assignment(assignment_id, payload.get("title", ""), payload.get("description", ""), payload.get("due_at") or None)
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
def api_assignment_delete(course_id: int, assignment_id: int) -> Any:
    assignment_allowed(course_id)
    delete_assignment(assignment_id)
    return json_response({"ok": True})


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>/submit")
@login_required
def submission_new_view(course_id: int, assignment_id: int) -> Any:
    course_member_required(course_id)
    return render_template("submission_form.html", course=get_course(course_id), assignment=get_assignment(assignment_id))


@app.post("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
def submission_create_html(course_id: int, assignment_id: int) -> Any:
    user = current_user()
    sub_id = create_submission(assignment_id, course_id, user["user_id"], request.form.get("content_text", ""), request.form.get("attachment_upload_id") or None)
    return redirect(url_for("assignment_detail_view", course_id=course_id, assignment_id=assignment_id))


@app.post("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>")
@login_required
def submission_update_html(course_id: int, assignment_id: int, submission_id: int) -> Any:
    user = current_user()
    update_submission(submission_id, user["user_id"], request.form.get("content_text", ""), request.form.get("attachment_upload_id") or None)
    return redirect(url_for("assignment_detail_view", course_id=course_id, assignment_id=assignment_id))


@app.get("/my/submissions")
@login_required
def my_submissions_view() -> Any:
    return render_template("submissions.html", submissions=list_submissions_for_student(current_user()["user_id"]))


@app.get("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
def assignment_submissions_view(course_id: int, assignment_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("submissions.html", submissions=list_submissions_for_assignment(assignment_id))


@app.get("/api/my/submissions")
@login_required
def api_my_submissions() -> Any:
    return json_response({"submissions": list_json_rows(list_submissions_for_student(current_user()["user_id"]))})


@app.get("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
def api_assignment_submissions(course_id: int, assignment_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return json_response({"submissions": list_json_rows(list_submissions_for_assignment(assignment_id))})


@app.get("/courses/<int:course_id>/uploads")
@login_required
def uploads_list_view(course_id: int) -> Any:
    course_member_required(course_id)
    return render_template("uploads.html", course=get_course(course_id), uploads=list_uploads(course_id))


@app.get("/courses/<int:course_id>/uploads/new")
@login_required
def uploads_new_view(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("upload_form.html", course=get_course(course_id))


@app.post("/courses/<int:course_id>/uploads")
@login_required
def uploads_create_html(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    f = request.files.get("file")
    if not f:
        abort(400)
    upload_dir = ensure_upload_dir()
    safe_name = secure_filename(f.filename or "upload.bin")
    storage_name = f"{datetime.now(timezone.utc).timestamp():.0f}_{safe_name}"
    storage_path = os.path.join(upload_dir, storage_name)
    f.save(storage_path)
    upload_id = create_upload_record(course_id, current_user()["user_id"], safe_name, storage_path)
    return redirect(url_for("uploads_list_view", course_id=course_id))


@app.get("/courses/<int:course_id>/uploads/<int:upload_id>/download")
@login_required
def upload_download_view(course_id: int, upload_id: int) -> Any:
    course_member_required(course_id)
    upload = get_upload(upload_id)
    if not upload:
        abort(404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.post("/courses/<int:course_id>/uploads/<int:upload_id>/delete")
@login_required
def upload_delete_html(course_id: int, upload_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    upload = get_upload(upload_id)
    if upload and os.path.exists(upload["storage_path"]):
        os.remove(upload["storage_path"])
    delete_upload_record(upload_id)
    return redirect(url_for("uploads_list_view", course_id=course_id))


@app.post("/api/courses/<int:course_id>/uploads")
@login_required
def api_upload_create(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    f = request.files.get("file")
    if not f:
        abort(400)
    upload_dir = ensure_upload_dir()
    safe_name = secure_filename(f.filename or "upload.bin")
    storage_name = f"{datetime.now(timezone.utc).timestamp():.0f}_{safe_name}"
    storage_path = os.path.join(upload_dir, storage_name)
    f.save(storage_path)
    upload_id = create_upload_record(course_id, current_user()["user_id"], safe_name, storage_path)
    return json_response({"upload_id": upload_id}, 201)


@app.get("/api/courses/<int:course_id>/uploads")
@login_required
def api_uploads_list(course_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"uploads": list_json_rows(list_uploads(course_id))})


@app.get("/api/courses/<int:course_id>/uploads/<int:upload_id>/download")
@login_required
def api_upload_download(course_id: int, upload_id: int) -> Any:
    course_member_required(course_id)
    upload = get_upload(upload_id)
    if not upload:
        abort(404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.delete("/api/courses/<int:course_id>/uploads/<int:upload_id>")
@login_required
def api_upload_delete(course_id: int, upload_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    upload = get_upload(upload_id)
    if upload and os.path.exists(upload["storage_path"]):
        os.remove(upload["storage_path"])
    delete_upload_record(upload_id)
    return json_response({"ok": True})


@app.get("/courses/<int:course_id>/questions")
@login_required
def questions_list_view(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("questions.html", course=get_course(course_id), questions=list_questions(course_id))


@app.post("/courses/<int:course_id>/questions")
@login_required
def questions_create_html(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    qid = create_question(course_id, current_user()["user_id"], request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json") or None, request.form.get("answer_json") or None)
    return redirect(url_for("questions_list_view", course_id=course_id))


@app.get("/courses/<int:course_id>/questions/new")
@login_required
def question_new_view(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("question_form.html", course=get_course(course_id), question=None, action=url_for("questions_create_html", course_id=course_id))


@app.get("/courses/<int:course_id>/questions/<int:question_id>")
@login_required
def question_detail_view(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    q = get_question(question_id)
    if not q:
        abort(404)
    return render_template("question_detail.html", course=get_course(course_id), question=q)


@app.get("/courses/<int:course_id>/questions/<int:question_id>/edit")
@login_required
def question_edit_view(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    q = get_question(question_id)
    if not q:
        abort(404)
    return render_template("question_form.html", course=get_course(course_id), question=q, action=url_for("question_update_html", course_id=course_id, question_id=question_id))


@app.post("/courses/<int:course_id>/questions/<int:question_id>")
@login_required
def question_update_html(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    update_question(question_id, request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json") or None, request.form.get("answer_json") or None)
    return redirect(url_for("questions_list_view", course_id=course_id))


@app.post("/courses/<int:course_id>/questions/<int:question_id>/delete")
@login_required
def question_delete_html(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    delete_question(question_id)
    return redirect(url_for("questions_list_view", course_id=course_id))


@app.get("/api/courses/<int:course_id>/questions")
@login_required
def api_questions_list(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return json_response({"questions": list_json_rows(list_questions(course_id))})


@app.post("/api/courses/<int:course_id>/questions")
@login_required
def api_questions_create(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    payload = get_json()
    options_json = payload.get("options_json")
    answer_json = payload.get("answer_json")
    if options_json is not None and not isinstance(options_json, str):
        options_json = json.dumps(options_json)
    if answer_json is not None and not isinstance(answer_json, str):
        answer_json = json.dumps(answer_json)
    qid = create_question(course_id, current_user()["user_id"], payload.get("qtype", ""), payload.get("prompt", ""), options_json, answer_json)
    return json_response({"question_id": qid}, 201)


@app.get("/api/courses/<int:course_id>/questions/<int:question_id>")
@login_required
def api_question_detail(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    q = get_question(question_id)
    if not q:
        abort(404)
    return json_response({"question": dict(q)})


@app.put("/api/courses/<int:course_id>/questions/<int:question_id>")
@login_required
def api_question_update(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    payload = get_json()
    options_json = payload.get("options_json")
    answer_json = payload.get("answer_json")
    if options_json is not None and not isinstance(options_json, str):
        options_json = json.dumps(options_json)
    if answer_json is not None and not isinstance(answer_json, str):
        answer_json = json.dumps(answer_json)
    update_question(question_id, payload.get("qtype", ""), payload.get("prompt", ""), options_json, answer_json)
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>/questions/<int:question_id>")
@login_required
def api_question_delete(course_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    delete_question(question_id)
    return json_response({"ok": True})


@app.get("/courses/<int:course_id>/quizzes")
@login_required
def quizzes_list_view(course_id: int) -> Any:
    course_member_required(course_id)
    return render_template("quizzes.html", course=get_course(course_id), quizzes=list_quizzes(course_id))


@app.get("/courses/<int:course_id>/quizzes/new")
@login_required
def quiz_new_view(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("quiz_form.html", course=get_course(course_id), quiz=None, action=url_for("quizzes_create_html", course_id=course_id))


@app.post("/courses/<int:course_id>/quizzes")
@login_required
def quizzes_create_html(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    qid = create_quiz(course_id, current_user()["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
    return redirect(url_for("quizzes_list_view", course_id=course_id))


@app.get("/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
def quiz_detail_view(course_id: int, quiz_id: int) -> Any:
    course_member_required(course_id)
    quiz = get_quiz(quiz_id)
    if not quiz:
        abort(404)
    return render_template("quiz_detail.html", course=get_course(course_id), quiz=quiz, questions=get_quiz_question_map(quiz_id))


@app.get("/courses/<int:course_id>/quizzes/<int:quiz_id>/edit")
@login_required
def quiz_edit_view(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    quiz = get_quiz(quiz_id)
    if not quiz:
        abort(404)
    return render_template("quiz_form.html", course=get_course(course_id), quiz=quiz, action=url_for("quiz_update_html", course_id=course_id, quiz_id=quiz_id))


@app.post("/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
def quiz_update_html(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    update_quiz(quiz_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
    return redirect(url_for("quizzes_list_view", course_id=course_id))


@app.post("/courses/<int:course_id>/quizzes/<int:quiz_id>/delete")
@login_required
def quiz_delete_html(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    delete_quiz(quiz_id)
    return redirect(url_for("quizzes_list_view", course_id=course_id))


@app.get("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions")
@login_required
def quiz_questions_view(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    return render_template("quiz_questions.html", course=get_course(course_id), quiz=get_quiz(quiz_id), questions=list_questions(course_id))


@app.post("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions")
@login_required
def quiz_questions_add_html(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    add_quiz_question(quiz_id, int(request.form.get("question_id", "0")), int(request.form.get("points", "1")), int(request.form.get("position", "1")))
    return redirect(url_for("quiz_questions_view", course_id=course_id, quiz_id=quiz_id))


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions")
@login_required
def api_quiz_questions_add(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    payload = get_json()
    add_quiz_question(quiz_id, int(payload.get("question_id", 0)), int(payload.get("points", 1)), int(payload.get("position", 1)))
    return json_response({"ok": True}, 201)


@app.delete("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>")
@login_required
def api_quiz_questions_delete(course_id: int, quiz_id: int, question_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    remove_quiz_question(quiz_id, question_id)
    return json_response({"ok": True})


@app.get("/api/courses/<int:course_id>/quizzes")
@login_required
def api_quizzes_list(course_id: int) -> Any:
    course_member_required(course_id)
    return json_response({"quizzes": list_json_rows(list_quizzes(course_id))})


@app.post("/api/courses/<int:course_id>/quizzes")
@login_required
def api_quizzes_create(course_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    payload = get_json()
    quiz_id = create_quiz(course_id, current_user()["user_id"], payload.get("title", ""), payload.get("description", ""), payload.get("open_at") or None, payload.get("due_at") or None)
    return json_response({"quiz_id": quiz_id}, 201)


@app.get("/api/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
def api_quiz_detail(course_id: int, quiz_id: int) -> Any:
    course_member_required(course_id)
    quiz = get_quiz(quiz_id)
    if not quiz:
        abort(404)
    return json_response({"quiz": dict(quiz)})


@app.put("/api/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
def api_quiz_update(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    payload = get_json()
    update_quiz(quiz_id, payload.get("title", ""), payload.get("description", ""), payload.get("open_at") or None, payload.get("due_at") or None)
    return json_response({"ok": True})


@app.delete("/api/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
def api_quiz_delete(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]):
        abort(403)
    delete_quiz(quiz_id)
    return json_response({"ok": True})


@app.post("/courses/<int:course_id>/quizzes/<int:quiz_id>/start")
@login_required
def start_attempt_html(course_id: int, quiz_id: int) -> Any:
    if not is_staff(course_id, current_user()["user_id"]) and user_role_in_course(course_id, current_user()["user_id"]) != "student":
        abort(403)
    attempt_id = create_attempt(quiz_id, course_id, current_user()["user_id"])
    return redirect(url_for("quiz_detail_view", course_id=course_id, quiz_id=quiz_id))


@app.post("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers")
@login_required
def answer_question_html(course_id: int, quiz_id: int, attempt_id: int) -> Any:
    payload = request.form.to_dict()
    create_or_replace_answer(attempt_id, int(payload.get("question_id", "0")), payload.get("answer_json", "null"))
    return redirect(url_for("quiz_detail_view", course_id=course_id, quiz_id=quiz_id))


@app.post("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit")
@login_required
def submit_attempt_html(course_id: int, quiz_id: int, attempt_id: int) -> Any:
    submit_attempt(attempt_id)
    return redirect(url_for("quiz_detail_view", course_id=course_id, quiz_id=quiz_id))


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start")
@login_required
def api_start_attempt(course_id: int, quiz_id: int) -> Any:
    attempt_id = create_attempt(quiz_id, course_id, current_user()["user_id"])
    return json_response({"attempt_id": attempt_id}, 201)


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers")
@login_required
def api_answer_question(course_id: int, quiz_id: int, attempt_id: int) -> Any:
    payload = get_json()
    create_or_replace_answer(attempt_id, int(payload.get("question_id", 0)), payload.get("answer_json", "null"))
    return json_response({"ok": True})


@app.post("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit")
@login_required
def api_submit_attempt(course_id: int, quiz_id: int, attempt_id: int) -> Any:
    submit_attempt(attempt_id)
    return json_response({"ok": True})


@app.get("/api/my/quizzes/attempts")
@login_required
def api_my_attempts() -> Any:
    return json_response({"attempts": list_json_rows(list_attempts_for_student(current_user()["user_id"]))})


if __name__ == "__main__":
    app.run(debug=True)