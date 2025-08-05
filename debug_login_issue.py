import sqlite3
import os
import numpy as np

DATABASE = 'database.db'

def debug_login_issue():
    print("Debugging login issue...")
    
    # Check if database exists
    if not os.path.exists(DATABASE):
        print("Database does not exist")
        return
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Check tables
    print("\nChecking database tables:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    for table in tables:
        print(f"  - {table[0]}")
    
    # Check users table
    print("\nChecking users table:")
    try:
        cursor.execute('SELECT * FROM users')
        users = cursor.fetchall()
        print(f"Found {len(users)} user(s):")
        for user in users:
            print(f"  ID: {user[0]}, Username: {user[1]}, Face encoding path: {user[3]}")
            
            # Check if face encoding file exists
            if user[3]:  # face_encoding_path
                file_exists = os.path.exists(user[3])
                print(f"    Face encoding file exists: {file_exists}")
                if file_exists:
                    try:
                        # Try to load the encoding
                        encoding = np.load(user[3])
                        print(f"    Face encoding shape: {encoding.shape}")
                    except Exception as e:
                        print(f"    Error loading encoding: {e}")
    except Exception as e:
        print(f"Error accessing users table: {e}")
    
    # Check login attempts
    print("\nChecking recent login attempts:")
    try:
        cursor.execute('SELECT * FROM login_attempts ORDER BY timestamp DESC LIMIT 5')
        attempts = cursor.fetchall()
        for attempt in attempts:
            print(f"  {attempt}")
    except Exception as e:
        print(f"Error accessing login attempts: {e}")
    
    conn.close()

if __name__ == "__main__":
    debug_login_issue()
