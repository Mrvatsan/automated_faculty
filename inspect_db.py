import sqlite3

conn = sqlite3.connect('database/exam_management.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [t[0] for t in cursor.fetchall()]

print('=== DATABASE TABLES ===')
print('Tables:', ', '.join(tables))

# Get columns for each table
for table in tables:
    cursor.execute(f'PRAGMA table_info({table})')
    cols = cursor.fetchall()
    print(f'\n{table}:')
    for col in cols:
        print(f'  - {col[1]} ({col[2]})')

conn.close()
