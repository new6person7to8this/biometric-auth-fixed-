import cv2
import os
from face_engine import get_best_face_embedding

def test_debug():
    print("=== Debug Test ===")
    
    # Check current directory
    print(f"Current directory: {os.getcwd()}")
    
    # Check if debug images exist
    debug_images = ["debug_login_hello_0.jpg", "debug_login_hello1_0.jpg"]
    
    for img_path in debug_images:
        exists = os.path.exists(img_path)
        print(f"{img_path} exists: {exists}")
        
        if exists:
            # Try to load the image
            try:
                frame = cv2.imread(img_path)
                if frame is not None:
                    print(f"  Successfully loaded {img_path}, shape: {frame.shape}")
                    
                    # Try to get embedding
                    try:
                        embedding, det_score = get_best_face_embedding(frame)
                        if embedding is not None:
                            print(f"  ✅ Embedding extracted, shape: {embedding.shape}")
                            print(f"  Detection score: {det_score}")
                        else:
                            print(f"  ❌ No face detected in {img_path}")
                    except Exception as e:
                        print(f"  Error getting embedding: {e}")
                else:
                    print(f"  ❌ Failed to load {img_path}")
            except Exception as e:
                print(f"  Error loading {img_path}: {e}")
        else:
            print(f"  {img_path} not found")

if __name__ == "__main__":
    test_debug()
