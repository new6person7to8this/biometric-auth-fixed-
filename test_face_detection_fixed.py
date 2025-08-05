import cv2
import numpy as np
from face_engine import get_best_face_embedding, detect_faces

def test_face_detection(image_path):
    # Load image
    frame = cv2.imread(image_path)
    
    if frame is None:
        print(f"Could not load image: {image_path}")
        return
    
    print(f"Image shape: {frame.shape}")
    
    # Test face detection
    faces = detect_faces(frame)
    print(f"Number of faces detected: {len(faces)}")
    
    # Test face embedding extraction
    embedding, det_score = get_best_face_embedding(frame)
    
    if embedding is not None:
        print(f"Embedding extracted successfully!")
        print(f"Detection score: {det_score}")
        print(f"Embedding shape: {embedding.shape}")
        print(f"Embedding first 5 values: {embedding[:5]}")
    else:
        print("Failed to extract embedding")
        
        # Let's debug why
        if len(faces) > 0:
            print("Faces were detected but embedding extraction failed")
            for i, face in enumerate(faces):
                print(f"Face {i}:")
                print(f"  Detection score: {face.det_score}")
                print(f"  Bounding box: {face.bbox}")
                if hasattr(face, 'aligned') and face.aligned is not None:
                    print(f"  Aligned face shape: {face.aligned.shape}")
                else:
                    print("  No aligned face available")
        else:
            print("No faces detected in the image")

# Test with one of the debug images
test_face_detection("debug_register_Hello_0.jpg")
