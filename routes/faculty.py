from flask import Blueprint, render_template, request, session, redirect,flash,url_for
from functools import wraps
from databases.queries import validate_faculty

faculty_bp = Blueprint('faculty', __name__)

# ==========================================================
# 1. ROUTE GUARD DECORATOR
# ==========================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'faculty_id' not in session:
            flash("Unauthorized access. Please log in first.", "danger")
            return redirect(url_for('faculty.faculty_login', next=request.path))
        return f(*args, **kwargs)
    return decorated_function


@faculty_bp.route('/login', methods=["GET","POST"])
def faculty_login():
    login_message="faculty_login_message"
    
    if request.method=="POST":
        username=request.form.get('username')
        password=request.form.get('password')
        
        faculty_verify = validate_faculty(username,password)
        
        if faculty_verify:
            session['faculty_id']=faculty_verify['id']
            session['faculty_username']=faculty_verify['username']
            flash("Login Successfull")
            return redirect(url_for('faculty.faculty_dashboard'))
        
        else:
            error_msg="Invalid Faculty username / password"
            return render_template('login.html', error_msg=error_msg)
    return render_template('login.html', login_message=login_message)

@faculty_bp.route('/dashboard')
@login_required
def faculty_dashboard():
    faculty_username = session.get('faculty_username')
    return render_template('faculty_dashboard.html', faculty_username=faculty_username)

@faculty_bp.route('/logout')
def faculty_logout():
    session.clear()
    return redirect(url_for('faculty.faculty_login'))