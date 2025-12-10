import sqlite3

conn = sqlite3.connect('database/exam_management.db')
cursor = conn.cursor()

print('=== FACULTY ASSIGNMENTS ===')
cursor.execute("SELECT * FROM faculty_assignments")
assignments = cursor.fetchall()
print(f"Count: {len(assignments)}")
for row in assignments:
    print(row)

print('\n=== FACULTY AVAILABILITY ===')
cursor.execute("SELECT * FROM faculty_availability")
availability = cursor.fetchall()
print(f"Count: {len(availability)}")
for row in availability:
    print(row)

print('\n=== STUDENT HALL SEATING ===')
cursor.execute("SELECT COUNT(*), hall_id FROM student_hall_seating GROUP BY hall_id")
seating = cursor.fetchall()
for row in seating:
    print(f"Hall {row[1]}: {row[0]} students")

conn.close()
