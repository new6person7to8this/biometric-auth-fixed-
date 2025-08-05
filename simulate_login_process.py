import sqlite3
import numpy as np
import os
from face_engine import get_best_face_embedding
import cv2
import base64
from utils import verify_user_face

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def simulate_login_process():
    print("=== Simulating Login Process ===")
    
    # Connect to database
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Get user data for 'hello'
    cursor.execute('SELECT username, face_encoding_path FROM users WHERE username = ?', ('hello',))
    user_data = cursor.fetchone()
    
    if not user_data:
        print("[ERROR] User 'hello' not found in database")
        conn.close()
        return
    
    username, face_encoding_path = user_data
    print(f"[INFO] Found user: {username}")
    print(f"[INFO] Face encoding path: {face_encoding_path}")
    
    # 1. Check if stored embedding is loaded correctly
    print("\n=== Stored Embedding Check ===")
    if not os.path.exists(face_encoding_path):
        print(f"[ERROR] Stored encoding file does not exist: {face_encoding_path}")
        conn.close()
        return
    
    try:
        stored_embedding = np.load(face_encoding_path)
        print(f"[SUCCESS] Stored embedding length: {len(stored_embedding)}")
        
        # Check if length is correct (should be 512 for InsightFace)
        if len(stored_embedding) != 512:
            print(f"[WARNING] Stored embedding length is {len(stored_embedding)}, expected 512")
        else:
            print("[SUCCESS] Stored embedding length is correct (512)")
            
        print(f"Stored embedding first 5 values: {stored_embedding[:5]}")
    except Exception as e:
        print(f"[ERROR] Error loading stored embedding: {e}")
        conn.close()
        return
    
    # 2. Simulate the actual login process
    print("\n=== Simulating Login Process ===")
    
    # Create a dummy frame (this will fail face detection, but we want to see the process)
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Convert dummy frame to base64 like it would be in a real login
    _, buffer = cv2.imencode('.jpg', dummy_frame)
    dummy_frame_b64 = base64.b64encode(buffer).decode('utf-8')
    dummy_frame_b64 = f"data:image/jpeg;base64,{dummy_frame_b64}"
    
    # Test the verify_user_face function with our dummy frame
    print("[INFO] Testing verify_user_face with dummy frame...")
    try:
        # Test with dummy frame in a list (simulating face_frames)
        face_frames = [dummy_frame_b64]
        result = verify_user_face(username, face_encoding_path, face_frames)
        print(f"[RESULT] Face verification result: {result}")
    except Exception as e:
        print(f"[ERROR] Exception during face verification: {e}")
        import traceback
        traceback.print_exc()
    
    # 3. Test distance calculation manually
    print("\n=== Manual Distance Calculation ===")
    
    # Get face embedding using InsightFace
    input_embedding, det_score = get_best_face_embedding(dummy_frame)
    
    if input_embedding is not None and det_score is not None:
        print(f"[SUCCESS] Face detected in dummy frame")
        print(f"Input embedding first 5 values: {input_embedding[:5]}")
        print(f"Detection score: {det_score}")
        
        # Calculate distance between embeddings
        distance = np.linalg.norm(stored_embedding - input_embedding)
        print(f"Distance: {distance}")
        
        # Check if distance is within threshold
        if distance < 0.5:
            print("[SUCCESS] Face would be recognized (if real face was detected)")
        elif distance < 0.7:
            print("[WARNING] Face would be borderline (if real face was detected)")
        else:
            print("[ERROR] Face would not be recognized (if real face was detected)")
            
        # Test with different thresholds
        print("\n=== Threshold Testing ===")
        print(f"Distance < 0.4: {'PASS' if distance < 0.4 else 'FAIL'}")
        print(f"Distance < 0.5: {'PASS' if distance < 0.5 else 'FAIL'} (current threshold)")
        print(f"Distance < 0.6: {'PASS' if distance < 0.6 else 'FAIL'}")
        print(f"Distance < 0.7: {'PASS' if distance < 0.7 else 'FAIL'}")
        print(f"Distance < 0.8: {'PASS' if distance < 0.8 else 'FAIL'}")
    else:
        print("[INFO] No face detected in dummy frame (expected for a blank image)")
        print("[INFO] This is normal for a blank dummy frame, but in real login there should be a face")
    
    # 4. Check database consistency
    print("\n=== Database Consistency Check ===")
    cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('hello',))
    user_count = cursor.fetchone()[0]
    print(f"Number of users with username 'hello': {user_count}")
    
    # Check if the face_encoding_path in DB matches the actual file
    if os.path.exists(face_encoding_path):
        print("[SUCCESS] Face encoding file exists at the path stored in database")
    else:
        print("[ERROR] Face encoding file does not exist at the path stored in database")
    
    conn.close()
    
    # 5. Additional checks
    print("\n=== Additional Checks ===")
    print(f"Current working directory: {os.getcwd()}")
    print(f"ENCODINGS_DIR exists: {os.path.exists(ENCODINGS_DIR)}")
    
    if os.path.exists(ENCODINGS_DIR):
        encodings_files = os.listdir(ENCODINGS_DIR)
        print(f"Files in encodings directory: {encodings_files}")
    
    # Check if the specific file exists with correct path
    expected_path = os.path.join(ENCODINGS_DIR, 'hello.npy')
    print(f"Expected encoding file path: {expected_path}")
    print(f"Expected file exists: {os.path.exists(expected_path)}")

if __name__ == "__main__":
    simulate_login_process()
