from flask import Blueprint, render_template, request
from databases.queries import validate_admin

from flask import flash, redirect, session,flash


admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login', methods=["POST","GET"])
def admin_login():
    login_message="admin_login"
    
    if request.form=='POST':
        username=request.form.get('username')
        password=request.form.get('password')
        
        validate_admin_result = validate_admin(username,password)
        
        if validate_admin_result:  # which means something has come up 
            session['admin_id']= validate_admin_result['id']
            session['admin_username'] = validate_admin_result['username']
            session['admin_password'] = validate_admin_result['password']
            flash("Login Successfull!!")
        else:
            render_template('login.html', error_message="Invalid Username / Password")
            
    return render_template('login.html',login_message=login_message)