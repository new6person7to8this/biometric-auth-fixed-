import cv2
import numpy as np
import base64
import os
from face_engine import get_best_face_embedding

def load_image_as_base64(image_path):
    """Load an image and convert it to base64 format like from web"""
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
        return f"data:image/jpeg;base64,{encoded_string.decode('utf-8')}"

def test_threshold_adjustment():
    print("=== Testing Threshold Adjustment ===")
    
    # Load test images (using existing debug images)
    face_frames = []
    for i in range(3):
        image_path = f"debug_register_Hello_{i}.jpg"
        if os.path.exists(image_path):
            base64_image = load_image_as_base64(image_path)
            face_frames.append(base64_image)
            print(f"Loaded frame {i}: {image_path}")
        else:
            print(f"Warning: {image_path} not found")
    
    if not face_frames:
        print("No test images found!")
        return
    
    # Extract embeddings from all frames
    embeddings = []
    for idx, frame_data in enumerate(face_frames):
        try:
            # Decode base64 image data
            image_data = base64.b64decode(frame_data.split(',')[1])
            np_img = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
            
            # Get face embedding
            embedding, det_score = get_best_face_embedding(frame)
            if embedding is not None:
                embeddings.append(embedding)
                print(f"Frame {idx}: Embedding extracted (score: {det_score:.3f})")
            else:
                print(f"Frame {idx}: No embedding extracted")
                
        except Exception as e:
            print(f"Error processing frame {idx}: {e}")
    
    if len(embeddings) < 2:
        print("Not enough embeddings for comparison!")
        return
    
    # Compare embeddings from different frames
    print(f"\n--- Embedding Comparison ---")
    for i in range(min(2, len(embeddings))):
        for j in range(i+1, min(3, len(embeddings))):
            # Calculate distance between embeddings
            distance = np.linalg.norm(embeddings[i] - embeddings[j])
            print(f"Distance between frame {i} and frame {j}: {distance:.2f}")
            
            # Test with different thresholds
            print(f"  Threshold tests:")
            thresholds = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0, 5.0, 10.0, 15.0]
            for threshold in thresholds:
                result = "PASS" if distance < threshold else "FAIL"
                if threshold == 1.0:  # Current threshold
                    print(f"    {threshold}: {result} (current)")
                elif threshold == 15.0:  # Suggested higher threshold
                    print(f"    {threshold}: {result} (suggested)")
    
    # Calculate average embedding
    if embeddings:
        avg_embedding = np.mean(embeddings, axis=0)
        print(f"\nAverage embedding calculated from {len(embeddings)} frames")
        
        # Compare average with individual embeddings
        print(f"\n--- Average Embedding Comparison ---")
        for i, embedding in enumerate(embeddings):
            distance = np.linalg.norm(avg_embedding - embedding)
            print(f"Distance between average and frame {i}: {distance:.2f}")

if __name__ == "__main__":
    test_threshold_adjustment()
