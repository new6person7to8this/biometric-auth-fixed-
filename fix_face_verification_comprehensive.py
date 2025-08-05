import sqlite3
import numpy as np
import os
from face_engine import get_best_face_embedding
import cv2
import base64
from utils import verify_user_face

DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'

def fix_face_verification_comprehensive():
    print("=== Comprehensive Face Verification Fix ===")
    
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
    
    # 2. Test the actual verify_user_face function with empty frames (to see error handling)
    print("\n=== Testing verify_user_face Function ===")
    try:
        # Test with empty frames list
        result = verify_user_face(username, face_encoding_path, [])
        print(f"[RESULT] Face verification with empty frames: {result}")
    except Exception as e:
        print(f"[ERROR] Exception during face verification with empty frames: {e}")
    
    # 3. Test distance calculation with actual face frames if we can simulate them
    print("\n=== Distance Calculation Test ===")
    
    # Create a dummy frame (this will fail face detection, but we want to see the process)
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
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
    
    # 6. Recommendations for fixing face verification
    print("\n=== Recommendations for Fixing Face Verification ===")
    print("1. Ensure good lighting when capturing face for login")
    print("2. Make sure face is centered and clearly visible")
    print("3. Sit close to the camera")
    print("4. Avoid extreme angles during login")
    print("5. Try adjusting the threshold in verify_user_face function")
    print("6. Consider using multiple frames for better accuracy")
    print("7. Check that the same person is used for registration and login")
    
    # 7. Suggest code modifications
    print("\n=== Suggested Code Modifications ===")
    print("In utils.py, in the verify_user_face function, consider these changes:")
    print("- Increase the threshold from 0.5 to 0.6 or 0.7 for testing")
    print("- Add more detailed logging to see what's happening during verification")
    print("- Consider using multiple frames and averaging the results")
    print("- Add better error handling for edge cases")
    
    # 8. Create a test function with adjusted parameters
    print("\n=== Creating Test Function with Adjusted Parameters ===")
    create_test_function()

def create_test_function():
    """Create a test function with adjusted parameters for better face recognition"""
    test_code = '''
def test_verify_user_face_adjusted(username, stored_encoding_path, face_frames=None):
    """
    Test function with adjusted parameters for better face recognition
    """
    print(f"Verifying face for {username} with adjusted parameters...")
    
    # Use the stored_encoding_path parameter instead of reconstructing the path
    if os.path.exists(stored_encoding_path):
        stored_encoding = np.load(stored_encoding_path)
    else:
        print(f"No stored encoding found at {stored_encoding_path}.")
        return False

    if not face_frames or len(face_frames) == 0:
        print("No face frames provided for verification.")
        return False

    # Process each frame for verification
    for frame_data in face_frames:
        try:
            # Decode base64 image data
            image_data = base64.b64decode(frame_data.split(',')[1])
            np_img = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
            
            # Get face embedding using InsightFace
            face_embedding, det_score = get_best_face_embedding(frame)
            
            if face_embedding is not None and det_score is not None:
                # Perform liveness check
                # Note: This is a conceptual placeholder for liveness detection.
                # In a real scenario, you'd need a sequence of frames and more robust logic.
                if det_score < 0.8:  # Lower threshold for detection score
                    print(f"Low detection score: {det_score}")
                    continue  # Continue to next frame
                
                # Calculate distance between embeddings
                distance = np.linalg.norm(stored_encoding - face_embedding)
                
                # Print debug information
                print(f"Input embedding: {face_embedding[:5]}")
                print(f"Stored embedding: {stored_encoding[:5]}")
                print(f"Distance: {distance}")
                
                # Check if distance is within threshold (lower distance = better match)
                # Adjusted threshold from 0.5 to 0.7 for testing
                if distance < 0.7:  # Adjusted threshold
                    print(f"Face recognized for {username}! Distance: {distance:.2f}")
                    return True
                else:
                    print(f"Face not matching for {username}. Distance: {distance:.2f}")
            else:
                print("No face detected in frame.")
        except Exception as e:
            print(f"Error processing frame for verification: {e}")
            continue  # Continue to next frame
    
    print(f"Face verification failed for {username}.")
    return False
'''
    
    print("Suggested test function code:")
    print(test_code)
    
    # Write the test function to a file
    with open("test_verify_user_face_adjusted.py", "w") as f:
        f.write(test_code)
    
    print("[SUCCESS] Test function written to test_verify_user_face_adjusted.py")

if __name__ == "__main__":
    fix_face_verification_comprehensive()
