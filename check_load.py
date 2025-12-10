import sqlite3
from config import DB_PATH

def check_load():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    exam_date = '2026-01-05'
    
    # 1. Total faculty
    cursor.execute("SELECT COUNT(*) FROM faculty")
    total_fac = cursor.fetchone()[0]
    
    # 2. Assigned faculty on date
    cursor.execute("SELECT COUNT(DISTINCT faculty_name) FROM faculty_assignments WHERE exam_date=?", (exam_date,))
    assigned_fac = cursor.fetchone()[0]
    
    print(f"Date: {exam_date}")
    print(f"Total Faculty: {total_fac}")
    print(f"Assigned Faculty: {assigned_fac}")
    print(f"Unassigned Candidates: {total_fac - assigned_fac}")
    
    # 3. Check small departments
    cursor.execute("SELECT department, COUNT(*) FROM faculty GROUP BY department")
    dep_counts = cursor.fetchall()
    small_depts = [r[0] for r in dep_counts if r[1] < 5]
    print(f"Small Departments (<5): {small_depts}")
    
    # 4. Check if unassigned candidates are in small departments
    cursor.execute(f"""
        SELECT faculty_name, department FROM faculty 
        WHERE faculty_name NOT IN (
            SELECT faculty_name FROM faculty_assignments WHERE exam_date=?
        )
    """, (exam_date,))
    unassigned = cursor.fetchall()
    
    print("\nUnassigned Faculty:")
    valid_candidates = 0
    for name, dept in unassigned:
        is_small = dept in small_depts
        status = "EXCLUDED (Small Dept)" if is_small else "VALID CANDIDATE"
        if not is_small: valid_candidates += 1
        print(f" - {name} ({dept}): {status}")
        
    print(f"\nValid Candidates for Substitution: {valid_candidates}")

    conn.close()

if __name__ == "__main__":
    check_load()
