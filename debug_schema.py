import sqlite3
from config import DB_PATH

def check_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tables = ['faculty', 'faculty_availability']
    for t in tables:
        print(f"\n=== {t} ===")
        cursor.execute(f"PRAGMA table_info({t})")
        for col in cursor.fetchall():
            print(col)
            
    # Sample data
    print("\n=== Sample Data ===")
    cursor.execute("SELECT * FROM faculty LIMIT 1")
    print("Faculty:", cursor.fetchone())
    
    cursor.execute("SELECT * FROM faculty_availability LIMIT 1")
    print("Availability:", cursor.fetchone())
    
    conn.close()

if __name__ == "__main__":
    check_schema()
