import sqlite3
from config import DB_PATH

def check_av():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Check total faculty
    cursor.execute("SELECT COUNT(*) FROM faculty")
    total_faculty = cursor.fetchone()[0]
    print(f"Total Faculty: {total_faculty}")
    
    # 2. Check availability records
    cursor.execute("SELECT COUNT(*) FROM faculty_availability")
    total_av_records = cursor.fetchone()[0]
    print(f"Total Availability Records: {total_av_records}")
    
    cursor.execute("SELECT COUNT(*) FROM faculty_availability WHERE is_available=1")
    available_records = cursor.fetchone()[0]
    print(f"Records marked Available: {available_records}")
    
    # 3. Check for a specific exam date from assignments
    cursor.execute("SELECT DISTINCT exam_date FROM faculty_assignments LIMIT 1")
    row = cursor.fetchone()
    if row:
        date = row[0]
        print(f"\nChecking availability for date: {date}")
        cursor.execute("SELECT COUNT(*) FROM faculty_availability WHERE exam_date=? AND is_available=1", (date,))
        count = cursor.fetchone()[0]
        print(f"Faculty marked available on {date}: {count}")
    
    conn.close()

if __name__ == "__main__":
    check_av()
