import cv2
import numpy as np
from insightface.app import FaceAnalysis
from face_engine import get_best_face_embedding

# Load InsightFace model for the old method comparison
face_app_old = FaceAnalysis(name='buffalo_l')
face_app_old.prepare(ctx_id=0)

def get_embedding_old_method(frame):
    """
    Extract embedding using the old method (direct embedding from face).
    """
    faces = face_app_old.get(frame)
    
    if not faces:
        return None, None
    
    # Get the face with the highest detection score
    best_face = max(faces, key=lambda face: face.det_score)
    
    # Return the direct embedding (old method)
    return best_face.embedding, best_face.det_score

def compare_embedding_methods():
    """
    Compare the old and new embedding extraction methods.
    """
    print("=== Comparing Embedding Methods ===")
    
    # Test with real face images if available
    debug_image_paths = [
        "debug_login_hello_0.jpg",
        "debug_login_hello1_0.jpg"
    ]
    
    embeddings_old = []
    embeddings_new = []
    scores_old = []
    scores_new = []
    
    for image_path in debug_image_paths:
        try:
            # Load image
            frame = cv2.imread(image_path)
            if frame is not None:
                print(f"\n=== Testing with {image_path} ===")
                
                # Old method (direct embedding)
                emb_old, score_old = get_embedding_old_method(frame)
                if emb_old is not None and score_old is not None:
                    embeddings_old.append(emb_old)
                    scores_old.append(score_old)
                    print(f"Old method - Detection score: {score_old:.4f}")
                    print(f"Old method - Embedding shape: {emb_old.shape}")
                else:
                    print(f"Old method - No face detected in {image_path}")
                
                # New method (aligned face)
                emb_new, score_new = get_best_face_embedding(frame)
                if emb_new is not None and score_new is not None:
                    embeddings_new.append(emb_new)
                    scores_new.append(score_new)
                    print(f"New method - Detection score: {score_new:.4f}")
                    print(f"New method - Embedding shape: {emb_new.shape}")
                else:
                    print(f"New method - No face detected in {image_path}")
            else:
                print(f"Could not load {image_path}")
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
    
    # Compare embeddings if we have pairs
    if len(embeddings_old) >= 2 and len(embeddings_new) >= 2:
        print("\n=== Distance Comparison ===")
        
        # Calculate distance between first two embeddings using old method
        dist_old = np.linalg.norm(embeddings_old[0] - embeddings_old[1])
        print(f"Distance (old method): {dist_old:.4f}")
        
        # Calculate distance between first two embeddings using new method
        dist_new = np.linalg.norm(embeddings_new[0] - embeddings_new[1])
        print(f"Distance (new method): {dist_new:.4f}")
        
        print(f"Improvement: {dist_old - dist_new:.4f}")
        
        if dist_new < dist_old:
            print("✅ New method produces more similar embeddings for the same person")
        elif dist_new > dist_old:
            print("⚠️ New method produces less similar embeddings (unexpected)")
        else:
            print("ℹ️ No difference between methods")
    else:
        print("\nℹ️ Not enough face detections to compare distances")

if __name__ == "__main__":
    compare_embedding_methods()
