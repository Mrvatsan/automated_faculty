"""
Test suite for Faculty Logging Module
Tests the logging functionality for all faculty operations
"""

import unittest
import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from faculty.faculty_logger import (
    log_login, log_logout, log_dashboard_view, log_availability_view,
    log_allocation_view, log_substitute_view, log_allocation_status_view,
    log_error, log_allocation_change, log_substitution, log_availability_update,
    get_log_file_path, get_recent_logs, get_logs_by_faculty, get_logs_by_action
)


class TestFacultyLogger(unittest.TestCase):
    """Test cases for faculty logging system"""
    
    def setUp(self):
        """Setup test fixtures"""
        self.test_faculty_id = "F001"
        self.test_email = "test_faculty@college.edu"
        
    def test_log_file_creation(self):
        """Test that log file is created"""
        log_path = get_log_file_path()
        self.assertTrue(os.path.exists(os.path.dirname(log_path)))
        print(f"[OK] Log directory exists: {os.path.dirname(log_path)}")
    
    def test_login_logging(self):
        """Test login logging"""
        try:
            log_login(self.test_faculty_id, self.test_email)
            print(f"[OK] Login logged successfully for {self.test_faculty_id}")
        except Exception as e:
            self.fail(f"Login logging failed: {e}")
    
    def test_logout_logging(self):
        """Test logout logging"""
        try:
            log_logout(self.test_faculty_id)
            print(f"[OK] Logout logged successfully for {self.test_faculty_id}")
        except Exception as e:
            self.fail(f"Logout logging failed: {e}")
    
    def test_dashboard_view_logging(self):
        """Test dashboard view logging"""
        try:
            log_dashboard_view(self.test_faculty_id)
            print(f"[OK] Dashboard view logged successfully")
        except Exception as e:
            self.fail(f"Dashboard view logging failed: {e}")
    
    def test_availability_view_logging(self):
        """Test availability view logging"""
        try:
            log_availability_view(self.test_faculty_id)
            print(f"[OK] Availability view logged successfully")
        except Exception as e:
            self.fail(f"Availability view logging failed: {e}")
    
    def test_allocation_view_logging(self):
        """Test allocation view logging with count"""
        try:
            log_allocation_view(self.test_faculty_id, 5)
            print(f"[OK] Allocation view (count=5) logged successfully")
        except Exception as e:
            self.fail(f"Allocation view logging failed: {e}")
    
    def test_substitute_view_logging(self):
        """Test substitute view logging"""
        try:
            log_substitute_view(self.test_faculty_id, 2)
            print(f"[OK] Substitute view (count=2) logged successfully")
        except Exception as e:
            self.fail(f"Substitute view logging failed: {e}")
    
    def test_allocation_status_logging(self):
        """Test allocation status view logging"""
        try:
            stats = {'confirmed': 3, 'pending': 1, 'cancelled': 0}
            log_allocation_status_view(self.test_faculty_id, stats)
            print(f"[OK] Allocation status logged successfully")
        except Exception as e:
            self.fail(f"Allocation status logging failed: {e}")
    
    def test_error_logging(self):
        """Test error logging"""
        try:
            log_error(self.test_faculty_id, 'TEST_ACTION', 'Test error message')
            print(f"[OK] Error logged successfully")
        except Exception as e:
            self.fail(f"Error logging failed: {e}")
    
    def test_allocation_change_logging(self):
        """Test allocation change logging"""
        try:
            log_allocation_change(self.test_faculty_id, 123, 'Pending', 'Confirmed')
            print(f"[OK] Allocation change logged successfully")
        except Exception as e:
            self.fail(f"Allocation change logging failed: {e}")
    
    def test_substitution_logging(self):
        """Test substitution logging"""
        try:
            log_substitution(self.test_faculty_id, 'F002', '2025-10-10', 'A101')
            print(f"[OK] Substitution logged successfully")
        except Exception as e:
            self.fail(f"Substitution logging failed: {e}")
    
    def test_availability_update_logging(self):
        """Test availability update logging"""
        try:
            log_availability_update(self.test_faculty_id, '2025-10-10', 'Available')
            print(f"[OK] Availability update logged successfully")
        except Exception as e:
            self.fail(f"Availability update logging failed: {e}")
    
    def test_log_retrieval(self):
        """Test log retrieval functions"""
        try:
            # Test getting recent logs
            logs = get_recent_logs(10)
            print(f"[OK] Retrieved recent logs: {len(logs)} records")
            
            # Test getting logs by faculty
            faculty_logs = get_logs_by_faculty(self.test_faculty_id, 10)
            print(f"[OK] Retrieved faculty logs for {self.test_faculty_id}")
            
            # Test getting logs by action
            action_logs = get_logs_by_action('LOGIN', 10)
            print(f"[OK] Retrieved logs by action: {len(action_logs)} records")
        except Exception as e:
            self.fail(f"Log retrieval failed: {e}")


class TestLoggingIntegration(unittest.TestCase):
    """Integration tests for logging system"""
    
    def test_full_session_logging(self):
        """Test complete user session logging"""
        faculty_id = "F_TEST_INT"
        email = "integration@test.edu"
        
        try:
            # Simulate full session
            log_login(faculty_id, email)
            log_dashboard_view(faculty_id)
            log_availability_view(faculty_id)
            log_allocation_view(faculty_id, 3)
            log_allocation_status_view(faculty_id, {'confirmed': 2, 'pending': 1, 'cancelled': 0})
            log_logout(faculty_id)
            
            print(f"[OK] Full session logging completed successfully")
        except Exception as e:
            self.fail(f"Session logging failed: {e}")


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add tests
    suite.addTests(loader.loadTestsFromTestCase(TestFacultyLogger))
    suite.addTests(loader.loadTestsFromTestCase(TestLoggingIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("=" * 70)
    print("FACULTY LOGGING MODULE - TEST SUITE")
    print("=" * 70)
    success = run_tests()
    print("=" * 70)
    if success:
        print("[PASS] All tests passed successfully!")
    else:
        print("[FAIL] Some tests failed. Please check the output above.")
    print("=" * 70)
