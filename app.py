from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from typing import Any, Callable

from flask import Flask, abort, g, jsonify, redirect, render_template, request, send_file, session, url_for

from db import DB_PATH, ensure_data_dirs
from repos.auth_repo import authenticate_user, get_user_by_id, get_user_by_username
from repos.courses_repo import (
    create_course,
    delete_course as repo_delete_course,
    get_course,
    list_courses,
    update_course,
)
from repos.assignments_repo import (
    create_assignment,
    delete_assignment,
    get_assignment,
    list_assignments,
    list_submissions_for_assignment,
    update_assignment,
)
from repos.comments_repo import (
    create_comment,
    delete_comment,
    get_comment,
    list_comments_for_post,
    search_comments,
    update_comment,
)
from repos.memberships_repo import (
    add_or_replace_membership,
    delete_membership,
    get_membership,
    get_membership_by_course_and_user,
    list_memberships_for_course,
    list_memberships_for_user,
)
from repos.posts_repo import (
    create_post,
    delete_post,
    get_post,
    list_posts_for_course,
    search_posts,
    update_post,
)
from repos.questions_repo import (
    create_question,
    delete_question,
    get_question,
    list_questions_for_course,
    update_question,
)
from repos.quiz_repo import (
    add_or_replace_quiz_question,
    create_quiz,
    create_quiz_attempt,
    create_quiz_answer,
    delete_quiz,
    get_quiz,
    get_quiz_attempt,
    list_quiz_attempts_for_student,
    list_quiz_questions_for_quiz,
    list_quizzes_for_course,
    remove_quiz_question,
    submit_quiz_attempt,
    update_quiz,
)
from repos.submissions_repo import (
    create_submission,
    get_submission,
    list_my_submissions,
    list_submissions_for_assignment as repo_list_submissions_for_assignment,
    update_submission,
)
from repos.uploads_repo import (
    create_upload,
    delete_upload as repo_delete_upload,
    get_upload,
    list_uploads_for_course,
)
from repos.users_repo import create_user, list_users

app = Flask(__name__)
app.secret_key = "educollab-dev-secret"
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def json_response(payload: dict[str, Any], status: int = 200):
    return jsonify(payload), status


def current_user() -> dict[str, Any] | None:
    uid = session.get("user_id")
    if uid is None:
        return None
    return get_user_by_id(int(uid))


def login_required(fn: Callable[..., Any]):
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        if current_user() is None:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)

    return wrapper


def api_login_required(fn: Callable[..., Any]):
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        user = current_user()
        if user is None:
            return json_response({"error": "unauthorized"}, 401)
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def course_member_required(course_id: int):
    user = current_user()
    if user is None:
        abort(401)
    membership = get_membership_by_course_and_user(course_id, user["user_id"])
    if membership is None:
        abort(403)
    return membership


def staff_roles() -> set[str]:
    return {"admin", "teacher", "assistant", "senior-assistant"}


def require_staff(course_id: int):
    membership = course_member_required(course_id)
    if membership["role_in_course"] not in staff_roles():
        abort(403)
    return membership


def can_manage_course(course_id: int) -> bool:
    user = current_user()
    if user is None:
        return False
    if user["username"] == "admin":
        return True
    membership = get_membership_by_course_and_user(course_id, user["user_id"])
    return bool(membership and membership["role_in_course"] in {"admin", "teacher"})


@app.before_request
def bootstrap() -> None:
    ensure_data_dirs()
    from repos.schema import init_db, seed_admin

    init_db()
    seed_admin()
    g.current_user = current_user()


def to_user_dict(row: dict[str, Any]) -> dict[str, Any]:
    return {k: row[k] for k in ("user_id", "username", "display_name")}


def to_course_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_membership_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_post_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_comment_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_assignment_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_upload_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_question_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def to_quiz_dict(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row)


def parse_json_field(value: Any) -> Any:
    if value is None or value == "":
        return None
    if isinstance(value, (dict, list, int, float, bool)):
        return value
    text = str(value)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


@app.route("/")
def index():
    if current_user():
        return redirect(url_for("courses_list_html"))
    return render_template("index.html", user=None)


