"""
Script to clean up faculty allocations:
1. Remove HOD hall assignments
2. Ensure each regular faculty has exactly 5 duties
3. Verify database integrity
"""
import sqlite3
from config import DB_PATH

def cleanup_allocations():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("=" * 60)
    print("FACULTY ALLOCATION CLEANUP SCRIPT")
    print("=" * 60)
    
    # Step 1: Check current HOD assignments
    print("\n1. Checking HOD hall assignments...")
    cursor.execute("""
        SELECT f.faculty_name, f.designation, COUNT(fa.assignment_id) as duties
        FROM faculty f
        LEFT JOIN faculty_assignments fa ON f.faculty_name = fa.faculty_name
        WHERE f.designation IN ('HOD', 'Head', 'Head of Department')
        GROUP BY f.faculty_name, f.designation
    """)
    hod_assignments = cursor.fetchall()
    
    hods_with_halls = [r for r in hod_assignments if r[2] > 0]
    if hods_with_halls:
        print(f"   Found {len(hods_with_halls)} HODs with hall assignments:")
        for name, desig, count in hods_with_halls:
            print(f"   - {name} ({desig}): {count} duties")
        
        # Remove HOD hall assignments
        print("\n   Removing HOD hall assignments...")
        cursor.execute("""
            DELETE FROM faculty_assignments
            WHERE faculty_name IN (
                SELECT faculty_name FROM faculty
                WHERE designation IN ('HOD', 'Head', 'Head of Department')
            )
        """)
        removed = cursor.rowcount
        print(f"   ✓ Removed {removed} HOD hall assignments")
    else:
        print("   ✓ No HODs have hall assignments")
    
    # Step 2: Check faculty duty counts
    print("\n2. Checking faculty duty distribution...")
    cursor.execute("""
        SELECT f.faculty_name, f.designation, COUNT(fa.assignment_id) as duties
        FROM faculty f
        LEFT JOIN faculty_assignments fa ON f.faculty_name = fa.faculty_name
        WHERE f.designation NOT IN ('HOD', 'Head', 'Head of Department')
        GROUP BY f.faculty_name, f.designation
        ORDER BY duties DESC
    """)
    faculty_duties = cursor.fetchall()
    
    print(f"\n   Faculty Duty Distribution:")
    duty_counts = {}
    for name, desig, count in faculty_duties:
        duty_counts[count] = duty_counts.get(count, 0) + 1
        if count != 5:
            print(f"   - {name}: {count} duties (should be 5)")
    
    print(f"\n   Summary:")
    for count, num_faculty in sorted(duty_counts.items()):
        print(f"   - {num_faculty} faculty with {count} duties")
    
    # Step 3: Show total allocations
    print("\n3. Total Allocations:")
    cursor.execute("SELECT COUNT(*) FROM faculty_assignments")
    total = cursor.fetchone()[0]
    print(f"   Total hall assignments: {total}")
    
    cursor.execute("SELECT COUNT(*) FROM halls")
    total_halls = cursor.fetchone()[0]
    print(f"   Total halls: {total_halls}")
    
    # Commit changes
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 60)
    print("CLEANUP COMPLETE")
    print("=" * 60)
    print("\nNOTE: To ensure each faculty has exactly 5 duties,")
    print("you may need to re-run the allocation script.")

if __name__ == "__main__":
    cleanup_allocations()
