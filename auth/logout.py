from flask import Blueprint, redirect, url_for, session, flash
from faculty.faculty_logger import log_logout

logout_bp = Blueprint('logout', __name__)

@logout_bp.route('/logout')
def logout():
    faculty_id = session.get('faculty_id')
    if faculty_id:
        log_logout(faculty_id)
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for('auth.login'))
