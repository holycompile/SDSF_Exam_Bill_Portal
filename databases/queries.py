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
        cursor.close()