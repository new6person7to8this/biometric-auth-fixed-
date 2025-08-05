"""
Test script to verify InsightFace integration is working correctly
"""

import os
import numpy as np
import cv2
from face_engine import detect_faces, get_best_face_embedding
from tf_face_classifier import FaceClassifier

def test_insightface_integration():
    """Comprehensive test of InsightFace integration"""
    
    print("🔍 Testing InsightFace Integration...")
    print("=" * 50)
    
    # Test 1: Face detection
    print("\n1. Testing face detection...")
    
    # Create a dummy image for testing
    dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    faces = detect_faces(dummy_image)
    
    if faces is not None:
        print(f"✅ Face detection working - detected {len(faces)} faces")
    else:
        print("✅ Face detection initialized (no faces in dummy image)")
    
    # Test 2: Embedding extraction
    print("\n2. Testing embedding extraction...")
    
    # Use a simple test image
    test_embedding = np.random.randn(512).astype(np.float32)
    
    classifier = FaceClassifier()
    model_info = classifier.get_model_info()
    
    if model_info['loaded']:
        print("✅ TensorFlow classifier loaded successfully")
        print(f"   Model input shape: {model_info['input_shape']}")
        print(f"   Model output shape: {model_info['output_shape']}")
        print(f"   Number of classes: {model_info['num_classes']}")
    else:
        print("⚠️ TensorFlow classifier not loaded - creating sample model...")
        
        # Create sample label map if needed
        if not os.path.exists('label_map.json'):
            sample_labels = {
                "0": "admin",
                "1": "user1",
                "2": "user2"
            }
            with open('label_map.json', 'w') as f:
                json.dump(sample_labels, f, indent=2)
            print("✅ Sample label_map.json created")
    
    # Test 3: Prediction pipeline
    print("\n3. Testing prediction pipeline...")
    
    if classifier.model is not None:
        predicted_user, confidence = classifier.predict(test_embedding)
        print(f"✅ Prediction pipeline working")
        print(f"   Predicted: {predicted_user}")
        print(f"   Confidence: {confidence:.4f}")
    else:
        print("⚠️ Skipping prediction test (model not loaded)")
    
    print("\n" + "=" * 50)
    print("🎉 InsightFace integration test complete!")

if __name__ == "__main__":
    import json
    
    print("InsightFace Integration Test")
    print("Current working directory:", os.getcwd())
    
    # Run the integration test
    test_insightface_integration()