@app.route("/register", methods=["GET", "POST"])
def register_html():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip()
        user = create_user(username, password, display_name)
        session["user_id"] = user["user_id"]
        return redirect(url_for("me_html"))
    return render_template("auth/register.html", user=current_user())


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = authenticate_user(username, password)
        if user is None:
            return render_template("auth/login.html", user=None, error="Invalid credentials"), 401
        session["user_id"] = user["user_id"]
        return redirect(url_for("me_html"))
    return render_template("auth/login.html", user=current_user())


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/me")
@login_required
def me_html():
    return render_template("auth/me.html", user=current_user())


@app.route("/admin/users")
@login_required
def admin_users_html():
    return render_template("users/list.html", user=current_user(), users=list_users())


@app.route("/memberships")
@login_required
def memberships_html():
    user = current_user()
    return render_template("memberships/list.html", user=user, memberships=list_memberships_for_user(user["user_id"]))


@app.route("/courses")
@login_required
def courses_list_html():
    return render_template("courses/list.html", user=current_user(), courses=list_courses())


@app.route("/courses/new")
@login_required
def courses_new_html():
    return render_template("courses/form.html", user=current_user(), course=None, action=url_for("courses_create_html"))


@app.route("/courses", methods=["POST"])
@login_required
def courses_create_html():
    course = create_course(request.form.get("title", ""), request.form.get("description", ""), current_user()["user_id"])
    return redirect(url_for("courses_detail_html", course_id=course["course_id"]))


@app.route("/courses/<int:course_id>")
@login_required
def courses_detail_html(course_id: int):
    course = get_course(course_id) or abort(404)
    return render_template("courses/detail.html", user=current_user(), course=course)


@app.route("/courses/<int:course_id>/edit")
@login_required
def courses_edit_html(course_id: int):
    course = get_course(course_id) or abort(404)
    return render_template("courses/form.html", user=current_user(), course=course, action=url_for("courses_update_html", course_id=course_id))


@app.route("/courses/<int:course_id>", methods=["POST"])
@login_required
def courses_update_html(course_id: int):
    update_course(course_id, request.form.get("title", ""), request.form.get("description", ""))
    return redirect(url_for("courses_detail_html", course_id=course_id))


@app.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
def courses_delete_html(course_id: int):
    repo_delete_course(course_id)
    return redirect(url_for("courses_list_html"))


@app.route("/courses/<int:course_id>/members")
@login_required
def members_list_html(course_id: int):
    require_staff(course_id)
    return render_template("memberships/list_course.html", user=current_user(), course=get_course(course_id), members=list_memberships_for_course(course_id))


@app.route("/courses/<int:course_id>/members/new")
@login_required
def members_new_html(course_id: int):
    require_staff(course_id)
    return render_template("memberships/form.html", user=current_user(), course=get_course(course_id), users=list_users(), action=url_for("members_create_html", course_id=course_id))


