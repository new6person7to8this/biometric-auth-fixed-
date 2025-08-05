import cv2
import numpy as np
from face_engine import get_best_face_embedding
import os

def test_aligned_functionality():
    """
    Test the aligned face functionality with actual debug images.
    """
    print("=== Testing Aligned Face Functionality ===")
    
    # Test with real face images
    debug_image_paths = [
        "debug_login_hello_0.jpg",
        "debug_login_hello1_0.jpg"
    ]
    
    embeddings = []
    detection_scores = []
    image_names = []
    
    for image_path in debug_image_paths:
        if not os.path.exists(image_path):
            print(f"ℹ️ {image_path} not found, skipping...")
            continue
            
        try:
            # Load image
            frame = cv2.imread(image_path)
            if frame is None:
                print(f"❌ Could not load {image_path}")
                continue
                
            print(f"\nProcessing {image_path}...")
            print(f"Image shape: {frame.shape}")
            
            # Extract embedding using the new aligned face method
            embedding, det_score = get_best_face_embedding(frame)
            
            if embedding is not None and det_score is not None:
                embeddings.append(embedding)
                detection_scores.append(det_score)
                image_names.append(image_path)
                print(f"✅ Embedding extracted successfully")
                print(f"   Detection score: {det_score:.4f}")
                print(f"   Embedding shape: {embedding.shape}")
                print(f"   First 5 values: {embedding[:5]}")
            else:
                print(f"❌ No face detected in {image_path}")
        except Exception as e:
            print(f"❌ Error processing {image_path}: {e}")
    
    # Compare embeddings if we have enough
    if len(embeddings) >= 2:
        print(f"\n=== Distance Analysis ===")
        print(f"Comparing embeddings from {len(embeddings)} images")
        
        # Calculate distance matrix
        for i in range(len(embeddings)):
            for j in range(i+1, len(embeddings)):
                distance = np.linalg.norm(embeddings[i] - embeddings[j])
                print(f"Distance between {image_names[i]} and {image_names[j]}: {distance:.4f}")
                
                # Evaluate distance
                if distance < 0.4:
                    print(f"✅ Excellent match (distance < 0.4)")
                elif distance < 0.6:
                    print(f"✅ Good match (distance < 0.6)")
                elif distance < 0.8:
                    print(f"⚠️ Acceptable match (distance < 0.8)")
                elif distance < 1.0:
                    print(f"⚠️ Lenient match (distance < 1.0)")
                else:
                    print(f"❌ Poor match (distance >= 1.0)")
    else:
        print(f"\nℹ️ Not enough successful face detections to compare ({len(embeddings)} embeddings extracted)")
    
    print(f"\n=== Summary ===")
    print(f"Modified get_best_face_embedding to use aligned faces")
    print(f"Aligned faces are cropped, rotated, scaled, and standardized to 112x112")
    print(f"This should provide more consistent embeddings across different lighting/angle conditions")

if __name__ == "__main__":
    test_aligned_functionality()
