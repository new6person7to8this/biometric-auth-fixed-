import cv2
import numpy as np
import base64
import os
from utils import register_user_face, verify_user_face
from face_engine import get_best_face_embedding, detect_faces

def load_image_as_base64(image_path):
    """Load an image and convert it to base64 format like from web"""
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
        return f"data:image/jpeg;base64,{encoded_string.decode('utf-8')}"

def test_full_face_process():
    print("=== Testing Full Face Registration and Verification Process ===")
    
    # Test user
    username = "test_user"
    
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
    
    print(f"\n--- Face Registration for {username} ---")
    # Test registration
    encoding_path = register_user_face(username, face_frames)
    
    if encoding_path:
        print(f"[SUCCESS] Face registration successful!")
        print(f"Encoding saved to: {encoding_path}")
        
        # Check if encoding files were created
        encodings_dir = "encodings"
        user_encodings = []
        for filename in os.listdir(encodings_dir):
            if filename.startswith(username):
                user_encodings.append(filename)
                print(f"  - Created encoding file: {filename}")
        
        if user_encodings:
            print(f"[SUCCESS] Total {len(user_encodings)} encoding files created")
        else:
            print("[FAILED] No encoding files found!")
    else:
        print("[FAILED] Face registration failed!")
        return
    
    print(f"\n--- Face Verification for {username} ---")
    # Test verification
    result = verify_user_face(username, encoding_path, face_frames)
    
    if result:
        print("[SUCCESS] Face verification successful!")
    else:
        print("[FAILED] Face verification failed!")
        
        # Let's debug why
        print("\n--- Debugging Verification ---")
        # Load and test each frame individually
        for idx, frame_data in enumerate(face_frames):
            try:
                # Decode base64 image data
                image_data = base64.b64decode(frame_data.split(',')[1])
                np_img = np.frombuffer(image_data, dtype=np.uint8)
                frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
                
                print(f"Frame {idx}:")
                print(f"  Shape: {frame.shape}")
                
                # Test face detection
                faces = detect_faces(frame)
                print(f"  Faces detected: {len(faces)}")
                
                if faces:
                    for i, face in enumerate(faces):
                        print(f"    Face {i}: score={face.det_score:.3f}, bbox={face.bbox.astype(int)}")
                
                # Test embedding extraction
                embedding, det_score = get_best_face_embedding(frame)
                if embedding is not None:
                    print(f"  Embedding extracted: shape={embedding.shape}, score={det_score:.3f}")
                else:
                    print(f"  No embedding extracted")
                    
            except Exception as e:
                print(f"  Error processing frame {idx}: {e}")
    
    # Clean up test encodings
    print(f"\n--- Cleaning Up ---")
    encodings_dir = "encodings"
    for filename in os.listdir(encodings_dir):
        if filename.startswith(username):
            file_path = os.path.join(encodings_dir, filename)
            os.remove(file_path)
            print(f"Removed test file: {file_path}")

if __name__ == "__main__":
    test_full_face_process()
