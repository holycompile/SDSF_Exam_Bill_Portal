from flask import Blueprint, render_template, request, get_flashed_messages, send_file, current_app, flash, redirect, session, url_for
from functools import wraps
import pymysql
from databases.queries import validate_admin
from databases.queries import insert_faculty
from databases.queries import show_entire_faculty_table
from databases.queries import validate_admin_password as verify_admin_credentials
from databases.queries import update_admin_pass as update_admin_password_db
from databases.queries import show_admin_list_fnc
from databases.queries import check_faculty_id
from databases.queries import update_faculty_details
from databases.queries import fetch_all_bills_admin
from databases.queries import fetch_bill_by_id_admin
from databases.queries import fetch_bill_details_by_bill_id
from databases.queries import get_faculty_details
from databases.queries import fetch_bank_details
from utils.bill_docx import build_bill_docx

admin_bp = Blueprint('admin', __name__)


# ==========================================================
# 1. ROUTE GUARD DECORATOR
# ==========================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('admin.admin_login', next=request.path))
        return f(*args, **kwargs)
    return decorated_function



@admin_bp.route('/login', methods=["POST","GET"])
def admin_login():
    login_message="admin_login"
    
    if request.method=='POST':
        username=(request.form.get('username') or '').strip()
        password=(request.form.get('password') or '').strip()
        if not username or not password:
            return render_template('login.html', error_message="Please enter both username and password.", login_message=login_message)
        
        try:
            validate_admin_result = validate_admin(username,password)
        except Exception:
            current_app.logger.exception("Admin login database error")
            return render_template('login.html', error_message="Database error occurred while logging in. Please try again.", login_message=login_message)
        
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
        faculty_username = (request.form.get('faculty_username') or '').strip()
        faculty_name = (request.form.get('faculty_name') or '').strip()
        enrollment_no = (request.form.get('enrollment_no') or '').strip()
        designation = (request.form.get('designation') or '').strip()
        faculty_no = (request.form.get('faculty_no') or '').strip()
        faculty_email = (request.form.get('faculty_email') or '').strip()
        faculty_address = (request.form.get('faculty_address') or '').strip()

        if not all([faculty_username, faculty_name, enrollment_no, designation, faculty_no, faculty_email]):
            return render_template('admin_dashboard.html', message=message, error="Please fill in all required faculty fields.")

        if not faculty_no.isdigit() or len(faculty_no) != 10:
            return render_template('admin_dashboard.html', message=message, error="Mobile number must be exactly 10 digits.")

        for label, value, limit in (
            ("Faculty username", faculty_username, 50),
            ("Faculty name", faculty_name, 50),
            ("Enrollment number", enrollment_no, 50),
            ("Designation", designation, 50),
            ("Email ID", faculty_email, 50),
            ("Address", faculty_address, 50),
        ):
            if len(value) > limit:
                return render_template('admin_dashboard.html', message=message, error=f"{label} must be {limit} characters or fewer.")

        digits = "".join(ch for ch in enrollment_no if ch.isdigit())[:4]
        if len(digits) < 4:
            return render_template('admin_dashboard.html', message=message, error="Enrollment number must contain at least 4 digits.")

        # Default password = SDSF@ + first 4 digits of enrollment number
        faculty_password = "SDSF@" + digits

        try:
            faculty_insertion = insert_faculty(faculty_username,faculty_password,faculty_name,designation,faculty_no,faculty_email,faculty_address,enrollment_no)
        except pymysql.err.IntegrityError as exc:
            if exc.args and exc.args[0] == 1062:
                return render_template('admin_dashboard.html', message=message, error=f"Username '{faculty_username}' already exists. Please choose a different username.")
            current_app.logger.exception("Integrity error registering faculty")
            return render_template('admin_dashboard.html', message=message, error="Could not register faculty due to invalid or duplicate data.")
        except pymysql.err.DataError:
            current_app.logger.exception("Data error registering faculty")
            return render_template('admin_dashboard.html', message=message, error="One or more fields are too long or have an invalid format.")
        except Exception:
            current_app.logger.exception("Unexpected error registering faculty")
            return render_template('admin_dashboard.html', message=message, error="Database error while registering faculty. Please try again.")

        if faculty_insertion:  # which means something has come up , a single dictionary has come up having key, value pairs
            flash(f"Faculty Registered Succesffuly with the credentials: Name: {faculty_name},\n Enrollment No: {enrollment_no},\n Designation:{designation}, \n Mobile No: {faculty_no}, \n Email: {faculty_email} \n, Address: {faculty_address} \n, Username: {faculty_username} and Auto-Generated Password: {faculty_password}", "success")
            return redirect(url_for('admin.admin_dashboard'))
        return render_template('admin_dashboard.html', message=message, error="Could not register faculty. Please try again.")
            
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
    return render_template('update_password.html', msg="show_admin_password_change_form")


