import sqlite3
import os
import numpy as np
from utils import verify_user_face

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def test_face_verification():
    print("Testing face verification...")
    
    # Check if database exists
    if not os.path.exists(DATABASE):
        print("Database does not exist")
        return
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Get user data
    cursor.execute('SELECT username, face_encoding_path FROM users')
    users = cursor.fetchall()
    
    if not users:
        print("No users found in database")
        conn.close()
        return
    
    print(f"Found {len(users)} user(s) in database")
    
    for user in users:
        username, face_encoding_path = user
        print(f"\nTesting user: {username}")
        print(f"Face encoding path: {face_encoding_path}")
        
        # Check if face encoding file exists
        if not os.path.exists(face_encoding_path):
            print(f"Face encoding file does not exist: {face_encoding_path}")
            continue
            
        print(f"Face encoding file exists: {face_encoding_path}")
        
        # Try to load the encoding
        try:
            stored_encoding = np.load(face_encoding_path)
            print(f"Successfully loaded face encoding. Shape: {stored_encoding.shape}")
        except Exception as e:
            print(f"Error loading face encoding: {e}")
            continue
            
        # Test the verification function with empty frames (this will fail, but we want to see the error)
        try:
            result = verify_user_face(username, face_encoding_path, [])
            print(f"Face verification result with empty frames: {result}")
        except Exception as e:
            print(f"Error during face verification: {e}")
    
    conn.close()

if __name__ == "__main__":
    test_face_verification()
