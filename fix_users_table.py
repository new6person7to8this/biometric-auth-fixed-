import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
    print("✅ password_hash column added.")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("ℹ️ Column 'password_hash' already exists.")
    else:
        print("❌ Error:", e)

conn.commit()
conn.close()
