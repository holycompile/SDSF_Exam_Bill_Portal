from flask import Blueprint, render_template, request, session, redirect, flash, url_for, get_flashed_messages, send_file, current_app
from functools import wraps
import pymysql
from databases.queries import validate_faculty
from databases.queries import update_faculty_username
from databases.queries import validate_faculty_prev_pass
from databases.queries import set_new_faculty_pass__
from databases.queries import get_faculty_details
from databases.queries import fetch_bank_details
from databases.queries import insert_bank_details as insert_bank_details_db
from databases.queries import insert_into_bills_db
from databases.queries import insert_into_bill_details_db
from databases.queries import fetch_bill_by_id
from databases.queries import fetch_bill_details_by_bill_id
from databases.queries import fetch_bills_by_faculty
from utils.bill_docx import build_bill_docx


faculty_bp = Blueprint('faculty', __name__)

# ==========================================================
# 1. ROUTE GUARD DECORATOR
# ==========================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'faculty_id' not in session:
            return redirect(url_for('faculty.faculty_login', next=request.path))
        return f(*args, **kwargs)
    return decorated_function


@faculty_bp.route('/login', methods=["GET","POST"])
def faculty_login():
    login_message="faculty_login_message"
    
    if request.method=="POST":
        username = (request.form.get('username') or '').strip()
        password = (request.form.get('password') or '').strip()

        if not username or not password:
            return render_template('login.html', error_message="Please enter both username and password.", login_message=login_message)

        try:
            faculty_verify = validate_faculty(username,password)   # Receives the single long dictionary !! 
        except Exception:
            current_app.logger.exception("Faculty login database error")
            return render_template('login.html', error_message="Database error occurred while logging in. Please try again.", login_message=login_message)

        if faculty_verify:

            # creating the various sessions 

            session['faculty_id']=faculty_verify['id']
            session['faculty_username']=faculty_verify['username']
            flash("Login successful")
            return redirect(url_for('faculty.faculty_dashboard'))

        else:
            error_msg="Invalid Faculty username / password"
            return render_template('login.html', error_msg=error_msg, login_message=login_message)
    return render_template('login.html', login_message=login_message)

@faculty_bp.route('/dashboard')
@login_required
def faculty_dashboard():
    faculty_username = session.get('faculty_username')
    flash_msg = get_flashed_messages(with_categories=True)
    return render_template('faculty_dashboard.html', faculty_username=faculty_username, flash_msg=flash_msg)





@faculty_bp.route('/logout')
def faculty_logout():
    session.clear()
    return redirect(url_for('faculty.faculty_login'))





@faculty_bp.route('/change_username', methods=["POST","GET"])
@login_required
def change_faculty_username():
    faculty_username = (session.get('faculty_username') or '').strip()
    faculty_id = session.get('faculty_id')

    if request.method=="POST":
        current_username = (request.form.get('current_username') or '').strip()
        new_username = (request.form.get('new_username') or '').strip()

        if not current_username or not new_username:
            return render_template("/faculty_templates/change_username_form.html", error="Please fill in both username fields.")

        if len(new_username) > 50:
            return render_template("/faculty_templates/change_username_form.html", error="New username must be 50 characters or fewer.")

        if current_username!=faculty_username:
           return render_template("/faculty_templates/change_username_form.html", error="Current username does not match the logged in session")

        if current_username==new_username:
            return render_template("/faculty_templates/change_username_form.html", error="Username repeated , make some other username")

        try:
            update_faculty_username(faculty_id, new_username)
        except pymysql.err.IntegrityError as exc:
            if exc.args and exc.args[0] == 1062:
                return render_template("/faculty_templates/change_username_form.html", error=f"Username '{new_username}' is already taken. Please choose another.")
            current_app.logger.exception("Integrity error updating faculty username")
            return render_template("/faculty_templates/change_username_form.html", error="Could not update username due to duplicate or invalid data.")
        except Exception:
            current_app.logger.exception("Database error updating faculty username")
            return render_template("/faculty_templates/change_username_form.html", error="Database error while updating username. Please try again.")

        session['faculty_username'] = new_username
        flash("Username updated successfully!", "success")
        return redirect(url_for('faculty.faculty_dashboard'))

    return render_template("/faculty_templates/change_username_form.html")


