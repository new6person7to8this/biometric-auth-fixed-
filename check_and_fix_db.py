import sqlite3
import os

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def check_and_fix_db():
    print("Checking and fixing database...")
    
    # Check if database exists
    if not os.path.exists(DATABASE):
        print("Database does not exist")
        return
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Check users table structure
    print("\nChecking users table structure:")
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    for column in columns:
        print(f"  {column}")
    
    # Check all users
    print("\nAll users:")
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    for user in users:
        print(f"  {user}")
    
    # Check if the user 'hello' exists
    cursor.execute('SELECT * FROM users WHERE username = ?', ('hello',))
    user = cursor.fetchone()
    
    if not user:
        print("User 'hello' not found in database")
        conn.close()
        return
    
    print(f"\nFound user: {user}")
    
    # Check if the face encoding file exists
    correct_path = os.path.join(ENCODINGS_DIR, "hello.npy")
    if os.path.exists(correct_path):
        print(f"Face encoding file exists: {correct_path}")
    else:
        print(f"Face encoding file does not exist: {correct_path}")
    
    conn.close()

if __name__ == "__main__":
    check_and_fix_db()
