from flask import Blueprint, render_template, session, redirect, flash, request, jsonify
from database.db_connect import get_db_connection
from functools import wraps
from faculty.faculty_logger import (
    log_dashboard_view, log_availability_view, log_allocation_view,
    log_substitute_view, log_allocation_status_view, log_error
)

faculty_bp = Blueprint("faculty", __name__, url_prefix="/faculty")


# ✅ Faculty Login Protection
def faculty_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'faculty':
            flash("You must be logged in as a faculty member.", "warning")
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function


# ✅ FACULTY DASHBOARD
@faculty_bp.route("/dashboard")
@faculty_required
def dashboard():
    allocations = []
    stats = {'confirmed': 0, 'pending': 0, 'total': 0}
    conn = None
    cursor = None
    faculty_id = session.get('faculty_id')
    faculty_name = session.get('faculty_name', 'Faculty')
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Determine if this faculty is senior (HOD or Dean/Director)
        cursor.execute("SELECT designation, faculty_name FROM faculty WHERE faculty_id = ?", (faculty_id,))
        fac_info = cursor.fetchone()
        is_senior = False
        if fac_info:
            designation_val, fname = fac_info
            if designation_val and designation_val.upper() == 'HOD':
                is_senior = True
            # also treat names/titles containing DEAN or DIRECTOR as senior
            if fname and any(x in fname.upper() for x in ('DEAN', 'DIRECTOR')):
                is_senior = True

        # Get ONLY this faculty's allocations from faculty_assignments table
        cursor.execute("""
            SELECT 
                fa.assignment_id,
                fa.hall_id,
                h.hall_number,
                h.floor_number,
                h.capacity,
                fa.exam_date,
                fa.session,
                fa.faculty_name
            FROM faculty_assignments fa
            JOIN halls h ON fa.hall_id = h.hall_id
            WHERE fa.faculty_name = ?
            ORDER BY fa.exam_date DESC, fa.session
        """, (faculty_name,))

        rows = cursor.fetchall()
        stats['total'] = len(rows)
        stats['confirmed'] = len(rows)  # All seeded allocations are confirmed

        # If senior, do not show detailed allocations; instead show squad duty status
        if is_senior:
            allocations = []
            squad_on_duty = True if len(rows) > 0 else False
            # Log and render a simplified dashboard
            log_dashboard_view(faculty_id)
            return render_template("faculty_dashboard.html", 
                                 allocations=allocations,
                                 stats={'total': 1 if squad_on_duty else 0, 'confirmed': 1 if squad_on_duty else 0, 'pending': 0},
                                 faculty_name=faculty_name,
                                 is_senior=True,
                                 squad_on_duty=squad_on_duty)

        # ✅ Convert tuples → dicts and fetch student details per hall
        for row in rows:
            assignment_id, hall_id, hall_number, floor_number, capacity, exam_date, exam_session, assigned_faculty = row
            
            # Get student distribution by department in this hall
            cursor.execute("""
                SELECT 
                    s.department,
                    COUNT(*) as student_count
                FROM student_hall_seating shs
                JOIN students s ON shs.student_id = s.student_id
                WHERE shs.hall_id = ?
                GROUP BY s.department
            """, (hall_id,))
            
            dept_distribution = {}
            dept_rows = cursor.fetchall()
            for dept_row in dept_rows:
                dept, count = dept_row
                dept_distribution[dept] = count
            
            allocation_detail = {
                "assignment_id": assignment_id,
                "hall_id": hall_id,
                "hall_number": hall_number,
                "floor_number": floor_number,
                "capacity": capacity,
                "exam_date": exam_date,
                "session": exam_session,
                "faculty_assigned": assigned_faculty,
                "dept_distribution": dept_distribution
            }
            allocations.append(allocation_detail)
        
        # ✅ Log dashboard access
        log_dashboard_view(faculty_id)

    except Exception as err:
        flash(f"Database error: {err}", "danger")
        log_error(faculty_id, 'DASHBOARD_VIEW', str(err))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template("faculty_dashboard.html", 
                         allocations=allocations,
                         stats=stats,
                         faculty_name=faculty_name)