@admin_bp.route('/validate_admin_password', methods=["GET", "POST"])
@login_required
def validate_admin_password():
    msg = "show_admin_password_change_form"
    if request.method == "POST":
        admin_username = (request.form.get('admin_username') or '').strip()
        password = (request.form.get('pass') or '').strip()

        # Validation: Check field presence
        if not admin_username or not password:
            return render_template(
                "update_password.html",
                msg=msg,
                error="Please enter both your current username and password.",
            )

        if admin_username != session.get('admin_username'):
            return render_template(
                "update_password.html",
                msg=msg,
                error="Username does not match the currently logged-in admin.",
            )

        # Call aliased DB query (avoids shadowing this route function)
        try:
            check_pass = verify_admin_credentials(admin_username, password)
        except Exception:
            current_app.logger.exception("Admin password verification DB error")
            return render_template(
                "update_password.html",
                msg=msg,
                error="Database error while verifying password. Please try again.",
            )
        if check_pass:
            session['old_pass_verified'] = True
            session['reset_admin_username'] = admin_username
            flash("Previous Password Matched!! Now enter your new password.", "success")
            return redirect(url_for('admin.pass_reset_admin'))

        return render_template(
            "update_password.html",
            msg=msg,
            error="Previous Password did not match.",
        )

    return redirect(url_for('admin.update_admin_pass'))


@admin_bp.route('/resetting_pass_for_admin', methods=["GET", "POST"])
@login_required
def pass_reset_admin():
    if not session.get('old_pass_verified'):
        flash("Please verify your current password first.", "danger")
        return redirect(url_for('admin.update_admin_pass'))

    msg = "show_new_password_form"
    if request.method == "POST":
        new_pass = (request.form.get('admin_new_pass') or '').strip()
        new_pass_2 = (request.form.get('admin_new_pass_2') or '').strip()

        if not new_pass or not new_pass_2:
            return render_template(
                "update_password.html",
                msg=msg,
                error="Please fill in both new password fields.",
            )

        if new_pass != new_pass_2:
            return render_template(
                "update_password.html",
                msg=msg,
                error="New password and confirm password do not match.",
            )

        if len(new_pass) > 50:
            return render_template(
                "update_password.html",
                msg=msg,
                error="New password must be 50 characters or fewer.",
            )

        username = session.get('reset_admin_username')
        try:
            update_admin_password_db(new_pass_2, username)
        except Exception:
            current_app.logger.exception("Admin password update DB error")
            return render_template(
                "update_password.html",
                msg=msg,
                error="Database error while updating password. Please try again.",
            )

        session.pop('old_pass_verified', None)
        session.pop('reset_admin_username', None)
        flash("Admin password updated successfully!", "success")
        return redirect(url_for('admin.admin_dashboard'))

    return render_template("update_password.html", msg=msg)


@admin_bp.route('/show_admin_list')
@login_required
def show_admin_list():
    admin_list=show_admin_list_fnc()
    return render_template("admin_list.html", admin_list=admin_list)



