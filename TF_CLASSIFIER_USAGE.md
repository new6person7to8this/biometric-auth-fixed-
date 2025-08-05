# TensorFlow Face Classifier Usage Guide

## Overview
The `tf_face_classifier.py` module provides a TensorFlow-based face classifier that works with InsightFace embeddings. This replaces the need for manual face comparison and uses a trained model for recognition.

## Quick Start

### 1. Basic Usage
```python
from tf_face_classifier import FaceClassifier

# Initialize classifier
classifier = FaceClassifier()

# Predict from embedding
embedding = get_face_embedding(face_image)  # Your existing method
predicted_user, confidence = classifier.predict(embedding)

if predicted_user:
    print(f"Recognized: {predicted_user} (confidence: {confidence:.2f})")
else:
    print("Unknown user")
```

### 2. Integration with Existing Login System

Replace your current face verification logic in the login route:

```python
# OLD WAY (manual comparison)
# similarity = compare_faces(known_embedding, current_embedding)
# if similarity > threshold:

# NEW WAY (TensorFlow classifier)
from tf_face_classifier import FaceClassifier

classifier = FaceClassifier()
predicted_user, confidence = classifier.predict(current_embedding)

if predicted_user == expected_username and confidence > 0.8:
    # Login successful
    pass
```

### 3. Required Files
- `face_classifier_tf.h5`: Your trained TensorFlow model
- `label_map.json`: JSON mapping of class indices to usernames

Example `label_map.json`:
```json
{
    "0": "admin",
    "1": "john_doe",
    "2": "jane_smith"
}
```

### 4. Testing the Integration

Run the integration test:
```bash
python integrate_tf_classifier.py
```

### 5. Configuration Options

```python
# Custom model and label map paths
classifier = FaceClassifier(
    model_path='custom_model.h5',
    label_map_path='custom_labels.json'
)

# Adjust confidence threshold
predicted_user, confidence = classifier.predict(embedding, threshold=0.85)
```

## Error Handling

The classifier includes robust error handling:
- Returns `None, 0.0` if model is not loaded
- Handles missing files gracefully
- Provides informative error messages

## Model Requirements

- Input shape: (512,) - InsightFace embedding
- Output shape: (n_classes,) - Probability for each user
- Model should be trained with softmax activation on final layer

## Next Steps

1. Place your `face_classifier_tf.h5` and `label_map.json` in the project root
2. Test with `integrate_tf_classifier.py`
3. Update your login routes to use the new classifier
4. Adjust confidence threshold based on your accuracy requirements
