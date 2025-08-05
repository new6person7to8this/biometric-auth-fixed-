import sqlite3
import os
import numpy as np
from utils import verify_user_face

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def test_face_verification_direct():
    print("Testing face verification directly...")
    
    # Check if database exists
    if not os.path.exists(DATABASE):
        print("Database does not exist")
        return
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Check if the user 'hello' exists
    cursor.execute('SELECT username, face_encoding_path FROM users WHERE username = ?', ('hello',))
    user = cursor.fetchone()
    
    if not user:
        print("User 'hello' not found in database")
        conn.close()
        return
    
    username, face_encoding_path = user
    print(f"Found user: {username}")
    print(f"Face encoding path: {face_encoding_path}")
    
    # Check if the face encoding file exists
    if os.path.exists(face_encoding_path):
        print(f"Face encoding file exists: {face_encoding_path}")
        
        # Try to load the encoding
        try:
            stored_encoding = np.load(face_encoding_path)
            print(f"Successfully loaded face encoding. Shape: {stored_encoding.shape}")
        except Exception as e:
            print(f"Error loading face encoding: {e}")
            conn.close()
            return
    else:
        print(f"Face encoding file does not exist: {face_encoding_path}")
        conn.close()
        return
    
    # Test the verification function with empty frames (this will fail, but we want to see the error)
    try:
        result = verify_user_face(username, face_encoding_path, [])
        print(f"Face verification result with empty frames: {result}")
    except Exception as e:
        print(f"Error during face verification: {e}")
    
    conn.close()

if __name__ == "__main__":
    test_face_verification_direct()
