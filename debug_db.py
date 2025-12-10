import sqlite3
import os
from config import DB_PATH

def inspect():
    if not os.path.exists(DB_PATH):
        print(f"DB not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # List tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("Tables:", [t[0] for t in tables])
    
    # Check reallocation_logs schema
    if ('reallocation_logs',) in tables:
        print("\nStructure of reallocation_logs:")
        cursor.execute("PRAGMA table_info(reallocation_logs)")
        for col in cursor.fetchall():
            print(col)
    else:
        print("\n❌ reallocation_logs table MISSING!")

    # Check faculty_assignments count
    cursor.execute("SELECT COUNT(*) FROM faculty_assignments")
    print(f"\nTotal Assignments: {cursor.fetchone()[0]}")

    conn.close()

if __name__ == "__main__":
    inspect()
