"""
Fix for face verification issue in biometric authentication system.
The problem was that face frames were not being passed correctly from 
the frontend to the backend verification function.
"""

def fix_face_verification_issue():
    """
    This function outlines the fixes needed for the face verification issue.
    """
    
    fixes = {
        "app.py_fix": """
# In app.py, in the perform_face_scan function, when verifying user face:
# Change this line:
if user_data and verify_user_face(username, user_data[0]):

# To this:
if user_data and verify_user_face(username, user_data[0], face_frames):
        """,
        
        "app.py_admin_fix": """
# Also fix the admin face verification in the same function:
# Change this line:
if admin_data and verify_user_face(username, admin_data[0]):

# To this:
if admin_data and verify_user_face(username, admin_data[0], face_frames):
        """,
        
        "utils.py_improvement": """
# In utils.py, improve the verify_user_face function with better error handling:
def verify_user_face(username, stored_encoding_path, face_frames=None):
    print(f"Verifying face for {username}...")
    
    # Check if face frames were provided
    if not face_frames or len(face_frames) == 0:
        print("No face frames provided for verification.")
        return False

    # Use the stored_encoding_path parameter instead of reconstructing the path
    if os.path.exists(stored_encoding_path):
        stored_encoding = np.load(stored_encoding_path)
    else:
        print(f"No stored encoding found at {stored_encoding_path}.")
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
                if not detect_liveness(frame, face_embedding):
                    print("Liveness check failed during verification.")
                    continue  # Continue to next frame
                
                # Calculate distance between embeddings
                distance = np.linalg.norm(stored_encoding - face_embedding)
                
                # Check if distance is within threshold (lower distance = better match)
                if distance < 0.5:  # Adjust threshold as needed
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
        """,
        
        "scan_face.html_check": """
# In scan_face.html, ensure the JavaScript is correctly sending face frames:
# The current implementation looks correct, but make sure it's sending the data properly:
fetch('/perform-face-scan', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ face_frames: faceFrames })
})
        """
    }
    
    return fixes

if __name__ == "__main__":
    fixes = fix_face_verification_issue()
    print("Fixes for face verification issue:")
    for fix_name, fix_code in fixes.items():
        print(f"\\n{fix_name}:")
        print(fix_code)
