import sqlite3
from config import DB_PATH

def check_dates():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("=== Exam Dates in Assignments ===")
    cursor.execute("SELECT DISTINCT exam_date FROM faculty_assignments ORDER BY exam_date")
    ass_dates = [r[0] for r in cursor.fetchall()]
    print(ass_dates)
    
    print("\n=== Exam Dates in Availability ===")
    cursor.execute("SELECT DISTINCT exam_date FROM faculty_availability ORDER BY exam_date")
    av_dates = [r[0] for r in cursor.fetchall()]
    print(av_dates)
    
    common = set(ass_dates).intersection(av_dates)
    print(f"\nCommon Dates: {sorted(list(common))}")
    
    if not common:
        print("\n❌ CRITICAL: No matching dates! Availability works for dates where you have no exam duties.")
    
    conn.close()

if __name__ == "__main__":
    check_dates()
