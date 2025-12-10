import sqlite3
import os

# Use database path relative to this script to avoid cwd issues
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, 'database', 'exam_management.db')
conn = sqlite3.connect(DB)
cur = conn.cursor()

# Update faculty passwords
cur.execute("UPDATE users SET password = ? WHERE role = 'faculty'", ('faculty@12345',))
conn.commit()

# Show sample emails
cur.execute("SELECT email FROM users WHERE role = 'faculty' ORDER BY email LIMIT 30")
rows = cur.fetchall()
print(f'Updated passwords for faculty users. Showing up to 30 faculty emails (total {len(rows)} shown):')
for r in rows:
    print(r[0])

# Count total faculty users
cur.execute("SELECT COUNT(*) FROM users WHERE role = 'faculty'")
count = cur.fetchone()[0]
print(f'\nTotal faculty user accounts: {count}')

conn.close()
