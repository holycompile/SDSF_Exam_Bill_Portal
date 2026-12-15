from flask import Blueprint, render_template

faculty_bp = Blueprint('faculty', __name__)

@faculty_bp.route('/login')
def faculty_login():
    login_message="faculty_login_message"
    return render_template('login.html', login_message=login_message)