@admin_bp.route('/update_faculty', methods=["POST","GET"])
@login_required
def calling_update_faculty():
    msg = "show form 1"
    
    if request.method == "POST":
        faculty_id = (request.form.get('faculty_id') or '').strip()

        if not faculty_id:
            return render_template('update_faculty_details.html', error="Please enter a Faculty ID.", msg=msg)

        if not faculty_id.isdigit():
            return render_template('update_faculty_details.html', error="Faculty ID must be a valid number.", msg=msg)

        try:
            validation_1 = check_faculty_id(int(faculty_id))
        except Exception:
            current_app.logger.exception("Error fetching faculty by ID")
            return render_template('update_faculty_details.html', error="Database error while searching for faculty. Please try again.", msg=msg) 
        # now we will extract all the things from validation_1
        
        # example on how can I fetch it #
        '''
        
        {
            'id': 1,
            'username': 'rahul_sdsf',
            'name': 'Dr. Rahul Sharma',
            'designation': 'Assistant Professor',
            ...... like this 
        }
        
        # Access them like this:
            id = validation_1['id']
            username = validation_1['username']
            name = validation_1['name']
            
            
            # Access like: row['name'], row['mobile_no'], row['email_id']  <---- importnnt to understand here how can i fetch
            # If no matching row exists: returns None
            # With cursor.fetchall(): returns a list of dicts [{...}, {...}] (or [] if empty)
        '''
        
        #error handling for the faculty id 
        if not validation_1:
            return render_template('update_faculty_details.html', error="No such Faculty with this ID exists", msg=msg)
            
        else: 
            faculty_id = validation_1['id']
            faculty_username = validation_1['username']
            faculty_name = validation_1['name']
            faculty_designation = validation_1['designation']
            faculty_mobileNo = validation_1['mobile_no']
            faculty_email = validation_1['email_id']
            faculty_address = validation_1['address']
            faculty_enrollmentNo = validation_1['enrollment_no']
            # print(faculty_id,faculty_username,faculty_designation,faculty_mobileNo,faculty_email,faculty_address,faculty_enrollmentNo)  <---- # for my terminal verification for now ( backend -devs knows !! xdxd )
            
            
            msg2="show form 2"
            return render_template('update_faculty_details.html',faculty_id=faculty_id,faculty_username=faculty_username,faculty_name=faculty_name,faculty_designation=faculty_designation,faculty_mobileNo=faculty_mobileNo,faculty_email=faculty_email,faculty_address=faculty_address,faculty_enrollmentNo=faculty_enrollmentNo, msg2=msg2)
    
    
    return render_template('update_faculty_details.html', msg=msg)


