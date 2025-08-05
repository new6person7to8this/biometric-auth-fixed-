import sqlite3
import numpy as np
import os
from face_engine import get_best_face_embedding
import cv2
import base64

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def debug_face_mismatch():
    print("=== Debugging Face Recognition Mismatch ===")
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Get user data for 'hello'
    cursor.execute('SELECT username, face_encoding_path FROM users WHERE username = ?', ('hello',))
    user_data = cursor.fetchone()
    
    if not user_data:
        print("User 'hello' not found in database")
        conn.close()
        return
    
    username, face_encoding_path = user_data
    print(f"Found user: {username}")
    print(f"Face encoding path: {face_encoding_path}")
    
    # 1. Check if stored embedding is loaded correctly
    if not os.path.exists(face_encoding_path):
        print(f"Stored encoding file does not exist: {face_encoding_path}")
        conn.close()
        return
    
    try:
        stored_embedding = np.load(face_encoding_path)
        print(f"Stored embedding length: {len(stored_embedding)}")
        print(f"Stored embedding first 5 values: {stored_embedding[:5]}")
    except Exception as e:
        print(f"Error loading stored embedding: {e}")
        conn.close()
        return
    
    # 2. Simulate a login attempt with a dummy frame to see distance calculation
    # Create a dummy frame (this will fail face detection, but we want to see the process)
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Get face embedding using InsightFace
    input_embedding, det_score = get_best_face_embedding(dummy_frame)
    
    if input_embedding is not None and det_score is not None:
        print(f"Input embedding first 5 values: {input_embedding[:5]}")
        print(f"Detection score: {det_score}")
        
        # Calculate distance between embeddings
        distance = np.linalg.norm(stored_embedding - input_embedding)
        print(f"Distance: {distance}")
        
        # Check if distance is within threshold
        if distance < 0.5:
            print("✅ Face would be recognized (if real face was detected)")
        elif distance < 0.7:
            print("⚠️ Face would be borderline (if real face was detected)")
        else:
            print("❌ Face would not be recognized (if real face was detected)")
    else:
        print("No face detected in dummy frame (expected)")
        print("To properly test, you need to provide actual face frames from login")
    
    # 3. Check database consistency
    print("\n=== Database Consistency Check ===")
    cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('hello',))
    user_count = cursor.fetchone()[0]
    print(f"Number of users with username 'hello': {user_count}")
    
    # Check if the face_encoding_path in DB matches the actual file
    if os.path.exists(face_encoding_path):
        print("✅ Face encoding file exists at the path stored in database")
    else:
        print("❌ Face encoding file does not exist at the path stored in database")
    
    conn.close()
    
