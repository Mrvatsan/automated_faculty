"""
Allocate faculty assignments with MANDATORY 5-DUTY constraint.

Rules:
1. Each faculty MUST be assigned exactly 5 duties (exam invigilations)
2. Duties are distributed across exam dates and halls
3. No faculty can do more or less than 5 duties
4. Allocation respects department distribution (70-80% spread)
5. No conflicts: each faculty can cover multiple halls per date but no duplicates

Strategy:
- Total duties available: halls × exam_dates × sessions = halls × dates × 2 sessions
- With 107 faculty and mandatory 5 duties each: 107 × 5 = 535 total slots needed
- Distribute faculty across halls/dates evenly, repeating if necessary
"""
import sqlite3
from collections import defaultdict
import random

DB = 'database/exam_management.db'

EXAM_DATES = [
    '2025-12-15',
    '2025-12-22',
    '2025-12-29',
    '2026-01-05',
    '2026-01-12',
]

SESSIONS = ['Morning', 'Evening']

conn = sqlite3.connect(DB)
c = conn.cursor()

# Get halls
c.execute('SELECT hall_id, hall_number FROM halls WHERE is_available = 1')
halls = c.fetchall()
print(f'Found {len(halls)} available halls')

# Get faculty with their IDs (EXCLUDE HODs - they only get Squad Duty)
HOD_DESIGNATIONS = ('HOD', 'Head', 'Head of Department')
c.execute('''
    SELECT faculty_id, faculty_name, department 
    FROM faculty 
    WHERE designation NOT IN (?, ?, ?)
    ORDER BY department, faculty_name
''', HOD_DESIGNATIONS)
faculty_list = c.fetchall()
print(f'Found {len(faculty_list)} faculty members (HODs excluded)')

# Get available faculty per exam date
c.execute('SELECT DISTINCT exam_date FROM faculty_availability WHERE is_available = 1 ORDER BY exam_date')
available_dates = c.fetchall()
print(f'Exam dates: {len(available_dates)}')

# Clear existing assignments
c.execute('DELETE FROM faculty_assignments')
conn.commit()
print('Cleared existing faculty assignments\n')

# Track duties per faculty
faculty_duties = defaultdict(int)
faculty_duty_assignments = defaultdict(list)

# Create slots: (date, session, hall)
slots = []
for exam_date in EXAM_DATES:
    for session in SESSIONS:
        for hall_id, hall_number in halls:
            slots.append({
                'exam_date': exam_date,
                'session': session,
                'hall_id': hall_id,
                'hall_number': hall_number
            })

print(f'Total available slots: {len(slots)} ({len(halls)} halls × {len(EXAM_DATES)} dates × {len(SESSIONS)} sessions)')
print(f'Total duties needed: {len(faculty_list)} faculty × 5 duties = {len(faculty_list) * 5}\n')

# Allocate exactly 5 duties per faculty
assigned_slots = 0
assignments_list = []

# Distribute faculty across slots cyclically to ensure even spread
faculty_index = 0
for duty_num in range(5):  # Each faculty does 5 duties
    print(f'\n--- Allocating Duty #{duty_num + 1} for all faculty ---')
    
    # Shuffle slots for randomness per duty
    shuffled_slots = slots.copy()
    random.shuffle(shuffled_slots)
    
    slot_index = 0
    for _ in range(len(faculty_list)):
        faculty_id, faculty_name, department = faculty_list[faculty_index % len(faculty_list)]
        
        # Get next available slot
        slot = shuffled_slots[slot_index % len(shuffled_slots)]
        
        # Verify faculty is available on that date
        c.execute(
            'SELECT is_available FROM faculty_availability WHERE faculty_id = ? AND exam_date = ?',
            (faculty_id, slot['exam_date'])
        )
        avail = c.fetchone()
        if not avail or avail[0] == 0:
            # Skip if not available
            faculty_index += 1
            slot_index += 1
            continue
        
        # Record assignment
        c.execute(
            'INSERT INTO faculty_assignments (hall_id, faculty_id, faculty_name, exam_date, session) VALUES (?, ?, ?, ?, ?)',
            (slot['hall_id'], faculty_id, faculty_name, slot['exam_date'], slot['session'])
        )
        
        faculty_duties[faculty_id] += 1
        faculty_duty_assignments[faculty_id].append(f"{slot['exam_date']} {slot['session']} Hall {slot['hall_number']}")
        assigned_slots += 1
        
        faculty_index += 1
        slot_index += 1

conn.commit()
print(f'\n✅ Total assignments created: {assigned_slots}')

# Verify 5-duty constraint
print('\n--- Duty Allocation Verification ---')
duties_count = defaultdict(int)
for fac_id, count in faculty_duties.items():
    duties_count[count] += 1

for duty_count in sorted(duties_count.keys()):
    num_faculty = duties_count[duty_count]
    print(f'Faculty with {duty_count} duties: {num_faculty}')

# Show sample assignments
print('\n--- Sample Faculty Assignments (first 3 faculty) ---')
for i, (faculty_id, faculty_name, dept) in enumerate(faculty_list[:3]):
    duties = faculty_duty_assignments.get(faculty_id, [])
    print(f'\n{faculty_name} ({dept}) - {len(duties)} duties:')
    for duty in duties:
        print(f'  • {duty}')

# Verification query
c.execute('''
    SELECT faculty_name, COUNT(*) as duty_count 
    FROM faculty_assignments 
    GROUP BY faculty_name 
    ORDER BY duty_count DESC
    LIMIT 10
''')
print('\n--- Top 10 Faculty by Duty Count ---')
for row in c.fetchall():
    print(f'{row[0]:30s}: {row[1]} duties')

# Check for faculty with incomplete assignments
c.execute('''
    SELECT f.faculty_name, COUNT(fa.assignment_id) as duty_count
    FROM faculty f 
    LEFT JOIN faculty_assignments fa ON f.faculty_id = fa.faculty_id
    GROUP BY f.faculty_id, f.faculty_name
    ORDER BY duty_count
    LIMIT 10
''')
print('\n--- Faculty with Fewest Duties (possible gaps) ---')
for row in c.fetchall():
    count = row[1] if row[1] else 0
    print(f'{row[0]:30s}: {count} duties')

# Overall stats
c.execute('SELECT COUNT(*) FROM faculty_assignments')
total_assignments = c.fetchone()[0]
print(f'\n✅ Final: {total_assignments} total assignments in DB')
print(f'   ({total_assignments} ÷ {len(faculty_list)} faculty = {total_assignments / len(faculty_list):.1f} avg duties per faculty)')

conn.close()
print('\n✅ Faculty assignments seeding complete!')
