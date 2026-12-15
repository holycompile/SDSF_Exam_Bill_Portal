from flask import Blueprint, render_template, request
from databases.queries import validate_admin


admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login', methods=["POST","GET"])
def admin_login():
    login_message="admin_login"
    
    if request.form=='POST':
        username=request.form.get('username')
        password=request.form.get('password')
        
        validate_admin_result = validate_admin(username,password)
    return render_template('login.html',login_message=login_message)