"""
Simulate marking a faculty as Not Available for one exam date and perform auto-substitution
This mirrors the logic in faculty_routes.mark_availability but runs standalone for testing.
"""
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, 'database', 'exam_management.db')

conn = sqlite3.connect(DB)
c = conn.cursor()

# Pick a faculty who has assignments
c.execute("SELECT faculty_id, faculty_name FROM faculty ORDER BY faculty_name LIMIT 1")
fac = c.fetchone()
if not fac:
    print('No faculty found')
    exit(1)
faculty_id, faculty_name = fac
print('Testing with faculty:', faculty_id, faculty_name)

# Find an exam_date where this faculty has assignments
c.execute('SELECT DISTINCT exam_date FROM faculty_assignments WHERE faculty_name = ? LIMIT 1', (faculty_name,))
row = c.fetchone()
if not row:
    print('No assignments found for this faculty; nothing to substitute')
    conn.close()
    exit(0)
exam_date = row[0]
print('Exam date chosen:', exam_date)

# Mark availability = 0 for that faculty/date
c.execute('UPDATE faculty_availability SET is_available = 0 WHERE faculty_id = ? AND exam_date = ?', (faculty_id, exam_date))
conn.commit()
print('Marked not available in faculty_availability')

# Get current assignments for that faculty/date
c.execute('SELECT assignment_id, hall_id, session FROM faculty_assignments WHERE faculty_name = ? AND exam_date = ?', (faculty_name, exam_date))
assigns = c.fetchall()
print('Current assignments count:', len(assigns))

new_subs = []
for assignment_id, hall_id, session in assigns:
    # find alternative
    c.execute('''
        SELECT f.faculty_id, f.faculty_name
        FROM faculty f
        WHERE f.faculty_id != ?
        AND EXISTS (
            SELECT 1 FROM faculty_availability fa
            WHERE fa.faculty_id = f.faculty_id AND fa.exam_date = ? AND fa.is_available = 1
        )
        AND NOT EXISTS (
            SELECT 1 FROM faculty_assignments fa2 WHERE fa2.faculty_name = f.faculty_name AND fa2.exam_date = ?
        )
        LIMIT 1
    ''', (faculty_id, exam_date, exam_date))
    alt = c.fetchone()
    if not alt:
        print('No alternative found for hall', hall_id)
        continue
    alt_id, alt_name = alt
    # insert log
    c.execute('INSERT INTO reallocation_logs (replaced_faculty_id, substitute_faculty_id, hall_id, reason, timestamp) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)', (faculty_id, alt_id, hall_id, f'Simulated Not Available on {exam_date}'))
    # update assignment
    c.execute('UPDATE faculty_assignments SET faculty_id = ?, faculty_name = ? WHERE assignment_id = ?', (alt_id, alt_name, assignment_id))
    conn.commit()
    c.execute('SELECT hall_number FROM halls WHERE hall_id = ?', (hall_id,))
    hr = c.fetchone()
    hall_number = hr[0] if hr else str(hall_id)
    new_subs.append({'hall_id': hall_id, 'hall_number': hall_number, 'exam_date': exam_date, 'session': session, 'substitute_faculty_name': alt_name})
    print('Assigned alternative', alt_name, 'to hall', hall_number)

print('\nSubstitutions performed:', len(new_subs))
for s in new_subs:
    print('-', s['substitute_faculty_name'], '->', s['hall_number'], s['exam_date'], s['session'])

# Show reallocation_logs recent
print('\nRecent reallocation_logs:')
c.execute('SELECT log_id, replaced_faculty_id, substitute_faculty_id, hall_id, reason, timestamp FROM reallocation_logs ORDER BY timestamp DESC LIMIT 5')
for r in c.fetchall():
    print(r)

conn.close()
print('\nSimulation complete')
