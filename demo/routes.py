from flask import Blueprint, render_template, jsonify
from seating.engine import seed_students_and_halls_and_seating
from database.db_connect import get_db_connection

demo_bp = Blueprint('demo', __name__, url_prefix='/demo')

@demo_bp.route('/run')
def run_demo():
    try:
        res = seed_students_and_halls_and_seating()
        return jsonify({'ok': True, 'result': res})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500

@demo_bp.route('/seating')
def seating_view():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # fetch halls
        cursor.execute('SELECT hall_id, hall_number, floor_number, capacity FROM halls')
        halls = cursor.fetchall()
        hall_list = []
        for h in halls:
            hid = h[0]
            cursor.execute('''
                SELECT s.roll_number, s.student_name, sh.seat_number
                FROM student_hall_seating sh
                JOIN students s ON sh.student_id = s.student_id
                WHERE sh.hall_id = ?
                ORDER BY sh.seat_number
            ''', (hid,))
            students = cursor.fetchall()

            cursor.execute('SELECT faculty_name, faculty_id FROM faculty_assignments WHERE hall_id = ?', (hid,))
            fac = cursor.fetchone()
            hall_list.append({
                'hall_number': h[1],
                'floor': h[2],
                'capacity': h[3],
                'students': [{'roll': r[0], 'name': r[1], 'seat': r[2]} for r in students],
                'faculty': {'name': fac[0], 'id': fac[1]} if fac else None
            })

        return render_template('demo_seating.html', halls=hall_list)
    finally:
        cursor.close()
        conn.close()
