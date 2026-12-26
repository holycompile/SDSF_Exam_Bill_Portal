from databases.connections import get_connection



def validate_admin(username, password):
    conn = get_connection()
    try: 
        with conn.cursor() as cursor:
            sql = """
            SELECT id,username,password FROM admin WHERE username=%s AND password=%s;
            """
            cursor.execute(sql,(username,password))
            return cursor.fetchone()  # this will return a single Dictionary 
            '''
            A single Dictionary
            (with DictCursor ):
            {'id': 1, 'username':'admin', 'password':'xyzzz'}

            '''
            
    finally:
        conn.close()
            
            
            
def validate_faculty(username, password):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
            SELECT id, username, password FROM faculty WHERE username=%s and password=%s;
            """
            cursor.execute(sql,(username,password))
            return cursor.fetchone()  # the single dictionary !!
    finally:
        conn.close()
    

def insert_faculty(faculty_username,faculty_password,faculty_name,designation,faculty_no,faculty_email,faculty_address,enrollment_no):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
            INSERT INTO faculty 
            (username,password,name,designation,mobile_no,email_id,address,enrollment_no)
            VALUES
            (%s, %s, %s, %s, %s, %s, %s, %s);
            """
            cursor.execute(sql,(faculty_username,faculty_password,faculty_name,designation,faculty_no,faculty_email,faculty_address,enrollment_no))
            conn.commit()
            return cursor.lastrowid
    finally:
        conn.close()
        

def show_entire_faculty_table():
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
            SELECT * FROM faculty;
            """
            cursor.execute(sql,)
            return cursor.fetchall()
    finally:
        conn.close()
        
def validate_admin_password(admin_username,password):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" SELECT username,password FROM admin WHERE username=%s and password=%s; """
            cursor.execute(sql,(admin_username,password))
            return cursor.fetchone()
    finally:
        conn.close()
        

def update_admin_pass(new_pass_2,username):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" UPDATE admin SET password=%s WHERE username=%s; """
            cursor.execute(sql,(new_pass_2,username))
            conn.commit()
            return cursor.rowcount
    finally:
        conn.close()   
        
def show_admin_list_fnc():
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
                SELECT * FROM admin; 
                """
            cursor.execute(sql,)
            return cursor.fetchall()
            #returns the LIST of dictionary
            """
                [
                    {  'id': 1,
                        'username':xyz,
                        'password':534367,
                        'created_at':1/1/26
                    },
                    {
                        'id':2,
                        'username':uydu,
                        'password':6325,
                        'created_at':7/7/26
                    }
                    .....
                ]
            """
    finally:
        conn.close()
           
            
            
def update_faculty_username(faculty_id, new_username):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""  
                UPDATE faculty SET username=%s WHERE id=%s 
            """
            cursor.execute(sql,(new_username,faculty_id))
            conn.commit()
            return cursor.rowcount
    finally:
        conn.close()
        
        
        
def validate_faculty_prev_pass(faculty_id,prev_pass):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """ SELECT * FROM faculty WHERE id=%s and password=%s; """
            cursor.execute(sql,(faculty_id,prev_pass))
            return cursor.fetchone()  # will return the Single dictionary
    finally:
        conn.close()
        

def set_new_faculty_pass__(faculty_id, new_pass):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """ UPDATE faculty SET password=%s WHERE id=%s; """
            cursor.execute(sql,(new_pass,faculty_id))
            conn.commit()
            return cursor.rowcount  # rowcount returns 0 if nothing has been updated 
    finally:
        conn.close()
            
            
            
            
            
def check_faculty_id(faculty_id):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """  SELECT * FROM faculty WHERE id=%s; """
            cursor.execute(sql,(faculty_id,))
            return cursor.fetchone()  # will return in Single dictionary format , I already know this !! 
            '''
            [
                {
                    'id':12343,
                    'username':...,
                    'password':....,
                }
            ] 
            '''
    
    finally:
        conn.close()
        
        
