import sqlite3
import os

DATABASE = 'database.db'

def check_database():
    print("Checking database...")
    
    # Check if database exists
    if not os.path.exists(DATABASE):
        print("Database does not exist")
        return
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Check users table
    print("\nUsers table:")
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    for user in users:
        print(f"  {user}")
    
    # Check specific user 'hello'
    print("\nUser 'hello':")
    cursor.execute('SELECT * FROM users WHERE username = ?', ('hello',))
    user = cursor.fetchone()
    if user:
        print(f"  {user}")
    else:
        print("  User 'hello' not found")
    
    conn.close()

if __name__ == "__main__":
    check_database()
