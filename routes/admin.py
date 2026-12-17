from flask import Blueprint, render_template, request,get_flashed_messages
from functools import wraps
from databases.queries import validate_admin
from flask import flash, redirect, session,flash,url_for
from databases.queries import insert_faculty
from databases.queries import show_entire_faculty_table
from databases.queries import validate_admin_password
from databases.queries import update_admin_pass
admin_bp = Blueprint('admin', __name__)


# ==========================================================
# 1. ROUTE GUARD DECORATOR
# ==========================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash("Unauthorized access. Please log in first.", "danger")
            return redirect(url_for('admin.admin_login', next=request.path))
        return f(*args, **kwargs)
    return decorated_function



@admin_bp.route('/login', methods=["POST","GET"])
def admin_login():
    login_message="admin_login"
    
    if request.method=='POST':
        username=request.form.get('username')
        password=request.form.get('password')
        
        validate_admin_result = validate_admin(username,password)
        
        if validate_admin_result:  # which means something has come up 
            session['admin_id']= validate_admin_result['id']
            session['admin_username'] = validate_admin_result['username']
            flash("Login Successfull!!")
            return redirect (url_for('admin.admin_dashboard'))
        else:
           return render_template('login.html', error_message="Invalid Username / Password", login_message=login_message)
            
    return render_template('login.html',login_message=login_message)


@admin_bp.route('/dashboard')
@login_required
def admin_dashboard():
    admin_username=session.get('admin_username')
    flash_msg= get_flashed_messages(with_categories=True)
    faculty_table_export_success = get_flashed_messages(with_categories=True, category_filter=['faculty_table_export_success'])
    return render_template('admin_dashboard.html', admin_username=admin_username, message="show admin header", flash_msg=flash_msg, faculty_table_export_success=faculty_table_export_success)


@admin_bp.route('/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin.admin_login'))





@admin_bp.route('/register_faculty', methods=["POST", "GET"])
@login_required
def register_faculty():
    message='show_register_faculty_section'
    
    if request.method=="POST":
        faculty_name=request.form.get('faculty_name')
        designation = request.form.get('designation')
        faculty_no = request.form.get('faculty_no')
        faculty_email = request.form.get('faculty_email')
        faculty_address = request.form.get('faculty_address')
        # username shall be auto generated as well as the password for now 
        # generating the username for now 
        faculty_username=""
        for i in range(0,5):
            faculty_username+=faculty_name[i]  # 1st 4 letters 
        faculty_username=faculty_username.capitalize()
        mobile_no=str(faculty_no)
        digits=""
        for i in range(0,5):
            digits+=mobile_no[i]   # 1st 4 digits
        
        faculty_username=faculty_username+digits
        print(faculty_username)
        
        faculty_password = "SDSF@"+digits
        print(faculty_password)
        
        faculty_insertion = insert_faculty(faculty_username,faculty_password,faculty_name,designation,faculty_no,faculty_email,faculty_address)
        
        if faculty_insertion:  # which means something has come up , a single dictionary has come up having key, value pairs
            flash(f"Faculty Registered Succesffuly with the credentials: Name: {faculty_name},\n Designation:{designation}, \n Mobile No: {faculty_no}, \n Email: {faculty_email} \n, Address: {faculty_address} \n, Username: {faculty_username} and Auto-Generated Password: {faculty_password}", "success")
            return redirect(url_for('admin.admin_dashboard'))
            
    return render_template('admin_dashboard.html', message=message)





@admin_bp.route('/faculty_list_details')
@login_required
def show_faculty_list():
    msg="Show the Faculty Table"
    faculty_table=show_entire_faculty_table()
    
    return render_template('admin_dashboard.html',msg=msg, faculty_table=faculty_table)


@admin_bp.route('/update_password')
@login_required
def update_admin_pass():
    msg="show_admin_password_change_form"
    return render_template('update_password.html',msg=msg)

@admin_bp.route('/validate_admin_password', methods=["GET", "POST"])
@login_required
def validate_admin_password():
    if request.method=="POST":
        admin_username=request.form.get('admin_username').strip()
        password =request.form.get('pass').strip()
        
        # Validation: To check field presence 
        if not password:
            msg="show_admin_password_change_form"
            error="Invalid Previous Password type something"
            return render_template("update_password.html",msg=msg, error=error)
        
        # success_1 : there is something legal that has been put in the password field 
        check_pass = validate_admin_password(admin_username,password)  # the single unified dictionary
        
        if check_pass: # which means something has come which means the previous password is correct
            flash("Previous Password Matched !!, now you need to add your new password ","sucess_prev_pass_check")
            return redirect(url_for('admin.pass_reset_admin'))
        else:
            error="Previous Password did not match "
            render_template('update_password.html', error=error)  
    return render_template("update_password.html")





@admin_bp.route('/resetting_pass_for_admin', methods=["GET","POST"])
def pass_reset_admin():
    flash_msg = get_flashed_messages(with_categories=True, category_filter=['sucess_prev_pass_check'])
    
    if request.method=="POST":
        new_pass=request.form.get('admin_new_pass').strip()
        new_pass_2=request.form.get('admin_new_pass_2').strip()
        
        if new_pass != new_pass_2:
            error="New password and confirm password do not match"
            msg = "show_admin_password_change_form"
            return render_template("update_password.html",error=error,msg=msg,flash_msg=flash_msg)
        
        else: # which means they match then we need to update in the database 
            update_pass = update_admin_pass(new_pass,new_pass_2)
    return render_template("update_password.html", flash_msg=flash_msg)