def update_faculty_details(faculty_username,faculty_name,faculty_designation,faculty_mobileNo,faculty_email,faculty_address,faculty_enrollmentNo,faculty_id):
    conn=get_connection()
    
    try:
        with conn.cursor() as cursor:
            sql=""" UPDATE faculty SET username=%s, name=%s, designation=%s, mobile_no=%s, email_id=%s, address=%s, enrollment_no=%s WHERE id=%s """
            cursor.execute(sql,(faculty_username,faculty_name,faculty_designation,faculty_mobileNo,faculty_email,faculty_address,faculty_enrollmentNo,faculty_id))
            conn.commit()
            return cursor.rowcount
    
    finally:
        conn.close()
        
        
        
def get_faculty_details(faculty_id):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" SELECT username, name,designation, mobile_no,email_id,address,enrollment_no from faculty WHERE id=%s ; """
            cursor.execute(sql,(faculty_id,))
            return cursor.fetchone() # will return a SINGLE Dictionaries
    finally:
        conn.close()
  
  
def fetch_bank_details(id):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" SELECT * from bank_details where faculty_id=%s; """
            cursor.execute(sql,(id,))
            return cursor.fetchone()  # return the SINGLE list of Dictionary
    finally:
        conn.close()



      

def insert_bank_details(faculty_id,acno,ifsc,bank_name,pan):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
                INSERT INTO bank_details (faculty_id, ac_no, ifsc, bank_name, pan)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    ac_no = VALUES(ac_no),
                    ifsc = VALUES(ifsc),
                    bank_name = VALUES(bank_name),
                    pan = VALUES(pan);
            """
            cursor.execute(sql,(faculty_id,acno,ifsc,bank_name,pan))
            conn.commit()
            return cursor.rowcount
            
    
    finally:
        conn.close()
        

            
def insert_into_bills_db(faculty_id, month, year, programme, branch, semester, subject, exam_name, grand_total, amount_in_words):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
                INSERT INTO bills (
                    faculty_id, month, year, programme, branch,
                    sem, subject, exam_name, grand_total, amount_in_words
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
            cursor.execute(
                sql,
                (
                    faculty_id, month, year, programme, branch,
                    semester, subject, exam_name, grand_total, amount_in_words,
                ),
            )
            conn.commit()
            return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_into_bill_details_db(
    bill_id,
    paper_codes,
    no_of_candidates,
    no_of_absentees,
    books_examined,
    qp_sets,
    qp_rates,
    qp_amounts,
    eval_rates,
    eval_amounts,
    row_totals,
):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
                INSERT INTO bill_details (
                    bill_id, paper_code, no_of_candidates, no_of_absentees,
                    books_examined, qp_sets, qp_rate, qp_amount,
                    eval_rate, eval_amount, row_total
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
            rows = list(
                zip(
                    [bill_id] * len(paper_codes),
                    paper_codes,
                    no_of_candidates,
                    no_of_absentees,
                    books_examined,
                    qp_sets,
                    qp_rates,
                    qp_amounts,
                    eval_rates,
                    eval_amounts,
                    row_totals,
                )
            )
            cursor.executemany(sql, rows)
            conn.commit()
            return cursor.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch_bill_by_id(bill_id, faculty_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM bills WHERE bill_id = %s AND faculty_id = %s;"
            cursor.execute(sql, (bill_id, faculty_id))
            return cursor.fetchone()
    finally:
        conn.close()


def fetch_bill_details_by_bill_id(bill_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM bill_details WHERE bill_id = %s ORDER BY bill_details_id ASC;"
            cursor.execute(sql, (bill_id,))
            return cursor.fetchall()
    finally:
        conn.close()


def fetch_bills_by_faculty(faculty_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM bills WHERE faculty_id = %s ORDER BY bill_id DESC;"
            cursor.execute(sql, (faculty_id,))
            return cursor.fetchall()
    finally:
        conn.close()


def fetch_all_bills_admin():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
                SELECT b.*,
                       f.name AS faculty_name,
                       f.designation AS faculty_designation,
                       f.username AS faculty_username
                FROM bills AS b
                INNER JOIN faculty AS f ON b.faculty_id = f.id
                ORDER BY b.bill_id DESC;
            """
            cursor.execute(sql)
            return cursor.fetchall()
    finally:
        conn.close()


def fetch_bill_by_id_admin(bill_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM bills WHERE bill_id = %s;"
            cursor.execute(sql, (bill_id,))
            return cursor.fetchone()
    finally:
        conn.close()
        