@faculty_bp.route('/change_password', methods=["POST","GET"])
@login_required
def change_faculty_password():
    faculty_id = session.get('faculty_id')
    faculty_username = (session.get('faculty_username') or '').strip()

    if request.method == "POST":
        f_username = (request.form.get('username') or '').strip()
        prev_pass = (request.form.get('prev_pass') or '').strip()

        if not f_username or not prev_pass:
            return render_template('/faculty_templates/change_password_form.html', error="All fields required")
        if f_username != faculty_username:
            return render_template('/faculty_templates/change_password_form.html', error = "Current username did not Match the given Username, Enter a Valid Username")

        try:
            validation = validate_faculty_prev_pass(faculty_id,prev_pass)
        except Exception:
            current_app.logger.exception("Database error validating faculty password")
            return render_template('/faculty_templates/change_password_form.html', error="Database error while verifying password. Please try again.")

        if not validation:  # which means nothing has come up 
            return render_template("/faculty_templates/change_password_form.html", error="Previous Password did not match at all")

        # which means its success
        # Unlock Step 2 in session
        session['faculty_old_pass_verified'] = True
        flash("Credentials matched successful, Now state your current password change", "success")
        return redirect(url_for('faculty.set_new_faculty_pass'))

    return render_template('/faculty_templates/change_password_form.html')



@faculty_bp.route('/set_new_pass', methods=["GET","POST"])
@login_required
def set_new_faculty_pass():
    flash_msgs = get_flashed_messages(with_categories=True , category_filter="success")
    faculty_id = session.get('faculty_id')

    # get the main mark that we made in From 1
    faculty_old_pass_verified = session.get('faculty_old_pass_verified')

    if faculty_old_pass_verified != True:
       flash("Please verify your current password first.", "danger")
       return redirect(url_for('faculty.change_faculty_password')) 

    if request.method=="POST":
        new_pass = (request.form.get('new_pass') or '').strip()
        conf_pass = (request.form.get('conf_pass') or '').strip()

        if not new_pass or not conf_pass:
            return render_template('/faculty_templates/set_new_pass_form.html',error="Form fillip incomplete")
        if len(new_pass) > 50:
            return render_template('/faculty_templates/set_new_pass_form.html', error="New password must be 50 characters or fewer.")
        if new_pass!=conf_pass:
            return render_template('/faculty_templates/set_new_pass_form.html', error="confirm Password did not match the new set password")

        try:
            set_new_faculty_pass__(faculty_id, new_pass)
        except Exception:
            current_app.logger.exception("Database error updating faculty password")
            return render_template('/faculty_templates/set_new_pass_form.html', error="Database error while updating password. Please try again.")

        session.pop('faculty_old_pass_verified', None)
        flash("Password updated successfuly!!", "success")
        return redirect(url_for('faculty.faculty_dashboard'))
    return render_template('/faculty_templates/set_new_pass_form.html', flash_msgs=flash_msgs)
@faculty_bp.route('/update_bank_details')
@login_required
def update_bank_details():
    # 1st we will fetch if any details are already updated or not 
    faculty_id=session.get('faculty_id')
    bank_data = fetch_bank_details(faculty_id)  # receives the SINGLE LIST dictionary
    if not bank_data :
        session['button_KEY']="Show insert button"
        flash("You need to INSERT your bank details here ","info")
    else:
        session['button_KEY']="Show update button"
        flash("YOUR BANK DETAILS ARE ALREADY THERE, you can UPDATE them here", "info")
    return redirect(url_for('faculty.showing_bank_details_form'))

@faculty_bp.route('/show_bank_details_form')
@login_required
def showing_bank_details_form():
    faculty_id=session.get('faculty_id')
    flash_msg=get_flashed_messages(with_categories=True)
    bank_data = fetch_bank_details(faculty_id)  # receives the SINGLE LIST dictionary
    KEY_optimizer=session.get('button_KEY')
    return render_template('faculty_templates/bank_details_form.html',flash_msg=flash_msg, bank_data=bank_data,KEY_optimizer=KEY_optimizer)


