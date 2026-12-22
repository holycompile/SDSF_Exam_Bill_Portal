from flask import Blueprint, render_template, request, session, redirect,flash,url_for, get_flashed_messages
from functools import wraps
from databases.queries import validate_faculty
from databases.queries import update_faculty_username
from databases.queries import validate_faculty_prev_pass
from databases.queries import set_new_faculty_pass__
from databases.queries import get_faculty_details
from databases.queries import insert_bank_details
from databases.queries import get_bank_details
from databases.queries import update_bank_details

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
        
        faculty_verify = validate_faculty(username,password)   # Receives the single long dictionary !! 
        
        if faculty_verify:
            
            # creating the various sessions 
            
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
    flash_msg = get_flashed_messages(with_categories=True)
    return render_template('faculty_dashboard.html', faculty_username=faculty_username, flash_msg=flash_msg)





@faculty_bp.route('/logout')
def faculty_logout():
    session.clear()
    return redirect(url_for('faculty.faculty_login'))





@faculty_bp.route('/change_username', methods=["POST","GET"])
@login_required
def change_faculty_username():
    faculty_username= session.get('faculty_username').strip()
    faculty_id = session.get('faculty_id')
    
    if request.method=="POST":
        current_username=request.form.get('current_username').strip()
        new_username = request.form.get('new_username').strip()
        
        if current_username!=faculty_username:
           return render_template("/faculty_templates/change_username_form.html", error="Current username does not match the logged in session")
       
        if current_username==new_username:
            return render_template("/faculty_templates/change_username_form.html", error="Username repeated , make some other username")
       
        else: # which means all is fine 
            update_faculty_username(faculty_id, new_username)
            session['faculty_username'] = new_username
            flash("Username updated successfully!", "success")
            return redirect(url_for('faculty.faculty_dashboard'))
            
    return render_template("/faculty_templates/change_username_form.html")


@faculty_bp.route('/change_password', methods=["POST","GET"])
@login_required
def change_faculty_password():
    faculty_id = session.get('faculty_id')
    faculty_username = session.get('faculty_username')
    
    # now we have the current faculty user here 
    
    if request.method == "POST":
        f_username=request.form.get('username').strip()
        prev_pass = request.form.get('prev_pass').strip()
        
        if f_username != faculty_username:
            return render_template('/faculty_templates/change_password_form.html', error = "Current username did not Match the given Username, Enter a Valid Username")
        if not f_username or not prev_pass:
            return render_template('/faculty_templates/change_password_form.html', error="All fields required")
        
        # now we shall validate 1st the prev_pass entered by him
        validation = validate_faculty_prev_pass(faculty_id,prev_pass)
        
        if  not validation:  # which means nothing has come up 
            return render_template("/faculty_templates/change_password_form.html", error="Previous Password did not match at all")
        
        # which means its success
        # Unlock Step 2 in session
        session['faculty_old_pass_verified'] = True  # <----- Very Important we are making a mark
        # we are assigning a session here very important 
        # so that then only it will open form 2 
        flash("Credentials matched sucessful, Now state your current password change", "success")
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
        new_pass=request.form.get('new_pass')
        conf_pass = request.form.get('conf_pass')
        
        if not new_pass or not conf_pass:
            return render_template('/faculty_templates/set_new_pass_form.html',error="Form fillup incomplete")
        if new_pass!=conf_pass:
            return render_template('/faculty_templates/set_new_pass_form.html', error="Confrim Password did not match the new set password")
        # otherwise it means all fine 
        validation = set_new_faculty_pass__(faculty_id, new_pass)
        
        if validation == 0 : # as rowcount returns 0 is nothing was updated 
            return render_template('/faculty_templates/set_new_pass_form.html',error="database error coount update the password")
        
        #otherwise all is well and its good 
        
        flash("Password updated successfuly!!", "success")
        return redirect(url_for('faculty.faculty_dashboard'))
    return render_template('/faculty_templates/set_new_pass_form.html', flash_msgs=flash_msgs)


@faculty_bp.route('/see_my_bill', methods=["GET","POST"])
@login_required
def edit_my_bill():
    msg1="show_form_1"
    faculty_id=session.get('faculty_id')
    list = get_faculty_details(faculty_id)
    '''
    name = detail_list['name']
    designation = detail_list['designation']
    mobile_no = detail_list['mobile_no']
    email_id = detail_list['email_id']
    address = detail_list['address']
    print("Details ----->>>> ",name,designation,mobile_no,email_id,address)
    '''
    if request.method =="POST":
        ac_no = request.form.get('ac_no').strip()
        ifsc = request.form.get('ifsc').strip()
        bank_name = request.form.get('bank_name').strip()
        pan = request.form.get('pan').strip()
        validation = insert_bank_details(faculty_id,ac_no,ifsc,bank_name,pan,month,year,programme,branch,semester,subject,name_of_examination)
        # once submitted there is no need for the faculty user to show the section again in _sidebar.html
        if validation:
            session['bank_and_programme_details_KEY']=True
        flash("Your Bank Deatils has been submitted successfully, In Case you want to update them later you can do so from the (Update Bank Details)","success")
        return redirect(url_for('faculty.faculty_dashboard'))
    return render_template("/faculty_templates/bank_details_form.html",list=list,msg1=msg1)


@faculty_bp.route('/update_bank_details')
@login_required
def update_bank_details():
    msg2="show_form_2"
    faculty_id = session.get('faculty_id')
    list= get_bank_details(faculty_id)  # gets the SINGLE List dictionary
    ''' <-- backend checking
    ac_no=list['ac_no']
    ifsc=list['ifsc']
    bank_name=list['bank_name']
    pan = list['pan']
    '''
    
    if request.method =="POST":
        ac_no = request.form.get('ac_no').strip()
        ifsc = request.form.get('ifsc').strip()
        bank_name = request.form.get('bank_name').strip()
        pan = request.form.get('pan').strip()
        update_bank_details(ac_no,ifsc,bank_name,pan.faculty_id)
        flash("Your Bank Deatails were Updated Successfully ","success")
        return redirect(url_for('faculty.faculty_dashboard'))
    return render_template('/faculty_templates/bank_details_form.html',msg2=msg2,list=list)