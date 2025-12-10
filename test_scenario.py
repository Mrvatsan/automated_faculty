#!/usr/bin/env python3
"""
Comprehensive test of availability-based assignment logic
Scenario: When Dr. Priya marks herself as NOT available on Dec 29,
she should be replaced by Dr. Ramesh (who is available and unassigned)
"""

import sqlite3

def test_scenario():
    conn = sqlite3.connect('database/exam_management.db')
    cursor = conn.cursor()
    
    print("\n" + "="*70)
    print(" SCENARIO: Dr. Priya marks herself NOT AVAILABLE on Dec 29")
    print("="*70)
    
    # Get Dr. Priya's ID
    cursor.execute("SELECT faculty_id FROM faculty WHERE faculty_name = ?", ('Dr. Priya R',))
    priya_id = cursor.fetchone()[0]
    
    # Step 1: Show current state
    print("\n[1] BEFORE: Current Assignments on Dec 29")
    print("-" * 70)
    cursor.execute("""
        SELECT assignment_id, faculty_name, hall_id, exam_date, session
        FROM faculty_assignments
        WHERE exam_date = '2025-12-29'
        ORDER BY faculty_name
    """)
    for row in cursor.fetchall():
        print(f"    Assignment #{row[0]}: {row[1]} → Hall {row[2]} ({row[3]}) {row[4]}")
    
    # Step 2: Show who is available on Dec 29
    print("\n[2] Faculty Availability on Dec 29")
    print("-" * 70)
    cursor.execute("""
        SELECT f.faculty_id, f.faculty_name, fa.is_available
        FROM faculty_availability fa
        JOIN faculty f ON fa.faculty_id = f.faculty_id
        WHERE fa.exam_date = '2025-12-29'
        ORDER BY f.faculty_name
    """)
    for row in cursor.fetchall():
        status = "✓ AVAILABLE" if row[2] else "✗ NOT AVAILABLE"
        is_assigned = "  (Already assigned to Hall)" if row[1] in ['Dr. Priya R', 'Mr. Karthik M'] else ""
        print(f"    {row[1]} (ID={row[0]}): {status}{is_assigned}")
    
    # Step 3: Simulate the logic - find alternative for Dr. Priya
    print("\n[3] FINDING ALTERNATIVE for Dr. Priya")
    print("-" * 70)
    
    exam_date = '2025-12-29'
    
    # Find assignments for Dr. Priya on this date
    cursor.execute("""
        SELECT assignment_id, hall_id FROM faculty_assignments
        WHERE faculty_name = 'Dr. Priya R' AND exam_date = ?
    """, (exam_date,))
    
    assignments = cursor.fetchall()
    print(f"    Dr. Priya has {len(assignments)} assignment(s) on {exam_date}")
    
    for assignment_id, hall_id in assignments:
        print(f"\n    → Assignment #{assignment_id}: Hall {hall_id}")
        
        # Find available faculty not already assigned
        cursor.execute("""
            SELECT f.faculty_id, f.faculty_name
            FROM faculty f
            WHERE f.faculty_id != ?
            AND EXISTS (
                SELECT 1 FROM faculty_availability
                WHERE faculty_id = f.faculty_id
                AND exam_date = ?
                AND is_available = 1
            )
            AND NOT EXISTS (
                SELECT 1 FROM faculty_assignments
                WHERE faculty_name = f.faculty_name
                AND exam_date = ?
            )
            LIMIT 1
        """, (priya_id, exam_date, exam_date))
        
        alternative = cursor.fetchone()
        if alternative:
            alt_id, alt_name = alternative
            print(f"      ✓ Alternative found: {alt_name} (ID={alt_id})")
            print(f"      → Would update: Assignment #{assignment_id} from")
            print(f"        Dr. Priya R → Hall {hall_id}")
            print(f"        to {alt_name} → Hall {hall_id}")
        else:
            print(f"      ✗ No suitable alternative found")
    
    # Step 4: Show what the system should do
    print("\n[4] EXPECTED RESULT (After update)")
    print("-" * 70)
    print("    - Dr. Priya's assignment(s) → Replaced by Dr. Ramesh")
    print("    - Mr. Karthik remains on Hall 2")
    print("    - Dashboard for Dr. Priya: would show 1 assignment (but on Dec 22, not 29)")
    print("    - Substitute view: would show Dr. Ramesh assigned to Hall 1")
    
    conn.close()

test_scenario()
