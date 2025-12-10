from database.db_connect import get_db_connection

try:
    conn = get_db_connection()
    print("[OK] SQLite Database connected successfully!")
    conn.close()
except Exception as e:
    print("[ERROR] SQLite Database connection failed!")
    print(e)
