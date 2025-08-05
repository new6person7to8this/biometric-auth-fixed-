import sqlite3
import os

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def fix_user_face_encoding():
    print("Fixing user face encoding path...")
    
    # Check if database exists
    if not os.path.exists(DATABASE):
        print("Database does not exist")
        return
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Check if the user 'hello' exists
    cursor.execute('SELECT id, username, face_encoding_path FROM users WHERE username = ?', ('hello',))
    user = cursor.fetchone()
    
    if not user:
        print("User 'hello' not found in database")
        conn.close()
        return
    
    user_id, username, face_encoding_path = user
    print(f"Found user: {username}")
    print(f"Current face_encoding_path: {face_encoding_path}")
    
    # Check if the current face_encoding_path is a file path or a password hash
    if face_encoding_path and (face_encoding_path.startswith('scrypt:') or '$' in face_encoding_path):
        print("Current face_encoding_path appears to be a password hash. Fixing...")
        
        # The correct path should be encodings/hello.npy
        correct_path = os.path.join(ENCODINGS_DIR, f"{username}.npy")
        
        # Check if the file exists
        if os.path.exists(correct_path):
            print(f"Face encoding file exists: {correct_path}")
            
            # Update the database with the correct path
            cursor.execute('UPDATE users SET face_encoding_path = ? WHERE id = ?', (correct_path, user_id))
            conn.commit()
            print("Successfully updated face_encoding_path in database")
        else:
            print(f"Face encoding file does not exist: {correct_path}")
            print("You may need to re-register the user's face")
    else:
        print("face_encoding_path already appears to be correct")
    
    conn.close()

if __name__ == "__main__":
    fix_user_face_encoding()
