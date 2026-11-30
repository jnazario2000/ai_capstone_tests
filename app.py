```python
from flask import Flask, request, jsonify, redirect, url_for, session, render_template
from repos import users_repo, courses_repo, memberships_repo, posts_repo, comments_repo, assignments_repo, uploads_repo, questions_repo, quizzes_repo, quiz_questions_repo, quiz_attempts_repo, quiz_answers_repo
from util import hash_password, verify_password
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "app.db")

@app.before_request
def init_db():
    if not os.path.exists(DB_PATH):
        users_repo.create_tables()
        courses_repo.create_tables()
        memberships_repo.create_tables()
        posts_repo.create_tables()
        comments_repo.create_tables()
        assignments_repo.create_tables()
        uploads_repo.create_tables()
        questions_repo.create_tables()
        quizzes_repo.create_tables()
        quiz_questions_repo.create_tables()
        quiz_attempts_repo.create_tables()
        quiz_answers_repo.create_tables()
        seed_admin()

def seed_admin():
    users_repo.seed_admin()

@app.route('/register', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        display_name = request.form['display_name']
        password_hash = hash_password(password)
        users_repo.create_user(username, password_hash, display_name)
        session['user_id'] = users_repo.get_user_id(username)
        return redirect(url_for('me'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = users_repo.get_user(username)
        if user and verify_password(password, user['password_hash']):
            session['user_id'] = user['user_id']
            return jsonify({'user': {'user_id': user['user_id'], 'username': user['username'], 'display_name': user['display_name']}})
        return jsonify({'error': 'Invalid credentials'}), 401
    return render_template('login.html')

@app.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'ok': True})

@app.route('/me')
def me():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    user = users_repo.get_user(session['user_id'])
    return jsonify({'user': {'user_id': user['user_id'], 'username': user['username'], 'display_name': user['display_name']}})

@app.route('/api/auth/me')
def api_me():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    user = users_repo.get_user(session['user_id'])
    return jsonify({'user': {'user_id': user['user_id'], 'username': user['username'], 'display_name': user['display_name']}})

@app.route('/api/users')
def api_users():
    users = users_repo.get_all_users()
    return jsonify({'users': users})

@app.route('/api/courses', methods=['POST'])
def api_create_course():
    title = request.json['title']
    description = request.json['description']
    course_id = courses_repo.create_course(title, description)
    return jsonify({'course_id': course_id})

@app.route('/api/courses')
def api_list_courses():
    courses = courses_repo.get_all_courses()
    return jsonify({'courses': courses})

@app.route('/api/courses/<course_id>')
def api_get_course(course_id):
    course = courses_repo.get_course(course_id)
    return jsonify({'course': course})

@app.route('/api/courses/<course_id>/delete', methods=['POST'])
def api_delete_course(course_id):
    courses_repo.delete_course(course_id)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/members', methods=['POST'])
def api_add_member(course_id):
    user_id = request.json['user_id']
    role_in_course = request.json['role_in_course']
    membership_id = memberships_repo.add_member(course_id, user_id, role_in_course)
    return jsonify({'membership_id': membership_id})

@app.route('/api/courses/<course_id>/members')
def api_list_members(course_id):
    members = memberships_repo.get_members(course_id)
    return jsonify({'members': members})

@app.route('/api/courses/<course_id>/members/<membership_id>', methods=['POST'])
def api_update_member_role(course_id, membership_id):
    role_in_course = request.json['role_in_course']
    memberships_repo.update_member_role(course_id, membership_id, role_in_course)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/members/<membership_id>/delete', methods=['POST'])
def api_remove_member(course_id, membership_id):
    memberships_repo.remove_member(course_id, membership_id)
    return jsonify({'ok': True})

@app.route('/api/memberships')
def api_list_memberships():
    memberships = memberships_repo.get_all_memberships()
    return jsonify({'memberships': memberships})

@app.route('/api/courses/<course_id>/posts', methods=['POST'])
def api_create_post(course_id):
    title = request.json['title']
    body = request.json['body']
    post_id = posts_repo.create_post(course_id, session['user_id'], title, body)
    return jsonify({'post_id': post_id})

@app.route('/api/courses/<course_id>/posts')
def api_list_posts(course_id):
    posts = posts_repo.get_posts(course_id)
    return jsonify({'posts': posts})

@app.route('/api/courses/<course_id>/posts/<post_id>')
def api_get_post(course_id, post_id):
    post = posts_repo.get_post(course_id, post_id)
    return jsonify({'post': post})

@app.route('/api/courses/<course_id>/posts/<post_id>/comments', methods=['POST'])
def api_create_comment(course_id, post_id):
    body = request.json['body']
    comment_id = comments_repo.create_comment(course_id, post_id, session['user_id'], body)
    return jsonify({'comment_id': comment_id})

@app.route('/api/courses/<course_id>/posts/<post_id>/comments')
def api_list_comments(course_id, post_id):
    comments = comments_repo.get_comments(course_id, post_id)
    return jsonify({'comments': comments})

@app.route('/api/courses/<course_id>/search/posts', methods=['GET'])
def api_search_posts(course_id):
    keyword = request.args.get('keyword')
    results = posts_repo.search_posts(course_id, keyword)
    return jsonify({'results': results})

@app.route('/api/courses/<course_id>/search/comments', methods=['GET'])
def api_search_comments(course_id):
    keyword = request.args.get('keyword')
    results = comments_repo.search_comments(course_id, keyword)
    return jsonify({'results': results})

@app.route('/api/courses/<course_id>/assignments', methods=['POST'])
def api_create_assignment(course_id):
    title = request.json['title']
    description = request.json['description']
    due_at = request.json.get('due_at')
    assignment_id = assignments_repo.create_assignment(course_id, session['user_id'], title, description, due_at)
    return jsonify({'assignment_id': assignment_id})

@app.route('/api/courses/<course_id>/assignments')
def api_list_assignments(course_id):
    assignments = assignments_repo.get_assignments(course_id)
    return jsonify({'assignments': assignments})

@app.route('/api/courses/<course_id>/assignments/<assignment_id>')
def api_get_assignment(course_id, assignment_id):
    assignment = assignments_repo.get_assignment(course_id, assignment_id)
    return jsonify({'assignment': assignment})

@app.route('/api/courses/<course_id>/assignments/<assignment_id>/edit', methods=['GET', 'POST'])
def api_update_assignment(course_id, assignment_id):
    title = request.json.get('title')
    description = request.json.get('description')
    due_at = request.json.get('due_at')
    assignments_repo.update_assignment(course_id, assignment_id, title, description, due_at)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/assignments/<assignment_id>/delete', methods=['POST'])
def api_delete_assignment(course_id, assignment_id):
    assignments_repo.delete_assignment(course_id, assignment_id)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/uploads', methods=['POST'])
def api_upload_file(course_id):
    file = request.files['file']
    if file:
        storage_path = os.path.join('data', 'uploads', file.filename)
        file.save(storage_path)
        upload_id = uploads_repo.create_upload(course_id, session['user_id'], file.filename, storage_path)
        return jsonify({'upload_id': upload_id})
    return jsonify({'error': 'No file uploaded'}), 400

@app.route('/api/courses/<course_id>/uploads')
def api_list_uploads(course_id):
    uploads = uploads_repo.get_uploads(course_id)
    return jsonify({'uploads': uploads})

@app.route('/api/courses/<course_id>/uploads/<upload_id>/download')
def api_download_upload(course_id, upload_id):
    upload = uploads_repo.get_upload(course_id, upload_id)
    if upload:
        return send_file(upload['storage_path'], as_attachment=True)
    return jsonify({'error': 'Upload not found'}), 404

@app.route('/api/courses/<course_id>/uploads/<upload_id>/delete', methods=['POST'])
def api_delete_upload(course_id, upload_id):
    uploads_repo.delete_upload(course_id, upload_id)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/assignments/<assignment_id>/submissions', methods=['POST'])
def api_create_submission(course_id, assignment_id):
    content_text = request.json.get('content_text')
    attachment_upload_id = request.json.get('attachment_upload_id')
    submission_id = submissions_repo.create_submission(course_id, assignment_id, session['user_id'], content_text, attachment_upload_id)
    return jsonify({'submission_id': submission_id})

@app.route('/api/my/submissions', methods=['GET'])
def api_list_my_submissions():
    submissions = submissions_repo.get_my_submissions(session['user_id'])
    return jsonify({'submissions': submissions})

@app.route('/api/courses/<course_id>/assignments/<assignment_id>/submissions')
def api_list_submissions_for_assignment(course_id, assignment_id):
    submissions = submissions_repo.get_submissions_for_assignment(course_id, assignment_id)
    return jsonify({'submissions': submissions})

@app.route('/api/courses/<course_id>/questions', methods=['POST'])
def api_create_question(course_id):
    qtype = request.json['qtype']
    prompt = request.json['prompt']
    options_json = request.json.get('options_json')
    answer_json = request.json.get('answer_json')
    question_id = questions_repo.create_question(course_id, session['user_id'], qtype, prompt, options_json, answer_json)
    return jsonify({'question_id': question_id})

@app.route('/api/courses/<course_id>/questions')
def api_list_questions(course_id):
    questions = questions_repo.get_questions(course_id)
    return jsonify({'questions': questions})

@app.route('/api/courses/<course_id>/questions/<question_id>')
def api_get_question(course_id, question_id):
    question = questions_repo.get_question(course_id, question_id)
    return jsonify({'question': question})

@app.route('/api/courses/<course_id>/questions/<question_id>/edit', methods=['GET', 'POST'])
def api_update_question(course_id, question_id):
    qtype = request.json.get('qtype')
    prompt = request.json.get('prompt')
    options_json = request.json.get('options_json')
    answer_json = request.json.get('answer_json')
    questions_repo.update_question(course_id, question_id, qtype, prompt, options_json, answer_json)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/questions/<question_id>/delete', methods=['POST'])
def api_delete_question(course_id, question_id):
    questions_repo.delete_question(course_id, question_id)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/quizzes', methods=['POST'])
def api_create_quiz(course_id):
    title = request.json['title']
    description = request.json['description']
    open_at = request.json.get('open_at')
    due_at = request.json.get('due_at')
    quiz_id = quizzes_repo.create_quiz(course_id, session['user_id'], title, description, open_at, due_at)
    return jsonify({'quiz_id': quiz_id})

@app.route('/api/courses/<course_id>/quizzes')
def api_list_quizzes(course_id):
    quizzes = quizzes_repo.get_quizzes(course_id)
    return jsonify({'quizzes': quizzes})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>')
def api_get_quiz(course_id, quiz_id):
    quiz = quizzes_repo.get_quiz(course_id, quiz_id)
    return jsonify({'quiz': quiz})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>/edit', methods=['GET', 'POST'])
def api_update_quiz(course_id, quiz_id):
    title = request.json.get('title')
    description = request.json.get('description')
    open_at = request.json.get('open_at')
    due_at = request.json.get('due_at')
    quizzes_repo.update_quiz(course_id, quiz_id, title, description, open_at, due_at)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>/delete', methods=['POST'])
def api_delete_quiz(course_id, quiz_id):
    quizzes_repo.delete_quiz(course_id, quiz_id)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>/questions', methods=['POST'])
def api_configure_quiz_questions(course_id, quiz_id):
    questions = request.json.get('questions')
    for question in questions:
        quiz_questions_repo.add_question_to_quiz(course_id, quiz_id, question['question_id'], question['points'], question['position'])
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>/attempts/start', methods=['POST'])
def api_start_attempt(course_id, quiz_id):
    attempt_id = quiz_attempts_repo.start_attempt(course_id, quiz_id, session['user_id'])
    return jsonify({'attempt_id': attempt_id})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>/attempts/<attempt_id>/answers', methods=['POST'])
def api_answer_question(course_id, quiz_id, attempt_id):
    question_id = request.json['question_id']
    answer_json = request.json['answer_json']
    quiz_answers_repo.create_answer(course_id, quiz_id, attempt_id, question_id, answer_json)
    return jsonify({'ok': True})

@app.route('/api/courses/<course_id>/quizzes/<quiz_id>/attempts/<attempt_id>/submit', methods=['POST'])
def api_submit_attempt(course_id, quiz_id, attempt_id):
    quiz_attempts_repo.submit_attempt(course_id, quiz_id, attempt_id)
    return jsonify({'ok': True})

@app.route('/api/my/quizzes/attempts', methods=['GET'])
def api_view_my_attempts():
    attempts = quiz_attempts_repo.get_my_attempts(session['user_id'])
    return jsonify({'attempts': attempts})

if __name__ == '__main__':
    app.run(debug=True)
```
