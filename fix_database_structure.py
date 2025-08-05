import sqlite3
import os

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def fix_database_structure():
    print("Fixing database structure...")
    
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
    
    # Check if the user 'hello' exists
    cursor.execute('SELECT id, username, password_hash, face_encoding_path, face_embedding FROM users WHERE username = ?', ('hello',))
    user = cursor.fetchone()
    
    if not user:
        print("User 'hello' not found in database")
        conn.close()
        return
    
    user_id, username, password_hash, face_encoding_path, face_embedding = user
    print(f"\nFound user: {username}")
    print(f"  ID: {user_id}")
    print(f"  Password hash: {password_hash[:50]}...")
    print(f"  Face encoding path: {face_encoding_path}")
    print(f"  Face embedding: {face_embedding}")
    
    # Check if the face encoding path is correct
    if face_encoding_path and not face_encoding_path.startswith('scrypt:'):
        # Check if the file exists
        if os.path.exists(face_encoding_path):
            print(f"Face encoding file exists: {face_encoding_path}")
        else:
            print(f"Face encoding file does not exist: {face_encoding_path}")
            
            # Try to find the correct file
            correct_path = os.path.join(ENCODINGS_DIR, f"{username}.npy")
            if os.path.exists(correct_path):
                print(f"Found correct file: {correct_path}")
                # Update the database with the correct path
                cursor.execute('UPDATE users SET face_encoding_path = ? WHERE id = ?', (correct_path, user_id))
                conn.commit()
                print("Successfully updated face_encoding_path in database")
            else:
                print(f"Correct file not found: {correct_path}")
    else:
        print("Face encoding path appears to be a password hash or empty")
        
        # Try to find the correct file
        correct_path = os.path.join(ENCODINGS_DIR, f"{username}.npy")
        if os.path.exists(correct_path):
            print(f"Found correct file: {correct_path}")
            # Update the database with the correct path
            cursor.execute('UPDATE users SET face_encoding_path = ? WHERE id = ?', (correct_path, user_id))
            conn.commit()
            print("Successfully updated face_encoding_path in database")
        else:
            print(f"Correct file not found: {correct_path}")
    
    conn.close()

if __name__ == "__main__":
    fix_database_structure()
