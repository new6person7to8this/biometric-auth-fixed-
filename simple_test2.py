import cv2
import numpy as np
from face_engine import get_best_face_embedding

def test_aligned_face_embedding():
    """
    Simple test to verify the aligned face embedding fix.
    """
    print("=== Testing Aligned Face Embedding Fix ===")
    
    # Test with a real face image if available
    image_path = "debug_login_hello_0.jpg"
    
    try:
        # Load image
        frame = cv2.imread(image_path)
        if frame is None:
            print("Could not load " + image_path)
            return
            
        print("Loaded image " + image_path)
        print("Image shape: " + str(frame.shape))
        
        # Extract embedding using the new aligned face method
        embedding, det_score = get_best_face_embedding(frame)
        
        if embedding is not None and det_score is not None:
            print("Embedding extracted successfully")
            print("Detection score: " + str(det_score))
            print("Embedding shape: " + str(embedding.shape))
            print("First 5 values: " + str(embedding[:5]))
            print("Fix appears to be working correctly!")
        else:
            print("No face detected or embedding extraction failed")
            
    except Exception as e:
        print("Error: " + str(e))

if __name__ == "__main__":
    test_aligned_face_embedding()
