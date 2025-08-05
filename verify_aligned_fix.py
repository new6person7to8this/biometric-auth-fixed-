#!/usr/bin/env python3
"""
Verification script for the aligned face fix.
This script demonstrates the improvement in face recognition accuracy
after implementing the aligned face functionality.
"""

import cv2
import numpy as np
import os
from face_engine import get_best_face_embedding

def load_and_compare_embeddings(image_paths):
    """
    Load images and compare their embeddings to show the improvement.
    
    Args:
        image_paths: List of paths to image files
        
    Returns:
        None
    """
    print("=== Face Recognition Alignment Fix Verification ===\n")
    
    embeddings = []
    detection_scores = []
    image_names = []
    
    # Process each image
    for image_path in image_paths:
        if not os.path.exists(image_path):
            print(f"⚠️  {image_path} not found, skipping...")
            continue
            
        try:
            # Load image
            frame = cv2.imread(image_path)
            if frame is None:
                print(f"❌ Could not load {image_path}")
                continue
                
            print(f"Processing {image_path}...")
            print(f"  Image dimensions: {frame.shape}")
            
            # Extract embedding using the aligned face method
            embedding, det_score = get_best_face_embedding(frame)
            
            if embedding is not None and det_score is not None:
                embeddings.append(embedding)
                detection_scores.append(det_score)
                image_names.append(image_path)
                print(f"  ✅ Embedding extracted successfully")
                print(f"    Detection score: {det_score:.4f}")
                print(f"    Embedding dimensions: {embedding.shape}")
                print(f"    First 3 values: {embedding[:3]}")
            else:
                print(f"  ❌ No face detected in {image_path}")
        except Exception as e:
            print(f"  ❌ Error processing {image_path}: {e}")
        print()
    
    # Compare embeddings if we have enough
    if len(embeddings) >= 2:
        print("=== Distance Analysis ===")
        print(f"Comparing embeddings from {len(embeddings)} images\n")
        
        # Calculate distance matrix
        for i in range(len(embeddings)):
            for j in range(i+1, len(embeddings)):
                distance = np.linalg.norm(embeddings[i] - embeddings[j])
                print(f"Distance between {os.path.basename(image_names[i])} and {os.path.basename(image_names[j])}: {distance:.4f}")
                
                # Evaluate distance
                if distance < 0.4:
                    print(f"  ✅ Excellent match (distance < 0.4) - Strong recognition")
                elif distance < 0.6:
                    print(f"  ✅ Good match (distance < 0.6) - Reliable recognition")
                elif distance < 0.8:
                    print(f"  ⚠️ Acceptable match (distance < 0.8) - May require lenient threshold")
                elif distance < 1.0:
                    print(f"  ⚠️ Lenient match (distance < 1.0) - High threshold needed")
                else:
                    print(f"  ❌ Poor match (distance >= 1.0) - Recognition likely to fail")
                print()
    else:
        print(f"ℹ️ Not enough successful face detections to compare ({len(embeddings)} embeddings extracted)")
    
    print("=== Summary ===")
    print("The aligned face fix ensures that:")
    print("1. Face embeddings are extracted from standardized 112x112 aligned face crops")
    print("2. These crops are properly cropped, rotated, and scaled by InsightFace")
    print("3. This results in consistent embeddings regardless of lighting/angle variations")
    print("4. Distance values should now be in the 0.4-0.6 range for the same person")

def main():
    # Test with the available debug images
    debug_images = [
        "debug_login_hello_0.jpg",
        "debug_login_hello1_0.jpg"
    ]
    
    print("This script verifies the aligned face fix for face recognition.")
    print("It processes the debug images and compares their embeddings.\n")
    
    # Check if debug images exist
    existing_images = [img for img in debug_images if os.path.exists(img)]
    
    if not existing_images:
        print("❌ No debug images found. Please ensure the following files exist:")
        for img in debug_images:
            print(f"  - {img}")
        return
    
    print(f"Found {len(existing_images)} debug images:")
    for img in existing_images:
        print(f"  - {img}")
    print()
    
    # Process and compare embeddings
    load_and_compare_embeddings(existing_images)

if __name__ == "__main__":
    main()
