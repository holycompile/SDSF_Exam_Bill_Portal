from databases.connections import get_connection



def validate_admin(username, password):
    conn = get_connection()
    try: 
        with conn.cursor() as cursor:
            sql = """
            SELECT id,username,password FROM ADMIN WHERE username=%s AND password=%s;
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
            return cursor.fetchone()
    finally:
        conn.close()
    

def insert_faculty(faculty_username,faculty_password,faculty_name,designation,faculty_no,faculty_email,faculty_address):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql="""
            INSERT INTO FACULTY 
            (username,password,name,designation,mobile_no,email_id,address)
            VALUES
            (%s, %s, %s, %s, %s, %s, %s);
            """
            cursor.execute(sql,(faculty_username,faculty_password,faculty_name,designation,faculty_no,faculty_email,faculty_address))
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
        

def update_admin_pass(new_pass,new_pass_2):
    conn=get_connection()
    try:
        with conn.cursor() as cursor:
            sql=""" UPDATE ADMIN password=%s WHERE username=%s; """
            cursor.execute(sql,())   