# ✅ FACULTY AVAILABILITY VIEW
@faculty_bp.route("/availability")
@faculty_required
def availability():
    availabilities = []
    conn = None
    cursor = None
    faculty_id = session.get('faculty_id')
    faculty_name = session.get('faculty_name')
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get ONLY dates where this faculty has allocations
        cursor.execute("""
            SELECT DISTINCT fa_assign.exam_date
            FROM faculty_assignments fa_assign
            WHERE fa_assign.faculty_name = ?
            ORDER BY fa_assign.exam_date DESC
        """, (faculty_name,))
        
        allocated_dates = [row[0] for row in cursor.fetchall()]
        
        # Get availability for ONLY those allocated dates
        if allocated_dates:
            placeholders = ','.join(['?' for _ in allocated_dates])
            cursor.execute(f"""
                SELECT availability_id, exam_date, is_available
                FROM faculty_availability
                WHERE faculty_id = ? AND exam_date IN ({placeholders})
                ORDER BY exam_date DESC
            """, (faculty_id, *allocated_dates))

            rows = cursor.fetchall()

            for row in rows:
                is_available = row[2]
                availabilities.append({
                    "availability_id": row[0],
                    "exam_date": row[1],
                    "status": "Available" if is_available == 1 else "Not Available",
                    "is_available": is_available
                })
        
        # ✅ Log availability view
        log_availability_view(faculty_id)

    except Exception as err:
        flash(f"Database error: {err}", "danger")
        log_error(faculty_id, 'AVAILABILITY_VIEW', str(err))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template("faculty_availability.html", availabilities=availabilities)