@admin_bp.route('/save_faculty_updates', methods=["POST","GET"])
@login_required
def save_faculty_details():
    if request.method=="POST":
        faculty_id = (request.form.get('faculty_id') or '').strip()
        faculty_username = (request.form.get('username') or '').strip()
        faculty_name = (request.form.get('name') or '').strip()
        faculty_designation = (request.form.get('designation') or '').strip()
        faculty_mobileNo = (request.form.get('mobile_no') or '').strip()
        faculty_email = (request.form.get('email') or '').strip()
        faculty_address = (request.form.get('address') or '').strip()
        faculty_enrollmentNo = (request.form.get('enrollment_no') or '').strip()

        form_ctx = dict(
            msg2="show form 2",
            faculty_id=faculty_id,
            faculty_username=faculty_username,
            faculty_name=faculty_name,
            faculty_designation=faculty_designation,
            faculty_mobileNo=faculty_mobileNo,
            faculty_email=faculty_email,
            faculty_address=faculty_address,
            faculty_enrollmentNo=faculty_enrollmentNo,
        )

        if not faculty_id or not faculty_id.isdigit():
            return render_template('update_faculty_details.html', error="Invalid Faculty ID.", msg="show form 1")

        if not all([faculty_username, faculty_name, faculty_designation, faculty_mobileNo, faculty_email]):
            return render_template('update_faculty_details.html', error="Please fill in all required faculty fields.", **form_ctx)

        if not faculty_mobileNo.isdigit() or len(faculty_mobileNo) > 15:
            return render_template('update_faculty_details.html', error="Mobile number must contain digits only (up to 15 digits).", **form_ctx)

        for label, value, limit in (
            ("Faculty username", faculty_username, 50),
            ("Faculty name", faculty_name, 50),
            ("Enrollment number", faculty_enrollmentNo, 50),
            ("Designation", faculty_designation, 50),
            ("Email ID", faculty_email, 50),
            ("Address", faculty_address, 50),
        ):
            if len(value) > limit:
                return render_template('update_faculty_details.html', error=f"{label} must be {limit} characters or fewer.", **form_ctx)

        try:
            validation_2 = update_faculty_details(
                faculty_username,faculty_name,faculty_designation,faculty_mobileNo,
                faculty_email,faculty_address,faculty_enrollmentNo,int(faculty_id)
            )
        except pymysql.err.IntegrityError as exc:
            if exc.args and exc.args[0] == 1062:
                return render_template('update_faculty_details.html', error=f"Username '{faculty_username}' is already used by another faculty member.", **form_ctx)
            current_app.logger.exception("Integrity error updating faculty")
            return render_template('update_faculty_details.html', error="Could not update faculty details due to duplicate or invalid data.", **form_ctx)
        except pymysql.err.DataError:
            current_app.logger.exception("Data error updating faculty")
            return render_template('update_faculty_details.html', error="One or more fields are too long or have an invalid format.", **form_ctx)
        except Exception:
            current_app.logger.exception("Unexpected error updating faculty")
            return render_template('update_faculty_details.html', error="Database error while updating faculty details. Please try again.", **form_ctx)

        if validation_2 == 0:
            if not check_faculty_id(int(faculty_id)):
                return render_template('update_faculty_details.html', error="No such Faculty with this ID exists.", msg="show form 1")
            flash("No changes were detected in the faculty record.", "success")
            return redirect(url_for('admin.admin_dashboard'))

        #otherwise it means all is good and it has been updated 
        flash("The Faculty Credentials were updated successfully!!","success")
        return redirect(url_for('admin.admin_dashboard'))

    return redirect(url_for('admin.calling_update_faculty'))


@admin_bp.route('/see_bills')
@login_required
def see_bills():
    bills = fetch_all_bills_admin()
    total_bills = len(bills)
    total_amount = round(sum(float(b['grand_total'] or 0) for b in bills), 2)
    flash_msg = get_flashed_messages(with_categories=True)
    return render_template(
        'admin_bills.html',
        bills=bills,
        total_bills=total_bills,
        total_amount=total_amount,
        flash_msg=flash_msg,
    )


@admin_bp.route('/view_bill/<int:bill_id>')
@login_required
def view_bill(bill_id):
    bill = fetch_bill_by_id_admin(bill_id)
    if not bill:
        flash("Bill not found.", "danger")
        return redirect(url_for('admin.see_bills'))

    faculty_id = bill['faculty_id']
    bill_items = fetch_bill_details_by_bill_id(bill_id)
    basic_details = get_faculty_details(faculty_id)
    bank_details = fetch_bank_details(faculty_id)
    flash_msg = get_flashed_messages(with_categories=True)

    return render_template(
        'faculty_templates/show_my_bill.html',
        bill=bill,
        bill_items=bill_items,
        basic_details=basic_details,
        bank_details=bank_details,
        flash_msg=flash_msg,
        back_url=url_for('admin.see_bills'),
        back_label='← Back to All Bills',
        word_url=url_for('admin.download_bill_word_admin', bill_id=bill_id),
    )


@admin_bp.route('/download_bill_word/<int:bill_id>')
@login_required
def download_bill_word_admin(bill_id):
    bill = fetch_bill_by_id_admin(bill_id)
    if not bill:
        flash("Bill not found.", "danger")
        return redirect(url_for('admin.see_bills'))

    faculty_id = bill['faculty_id']
    bill_items = fetch_bill_details_by_bill_id(bill_id)
    basic_details = get_faculty_details(faculty_id)
    bank_details = fetch_bank_details(faculty_id)

    buf = build_bill_docx(bill, bill_items, basic_details, bank_details)
    return send_file(
        buf,
        as_attachment=True,
        download_name=f"SDSF_Bill_{bill_id}.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )





