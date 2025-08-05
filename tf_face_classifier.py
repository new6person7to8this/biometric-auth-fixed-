"""
TensorFlow Face Classifier Module
This module provides a classifier that uses InsightFace embeddings with a trained TensorFlow model
for face recognition in the biometric authentication system.
"""

import numpy as np
import tensorflow as tf
import json
import os
from typing import Tuple, Optional

class FaceClassifier:
    """
    Face classifier using TensorFlow model and InsightFace embeddings
    """
    
    def __init__(self, model_path: str = 'face_classifier_tf.h5', label_map_path: str = 'label_map.json'):
        """
        Initialize the face classifier
        
        Args:
            model_path: Path to the TensorFlow model file
            label_map_path: Path to the label mapping JSON file
        """
        self.model_path = model_path
        self.label_map_path = label_map_path
        self.model = None
        self.label_map = {}
        self.inv_label_map = {}
        
        self._load_model()
        self._load_label_map()
    
    def _load_model(self):
        """Load the TensorFlow model"""
        try:
            if os.path.exists(self.model_path):
                self.model = tf.keras.models.load_model(self.model_path)
                print(f"Successfully loaded model from {self.model_path}")
            else:
                print(f"Warning: Model file {self.model_path} not found")
                self.model = None
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
    
    def _load_label_map(self):
        """Load the label mapping from JSON file"""
        try:
            if os.path.exists(self.label_map_path):
                with open(self.label_map_path, 'r') as f:
                    self.label_map = json.load(f)
                # Create inverse mapping for quick lookup
                self.inv_label_map = {v: k for k, v in self.label_map.items()}
                print(f"Successfully loaded label map from {self.label_map_path}")
            else:
                print(f"Warning: Label map file {self.label_map_path} not found")
                # Create a default label map if file doesn't exist
                self.label_map = {"0": "unknown"}
                self.inv_label_map = {0: "unknown"}
        except Exception as e:
            print(f"Error loading label map: {e}")
            self.label_map = {"0": "unknown"}
            self.inv_label_map = {0: "unknown"}
    
    def predict(self, embedding: np.ndarray, threshold: float = 0.8) -> Tuple[Optional[str], float]:
        """
        Predict identity from face embedding
        
        Args:
            embedding: Face embedding vector (512-dimensional)
            threshold: Confidence threshold for prediction
            
        Returns:
            Tuple of (predicted_label, confidence_score)
        """
        if self.model is None:
            return None, 0.0
        
        try:
            # Ensure embedding is the right shape
            if len(embedding.shape) == 1:
                embedding = np.expand_dims(embedding, axis=0)
            
            # Get model predictions
            predictions = self.model.predict(embedding, verbose=0)
            confidence = float(np.max(predictions))
            pred_class = int(np.argmax(predictions))
            
            # Check confidence threshold
            if confidence >= threshold:
                predicted_label = self.inv_label_map.get(pred_class, "unknown")
                return predicted_label, confidence
            else:
                return None, confidence
                
        except Exception as e:
            print(f"Error during prediction: {e}")
            return None, 0.0
    
    def predict_batch(self, embeddings: np.ndarray, threshold: float = 0.8) -> list:
        """
        Predict identities for multiple face embeddings
        
        Args:
            embeddings: Array of face embeddings
            threshold: Confidence threshold
            
        Returns:
            List of (predicted_label, confidence_score) tuples
        """
        if self.model is None:
            return [(None, 0.0) for _ in range(len(embeddings))]
        
        try:
            predictions = self.model.predict(embeddings, verbose=0)
            results = []
            
            for i, pred in enumerate(predictions):
                confidence = float(np.max(pred))
                pred_class = int(np.argmax(pred))
                
                if confidence >= threshold:
                    predicted_label = self.inv_label_map.get(pred_class, "unknown")
                    results.append((predicted_label, confidence))
                else:
                    results.append((None, confidence))
            
            return results
            
        except Exception as e:
            print(f"Error during batch prediction: {e}")
            return [(None, 0.0) for _ in range(len(embeddings))]
    
    def get_model_info(self) -> dict:
        """Get information about the loaded model"""
        if self.model is None:
            return {"loaded": False, "input_shape": None, "output_shape": None}
        
        return {
            "loaded": True,
            "input_shape": self.model.input_shape,
            "output_shape": self.model.output_shape,
            "num_classes": len(self.label_map),
            "label_map": self.label_map
        }

# Example usage and testing
if __name__ == "__main__":
    # Test the classifier
    classifier = FaceClassifier()
    
    # Print model info
    print("Model Info:", classifier.get_model_info())
    
    # Test with dummy embedding (512-dimensional)
    dummy_embedding = np.random.randn(512)
    predicted_label, confidence = classifier.predict(dummy_embedding)
    
    print(f"Predicted: {predicted_label}, Confidence: {confidence}")
