import sqlite3

# Test the database directly
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("Testing database schema...")

try:
    # This is the exact query that was failing
    cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', ('hello4',))
    result = cursor.fetchone()
    print("SUCCESS: Query executed without error!")
    print(f"Result: {result}")
except Exception as e:
    print(f"FAILED: {e}")

# Show schema
cursor.execute("PRAGMA table_info(users)")
columns = cursor.fetchall()
print("\nTable schema:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

conn.close()
