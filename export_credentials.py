import sqlite3
import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, 'database', 'exam_management.db')
OUT = os.path.join(BASE_DIR, 'faculty_credentials.csv')

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute("SELECT email, password FROM users WHERE role = 'faculty' ORDER BY email")
rows = cur.fetchall()

with open(OUT, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['email','password'])
    for email, pwd in rows:
        writer.writerow([email, pwd])

print(f'Exported {len(rows)} faculty credentials to {OUT}')
conn.close()
