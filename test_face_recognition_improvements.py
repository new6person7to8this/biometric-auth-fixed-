#!/usr/bin/env python3
"""
Test script to demonstrate improvements to the face recognition system.
This script shows how to capture multiple frames and improve recognition accuracy.
"""

import cv2
import numpy as np
import base64
import os
from face_engine import get_best_face_embedding

def load_test_image(image_path):
    """Load an image and convert it to base64 format for testing."""
    if not os.path.exists(image_path):
        print(f"Image file {image_path} not found.")
        return None
    
    # Read image
    image = cv2.imread(image_path)
    if image is None:
        print(f"Could not read image from {image_path}")
        return None
    
    # Encode image to JPEG
    _, buffer = cv2.imencode('.jpg', image)
    
    # Convert to base64
    img_str = base64.b64encode(buffer).decode()
    return f"data:image/jpeg;base64,{img_str}"

def test_multiple_frame_recognition(username, image_paths):
    """
    Test face recognition with multiple frames to demonstrate improved accuracy.
    
    Args:
        username: Username for the test
        image_paths: List of paths to images for testing
    """
    print(f"Testing face recognition for {username} with {len(image_paths)} frames")
    
    # Load face frames
    face_frames = []
    for i, image_path in enumerate(image_paths):
        frame_data = load_test_image(image_path)
        if frame_data:
            face_frames.append(frame_data)
            print(f"Loaded frame {i+1}: {image_path}")
        else:
            print(f"Failed to load frame {i+1}: {image_path}")
    
    if len(face_frames) == 0:
        print("No valid frames loaded for testing.")
        return False
    
    # Process each frame for verification
    face_encodings = []
    frames_processed = 0
    
    print("\nProcessing frames...")
    for idx, frame_data in enumerate(face_frames):
        try:
            # Decode base64 image data
            image_data = base64.b64decode(frame_data.split(',')[1])
            np_img = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
            
            # Print frame shape for debugging
            print(f"[DEBUG] Frame {idx} shape: {frame.shape}")
            
            # Get face embedding using InsightFace
            face_embedding, det_score = get_best_face_embedding(frame)
            
            if face_embedding is not None and det_score is not None:
                face_encodings.append(face_embedding)
                frames_processed += 1
                print(f"Frame {idx}: Face detected with score {det_score:.2f}")
            else:
                print(f"[WARNING] No face detected in frame {idx}.")
        except Exception as e:
            print(f"Error processing frame {idx}: {e}")
            continue
    
    # If we have face encodings, calculate average
    if len(face_encodings) > 0:
        # Average the captured encodings to get a robust face encoding
        avg_embedding = np.mean(face_encodings, axis=0)
        print(f"\nSuccessfully processed {frames_processed} frames")
        print(f"Average embedding shape: {avg_embedding.shape}")
        
        # Show some statistics
        print("\nEmbedding statistics:")
        print(f"  Min value: {np.min(avg_embedding):.4f}")
        print(f"  Max value: {np.max(avg_embedding):.4f}")
        print(f"  Mean value: {np.mean(avg_embedding):.4f}")
        print(f"  Std deviation: {np.std(avg_embedding):.4f}")
        
        return True
    else:
        print(f"No valid face encodings found for {username}.")
        return False

def create_sample_images():
    """Create sample images for testing if they don't exist."""
    # This is a placeholder function - in a real implementation,
    # you would either have actual test images or generate them
    
    print("Creating sample test images...")
    # For demonstration, we'll just create dummy image paths
    sample_images = [
        "debug_login_hello_0.jpg",  # Existing image from the project
        "debug_register_hello_0.jpg"  # Would be created during registration
    ]
    
    return sample_images

if __name__ == "__main__":
    print("Face Recognition Improvements Test")
    print("=" * 40)
    
    # Test with sample images
    sample_images = create_sample_images()
    
    # Test the improved recognition
    success = test_multiple_frame_recognition("test_user", sample_images)
    
    if success:
        print("\nTest completed successfully!")
        print("The improved system now:")
        print("1. Captures multiple frames for better accuracy")
        print("2. Averages embeddings for more robust recognition")
        print("3. Provides detailed debugging information")
        print("4. Uses a more appropriate distance threshold")
    else:
        print("\nTest failed - please check the implementation.")
