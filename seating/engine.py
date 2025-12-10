from database.db_connect import get_db_connection
import csv
import math
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STUDENTS_CSV = os.path.join(BASE_DIR, 'data', 'students.csv')
FACULTY_CSV = os.path.join(BASE_DIR, 'data', 'faculty.csv')

HALL_CAPACITY = 30


def normalize_session(s):
    if not s:
        return None
    s_clean = s.strip().lower()
    # Map common human-friendly session names to DB allowed values
    if s_clean in ('morning', 'forenoon', 'fn'):
        return 'forenoon'
    if s_clean in ('afternoon', 'an', 'evening'):
        return 'afternoon'
    if s_clean in ('both', 'full', 'both sessions'):
        return 'both'
    # fallback: if it already matches allowed tokens
    if s_clean in ('forenoon', 'afternoon', 'both'):
        return s_clean
    return s_clean


def load_students():
    students = []
    with open(STUDENTS_CSV, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            students.append({
                'rollno': r.get('RollNo') or r.get('Roll-no') or r.get('Roll-No'),
                'name': r.get('Name'),
                'course_code': r.get('CourseCode') or r.get('Course_code'),
                'course_name': r.get('CourseName') or r.get('Course-name'),
                'exam_date': r.get('ExamDate') or r.get('Date-Session') or r.get('Date-Session'),
                'session': (r.get('Session') or r.get('Date-Session') or '').strip(),
                'dob': r.get('DateOfBirth') or r.get('Date-of-Birth') or r.get('DateOfBirth'),
                'dept': r.get('Dept') or r.get('Dept')
            })
    return students


def load_faculty():
    facs = []
    with open(FACULTY_CSV, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            facs.append({
                'faculty_id': r.get('Faculty_ID') or r.get('Faculty_ID'),
                'name': r.get('Faculty_Name'),
                'dept': r.get('Dept'),
                'designation': r.get('Designation'),
                'available': r.get('Availability','Yes').strip().lower() in ('yes','true','1')
            })
    return facs


def prepare_halls(total_students):
    halls_needed = math.ceil(total_students / HALL_CAPACITY)
    halls = []
    for i in range(1, halls_needed+1):
        hall_number = f'H{str(i).zfill(2)}'
        floor_number = ((i-1) % 5) + 1
        halls.append({'hall_number': hall_number, 'floor_number': floor_number, 'capacity': HALL_CAPACITY})
    return halls


def seed_students_and_halls_and_seating():
    """Main function: seeds students and halls into DB and creates seating and faculty assignments."""
    students = load_students()
    faculty = load_faculty()

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Insert students into `students` table and keep mapping roll->id
        roll_to_id = {}
        for s in students:
            cursor.execute(
                "INSERT INTO students (student_name, roll_number, department, semester, course_code) VALUES (?, ?, ?, ?, ?)",
                (s['name'], s['rollno'], s['dept'], 1, s['course_code'])
            )
            sid = cursor.lastrowid
            roll_to_id[s['rollno']] = sid

        # Create halls
        halls = prepare_halls(len(students))
        hall_ids = []
        for h in halls:
            cursor.execute(
                "INSERT INTO halls (hall_number, floor_number, capacity, is_available) VALUES (?, ?, ?, 1)",
                (h['hall_number'], h['floor_number'], h['capacity'])
            )
            hid = cursor.lastrowid
            hall_ids.append(hid)

        # Group students by dept queues
        dept_queues = {}
        for s in students:
            dept_queues.setdefault(s['dept'], []).append(s)

        dept_order = list(dept_queues.keys())
        if not dept_order:
            dept_order = ['UAM','UCS','UPH']

        # Fill halls with round-robin across dept_order
        seat_counter = 0
        hall_index = 0
        seating_records = []

        for hid in hall_ids:
            seats_filled = 0
            seat_no = 1
            while seats_filled < HALL_CAPACITY:
                allocated = False
                for dept in dept_order:
                    queue = dept_queues.get(dept, [])
                    if queue:
                        student = queue.pop(0)
                        sid = roll_to_id.get(student['rollno'])
                        cursor.execute(
                            "INSERT INTO student_hall_seating (student_id, hall_id, exam_id, seat_number, exam_date, session) VALUES (?, ?, ?, ?, ?, ?)",
                            (sid, hid, None, seat_no, student['exam_date'], normalize_session(student['session']))
                        )
                        seating_records.append({'hall_id': hid, 'seat_number': seat_no, 'student_roll': student['rollno'], 'student_name': student['name']})
                        seat_no += 1
                        seats_filled += 1
                        allocated = True
                        if seats_filled >= HALL_CAPACITY:
                            break
                if not allocated:
                    # no students left
                    break

        # Create faculty_assignments table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faculty_assignments (
                assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                hall_id INTEGER,
                faculty_id TEXT,
                faculty_name TEXT,
                exam_date TEXT,
                session TEXT
            )
        ''')

        # Assign faculties to halls: exclude HODs (they only get Squad Duty)
        # HOD designations to exclude
        HOD_DESIGNATIONS = ('HOD', 'Head', 'Head of Department')
        available_facs = [f for f in faculty if f['available'] and f['designation'] not in HOD_DESIGNATIONS]
        
        # Shuffle for fairness (no priority sorting)
        import random
        random.shuffle(available_facs)

        assignments = []
        fi = 0
        for hid in hall_ids:
            if fi >= len(available_facs):
                break
            fac = available_facs[fi]
            cursor.execute(
                "INSERT INTO faculty_assignments (hall_id, faculty_id, faculty_name, exam_date, session) VALUES (?, ?, ?, ?, ?)",
                (hid, fac['faculty_id'], fac['name'], students[0]['exam_date'] if students else None, normalize_session(students[0]['session']) if students else None)
            )
            assignments.append({'hall_id': hid, 'faculty_id': fac['faculty_id'], 'faculty_name': fac['name']})
            fi += 1

        conn.commit()

        return {
            'students_seeded': len(students),
            'halls_created': len(hall_ids),
            'seatings_created': len(seating_records),
            'assignments_created': len(assignments)
        }

    except Exception as e:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


if __name__ == '__main__':
    res = seed_students_and_halls_and_seating()
    print('Seeding result:', res)
