#!/usr/bin/env python3
"""
Add a third faculty member for testing auto-assignment
"""

import sqlite3

conn = sqlite3.connect('database/exam_management.db')
cursor = conn.cursor()

# First, add a third faculty member
print("Adding a third faculty member...")

# Check if user exists for this faculty
cursor.execute("SELECT id FROM users WHERE email = ?", ('dr.ramesh@college.edu',))
user_exists = cursor.fetchone()

if not user_exists:
    cursor.execute("""
        INSERT INTO users (email, password, role)
        VALUES (?, ?, ?)
    """, ('dr.ramesh@college.edu', 'Kite@12345', 'faculty'))
    user_id = cursor.lastrowid
    print(f"✓ Created user for Dr. Ramesh (user_id={user_id})")
else:
    user_id = user_exists[0]
    print(f"✓ User already exists for Dr. Ramesh (user_id={user_id})")

# Add faculty record
cursor.execute("SELECT faculty_id FROM faculty WHERE faculty_name = ?", ('Dr. Ramesh P',))
faculty_exists = cursor.fetchone()

if not faculty_exists:
    cursor.execute("""
        INSERT INTO faculty (user_id, faculty_name, department, designation)
        VALUES (?, ?, ?, ?)
    """, (user_id, 'Dr. Ramesh P', 'CSE', 'Professor'))
    faculty_id = cursor.lastrowid
    print(f"✓ Created faculty record for Dr. Ramesh (faculty_id={faculty_id})")
else:
    faculty_id = faculty_exists[0]
    print(f"✓ Faculty already exists for Dr. Ramesh (faculty_id={faculty_id})")

# Add availability records for Dr. Ramesh
# Make him available on all three dates
cursor.execute("SELECT COUNT(*) FROM faculty_availability WHERE faculty_id = ?", (faculty_id,))
if cursor.fetchone()[0] == 0:
    availability_records = [
        (faculty_id, '2025-12-15', 1),  # Available
        (faculty_id, '2025-12-22', 0),  # Not Available
        (faculty_id, '2025-12-29', 1),  # Available
    ]
    
    for fid, exam_date, is_available in availability_records:
        cursor.execute("""
            INSERT INTO faculty_availability (faculty_id, exam_date, is_available)
            VALUES (?, ?, ?)
        """, (fid, exam_date, is_available))
        status = "Available" if is_available else "Not Available"
        print(f"✓ Added availability: Dr. Ramesh {exam_date} → {status}")
else:
    print("✓ Availability records already exist for Dr. Ramesh")

conn.commit()

# Verify
print("\n" + "="*60)
print("All Faculty:")
cursor.execute("SELECT faculty_id, faculty_name FROM faculty ORDER BY faculty_id")
for row in cursor.fetchall():
    print(f"  ID {row[0]}: {row[1]}")

print("\nAll Availability Records:")
cursor.execute("""
    SELECT f.faculty_name, fa.exam_date, fa.is_available
    FROM faculty_availability fa
    JOIN faculty f ON fa.faculty_id = f.faculty_id
    ORDER BY f.faculty_name, fa.exam_date
""")
for row in cursor.fetchall():
    status = "✓ Available" if row[2] else "✗ Not Available"
    print(f"  {row[0]}: {row[1]} → {status}")

conn.close()
print("\n✓ Database updated successfully!")