@app.route("/courses/<int:course_id>/members", methods=["POST"])
@login_required
def members_create_html(course_id: int):
    require_staff(course_id)
    add_or_replace_membership(course_id, int(request.form["user_id"]), request.form["role_in_course"])
    return redirect(url_for("members_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>", methods=["POST"])
@login_required
def members_update_html(course_id: int, membership_id: int):
    require_staff(course_id)
    membership = get_membership(membership_id) or abort(404)
    add_or_replace_membership(course_id, membership["user_id"], request.form["role_in_course"])
    return redirect(url_for("members_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/members/<int:membership_id>/delete", methods=["POST"])
@login_required
def members_delete_html(course_id: int, membership_id: int):
    require_staff(course_id)
    delete_membership(membership_id)
    return redirect(url_for("members_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/posts")
@login_required
def posts_list_html(course_id: int):
    course_member_required(course_id)
    return render_template("posts/list.html", user=current_user(), course=get_course(course_id), posts=list_posts_for_course(course_id))


@app.route("/courses/<int:course_id>/posts/new")
@login_required
def posts_new_html(course_id: int):
    course_member_required(course_id)
    return render_template("posts/form.html", user=current_user(), course=get_course(course_id), post=None, action=url_for("posts_create_html", course_id=course_id))


@app.route("/courses/<int:course_id>/posts", methods=["POST"])
@login_required
def posts_create_html(course_id: int):
    course_member_required(course_id)
    post = create_post(course_id, current_user()["user_id"], request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("posts_detail_html", course_id=course_id, post_id=post["post_id"]))


@app.route("/courses/<int:course_id>/posts/<int:post_id>")
@login_required
def posts_detail_html(course_id: int, post_id: int):
    course_member_required(course_id)
    return render_template("posts/detail.html", user=current_user(), course=get_course(course_id), post=get_post(post_id) or abort(404), comments=list_comments_for_post(post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/edit")
@login_required
def posts_edit_html(course_id: int, post_id: int):
    course_member_required(course_id)
    return render_template("posts/form.html", user=current_user(), course=get_course(course_id), post=get_post(post_id) or abort(404), action=url_for("posts_update_html", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>", methods=["POST"])
@login_required
def posts_update_html(course_id: int, post_id: int):
    course_member_required(course_id)
    update_post(post_id, request.form.get("title", ""), request.form.get("body", ""))
    return redirect(url_for("posts_detail_html", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/delete", methods=["POST"])
@login_required
def posts_delete_html(course_id: int, post_id: int):
    course_member_required(course_id)
    delete_post(post_id)
    return redirect(url_for("posts_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST"])
@login_required
def comments_create_html(course_id: int, post_id: int):
    course_member_required(course_id)
    create_comment(post_id, course_id, current_user()["user_id"], request.form.get("body", ""))
    return redirect(url_for("posts_detail_html", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["POST"])
@login_required
def comments_update_html(course_id: int, post_id: int, comment_id: int):
    course_member_required(course_id)
    update_comment(comment_id, request.form.get("body", ""))
    return redirect(url_for("posts_detail_html", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>/delete", methods=["POST"])
@login_required
def comments_delete_html(course_id: int, post_id: int, comment_id: int):
    course_member_required(course_id)
    delete_comment(comment_id)
    return redirect(url_for("posts_detail_html", course_id=course_id, post_id=post_id))


@app.route("/courses/<int:course_id>/search")
@login_required
def search_posts_html(course_id: int):
    course_member_required(course_id)
    keyword = request.args.get("keyword", "")
    return render_template("search/results.html", user=current_user(), course=get_course(course_id), results=search_posts(course_id, keyword), kind="posts", keyword=keyword)


@app.route("/courses/<int:course_id>/search/comments")
@login_required
def search_comments_html(course_id: int):
    course_member_required(course_id)
    keyword = request.args.get("keyword", "")
    return render_template("search/results.html", user=current_user(), course=get_course(course_id), results=search_comments(course_id, keyword), kind="comments", keyword=keyword)


@app.route("/courses/<int:course_id>/assignments")
@login_required
def assignments_list_html(course_id: int):
    course_member_required(course_id)
    return render_template("assignments/list.html", user=current_user(), course=get_course(course_id), assignments=list_assignments(course_id))


@app.route("/courses/<int:course_id>/assignments/new")
@login_required
def assignments_new_html(course_id: int):
    require_staff(course_id)
    return render_template("assignments/form.html", user=current_user(), course=get_course(course_id), assignment=None, action=url_for("assignments_create_html", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments", methods=["POST"])
@login_required
def assignments_create_html(course_id: int):
    require_staff(course_id)
    assignment = create_assignment(course_id, current_user()["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
    return redirect(url_for("assignments_detail_html", course_id=course_id, assignment_id=assignment["assignment_id"]))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>")
@login_required
def assignments_detail_html(course_id: int, assignment_id: int):
    course_member_required(course_id)
    return render_template("assignments/detail.html", user=current_user(), course=get_course(course_id), assignment=get_assignment(assignment_id) or abort(404), submissions=list_submissions_for_assignment(assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/edit")
@login_required
def assignments_edit_html(course_id: int, assignment_id: int):
    require_staff(course_id)
    return render_template("assignments/form.html", user=current_user(), course=get_course(course_id), assignment=get_assignment(assignment_id) or abort(404), action=url_for("assignments_update_html", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["POST"])
@login_required
def assignments_update_html(course_id: int, assignment_id: int):
    require_staff(course_id)
    update_assignment(assignment_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("due_at") or None)
    return redirect(url_for("assignments_detail_html", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/delete", methods=["POST"])
@login_required
def assignments_delete_html(course_id: int, assignment_id: int):
    require_staff(course_id)
    delete_assignment(assignment_id)
    return redirect(url_for("assignments_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submit")
@login_required
def submissions_new_html(course_id: int, assignment_id: int):
    course_member_required(course_id)
    return render_template("submissions/form.html", user=current_user(), course=get_course(course_id), assignment=get_assignment(assignment_id) or abort(404), action=url_for("submissions_create_html", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST"])
@login_required
def submissions_create_html(course_id: int, assignment_id: int):
    course_member_required(course_id)
    create_submission(assignment_id, course_id, current_user()["user_id"], request.form.get("content_text", ""), request.form.get("attachment_upload_id") or None)
    return redirect(url_for("assignments_detail_html", course_id=course_id, assignment_id=assignment_id))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>", methods=["POST"])
@login_required
def submissions_update_html(course_id: int, assignment_id: int, submission_id: int):
    course_member_required(course_id)
    update_submission(submission_id, request.form.get("content_text", ""), request.form.get("attachment_upload_id") or None)
    return redirect(url_for("assignments_detail_html", course_id=course_id, assignment_id=assignment_id))


@app.route("/my/submissions")
@login_required
def my_submissions_html():
    return render_template("submissions/list.html", user=current_user(), submissions=list_my_submissions(current_user()["user_id"]))


@app.route("/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@login_required
def submissions_list_html(course_id: int, assignment_id: int):
    require_staff(course_id)
    return render_template("submissions/list.html", user=current_user(), submissions=repo_list_submissions_for_assignment(assignment_id))


@app.route("/courses/<int:course_id>/uploads")
@login_required
def uploads_list_html(course_id: int):
    course_member_required(course_id)
    return render_template("uploads/list.html", user=current_user(), course=get_course(course_id), uploads=list_uploads_for_course(course_id))


@app.route("/courses/<int:course_id>/uploads/new")
@login_required
def uploads_new_html(course_id: int):
    require_staff(course_id)
    return render_template("uploads/form.html", user=current_user(), course=get_course(course_id), action=url_for("uploads_create_html", course_id=course_id))


@app.route("/courses/<int:course_id>/uploads", methods=["POST"])
@login_required
def uploads_create_html(course_id: int):
    require_staff(course_id)
    file = request.files["file"]
    upload = create_upload(course_id, current_user()["user_id"], file)
    return redirect(url_for("uploads_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/download")
@login_required
def uploads_download_html(course_id: int, upload_id: int):
    course_member_required(course_id)
    upload = get_upload(upload_id) or abort(404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/courses/<int:course_id>/uploads/<int:upload_id>/delete", methods=["POST"])
@login_required
def uploads_delete_html(course_id: int, upload_id: int):
    require_staff(course_id)
    repo_delete_upload(upload_id)
    return redirect(url_for("uploads_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/questions")
@login_required
def questions_list_html(course_id: int):
    require_staff(course_id)
    return render_template("questions/list.html", user=current_user(), course=get_course(course_id), questions=list_questions_for_course(course_id))


@app.route("/courses/<int:course_id>/questions/new")
@login_required
def questions_new_html(course_id: int):
    require_staff(course_id)
    return render_template("questions/form.html", user=current_user(), course=get_course(course_id), question=None, action=url_for("questions_create_html", course_id=course_id))


@app.route("/courses/<int:course_id>/questions", methods=["POST"])
@login_required
def questions_create_html(course_id: int):
    require_staff(course_id)
    q = create_question(course_id, current_user()["user_id"], request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json") or None, request.form.get("answer_json") or None)
    return redirect(url_for("questions_detail_html", course_id=course_id, question_id=q["question_id"]))


@app.route("/courses/<int:course_id>/questions/<int:question_id>")
@login_required
def questions_detail_html(course_id: int, question_id: int):
    require_staff(course_id)
    return render_template("questions/detail.html", user=current_user(), course=get_course(course_id), question=get_question(question_id) or abort(404))


@app.route("/courses/<int:course_id>/questions/<int:question_id>/edit")
@login_required
def questions_edit_html(course_id: int, question_id: int):
    require_staff(course_id)
    return render_template("questions/form.html", user=current_user(), course=get_course(course_id), question=get_question(question_id) or abort(404), action=url_for("questions_update_html", course_id=course_id, question_id=question_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>", methods=["POST"])
@login_required
def questions_update_html(course_id: int, question_id: int):
    require_staff(course_id)
    update_question(question_id, request.form.get("qtype", ""), request.form.get("prompt", ""), request.form.get("options_json") or None, request.form.get("answer_json") or None)
    return redirect(url_for("questions_detail_html", course_id=course_id, question_id=question_id))


@app.route("/courses/<int:course_id>/questions/<int:question_id>/delete", methods=["POST"])
@login_required
def questions_delete_html(course_id: int, question_id: int):
    require_staff(course_id)
    delete_question(question_id)
    return redirect(url_for("questions_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes")
@login_required
def quizzes_list_html(course_id: int):
    course_member_required(course_id)
    return render_template("quizzes/list.html", user=current_user(), course=get_course(course_id), quizzes=list_quizzes_for_course(course_id))


@app.route("/courses/<int:course_id>/quizzes/new")
@login_required
def quizzes_new_html(course_id: int):
    require_staff(course_id)
    return render_template("quizzes/form.html", user=current_user(), course=get_course(course_id), quiz=None, action=url_for("quizzes_create_html", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes", methods=["POST"])
@login_required
def quizzes_create_html(course_id: int):
    require_staff(course_id)
    quiz = create_quiz(course_id, current_user()["user_id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
    return redirect(url_for("quizzes_detail_html", course_id=course_id, quiz_id=quiz["quiz_id"]))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>")
@login_required
def quizzes_detail_html(course_id: int, quiz_id: int):
    course_member_required(course_id)
    return render_template("quizzes/detail.html", user=current_user(), course=get_course(course_id), quiz=get_quiz(quiz_id) or abort(404), quiz_questions=list_quiz_questions_for_quiz(quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/edit")
@login_required
def quizzes_edit_html(course_id: int, quiz_id: int):
    require_staff(course_id)
    return render_template("quizzes/form.html", user=current_user(), course=get_course(course_id), quiz=get_quiz(quiz_id) or abort(404), action=url_for("quizzes_update_html", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["POST"])
@login_required
def quizzes_update_html(course_id: int, quiz_id: int):
    require_staff(course_id)
    update_quiz(quiz_id, request.form.get("title", ""), request.form.get("description", ""), request.form.get("open_at") or None, request.form.get("due_at") or None)
    return redirect(url_for("quizzes_detail_html", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/delete", methods=["POST"])
@login_required
def quizzes_delete_html(course_id: int, quiz_id: int):
    require_staff(course_id)
    delete_quiz(quiz_id)
    return redirect(url_for("quizzes_list_html", course_id=course_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["GET", "POST"])
@login_required
def quizzes_questions_html(course_id: int, quiz_id: int):
    require_staff(course_id)
    if request.method == "POST":
        add_or_replace_quiz_question(quiz_id, int(request.form["question_id"]), int(request.form["points"]), int(request.form["position"]))
        return redirect(url_for("quizzes_detail_html", course_id=course_id, quiz_id=quiz_id))
    return render_template("quizzes/questions.html", user=current_user(), course=get_course(course_id), quiz=get_quiz(quiz_id) or abort(404), questions=list_questions_for_course(course_id), quiz_questions=list_quiz_questions_for_quiz(quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>/delete", methods=["POST"])
@login_required
def quizzes_question_delete_html(course_id: int, quiz_id: int, question_id: int):
    require_staff(course_id)
    remove_quiz_question(quiz_id, question_id)
    return redirect(url_for("quizzes_questions_html", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/start", methods=["POST"])
@login_required
def quiz_start_html(course_id: int, quiz_id: int):
    course_member_required(course_id)
    attempt = create_quiz_attempt(quiz_id, course_id, current_user()["user_id"])
    return redirect(url_for("quizzes_detail_html", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
@login_required
def quiz_answer_html(course_id: int, quiz_id: int, attempt_id: int):
    course_member_required(course_id)
    create_quiz_answer(attempt_id, int(request.form["question_id"]), request.form.get("answer_json", "null"))
    return redirect(url_for("quizzes_detail_html", course_id=course_id, quiz_id=quiz_id))


@app.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
@login_required
def quiz_submit_html(course_id: int, quiz_id: int, attempt_id: int):
    course_member_required(course_id)
    submit_quiz_attempt(attempt_id)
    return redirect(url_for("quizzes_detail_html", course_id=course_id, quiz_id=quiz_id))


@app.route("/my/quizzes")
@login_required
def my_quizzes_html():
    return render_template("quizzes/attempts.html", user=current_user(), attempts=list_quiz_attempts_for_student(current_user()["user_id"]))


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(force=True, silent=True) or {}
    user = create_user(data.get("username", ""), data.get("password", ""), data.get("display_name", ""))
    session["user_id"] = user["user_id"]
    return json_response(to_user_dict(user), 201)


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True, silent=True) or {}
    user = authenticate_user(data.get("username", ""), data.get("password", ""))
    if user is None:
        return json_response({"error": "invalid credentials"}, 401)
    session["user_id"] = user["user_id"]
    return json_response({"user": to_user_dict(user)})


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return json_response({"ok": True})


@app.route("/api/auth/me")
def api_me():
    user = current_user()
    if user is None:
        return json_response({"error": "unauthorized"}, 401)
    return json_response({"user": to_user_dict(user)})


@app.route("/api/users")
@api_login_required
def api_users():
    return json_response({"users": [to_user_dict(u) for u in list_users()]})


@app.route("/api/courses", methods=["POST"])
@api_login_required
def api_courses_create():
    data = request.get_json(force=True, silent=True) or {}
    course = create_course(data.get("title", ""), data.get("description", ""), g.current_user["user_id"])
    return json_response({"course_id": course["course_id"]}, 201)


@app.route("/api/courses")
@api_login_required
def api_courses_list():
    return json_response({"courses": [to_course_dict(c) for c in list_courses()]})


@app.route("/api/courses/<int:course_id>")
@api_login_required
def api_courses_detail(course_id: int):
    course = get_course(course_id)
    if course is None:
        return json_response({"error": "not found"}, 404)
    return json_response({"course": to_course_dict(course)})


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
@api_login_required
def api_courses_update(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_course(course_id, data.get("title", ""), data.get("description", ""))
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
@api_login_required
def api_courses_delete(course_id: int):
    repo_delete_course(course_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/members", methods=["POST"])
@api_login_required
def api_members_create(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    membership_id = add_or_replace_membership(course_id, int(data["user_id"]), data["role_in_course"])
    return json_response({"membership_id": membership_id}, 201)


@app.route("/api/courses/<int:course_id>/members")
@api_login_required
def api_members_list(course_id: int):
    return json_response({"members": [to_membership_dict(m) for m in list_memberships_for_course(course_id)]})


@app.route("/api/memberships")
@api_login_required
def api_my_memberships():
    return json_response({"memberships": [to_membership_dict(m) for m in list_memberships_for_user(g.current_user["user_id"])]})


@app.route("/api/courses/<int:course_id>/members/<int:membership_id>", methods=["PUT"])
@api_login_required
def api_member_update(course_id: int, membership_id: int):
    data = request.get_json(force=True, silent=True) or {}
    membership = get_membership(membership_id)
    if membership is None:
        return json_response({"error": "not found"}, 404)
    add_or_replace_membership(course_id, membership["user_id"], data["role_in_course"])
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/members/<int:membership_id>", methods=["DELETE"])
@api_login_required
def api_member_delete(course_id: int, membership_id: int):
    delete_membership(membership_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/posts", methods=["POST"])
@api_login_required
def api_posts_create(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    post = create_post(course_id, g.current_user["user_id"], data.get("title", ""), data.get("body", ""))
    return json_response({"post_id": post["post_id"]}, 201)


@app.route("/api/courses/<int:course_id>/posts")
@api_login_required
def api_posts_list(course_id: int):
    return json_response({"posts": [to_post_dict(p) for p in list_posts_for_course(course_id)]})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>")
@api_login_required
def api_posts_detail(course_id: int, post_id: int):
    post = get_post(post_id)
    if post is None:
        return json_response({"error": "not found"}, 404)
    return json_response({"post": to_post_dict(post)})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["PUT"])
@api_login_required
def api_posts_update(course_id: int, post_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_post(post_id, data.get("title", ""), data.get("body", ""))
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>", methods=["DELETE"])
@api_login_required
def api_posts_delete(course_id: int, post_id: int):
    delete_post(post_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments", methods=["POST"])
@api_login_required
def api_comments_create(course_id: int, post_id: int):
    data = request.get_json(force=True, silent=True) or {}
    comment = create_comment(post_id, course_id, g.current_user["user_id"], data.get("body", ""))
    return json_response({"comment_id": comment["comment_id"]}, 201)


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments")
@api_login_required
def api_comments_list(course_id: int, post_id: int):
    return json_response({"comments": [to_comment_dict(c) for c in list_comments_for_post(post_id)]})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["PUT"])
@api_login_required
def api_comments_update(course_id: int, post_id: int, comment_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_comment(comment_id, data.get("body", ""))
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/posts/<int:post_id>/comments/<int:comment_id>", methods=["DELETE"])
@api_login_required
def api_comments_delete(course_id: int, post_id: int, comment_id: int):
    delete_comment(comment_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/search/posts")
@api_login_required
def api_search_posts(course_id: int):
    return json_response({"results": [to_post_dict(p) for p in search_posts(course_id, request.args.get("keyword", ""))]})


@app.route("/api/courses/<int:course_id>/search/comments")
@api_login_required
def api_search_comments(course_id: int):
    return json_response({"results": [to_comment_dict(c) for c in search_comments(course_id, request.args.get("keyword", ""))]})


@app.route("/api/courses/<int:course_id>/assignments", methods=["POST"])
@api_login_required
def api_assignments_create(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    assignment = create_assignment(course_id, g.current_user["user_id"], data.get("title", ""), data.get("description", ""), data.get("due_at"))
    return json_response({"assignment_id": assignment["assignment_id"]}, 201)


@app.route("/api/courses/<int:course_id>/assignments")
@api_login_required
def api_assignments_list(course_id: int):
    return json_response({"assignments": [to_assignment_dict(a) for a in list_assignments(course_id)]})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>")
@api_login_required
def api_assignments_detail(course_id: int, assignment_id: int):
    assignment = get_assignment(assignment_id)
    if assignment is None:
        return json_response({"error": "not found"}, 404)
    return json_response({"assignment": to_assignment_dict(assignment)})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["PUT"])
@api_login_required
def api_assignments_update(course_id: int, assignment_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_assignment(assignment_id, data.get("title", ""), data.get("description", ""), data.get("due_at"))
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>", methods=["DELETE"])
@api_login_required
def api_assignments_delete(course_id: int, assignment_id: int):
    delete_assignment(assignment_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/uploads", methods=["POST"])
@api_login_required
def api_uploads_create(course_id: int):
    file = request.files["file"]
    upload = create_upload(course_id, g.current_user["user_id"], file)
    return json_response({"upload_id": upload["upload_id"]}, 201)


@app.route("/api/courses/<int:course_id>/uploads")
@api_login_required
def api_uploads_list(course_id: int):
    return json_response({"uploads": [to_upload_dict(u) for u in list_uploads_for_course(course_id)]})


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>/download")
@api_login_required
def api_uploads_download(course_id: int, upload_id: int):
    upload = get_upload(upload_id)
    if upload is None:
        return json_response({"error": "not found"}, 404)
    return send_file(upload["storage_path"], as_attachment=True, download_name=upload["original_name"])


@app.route("/api/courses/<int:course_id>/uploads/<int:upload_id>", methods=["DELETE"])
@api_login_required
def api_uploads_delete(course_id: int, upload_id: int):
    repo_delete_upload(upload_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions", methods=["POST"])
@api_login_required
def api_submissions_create(course_id: int, assignment_id: int):
    data = request.get_json(force=True, silent=True) or {}
    submission = create_submission(assignment_id, course_id, g.current_user["user_id"], data.get("content_text", ""), data.get("attachment_upload_id"))
    return json_response({"submission_id": submission["submission_id"]}, 201)


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions/<int:submission_id>", methods=["PUT"])
@api_login_required
def api_submissions_update(course_id: int, assignment_id: int, submission_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_submission(submission_id, data.get("content_text", ""), data.get("attachment_upload_id"))
    return json_response({"ok": True})


@app.route("/api/my/submissions")
@api_login_required
def api_my_submissions():
    return json_response({"submissions": [dict(s) for s in list_my_submissions(g.current_user["user_id"])]})


@app.route("/api/courses/<int:course_id>/assignments/<int:assignment_id>/submissions")
@api_login_required
def api_assignment_submissions(course_id: int, assignment_id: int):
    return json_response({"submissions": [dict(s) for s in repo_list_submissions_for_assignment(assignment_id)]})


@app.route("/api/courses/<int:course_id>/questions", methods=["POST"])
@api_login_required
def api_questions_create(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    q = create_question(course_id, g.current_user["user_id"], data.get("qtype", ""), data.get("prompt", ""), data.get("options_json"), data.get("answer_json"))
    return json_response({"question_id": q["question_id"]}, 201)


@app.route("/api/courses/<int:course_id>/questions")
@api_login_required
def api_questions_list(course_id: int):
    return json_response({"questions": [to_question_dict(q) for q in list_questions_for_course(course_id)]})


@app.route("/api/courses/<int:course_id>/questions/<int:question_id>")
@api_login_required
def api_questions_detail(course_id: int, question_id: int):
    q = get_question(question_id)
    if q is None:
        return json_response({"error": "not found"}, 404)
    return json_response({"question": to_question_dict(q)})


@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["PUT"])
@api_login_required
def api_questions_update(course_id: int, question_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_question(question_id, data.get("qtype", ""), data.get("prompt", ""), data.get("options_json"), data.get("answer_json"))
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/questions/<int:question_id>", methods=["DELETE"])
@api_login_required
def api_questions_delete(course_id: int, question_id: int):
    delete_question(question_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes", methods=["POST"])
@api_login_required
def api_quizzes_create(course_id: int):
    data = request.get_json(force=True, silent=True) or {}
    quiz = create_quiz(course_id, g.current_user["user_id"], data.get("title", ""), data.get("description", ""), data.get("open_at"), data.get("due_at"))
    return json_response({"quiz_id": quiz["quiz_id"]}, 201)


@app.route("/api/courses/<int:course_id>/quizzes")
@api_login_required
def api_quizzes_list(course_id: int):
    return json_response({"quizzes": [to_quiz_dict(q) for q in list_quizzes_for_course(course_id)]})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>")
@api_login_required
def api_quizzes_detail(course_id: int, quiz_id: int):
    quiz = get_quiz(quiz_id)
    if quiz is None:
        return json_response({"error": "not found"}, 404)
    return json_response({"quiz": to_quiz_dict(quiz)})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["PUT"])
@api_login_required
def api_quizzes_update(course_id: int, quiz_id: int):
    data = request.get_json(force=True, silent=True) or {}
    update_quiz(quiz_id, data.get("title", ""), data.get("description", ""), data.get("open_at"), data.get("due_at"))
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>", methods=["DELETE"])
@api_login_required
def api_quizzes_delete(course_id: int, quiz_id: int):
    delete_quiz(quiz_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["POST"])
@api_login_required
def api_quiz_questions_create(course_id: int, quiz_id: int):
    data = request.get_json(force=True, silent=True) or {}
    add_or_replace_quiz_question(quiz_id, int(data["question_id"]), int(data["points"]), int(data["position"]))
    return json_response({"ok": True}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>", methods=["DELETE"])
@api_login_required
def api_quiz_questions_delete(course_id: int, quiz_id: int, question_id: int):
    remove_quiz_question(quiz_id, question_id)
    return json_response({"ok": True})


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/start", methods=["POST"])
@api_login_required
def api_quiz_start(course_id: int, quiz_id: int):
    attempt = create_quiz_attempt(quiz_id, course_id, g.current_user["user_id"])
    return json_response({"attempt_id": attempt["attempt_id"]}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/answers", methods=["POST"])
@api_login_required
def api_quiz_answer(course_id: int, quiz_id: int, attempt_id: int):
    data = request.get_json(force=True, silent=True) or {}
    create_quiz_answer(attempt_id, int(data["question_id"]), data.get("answer_json"))
    return json_response({"ok": True}, 201)


@app.route("/api/courses/<int:course_id>/quizzes/<int:quiz_id>/attempts/<int:attempt_id>/submit", methods=["POST"])
@api_login_required
def api_quiz_submit(course_id: int, quiz_id: int, attempt_id: int):
    submit_quiz_attempt(attempt_id)
    return json_response({"ok": True})


@app.route("/api/my/quizzes/attempts")
@api_login_required
def api_my_quiz_attempts():
    return json_response({"attempts": [dict(a) for a in list_quiz_attempts_for_student(g.current_user["user_id"])]})


if __name__ == "__main__":
    app.run(debug=True)