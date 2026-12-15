from databases.connections import get_connection



def validate_admin(username, password):
    conn = get_connection()
    try: 
        with conn.cursor() as cursor:
            sql = """
            SELECT username,password FROM ADMIN WHERE username=%s AND password=%s;
            """
            cursor.execute(sql,(username,password))
            