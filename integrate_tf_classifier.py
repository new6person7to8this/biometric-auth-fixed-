"""
Integration script for TensorFlow Face Classifier
This script demonstrates how to integrate the tf_face_classifier with the existing face recognition system
"""

import numpy as np
from tf_face_classifier import FaceClassifier
from face_engine import FaceEngine
import cv2

def test_classifier_integration():
    """Test the integration of TensorFlow classifier with face engine"""
    
    # Initialize components
    classifier = FaceClassifier()
    face_engine = FaceEngine()
    
    # Get model info
    model_info = classifier.get_model_info()
    print("Model Information:")
    print(f"  Loaded: {model_info['loaded']}")
    print(f"  Input Shape: {model_info['input_shape']}")
    print(f"  Output Shape: {model_info['output_shape']}")
    print(f"  Number of Classes: {model_info['num_classes']}")
    print(f"  Label Map: {model_info['label_map']}")
    
    # Test with a sample image (if available)
    # This is a placeholder - replace with actual image path
    test_image_path = None  # Add your test image path here
    
    if test_image_path and os.path.exists(test_image_path):
        # Load and process image
        image = cv2.imread(test_image_path)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Get face embedding using face engine
        faces = face_engine.detect_faces(rgb_image)
        
        if faces:
            # Get the first face
            face = faces[0]
            embedding = face_engine.get_embedding(face)
            
            # Classify the face
            predicted_user, confidence = classifier.predict(embedding)
            
            print(f"\nClassification Results:")
            print(f"  Predicted User: {predicted_user}")
            print(f"  Confidence: {confidence:.4f}")
            
            if predicted_user:
                print(f"✅ User recognized: {predicted_user}")
            else:
                print("❌ Unknown user or low confidence")
        else:
            print("No faces detected in the image")
    else:
        print("\nNo test image provided. Testing with dummy data...")
        
        # Test with dummy embedding
        dummy_embedding = np.random.randn(512)
        predicted_user, confidence = classifier.predict(dummy_embedding)
        
        print(f"Dummy Test Results:")
        print(f"  Predicted User: {predicted_user}")
        print(f"  Confidence: {confidence:.4f}")

def create_sample_label_map():
    """Create a sample label_map.json for testing"""
    import json
    
    sample_label_map = {
        "0": "admin",
        "1": "user1", 
        "2": "user2",
        "3": "user3"
    }
    
    with open('label_map.json', 'w') as f:
        json.dump(sample_label_map, f, indent=2)
    
    print("Sample label_map.json created")

if __name__ == "__main__":
    import os
    
    # Create sample label map if it doesn't exist
    if not os.path.exists('label_map.json'):
        create_sample_label_map()
    
    # Test the integration
    test_classifier_integration()
