import cv2
import numpy as np
from face_engine import get_best_face_embedding
import os

def simple_aligned_test():
    print("=== Simple Aligned Face Test ===")
    
    # Test with one of the debug images
    image_path = "debug_login_hello_0.jpg"
    
    if os.path.exists(image_path):
        print(f"Loading {image_path}...")
        # Load image
        frame = cv2.imread(image_path)
        if frame is not None:
            print(f"Image loaded successfully, shape: {frame.shape}")
            
            # Try to extract embedding
            try:
                embedding, det_score = get_best_face_embedding(frame)
                if embedding is not None and det_score is not None:
                    print(f"✅ Embedding extracted successfully")
                    print(f"Detection score: {det_score:.4f}")
                    print(f"Embedding shape: {embedding.shape}")
                    print(f"First 5 values: {embedding[:5]}")
                else:
                    print("❌ No face detected")
            except Exception as e:
                print(f"❌ Error extracting embedding: {e}")
        else:
            print(f"❌ Could not load {image_path}")
    else:
        print(f"❌ {image_path} not found")

if __name__ == "__main__":
    simple_aligned_test()
