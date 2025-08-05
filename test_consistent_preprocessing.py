import cv2
import numpy as np
import base64
from face_engine import get_best_face_embedding

def load_image_as_base64(image_path):
    """Load an image and convert it to base64 format like from web"""
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
        return f"data:image/jpeg;base64,{encoded_string.decode('utf-8')}"

def test_consistent_preprocessing():
    print("=== Testing Consistent Preprocessing ===")
    
    # Load the same image multiple times to test consistency
    image_path = "debug_register_Hello_0.jpg"
    base64_image = load_image_as_base64(image_path)
    
    print(f"Testing consistency with image: {image_path}")
    
    # Extract embeddings multiple times from the same image
    embeddings = []
    for i in range(5):
        try:
            # Decode base64 image data
            image_data = base64.b64decode(base64_image.split(',')[1])
            np_img = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
            
            # Get face embedding
            embedding, det_score = get_best_face_embedding(frame)
            if embedding is not None:
                embeddings.append(embedding)
                print(f"Run {i+1}: Embedding extracted (score: {det_score:.3f})")
            else:
                print(f"Run {i+1}: No embedding extracted")
                
        except Exception as e:
            print(f"Error in run {i+1}: {e}")
    
    if len(embeddings) < 2:
        print("Not enough embeddings for comparison!")
        return
    
    # Compare embeddings from the same image
    print(f"\n--- Consistency Check (Same Image) ---")
    distances = []
    for i in range(len(embeddings)):
        for j in range(i+1, len(embeddings)):
            # Calculate distance between embeddings
            distance = np.linalg.norm(embeddings[i] - embeddings[j])
            distances.append(distance)
            print(f"Distance between run {i+1} and run {j+1}: {distance:.2f}")
    
    if distances:
        avg_distance = np.mean(distances)
        max_distance = np.max(distances)
        min_distance = np.min(distances)
        print(f"\nAverage distance: {avg_distance:.2f}")
        print(f"Max distance: {max_distance:.2f}")
        print(f"Min distance: {min_distance:.2f}")
        
        # Test with different thresholds
        print(f"\nThreshold tests:")
        thresholds = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0, 5.0, 10.0, 15.0, 20.0]
        for threshold in thresholds:
            result = "PASS" if avg_distance < threshold else "FAIL"
            if threshold == 1.0:  # Current threshold
                print(f"  {threshold}: {result} (current)")
            elif threshold == 15.0:  # Suggested higher threshold
                print(f"  {threshold}: {result} (suggested)")
    
    # Check embedding values
    if embeddings:
        print(f"\n--- Embedding Value Analysis ---")
        first_embedding = embeddings[0]
        print(f"First embedding (first 10 values): {first_embedding[:10]}")
        print(f"Embedding shape: {first_embedding.shape}")
        print(f"Embedding min value: {np.min(first_embedding):.4f}")
        print(f"Embedding max value: {np.max(first_embedding):.4f}")
        print(f"Embedding mean value: {np.mean(first_embedding):.4f}")
        print(f"Embedding std value: {np.std(first_embedding):.4f}")

if __name__ == "__main__":
    test_consistent_preprocessing()
