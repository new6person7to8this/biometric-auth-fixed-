import cv2
import numpy as np
from face_engine import get_best_face_embedding

def test_aligned_face_embedding():
    """
    Test the modified get_best_face_embedding function that uses aligned faces.
    """
    print("=== Testing Aligned Face Embedding ===")
    
    # Create a simple test image (this won't have a real face, but we can test the function)
    test_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    # Try to get embedding
    embedding, det_score = get_best_face_embedding(test_frame)
    
    if embedding is not None and det_score is not None:
        print(f"✅ Embedding extracted successfully")
        print(f"Embedding shape: {embedding.shape}")
        print(f"Detection score: {det_score}")
        print(f"First 5 values of embedding: {embedding[:5]}")
    else:
        print("ℹ️ No face detected in test frame (expected for random image)")
        print("To properly test, you need to provide actual face images")
    
    # Test with a real face image if available
    # Try to load one of the debug images
    debug_image_paths = [
        "debug_login_hello_0.jpg",
        "debug_login_hello1_0.jpg"
    ]
    
    for image_path in debug_image_paths:
        try:
            # Load image
            frame = cv2.imread(image_path)
            if frame is not None:
                print(f"\n=== Testing with {image_path} ===")
                embedding, det_score = get_best_face_embedding(frame)
                
                if embedding is not None and det_score is not None:
                    print(f"✅ Embedding extracted successfully from {image_path}")
                    print(f"Embedding shape: {embedding.shape}")
                    print(f"Detection score: {det_score}")
                    print(f"First 5 values of embedding: {embedding[:5]}")
                else:
                    print(f"ℹ️ No face detected in {image_path}")
            else:
                print(f"ℹ️ Could not load {image_path}")
        except Exception as e:
            print(f"Error loading {image_path}: {e}")

if __name__ == "__main__":
    test_aligned_face_embedding()
