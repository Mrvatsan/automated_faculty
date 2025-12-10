#!/usr/bin/env python3
"""
Test script: Better scenario for availability-based assignment logic
Look at Dec 29 where Priya is NOT available but Karthik IS available
"""

import sqlite3

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def show_availability_details(conn):
    cursor = conn.cursor()
    print("\nAll Faculty Availability:")
    cursor.execute("""
        SELECT f.faculty_name, fa.exam_date, fa.is_available
        FROM faculty_availability fa
        JOIN faculty f ON fa.faculty_id = f.faculty_id
        ORDER BY f.faculty_name, fa.exam_date
    """)
    for row in cursor.fetchall():
        status = "✓ Available" if row[2] else "✗ Not Available"
        print(f"  {row[0]}: {row[1]} → {status}")

conn = sqlite3.connect('database/exam_management.db')
cursor = conn.cursor()

print_section("CURRENT DATABASE STATE")

print("\nFaculty Assignments (All):")
cursor.execute("""
    SELECT assignment_id, faculty_name, hall_id, exam_date, session
    FROM faculty_assignments
    ORDER BY exam_date, session, faculty_name
""")
for row in cursor.fetchall():
    print(f"  Assignment #{row[0]}: {row[1]} → Hall {row[2]} ({row[3]} {row[4]})")

show_availability_details(conn)

print_section("ANALYSIS")
print("\nObservation:")
print("- Only 2 assignments exist: both for 2025-12-15")
print("- No assignments for 2025-12-22 or 2025-12-29")
print("- So marking availability for those dates won't trigger auto-assignment")
print("  because there are no assignments to replace on those dates!")
print("\nConclusion:")
print("The current data setup only has 1 assignment per faculty.")
print("To fully test auto-assignment, we need to CREATE assignments")
print("for Dec 22 and Dec 29 as well.")

conn.close()
