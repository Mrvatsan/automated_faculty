"""
Create SINGLE allocation per faculty (1 duty each)
Excludes HODs from hall invigilation
"""
import sqlite3
from collections import defaultdict
import random

DB = 'database/exam_management.db'

# Use only ONE exam date for single allocation
EXAM_DATE = '2026-01-05'
SESSIONS = ['Morning', 'Evening']

conn = sqlite3.connect(DB)
c = conn.cursor()

# Get halls
c.execute('SELECT hall_id, hall_number FROM halls WHERE is_available = 1')
halls = c.fetchall()
print(f'Found {len(halls)} available halls')

# Get faculty EXCLUDING HODs
HOD_DESIGNATIONS = ('HOD', 'Head', 'Head of Department')
c.execute('''
    SELECT faculty_id, faculty_name, department 
    FROM faculty 
    WHERE designation NOT IN (?, ?, ?)
    ORDER BY department, faculty_name
''', HOD_DESIGNATIONS)
faculty_list = c.fetchall()
print(f'Found {len(faculty_list)} faculty members (HODs excluded)')

# Clear existing assignments
c.execute('DELETE FROM faculty_assignments')
conn.commit()
print('Cleared existing faculty assignments\n')

# Create slots for SINGLE date
slots = []
for session in SESSIONS:
    for hall_id, hall_number in halls:
        slots.append({
            'exam_date': EXAM_DATE,
            'session': session,
            'hall_id': hall_id,
            'hall_number': hall_number
        })

print(f'Total available slots: {len(slots)} ({len(halls)} halls × {len(SESSIONS)} sessions)')
print(f'Faculty to assign: {len(faculty_list)}\n')

# Shuffle for random distribution
random.shuffle(slots)
random.shuffle(faculty_list)

# Assign EXACTLY 1 duty per faculty
assignments = 0
for i, (faculty_id, faculty_name, department) in enumerate(faculty_list):
    if i >= len(slots):
        print(f'Warning: Not enough slots for all faculty')
        break
    
    slot = slots[i]
    
    # Check if faculty is available on this date
    c.execute(
        'SELECT is_available FROM faculty_availability WHERE faculty_id = ? AND exam_date = ?',
        (faculty_id, slot['exam_date'])
    )
    avail = c.fetchone()
    if not avail or avail[0] == 0:
        print(f'Skipping {faculty_name} - not available on {slot["exam_date"]}')
        continue
    
    # Insert assignment
    c.execute(
        'INSERT INTO faculty_assignments (hall_id, faculty_id, faculty_name, exam_date, session) VALUES (?, ?, ?, ?, ?)',
        (slot['hall_id'], faculty_id, faculty_name, slot['exam_date'], slot['session'])
    )
    
    assignments += 1

conn.commit()
print(f'\n✅ Created {assignments} single allocations')

# Verify
c.execute('''
    SELECT faculty_name, COUNT(*) as duty_count 
    FROM faculty_assignments 
    GROUP BY faculty_name 
    ORDER BY duty_count DESC
    LIMIT 10
''')
print('\nTop 10 Faculty by Duty Count:')
for row in c.fetchall():
    print(f'{row[0]:30s}: {row[1]} duty')

# Check HODs
c.execute('''
    SELECT f.faculty_name, f.designation, COUNT(fa.assignment_id) as duties
    FROM faculty f
    LEFT JOIN faculty_assignments fa ON f.faculty_id = fa.faculty_id
    WHERE f.designation IN ('HOD', 'Head', 'Head of Department')
    GROUP BY f.faculty_id
    LIMIT 5
''')
print('\nHOD Assignments (should be 0):')
for row in c.fetchall():
    print(f'{row[0]:30s} ({row[1]}): {row[2]} duties')

conn.close()
print('\n✅ Single allocation complete!')
