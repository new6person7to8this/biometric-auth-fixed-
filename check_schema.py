import sqlite3

try:
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    print("=== USERS TABLE SCHEMA ===")
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    
    print("Columns in users table:")
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    print("\n=== SAMPLE USER DATA ===")
    cursor.execute("SELECT * FROM users LIMIT 1")
    sample = cursor.fetchone()
    if sample:
        print("Sample user record:")
        for i, col in enumerate(columns):
            print(f"  {col[1]}: {sample[i]}")
    else:
        print("No users found in database")
    
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")
