import cv2
import numpy as np
from insightface.app import FaceAnalysis

# Load InsightFace model (CPU only)
face_app = FaceAnalysis(name='buffalo_l')
face_app.prepare(ctx_id=0)

def test_face_detection(image_path):
    # Load image
    frame = cv2.imread(image_path)
    
    if frame is None:
        print(f"Could not load image: {image_path}")
        return
    
    print(f"Image shape: {frame.shape}")
    
    # Convert BGR to RGB (OpenCV uses BGR by default)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Detect faces
    faces = face_app.get(rgb_frame)
    
    print(f"Number of faces detected: {len(faces)}")
    
    if len(faces) > 0:
        for i, face in enumerate(faces):
            print(f"Face {i}:")
            print(f"  Detection score: {face.det_score}")
            print(f"  Bounding box: {face.bbox}")
            if hasattr(face, 'aligned') and face.aligned is not None:
                print(f"  Aligned face shape: {face.aligned.shape}")
            else:
                print("  No aligned face available")
            
            # Get embedding
            embedding = face_app.models['recognition'].get_feat(face.aligned).flatten()
            print(f"  Embedding shape: {embedding.shape}")
            print(f"  Embedding first 5 values: {embedding[:5]}")
    else:
        print("No faces detected in the image")

# Test with one of the debug images
test_face_detection("debug_register_Hello_0.jpg")
