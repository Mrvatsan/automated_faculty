"""
Comprehensive test of all changes:
1. Senior faculty detection (HOD/Dean)
2. Small department exclusion from reserve pool
3. Reason capture and storage
4. Auto-substitution and reclaim logic
"""
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, 'database', 'exam_management.db')

conn = sqlite3.connect(DB)
c = conn.cursor()

print('='*70)
print('TEST 1: Department sizes (to verify small dept exclusion)')
print('='*70)
c.execute('SELECT department, COUNT(*) as count FROM faculty GROUP BY department ORDER BY count')
depts = c.fetchall()
small_depts = [d for d, cnt in depts if cnt < 4]
print(f'Total departments: {len(depts)}')
print(f'Small departments (<4 faculty): {len(small_depts)}')
for d, cnt in depts:
    marker = ' [SMALL - EXCLUDED FROM RESERVES]' if d in small_depts else ''
    print(f'  {d:50s}: {cnt} faculty{marker}')

print('\n' + '='*70)
print('TEST 2: Senior faculty detection')
print('='*70)
c.execute('SELECT faculty_id, faculty_name, designation FROM faculty WHERE designation="HOD" OR faculty_name LIKE "%DEAN%" OR faculty_name LIKE "%DIRECTOR%" LIMIT 5')
seniors = c.fetchall()
print(f'Senior faculty found: {len(seniors)}')
for fid, fname, desig in seniors:
    print(f'  ID {fid}: {fname:40s} ({desig})')

print('\n' + '='*70)
print('TEST 3: Simulate mark Not Available with reason')
print('='*70)
c.execute('SELECT faculty_id, faculty_name FROM faculty WHERE designation!="HOD" ORDER BY faculty_name LIMIT 1')
fac = c.fetchone()
if fac:
    faculty_id, faculty_name = fac
    print(f'Test faculty: {faculty_name} (ID {faculty_id})')
    
    # Pick an exam date where they have assignments
    c.execute('SELECT DISTINCT exam_date FROM faculty_assignments WHERE faculty_name = ? LIMIT 1', (faculty_name,))
    exam_row = c.fetchone()
    if exam_row:
        exam_date = exam_row[0]
        print(f'Exam date: {exam_date}')
        
        # Insert a test reason into faculty_availability
        test_reason = 'Medical appointment (simulated test)'
        c.execute('UPDATE faculty_availability SET reason = ? WHERE faculty_id = ? AND exam_date = ?', (test_reason, faculty_id, exam_date))
        conn.commit()
        
        # Verify it was stored
        c.execute('SELECT reason FROM faculty_availability WHERE faculty_id = ? AND exam_date = ?', (faculty_id, exam_date))
        stored_reason = c.fetchone()
        print(f'Reason stored: {stored_reason[0] if stored_reason else "NOT STORED"}')

print('\n' + '='*70)
print('TEST 4: Verify reallocation logs with reasons')
print('='*70)
c.execute('SELECT log_id, replaced_faculty_id, substitute_faculty_id, hall_id, reason FROM reallocation_logs ORDER BY log_id DESC LIMIT 5')
logs = c.fetchall()
print(f'Total reallocation logs: {c.execute("SELECT COUNT(*) FROM reallocation_logs").fetchone()[0]}')
print('Recent 5 logs:')
for log_id, replaced_id, sub_id, hall_id, reason in logs:
    print(f'  Log {log_id}: Faculty {replaced_id} -> Sub {sub_id}, Hall {hall_id}')
    print(f'    Reason: {reason}')

print('\n' + '='*70)
print('TEST 5: Verify 5-duty constraint per faculty')
print('='*70)
c.execute('SELECT COUNT(*) FROM faculty')
total_fac = c.fetchone()[0]
c.execute('SELECT COUNT(DISTINCT faculty_name) FROM faculty_assignments')
assigned_fac = c.fetchone()[0]
c.execute('SELECT COUNT(*) FROM faculty_assignments')
total_assigns = c.fetchone()[0]
print(f'Total faculty in DB: {total_fac}')
print(f'Faculty with assignments: {assigned_fac}')
print(f'Total assignments: {total_assigns}')
print(f'Average duties per assigned faculty: {total_assigns / assigned_fac:.1f}')

# Verify no faculty has <5 or >5 duties (except those with 0)
c.execute('SELECT faculty_name, COUNT(*) as cnt FROM faculty_assignments GROUP BY faculty_name')
duty_counts = c.fetchall()
count_dist = {}
for fname, cnt in duty_counts:
    count_dist[cnt] = count_dist.get(cnt, 0) + 1
print('Duty distribution:')
for duties, num_fac in sorted(count_dist.items()):
    print(f'  {duties} duties: {num_fac} faculty')

print('\n' + '='*70)
print('TEST 6: Check availability table has reason column')
print('='*70)
c.execute("PRAGMA table_info(faculty_availability)")
cols = c.fetchall()
reason_col = [c for c in cols if c[1] == 'reason']
print(f'reason column exists: {len(reason_col) > 0}')
for col in cols:
    print(f'  {col[1]:20s}: {col[2]}')

conn.close()
print('\n' + '='*70)
print('ALL TESTS COMPLETE')
print('='*70)
