import sqlite3
from config import DB_PATH

def check():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("=== reallocation_logs columns ===")
    cursor.execute("PRAGMA table_info(reallocation_logs)")
    for col in cursor.fetchall():
        print(col)
        
    print("\n=== Faculty Name Match Check ===")
    # Get a sample faculty and their assignments
    cursor.execute("SELECT faculty_id, faculty_name FROM faculty LIMIT 1")
    fac = cursor.fetchone()
    if fac:
        fid, fname = fac
        print(f"Faculty: ID={fid}, Name='{fname}'")
        
        cursor.execute("SELECT COUNT(*) FROM faculty_assignments WHERE faculty_name = ?", (fname,))
        count = cursor.fetchone()[0]
        print(f"Assignments found for '{fname}': {count}")
        
        if count == 0:
            print("WARNING: Name mismatch suspect. Checking similar names...")
            cursor.execute("SELECT DISTINCT faculty_name FROM faculty_assignments WHERE faculty_name LIKE ?", (f"%{fname.split()[0]}%",))
            print("Similar names in assignments:", cursor.fetchall())
            
    conn.close()

if __name__ == "__main__":
    check()
