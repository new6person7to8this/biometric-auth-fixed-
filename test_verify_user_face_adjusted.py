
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
