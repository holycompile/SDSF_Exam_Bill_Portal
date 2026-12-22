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
            SELECT id, username, password FROM FACULTY WHERE username=%s and password=%s;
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
            SELECT * FROM FACULTY;
            """
            cursor.execute(sql,)
            return cursor.fetchall()
    finally:
        conn.close()
        
def validate_admin_password(admin_username,password):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" SELECT username,password FROM ADMIN WHERE username=%s and password=%s; """
            cursor.execute(sql,(admin_username,password))
            return cursor.fetchone()
    finally:
        conn.close()
        

def update_admin_pass(new_pass_2,username):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" UPDATE ADMIN SET password=%s WHERE username=%s; """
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
                SELECT * FROM ADMIN; 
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
                UPDATE FACULTY SET username=%s WHERE id=%s 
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
            sql = """ SELECT * FROM FACULTY WHERE id=%s and password=%s; """
            cursor.execute(sql,(faculty_id,prev_pass))
            return cursor.fetchone()  # will return the Single dictionary
    finally:
        conn.close()
        

def set_new_faculty_pass__(faculty_id, new_pass):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """ UPDATE FACULTY SET password=%s WHERE id=%s; """
            cursor.execute(sql,(new_pass,faculty_id))
            conn.commit()
            return cursor.rowcount  # rowcount returns 0 if nothing has been updated 
    finally:
        conn.close()
            
            
            
            
            
def check_faculty_id(faculty_id):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """  SELECT * FROM FACULTY WHERE id=%s; """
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
            sql=""" UPDATE FACULTY SET username=%s, name=%s, designation=%s, mobile_no=%s, email_id=%s, address=%s, enrollment_no=%s WHERE id=%s """
            cursor.execute(sql,(faculty_username,faculty_name,faculty_designation,faculty_mobileNo,faculty_email,faculty_address,faculty_enrollmentNo,faculty_id))
            conn.commit()
            return cursor.rowcount
    
    finally:
        conn.close()
        
        
        
def get_faculty_details(faculty_id):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" SELECT username, name,designation, mobile_no,email_id,address,enrollment_no from FACULTY WHERE id=%s ; """
            cursor.execute(sql,(faculty_id))
            return cursor.fetchone() # will return a SINGLE Dictionaries
    finally:
        conn.close()
        
def insert_bank_details(faculty_id,ac_no,ifsc,bank_name,pan):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" INSERT INTO bank_details
                    (faculty_id,ac_no,ifsc,bank_name,pan)
                    VALUES
                    (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """
            cursor.execute(sql,(faculty_id,ac_no,ifsc,bank_name,pan))
            conn.commit()
            return cursor.lastrowid
    finally:
        conn.close()
        
def get_bank_details(id):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
                SELECT ac_no,ifsc,bank_name,pan FROM bank_details WHERE faculty_id=%s;
                """
            cursor.execute(sql,(id))
            return cursor.fetchone()  # get the SINGLE List dictionary
    finally:
        conn.close()
        
def update_bank_details(id,ac_no,ifsc,bank_name,pan):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
                update bank_details set ac_no=%s, ifsc=%s, bank_name=%s, pan=%s where id=%s
            """
            cursor.execute(sql,(ac_no,ifsc,bank_name,pan,id))
            conn.commit()
            return cursor.rowcount
    finally:
        conn.close()
            