import cv2
import numpy as np
from face_engine import get_best_face_embedding

# Create a simple test to check if the function works
def test_get_best_face_embedding():
    # Create a dummy image (100x100 pixels, 3 channels)
    dummy_image = np.zeros((100, 100, 3), dtype=np.uint8)
    
    # Test the function
    embedding, score = get_best_face_embedding(dummy_image)
    
    # Since we're using a dummy image, we expect no faces to be detected
    print(f"Embedding: {embedding}")
    print(f"Score: {score}")
    print("Test completed")

if __name__ == "__main__":
    test_get_best_face_embedding()
