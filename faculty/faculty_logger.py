# faculty/faculty_logger.py
"""
Faculty Activity Logger Module
Logs all faculty-related activities to both database and file.
"""

import logging
import os
from datetime import datetime
from database.db_connect import get_db_connection

# ============================================
# Configure File & Console Logging
# ============================================

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

# Create logger instance
faculty_logger = logging.getLogger('faculty_operations')
faculty_logger.setLevel(logging.DEBUG)

# File handler (rotating logs)
log_file = os.path.join(LOG_DIR, 'faculty_operations.log')
file_handler = logging.FileHandler(log_file)
file_handler.setLevel(logging.DEBUG)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add handlers
faculty_logger.addHandler(file_handler)
faculty_logger.addHandler(console_handler)

# ============================================
# Database Logging Functions
# ============================================

def log_to_database(action, faculty_id, details=None, status='SUCCESS'):
    """
    Logs faculty activity to the database.
    
    Args:
        action (str): Type of action (LOGIN, LOGOUT, VIEW_ALLOCATION, etc.)
        faculty_id (str): Faculty ID from session
        details (dict): Additional details about the action
        status (str): SUCCESS or FAILURE
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Prepare details JSON
        details_str = str(details) if details else None
        
        # Insert log entry
        cursor.execute("""
            INSERT INTO faculty_activity_logs 
            (faculty_id, action, details, status, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (faculty_id, action, details_str, status, datetime.now().isoformat()))
        
        conn.commit()
        faculty_logger.debug(f"Database log created: {action} for faculty_id={faculty_id}")
        
    except Exception as e:
        faculty_logger.error(f"Database logging failed: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# ============================================
# File Logging Functions
# ============================================

def log_login(faculty_id, email):
    """Logs faculty login event."""
    message = f"FACULTY LOGIN: ID={faculty_id}, Email={email}"
    faculty_logger.info(message)
    log_to_database('LOGIN', faculty_id, {'email': email}, 'SUCCESS')

def log_logout(faculty_id):
    """Logs faculty logout event."""
    message = f"FACULTY LOGOUT: ID={faculty_id}"
    faculty_logger.info(message)
    log_to_database('LOGOUT', faculty_id, {}, 'SUCCESS')

def log_dashboard_view(faculty_id):
    """Logs dashboard access."""
    message = f"DASHBOARD VIEW: Faculty ID={faculty_id}"
    faculty_logger.info(message)
    log_to_database('VIEW_DASHBOARD', faculty_id, {}, 'SUCCESS')

def log_availability_view(faculty_id):
    """Logs availability page access."""
    message = f"AVAILABILITY VIEW: Faculty ID={faculty_id}"
    faculty_logger.info(message)
    log_to_database('VIEW_AVAILABILITY', faculty_id, {}, 'SUCCESS')

def log_allocation_view(faculty_id, count=0):
    """Logs allocation view with count."""
    message = f"ALLOCATION VIEW: Faculty ID={faculty_id}, Allocations={count}"
    faculty_logger.info(message)
    log_to_database('VIEW_ALLOCATIONS', faculty_id, {'count': count}, 'SUCCESS')

def log_substitute_view(faculty_id, count=0):
    """Logs substitute history view."""
    message = f"SUBSTITUTE VIEW: Faculty ID={faculty_id}, Substitutes={count}"
    faculty_logger.info(message)
    log_to_database('VIEW_SUBSTITUTES', faculty_id, {'count': count}, 'SUCCESS')

def log_allocation_status_view(faculty_id, stats=None):
    """Logs allocation status view with statistics."""
    message = f"STATUS VIEW: Faculty ID={faculty_id}, Stats={stats}"
    faculty_logger.info(message)
    log_to_database('VIEW_STATUS', faculty_id, stats, 'SUCCESS')

def log_error(faculty_id, action, error_message):
    """Logs errors during faculty operations."""
    message = f"ERROR in {action}: Faculty ID={faculty_id}, Error={error_message}"
    faculty_logger.error(message)
    log_to_database(action, faculty_id, {'error': error_message}, 'FAILURE')

def log_allocation_change(faculty_id, allocation_id, old_status, new_status):
    """Logs allocation status changes."""
    message = f"ALLOCATION CHANGE: Faculty ID={faculty_id}, AllocationID={allocation_id}, {old_status} -> {new_status}"
    faculty_logger.info(message)
    log_to_database('ALLOCATION_CHANGE', faculty_id, 
                   {'allocation_id': allocation_id, 'old_status': old_status, 'new_status': new_status}, 
                   'SUCCESS')

def log_substitution(faculty_id, original_faculty_id, exam_date, hall_no):
    """Logs faculty substitution events."""
    message = f"SUBSTITUTION: Original={original_faculty_id} replaced by Faculty ID={faculty_id}, Exam={exam_date}, Hall={hall_no}"
    faculty_logger.info(message)
    log_to_database('SUBSTITUTION', faculty_id, 
                   {'replaced_faculty': original_faculty_id, 'exam_date': exam_date, 'hall': hall_no}, 
                   'SUCCESS')

def log_availability_update(faculty_id, exam_date, availability_status):
    """Logs availability updates."""
    message = f"AVAILABILITY UPDATE: Faculty ID={faculty_id}, Date={exam_date}, Status={availability_status}"
    faculty_logger.info(message)
    log_to_database('AVAILABILITY_UPDATE', faculty_id, 
                   {'exam_date': exam_date, 'status': availability_status}, 
                   'SUCCESS')

# ============================================
# Batch Logging Helper
# ============================================

def log_bulk_action(faculty_ids, action, details=None):
    """Logs an action performed on multiple faculty members."""
    message = f"BULK ACTION: {action}, Faculty Count={len(faculty_ids)}, Details={details}"
    faculty_logger.info(message)
    for fid in faculty_ids:
        log_to_database(action, fid, details, 'SUCCESS')

# ============================================
# Export Summary Report
# ============================================

def get_log_file_path():
    """Returns the path to the faculty operations log file."""
    return log_file

def get_recent_logs(limit=50):
    """Retrieves recent logs from database."""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT faculty_id, action, status, timestamp
            FROM faculty_activity_logs
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        return cursor.fetchall()
    except Exception as e:
        faculty_logger.error(f"Failed to retrieve logs: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def get_logs_by_faculty(faculty_id, limit=100):
    """Retrieves logs for a specific faculty member."""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT action, status, details, timestamp
            FROM faculty_activity_logs
            WHERE faculty_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (faculty_id, limit))
        
        return cursor.fetchall()
    except Exception as e:
        faculty_logger.error(f"Failed to retrieve logs for faculty {faculty_id}: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def get_logs_by_action(action, limit=100):
    """Retrieves logs for a specific action type."""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT faculty_id, action, status, details, timestamp
            FROM faculty_activity_logs
            WHERE action = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (action, limit))
        
        return cursor.fetchall()
    except Exception as e:
        faculty_logger.error(f"Failed to retrieve logs for action {action}: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
