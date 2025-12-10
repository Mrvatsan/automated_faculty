"""
Seed faculty_availability records for all 107 faculty across defined exam dates.
Each faculty will initially be marked as 'available' (is_available = 1).

This prepares the system for faculty to toggle their availability.
"""
import sqlite3
from datetime import datetime

DB = 'database/exam_management.db'

# Define exam dates for the current semester
EXAM_DATES = [
    '2025-12-15',  # Week 1
    '2025-12-22',  # Week 2
    '2025-12-29',  # Week 3
    '2026-01-05',  # Week 4
    '2026-01-12',  # Week 5
]

conn = sqlite3.connect(DB)
c = conn.cursor()

# Get all faculty
c.execute('SELECT faculty_id, faculty_name FROM faculty')
faculty_list = c.fetchall()

print(f'Found {len(faculty_list)} faculty members')

# Clear existing availability records to start fresh
c.execute('DELETE FROM faculty_availability')
conn.commit()
print('Cleared existing availability records')

# Seed availability for each faculty across all exam dates
inserted = 0
for fac_id, fac_name in faculty_list:
    for exam_date in EXAM_DATES:
        # Insert as available (is_available = 1)
        c.execute(
            'INSERT INTO faculty_availability (faculty_id, exam_date, is_available) VALUES (?, ?, ?)',
            (fac_id, exam_date, 1)
        )
        inserted += 1

conn.commit()
print(f'Inserted {inserted} availability records ({len(faculty_list)} faculty × {len(EXAM_DATES)} dates)')

# Verify
c.execute('SELECT COUNT(*) FROM faculty_availability')
total = c.fetchone()[0]
print(f'Faculty availability table now has {total} records')

# Show sample
print('\nSample availability records:')
c.execute('SELECT fa.availability_id, f.faculty_name, fa.exam_date, fa.is_available FROM faculty_availability fa JOIN faculty f ON fa.faculty_id = f.faculty_id LIMIT 10')
for row in c.fetchall():
    print(f'  ID {row[0]}: {row[1]} on {row[2]} - Available: {row[3]}')

conn.close()
print('✅ Availability seeding complete')
