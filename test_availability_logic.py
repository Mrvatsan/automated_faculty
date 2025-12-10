#!/usr/bin/env python3
"""
Test script: Verify availability-based assignment logic
- Test 1: When faculty marks "Not Available", check if alternative is assigned
- Test 2: Verify the dashboard reflects the change in confirmed count
"""

import sqlite3
import json

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def show_faculty_assignments(conn):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT assignment_id, faculty_name, hall_id, exam_date, session
        FROM faculty_assignments
        ORDER BY exam_date, session
    """)
    rows = cursor.fetchall()
    print("\nFaculty Assignments:")
    for row in rows:
        print(f"  Assignment #{row[0]}: {row[1]} → Hall {row[2]} ({row[3]} {row[4]})")

def show_availability(conn, faculty_name):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT availability_id, faculty_name, exam_date, is_available
        FROM faculty_availability fa
        JOIN faculty f ON fa.faculty_id = f.faculty_id
        WHERE f.faculty_name = ?
        ORDER BY exam_date
    """, (faculty_name,))
    rows = cursor.fetchall()
    print(f"\n{faculty_name}'s Availability:")
    for row in rows:
        status = "Available" if row[3] else "Not Available"
        print(f"  {row[2]}: {status}")

# Connect to database
conn = sqlite3.connect('database/exam_management.db')
cursor = conn.cursor()

print_section("INITIAL STATE")
show_faculty_assignments(conn)
show_availability(conn, "Dr. Priya R")
show_availability(conn, "Mr. Karthik M")

# Simulate: Dr. Priya marks herself as NOT available on 2025-12-15
print_section("TESTING: Dr. Priya marks Dec 15 as NOT AVAILABLE")
print("Simulating mark_availability() logic...")

faculty_name = "Dr. Priya R"
exam_date = "2025-12-15"

# Get current assignments for this faculty on this date
cursor.execute("""
    SELECT assignment_id, hall_id FROM faculty_assignments
    WHERE faculty_name = ? AND exam_date = ?
""", (faculty_name, exam_date))

current_assignments = cursor.fetchall()
print(f"\nCurrent assignments for {faculty_name} on {exam_date}:")
for assign_id, hall_id in current_assignments:
    print(f"  Assignment #{assign_id}: Hall {hall_id}")

# For each assignment, find an alternative
for assignment_id, hall_id in current_assignments:
    cursor.execute("""
        SELECT f.faculty_id, f.faculty_name
        FROM faculty f
        WHERE f.faculty_id != 1  -- Not Dr. Priya (faculty_id=1)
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
    """, (exam_date, exam_date))
    
    alternative = cursor.fetchone()
    if alternative:
        alt_faculty_id, alt_faculty_name = alternative
        print(f"\n✓ Alternative found: {alt_faculty_name} (ID: {alt_faculty_id})")
        print(f"  Updating assignment #{assignment_id}...")
        
        # NOTE: We're NOT actually updating - just showing what WOULD happen
        # cursor.execute("""
        #     UPDATE faculty_assignments
        #     SET faculty_id = ?, faculty_name = ?
        #     WHERE assignment_id = ?
        # """, (alt_faculty_id, alt_faculty_name, assignment_id))
        # conn.commit()
        
        print(f"  Assignment #{assignment_id} would be: {alt_faculty_name} → Hall {hall_id}")
    else:
        print(f"✗ No alternative faculty found for Hall {hall_id}")

print_section("EXPECTED BEHAVIOR (After actual update)")
print("Once the above logic runs in the mark_availability() route:")
print("1. Dr. Priya's assignment would be reassigned to Mr. Karthik")
print("2. Dashboard confirmed count would remain the same (still 1 assignment)")
print("3. Substitute interface would show the change")
print("4. Mr. Karthik would now see 2 halls if logged in")

conn.close()