@faculty_bp.route('/insert_bank_details', methods=["GET","POST"])
@login_required
def insert_bank_details():
    faculty_id = session.get('faculty_id')
    key_opt = session.get('button_KEY') or "Show update button"
    if request.method=="POST":
        acno = (request.form.get('acno') or '').strip()
        ifsc = (request.form.get('ifsc') or '').strip()
        bank_name = (request.form.get('bank_name') or '').strip()
        pan = (request.form.get('pan') or '').strip()
        submitted = {"ac_no": acno, "ifsc": ifsc, "bank_name": bank_name, "pan": pan}

        if not all([acno, ifsc, bank_name, pan]):
            return render_template('faculty_templates/bank_details_form.html', bank_data=submitted, KEY_optimizer=key_opt, error="Please fill in all bank details fields.")

        for label, value, limit in (
            ("Bank A/C No", acno, 60),
            ("IFSC Code", ifsc, 60),
            ("Bank Name", bank_name, 50),
            ("PAN No", pan, 50),
        ):
            if len(value) > limit:
                return render_template('faculty_templates/bank_details_form.html', bank_data=submitted, KEY_optimizer=key_opt, error=f"{label} must be {limit} characters or fewer.")

        try:
            validation = insert_bank_details_db(faculty_id,acno,ifsc,bank_name,pan)
        except pymysql.err.DataError:
            current_app.logger.exception("Data error saving bank details")
            return render_template('faculty_templates/bank_details_form.html', bank_data=submitted, KEY_optimizer=key_opt, error="One or more bank detail fields are too long or invalid.")
        except Exception:
            current_app.logger.exception("Database error saving bank details")
            return render_template('faculty_templates/bank_details_form.html', bank_data=submitted, KEY_optimizer=key_opt, error="Database error while saving bank details. Please try again.")

        if validation == 0:
            flash("Bank Details are already up to date (no changes detected).", "success")
        else:
            flash("Bank Details was updated Successfully!! ","success")
        return redirect(url_for('faculty.faculty_dashboard'))
    return redirect(url_for('faculty.update_bank_details'))


@faculty_bp.route('/my_bill')
@login_required
def my_bill():
    faculty_id=session.get('faculty_id')
    basic_details = get_faculty_details(faculty_id)  # will return a SINGLE Dictionary
    bank_details = fetch_bank_details(faculty_id)    # return the SINGLE list of Dictionary
    
    if not bank_details:
        return render_template('faculty_templates/my_bill.html', error="Please update your BANK DETAILS before")
    
    return render_template('faculty_templates/my_bill.html',basic_details=basic_details, bank_details=bank_details)