# ✅ MARK AVAILABILITY ENDPOINT
@faculty_bp.route("/mark_availability", methods=["POST"])
@faculty_required
def mark_availability():
    faculty_id = session.get('faculty_id')
    faculty_name = session.get('faculty_name')
    data = request.get_json()
    availability_id = data.get('availability_id')
    is_available = data.get('is_available')
    
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get exam_date for this availability record
        cursor.execute("""
            SELECT exam_date FROM faculty_availability
            WHERE availability_id = ? AND faculty_id = ?
        """, (availability_id, faculty_id))
        availability_record = cursor.fetchone()
        
        if not availability_record:
            return jsonify({"success": False, "message": "Availability record not found"})
        
        exam_date = availability_record[0]
        
        # Update availability status (also store reason if provided)
        reason = data.get('reason') if data else None
        cursor.execute("""
            UPDATE faculty_availability
            SET is_available = ?, reason = ?
            WHERE availability_id = ? AND faculty_id = ?
        """, (is_available, reason, availability_id, faculty_id))
        
        conn.commit()
        
        # If marking as NOT available, find alternative faculty and auto-assign
        # We'll collect substitutions made during this request to return to frontend
        new_substitutions = []
        if is_available == 0:  # Marking as NOT available
            # Get all assignments this faculty has for this exam_date
            # ✅ USE faculty_id for better reliability than name
            cursor.execute("""
                SELECT assignment_id, hall_id, session FROM faculty_assignments
                WHERE (faculty_id = ? OR faculty_name = ?) AND exam_date = ?
            """, (faculty_id, faculty_name, exam_date))
            
            current_assignments = cursor.fetchall()
            print(f"DEBUG: Found {len(current_assignments)} assignments for ID {faculty_id} / {faculty_name} on {exam_date}")
            
            # Get current faculty's department
            cursor.execute("SELECT department FROM faculty WHERE faculty_id = ?", (faculty_id,))
            fac_row = cursor.fetchone()
            my_dept = fac_row[0] if fac_row else ""

            for assignment_id, hall_id, exam_session in current_assignments:
                # Substitution Priority:
                # ONLY Same Department (not HOD, available, not busy)
                # NO reserves, NO other departments
                
                # HOD designations to exclude
                HOD_DESIGNATIONS = ('HOD', 'Head', 'Head of Department')
                
                alternative = None
                
                # ONLY Strategy: Same Dept, Not HOD, Available, Not Busy
                query = """
                    SELECT f.faculty_id, f.faculty_name, f.department
                    FROM faculty f
                    WHERE f.faculty_id != ? AND f.department = ?
                    AND f.designation NOT IN ('HOD', 'Head', 'Head of Department')
                    AND EXISTS (SELECT 1 FROM faculty_availability WHERE faculty_id = f.faculty_id AND exam_date = ? AND is_available = 1)
                    AND NOT EXISTS (SELECT 1 FROM faculty_assignments WHERE faculty_name = f.faculty_name AND exam_date = ?)
                    LIMIT 1
                """
                
                cursor.execute(query, (faculty_id, my_dept, exam_date, exam_date))
                alternative = cursor.fetchone()
                
                if alternative:
                    print(f"DEBUG: Found same-dept substitute: {alternative}")
                else:
                    print(f"DEBUG: No same-dept substitute available for {faculty_name} in {my_dept}")
                
                if alternative:
                    alt_faculty_id, alt_faculty_name = alternative[0], alternative[1]
                    # Record the substitution in reallocation_logs
                    # Use provided reason for the reallocation log when available
                    log_reason = reason if reason else f"Marked Not Available on {exam_date}"
                    cursor.execute("""
                        INSERT INTO reallocation_logs (replaced_faculty_id, substitute_faculty_id, hall_id, reason, timestamp)
                        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                    """, (faculty_id, alt_faculty_id, hall_id, log_reason))
                    
                    # Update this assignment to the alternative faculty
                    cursor.execute("""
                        UPDATE faculty_assignments
                        SET faculty_id = ?, faculty_name = ?
                        WHERE assignment_id = ?
                    """, (alt_faculty_id, alt_faculty_name, assignment_id))
                    
                    conn.commit()
                    # Fetch hall_number for frontend display
                    cursor.execute('SELECT hall_number FROM halls WHERE hall_id = ?', (hall_id,))
                    hall_row = cursor.fetchone()
                    hall_number = hall_row[0] if hall_row else str(hall_id)
                    # Append to substitutions list to return to frontend
                    new_substitutions.append({
                        'hall_id': hall_id,
                        'hall_number': hall_number,
                        'exam_date': exam_date,
                        'session': session,
                        'substitute_faculty_name': alt_faculty_name
                    })
                    log_error(faculty_id, "AUTO_SUBSTITUTE", f"Hall {hall_id} assigned to {alt_faculty_name} (Exam: {exam_date})")
        
        # If marking as AVAILABLE, check if this faculty was substituted before
        elif is_available == 1:  # Marking as AVAILABLE
            # Find halls where THIS faculty was originally assigned (by hall_id)
            # but now has a substitute (different faculty_name) for the same exam_date
            cursor.execute("""
                SELECT DISTINCT fa.hall_id 
                FROM faculty_assignments fa
                WHERE fa.hall_id IN (
                    SELECT DISTINCT hall_id FROM faculty_assignments
                    WHERE faculty_name = ? AND exam_date = ?
                )
                AND fa.exam_date = ?
                ORDER BY fa.hall_id
            """, (faculty_name, exam_date, exam_date))
            
            halls = cursor.fetchall()
            for (hall_id,) in halls:
                # Check if there's a reallocation_log for this hall and faculty
                cursor.execute("""
                    SELECT log_id, substitute_faculty_id 
                    FROM reallocation_logs
                    WHERE replaced_faculty_id = ? AND hall_id = ?
                    ORDER BY timestamp DESC LIMIT 1
                """, (faculty_id, hall_id))
                
                log_row = cursor.fetchone()
                if log_row:
                    # Found a previous substitution - reclaim this hall
                    log_id, substitute_id = log_row
                    
                    # Update the assignment back to original faculty
                    cursor.execute("""
                        UPDATE faculty_assignments
                        SET faculty_id = ?, faculty_name = ?
                        WHERE hall_id = ? AND exam_date = ?
                    """, (faculty_id, faculty_name, hall_id, exam_date))
                    
                    # Mark the reallocation as resolved
                    cursor.execute("""
                        UPDATE reallocation_logs
                        SET reason = reason || ' [RECLAIMED]'
                        WHERE log_id = ?
                    """, (log_id,))
                    
                    conn.commit()
                    log_error(faculty_id, "AUTO_RECLAIM", f"Reclaimed Hall {hall_id} (was assigned to substitute)")
        
        # Log the action
        action_type = "MARKED_AVAILABLE" if is_available else "MARKED_NOT_AVAILABLE"
        log_error(faculty_id, action_type, f"Exam Date: {exam_date}")

        # Recompute stats for this faculty (so frontend can update counts)
        cursor.execute("""
            SELECT COUNT(*) FROM faculty_assignments
            WHERE faculty_name = ?
        """, (faculty_name,))
        total_assignments = cursor.fetchone()[0] or 0

        stats = {
            'confirmed': total_assignments,
            'pending': 0,
            'cancelled': 0,
            'total': total_assignments
        }

        # If any substitutions happened earlier in this request, we collected them
        # into the local `new_substitutions` list while processing assignments.
        # Fall back to empty list if not present.
        substitutions = locals().get('new_substitutions', []) or []

        return jsonify({"success": True, "message": "Availability updated successfully", "stats": stats, "substitutions": substitutions})
    
    except Exception as err:
        return jsonify({"success": False, "message": str(err)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ✅ FULL ALLOCATION VIEW
@faculty_bp.route("/allocation_view")
@faculty_required
def allocation_view():
    allocations = []
    conn = None
    cursor = None
    faculty_id = session.get('faculty_id')
    faculty_name = session.get('faculty_name', 'Faculty')
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get ONLY this faculty's assignments with hall and student details
        cursor.execute("""
            SELECT 
                fa.assignment_id,
                fa.hall_id,
                h.hall_number,
                h.floor_number,
                h.capacity,
                fa.exam_date,
                fa.session,
                fa.faculty_name,
                COUNT(DISTINCT shs.student_id) as total_students
            FROM faculty_assignments fa
            JOIN halls h ON fa.hall_id = h.hall_id
            LEFT JOIN student_hall_seating shs ON shs.hall_id = h.hall_id
            WHERE fa.faculty_name = ?
            GROUP BY fa.assignment_id, fa.hall_id, h.hall_number, h.floor_number, h.capacity, fa.exam_date, fa.session, fa.faculty_name
            ORDER BY fa.exam_date DESC, fa.session
        """, (faculty_name,))

        rows = cursor.fetchall()

        for row in rows:
            assignment_id, hall_id, hall_number, floor_number, capacity, exam_date, exam_session, faculty_assigned, total_students = row
            
            # Get department distribution
            cursor.execute("""
                SELECT 
                    s.department,
                    COUNT(*) as count
                FROM student_hall_seating shs
                JOIN students s ON shs.student_id = s.student_id
                WHERE shs.hall_id = ?
                GROUP BY s.department
            """, (hall_id,))
            
            dept_data = cursor.fetchall()
            dept_dist = {dept: count for dept, count in dept_data}
            
            allocations.append({
                "assignment_id": assignment_id,
                "hall_number": hall_number,
                "floor": floor_number,
                "capacity": capacity,
                "exam_date": exam_date,
                "session": exam_session,
                "faculty": faculty_assigned,
                "total_students": total_students or 0,
                "dept_distribution": dept_dist
            })
        
        # ✅ Log allocation view
        log_allocation_view(faculty_id, len(allocations))

    except Exception as err:
        flash(f"Database error: {err}", "danger")
        log_error(faculty_id, 'ALLOCATION_VIEW', str(err))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template("faculty_allocation_view.html", allocations=allocations)


# ✅ SUBSTITUTE HISTORY - Shows who replaced you when you marked unavailable
@faculty_bp.route("/substitute")
@faculty_required
def substitute_faculty():
    substitutions = []
    conn = None
    cursor = None
    faculty_id = session.get('faculty_id')
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get the current faculty's department
        cursor.execute("SELECT department FROM faculty WHERE faculty_id = ?", (faculty_id,))
        dept_row = cursor.fetchone()
        my_department = dept_row[0] if dept_row else None

        # Show substitutes ONLY when faculty marked themselves as UNAVAILABLE
        # Display who replaced them for their allocations
        # ONLY from SAME DEPARTMENT, EXCLUDE HODs and Deans
        cursor.execute("""
            SELECT 
                rl.log_id,
                h.hall_number,
                f.faculty_name,
                f.department,
                rl.reason,
                fa.exam_date,
                fa.session,
                rl.timestamp
            FROM reallocation_logs rl
            JOIN faculty f ON rl.substitute_faculty_id = f.faculty_id
            JOIN halls h ON rl.hall_id = h.hall_id
            JOIN faculty_assignments fa 
                ON rl.hall_id = fa.hall_id 
                AND fa.faculty_id = rl.substitute_faculty_id
                AND fa.exam_date IS NOT NULL
            JOIN faculty_availability fav
                ON fav.faculty_id = rl.replaced_faculty_id
                AND fav.exam_date = fa.exam_date
                AND fav.is_available = 0
            WHERE rl.replaced_faculty_id = ?
                AND f.department = ?
                AND f.designation NOT IN ('HOD', 'Head', 'Head of Department', 'Dean', 'DEAN', 'Director', 'DIRECTOR')
                AND rl.reason NOT LIKE '%[RECLAIMED]%'
            ORDER BY fa.exam_date DESC, rl.timestamp DESC
        """, (faculty_id, my_department))

        rows = cursor.fetchall()

        for row in rows:
            exam_date = row[5] if row[5] else "See Schedule"
            session_val = row[6] if row[6] else "-"

            substitutions.append({
                "id": row[0],
                "hall_number": row[1],
                "substitute_faculty_name": row[2],
                "department": row[3],
                "reason": row[4],
                "exam_date": exam_date,
                "session": session_val,
                "status": "Confirmed"
            })
        
        # ✅ Log substitute view
        log_substitute_view(faculty_id, len(substitutions))

    except Exception as err:
        flash(f"Database error: {err}", "danger")
        log_error(faculty_id, 'SUBSTITUTE_VIEW', str(err))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template("substitute_faculty.html", substitutions=substitutions)


# ✅ ALLOCATION STATUS COUNTS
@faculty_bp.route("/allocation_status")
@faculty_required
def allocation_status():
    stats = {'confirmed': 0, 'pending': 0, 'cancelled': 0, 'total': 0}
    hall_summary = []
    conn = None
    cursor = None
    faculty_id = session.get('faculty_id')
    faculty_name = session.get('faculty_name', 'Faculty')
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get THIS faculty's total allocations
        cursor.execute("""
            SELECT COUNT(*) FROM faculty_assignments
            WHERE faculty_name = ?
        """, (faculty_name,))
        
        result = cursor.fetchone()
        if result:
            stats['total'] = result[0] or 0
            stats['confirmed'] = stats['total']  # All seeded are confirmed
        
        # Get summary of THIS faculty's halls
        cursor.execute("""
            SELECT 
                h.hall_number,
                h.floor_number,
                COUNT(DISTINCT shs.student_id) as student_count,
                fa.faculty_name,
                fa.exam_date,
                fa.session
            FROM faculty_assignments fa
            JOIN halls h ON fa.hall_id = h.hall_id
            LEFT JOIN student_hall_seating shs ON shs.hall_id = h.hall_id
            WHERE fa.faculty_name = ?
            GROUP BY h.hall_id, h.hall_number, h.floor_number, fa.faculty_name, fa.exam_date, fa.session
            ORDER BY fa.exam_date, fa.session
        """, (faculty_name,))
        
        rows = cursor.fetchall()
        for row in rows:
            hall_num, floor, students, faculty, exam_date, exam_session = row
            hall_summary.append({
                "hall": hall_num,
                "floor": floor,
                "students": students or 0,
                "faculty": faculty,
                "exam_date": exam_date,
                "session": exam_session
            })
        
        # ✅ Log status view
        log_allocation_status_view(faculty_id, stats)

    except Exception as err:
        flash(f"Database error: {err}", "danger")
        log_error(faculty_id, 'STATUS_VIEW', str(err))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template("allocation_status.html", stats=stats, hall_summary=hall_summary)
