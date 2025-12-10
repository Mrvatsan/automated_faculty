#!/usr/bin/env python3
"""
Seed additional faculty assignments for testing availability logic
"""

import sqlite3

conn = sqlite3.connect('database/exam_management.db')
cursor = conn.cursor()

# Add assignments for Dec 22 and Dec 29
assignments_to_add = [
    # Dec 22 (Priya is available, Karthik is available)
    (2, 1, 'F001', 'Dr. Priya R', '2025-12-22', 'forenoon'),
    (2, 2, 'F002', 'Mr. Karthik M', '2025-12-22', 'forenoon'),
    
    # Dec 29 (Priya is NOT available, Karthik is NOT available)
    (2, 1, 'F001', 'Dr. Priya R', '2025-12-29', 'forenoon'),
    (2, 2, 'F002', 'Mr. Karthik M', '2025-12-29', 'forenoon'),
]

print("Adding faculty assignments for Dec 22 and Dec 29...")

for dept_id, hall_id, faculty_id, faculty_name, exam_date, session in assignments_to_add:
    cursor.execute("""
        INSERT INTO faculty_assignments (hall_id, faculty_id, faculty_name, exam_date, session)
        VALUES (?, ?, ?, ?, ?)
    """, (hall_id, faculty_id, faculty_name, exam_date, session))
    print(f"✓ Added: {faculty_name} → Hall {hall_id} ({exam_date} {session})")

conn.commit()

# Verify
print("\n" + "="*60)
print("Final Faculty Assignments:")
cursor.execute("""
    SELECT assignment_id, faculty_name, hall_id, exam_date, session
    FROM faculty_assignments
    ORDER BY exam_date, session, faculty_name
""")
for row in cursor.fetchall():
    print(f"  #{row[0]}: {row[1]} → Hall {row[2]} ({row[3]} {row[4]})")

conn.close()
print("\n✓ Database updated successfully!")
