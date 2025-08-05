import cv2
import numpy as np
from insightface.app import FaceAnalysis
import os

# Load InsightFace model
face_app = FaceAnalysis(name='buffalo_l')
face_app.prepare(ctx_id=0)

def save_aligned_faces(image_path, output_prefix="aligned"):
    """
    Detect faces in an image and save the aligned faces for debugging.
    """
    print(f"=== Processing {image_path} ===")
    
    # Load image
    frame = cv2.imread(image_path)
    if frame is None:
        print(f"❌ Could not load {image_path}")
        return
    
    print(f"Original image shape: {frame.shape}")
    
    # Detect faces
    faces = face_app.get(frame)
    
    if not faces:
        print("❌ No faces detected")
        return
    
    print(f"✅ Detected {len(faces)} face(s)")
    
    # Save aligned face for each detected face
    for i, face in enumerate(faces):
        print(f"\nFace {i}:")
        print(f"  Detection score: {face.det_score:.4f}")
        print(f"  Bounding box: {face.bbox}")
        
        # Check if aligned face exists
        if hasattr(face, 'aligned') and face.aligned is not None:
            aligned_face = face.aligned
            print(f"  Aligned face shape: {aligned_face.shape}")
            
            # Save the aligned face
            output_path = f"{output_prefix}_{os.path.basename(image_path)}_face_{i}.jpg"
            success = cv2.imwrite(output_path, aligned_face)
            
            if success:
                print(f"  ✅ Saved aligned face to {output_path}")
            else:
                print(f"  ❌ Failed to save aligned face to {output_path}")
        else:
            print(f"  ❌ No aligned face available for face {i}")

def compare_debug_images():
    """
    Compare debug images using the aligned face approach.
    """
    debug_image_paths = [
        "debug_login_hello_0.jpg",
        "debug_login_hello1_0.jpg"
    ]
    
    for image_path in debug_image_paths:
        if os.path.exists(image_path):
            save_aligned_faces(image_path, f"debug_aligned_{os.path.splitext(os.path.basename(image_path))[0]}")
        else:
            print(f"ℹ️ {image_path} not found")

if __name__ == "__main__":
    compare_debug_images()