@faculty_bp.route('/bill_insertion', methods=["GET","POST"])
@login_required
def my_bill_insertion():
    faculty_id=session.get('faculty_id')
    
    if request.method=="POST":
        month = (request.form.get('bill_month') or '').strip()
        year = (request.form.get('bill_year') or '').strip()
        programme = (request.form.get('programme') or '').strip()
        branch = (request.form.get('branch') or '').strip()
        semester = (request.form.get('semester') or '').strip()
        subject = (request.form.get('subject') or '').strip()
        exam_name = (request.form.get('exam_name') or '').strip()
        grand_total = (request.form.get('grand_total') or '').strip()
        amount_in_words = (request.form.get('amount_in_words') or '').strip()

        paper_codes = []
        for x in request.form.getlist('paper_code'):
            paper_codes.append(x.strip())

        no_of_candidates = []
        for x in request.form.getlist('no_of_candidates'):
            no_of_candidates.append(x.strip())

        no_of_absentees = []
        for x in request.form.getlist('no_of_absentees'):
            no_of_absentees.append(x.strip())

        books_examined = []
        for x in request.form.getlist('books_examined'):
            books_examined.append(x.strip())

        qp_sets = []
        for x in request.form.getlist('qp_sets'):
            qp_sets.append(x.strip())

        qp_rates = []
        for x in request.form.getlist('qp_rate'):
            qp_rates.append(x.strip())

        qp_amounts = []
        for x in request.form.getlist('qp_amount'):
            qp_amounts.append(x.strip())

        eval_rates = []
        for x in request.form.getlist('eval_rate'):
            eval_rates.append(x.strip())

        eval_amounts = []
        for x in request.form.getlist('eval_amount'):
            eval_amounts.append(x.strip())

        row_totals = []
        for x in request.form.getlist('row_total'):
            row_totals.append(x.strip())

        has_empty_code = False
        for code in paper_codes:
            if not code:
                has_empty_code = True
                break

        for label, value, limit in (
            ("Month", month, 50),
            ("Year", year, 50),
            ("Programme", programme, 100),
            ("Branch", branch, 100),
            ("Semester", semester, 20),
            ("Subject", subject, 100),
            ("Examination name", exam_name, 150),
            ("Amount in words", amount_in_words, 300),
        ):
            if len(value) > limit:
                flash(f"{label} must be {limit} characters or fewer.", "danger")
                return redirect(url_for('faculty.my_bill'))

        if not paper_codes or has_empty_code:
            flash("Please enter at least one valid paper code.", "danger")
            return redirect(url_for('faculty.my_bill'))

        if any(len(code) > 50 for code in paper_codes):
            flash("Each paper code must be 50 characters or fewer.", "danger")
            return redirect(url_for('faculty.my_bill'))

        row_count = len(paper_codes)
        if not (
            len(no_of_candidates) == row_count
            and len(no_of_absentees) == row_count
            and len(qp_sets) == row_count
            and len(qp_rates) == row_count
            and len(eval_rates) == row_count
        ):
            flash("Bill row fields are incomplete or mismatched. Please try again.", "danger")
            return redirect(url_for('faculty.my_bill'))

        # Recompute amounts server-side so tampered browser totals cannot be saved
        allowed_qp = {0.0, 1000.0, 1200.0}
        allowed_eval = {0.0, 15.0, 20.0}
        clean_cand, clean_abs, clean_exam = [], [], []
        clean_sets, clean_qp_r, clean_qp_a = [], [], []
        clean_ev_r, clean_ev_a, clean_row_t = [], [], []
        computed_grand = 0.0
        for c_s, a_s, s_s, qr_s, er_s in zip(
            no_of_candidates, no_of_absentees, qp_sets, qp_rates, eval_rates
        ):
            try:
                cand = int(c_s)
                abs_cnt = int(a_s)
                sets = int(s_s)
                q_rate = float(qr_s)
                e_rate = float(er_s)
            except ValueError:
                flash("Invalid numeric values submitted in bill rows.", "danger")
                return redirect(url_for('faculty.my_bill'))
            if cand < 0 or abs_cnt < 0 or abs_cnt > cand or sets < 0:
                flash("Invalid candidate, absentee, or QP set counts.", "danger")
                return redirect(url_for('faculty.my_bill'))
            if q_rate not in allowed_qp or e_rate not in allowed_eval:
                flash("Invalid remuneration rate selected.", "danger")
                return redirect(url_for('faculty.my_bill'))
            exam_cnt = cand - abs_cnt
            q_amt = round(sets * q_rate, 2)
            e_amt = round(exam_cnt * e_rate, 2)
            r_tot = round(q_amt + e_amt, 2)
            computed_grand = round(computed_grand + r_tot, 2)
            clean_cand.append(cand)
            clean_abs.append(abs_cnt)
            clean_exam.append(exam_cnt)
            clean_sets.append(sets)
            clean_qp_r.append(q_rate)
            clean_qp_a.append(q_amt)
            clean_ev_r.append(e_rate)
            clean_ev_a.append(e_amt)
            clean_row_t.append(r_tot)

        if computed_grand > 99999999.99:
            flash("Grand total exceeds the maximum allowed amount.", "danger")
            return redirect(url_for('faculty.my_bill'))

        try:
            bill_id = insert_into_bills_db(
                faculty_id, month, year, programme, branch,
                semester, subject, exam_name, computed_grand, amount_in_words,
            )
            session['bill_id']=bill_id
            validation_2 = insert_into_bill_details_db(
                bill_id, paper_codes, clean_cand, clean_abs, clean_exam,
                clean_sets, clean_qp_r, clean_qp_a, clean_ev_r, clean_ev_a, clean_row_t,
            )
        except Exception:
            current_app.logger.exception("Database error saving submitted bill")
            flash("Database error while saving your bill. Please try again.", "danger")
            return redirect(url_for('faculty.my_bill'))

        if validation_2:
            flash(f"Bill #{bill_id} submitted successfully! Total: ₹{computed_grand:,.2f}", "success")
            return redirect(url_for('faculty.show_my_bill', bill_id=bill_id))
        flash("Could not save bill row details. Please try again.", "danger")

    return redirect(url_for('faculty.my_bill'))


@faculty_bp.route('/show_my_bill/<int:bill_id>')
@login_required
def show_my_bill(bill_id):
    faculty_id = session.get('faculty_id')
    bill = fetch_bill_by_id(bill_id, faculty_id)
    if not bill:
        flash("Bill not found or access denied.", "danger")
        return redirect(url_for('faculty.faculty_dashboard'))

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
    )


@faculty_bp.route('/my_bills')
@login_required
def my_bills():
    faculty_id = session.get('faculty_id')
    bills = fetch_bills_by_faculty(faculty_id)
    flash_msg = get_flashed_messages(with_categories=True)
    return render_template(
        'faculty_templates/my_bills.html',
        bills=bills,
        flash_msg=flash_msg,
    )


@faculty_bp.route('/download_bill_word/<int:bill_id>')
@login_required
def download_bill_word(bill_id):
    faculty_id = session.get('faculty_id')
    bill = fetch_bill_by_id(bill_id, faculty_id)
    if not bill:
        flash("Bill not found or access denied.", "danger")
        return redirect(url_for('faculty.faculty_dashboard'))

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
        
        
