from insightface.app import FaceAnalysis
import cv2
import numpy as np

# Load InsightFace model (CPU only)
face_app = FaceAnalysis(name='buffalo_l')
face_app.prepare(ctx_id=0)

def detect_faces(frame):
    """
    Detect faces in a frame using InsightFace.
    
    Args:
        frame: OpenCV image (numpy array) in BGR format
        
    Returns:
        list: List of detected faces
    """
    # Convert BGR to RGB as InsightFace expects RGB input
    if len(frame.shape) == 3 and frame.shape[2] == 3:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    else:
        rgb_frame = frame
    
    faces = face_app.get(rgb_frame)
    return faces

def get_best_face_embedding(frame):
    """
    Extract the best face embedding from a frame using aligned face.
    
    Args:
        frame: OpenCV image (numpy array) in BGR format
        
    Returns:
        tuple: (embedding, detection_score) or (None, None) if no face detected
    """
    # Convert BGR to RGB as InsightFace expects RGB input
    if len(frame.shape) == 3 and frame.shape[2] == 3:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    else:
        rgb_frame = frame
    
    faces = face_app.get(rgb_frame)
    
    if not faces:
        return None, None
    
    # Get the face with the highest detection score
    best_face = max(faces, key=lambda face: face.det_score)
    
    # Try to use the aligned face first
    aligned_face = None
    if hasattr(best_face, 'aligned') and best_face.aligned is not None and best_face.aligned.size > 0:
        aligned_face = best_face.aligned
    else:
        # If aligned face is not available, create it manually
        # Extract face region from the original frame
        bbox = best_face.bbox.astype(int)
        x1, y1, x2, y2 = bbox[0], bbox[1], bbox[2], bbox[3]
        
        # Add some padding to the face region
        pad = 20
        x1 = max(0, x1 - pad)
        y1 = max(0, y1 - pad)
        x2 = min(frame.shape[1], x2 + pad)
        y2 = min(frame.shape[0], y2 + pad)
        
        # Extract face region
        face_region = frame[y1:y2, x1:x2]
        
        # Resize to 112x112 (standard size for face recognition)
        if face_region.size > 0:
            aligned_face = cv2.resize(face_region, (112, 112))
    
    # Check if we have a valid aligned face
    if aligned_face is None or aligned_face.size == 0:
        return None, None
    
    # Ensure the aligned face is in the correct format (RGB)
    if len(aligned_face.shape) == 3 and aligned_face.shape[2] == 3:
        aligned_face_rgb = cv2.cvtColor(aligned_face, cv2.COLOR_BGR2RGB)
    else:
        aligned_face_rgb = aligned_face
    
    # Get embedding from the recognition model using the aligned face
    try:
        embedding = face_app.models['recognition'].get_feat(aligned_face_rgb).flatten()
        return embedding, best_face.det_score
    except Exception as e:
        print(f"Error getting face embedding: {e}")
        return None, None
