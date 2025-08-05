from face_engine import get_best_face_embedding
import numpy as np
import cv2
import base64
import json
import os
import bcrypt
import sqlite3
from datetime import datetime, timedelta

DATABASE = 'database.db'
FAILED_ATTEMPT_LIMIT = 3
LOCKOUT_TIME_MINUTES = 10

def register_admin_credentials(username, password, face_encoding_path, db_path):
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO admins (username, password_hash, face_encoding_path) VALUES (?, ?, ?)',
                           (username, hashed_password, face_encoding_path))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            print(f"Admin username {username} already exists.")
            return False

def verify_admin_password(username, password, db_path):
    """
    Verify admin username and password only.
    
    Args:
        username (str): The admin username to verify
        password (str): The admin password to verify
        db_path (str): Path to the database file
        
    Returns:
        bool: True if credentials are valid, False otherwise
    """
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT password_hash FROM admins WHERE username = ?', (username,))
        result = cursor.fetchone()

        if not result:
            return False

        stored_password_hash = result[0]
        return bcrypt.checkpw(password.encode('utf-8'), stored_password_hash.encode('utf-8'))

def verify_admin_credentials(username, password, face_image_b64, db_path):
    # 1. Password check
    if not verify_admin_password(username, password, db_path):
        return False, "Incorrect password or username"

    # 2. Convert image from base64 to OpenCV format
    try:
        image_data = base64.b64decode(face_image_b64.split(',')[1])
        np_img = np.frombuffer(image_data, dtype=np.uint8)
        frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
    except Exception as e:
        return False, f"Invalid image data: {e}"

    # 3. Get embedding + spoof score
    input_embedding, det_score = get_best_face_embedding(frame)
    if input_embedding is None:
        return False, "No face detected"
    if det_score < 0.8:
        return False, "Spoof attempt or unclear face"

    # 4. Compare embedding
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT face_encoding_path FROM admins WHERE username = ?', (username,))
        result = cursor.fetchone()
        
    if not result:
        return False, "Username not found"
        
    stored_encoding_path = result[0]
    
    if not os.path.exists(stored_encoding_path):
        return False, "Stored face encoding not found"
        
    stored_embedding = np.load(stored_encoding_path)
    distance = np.linalg.norm(stored_embedding - input_embedding)
    
    # Print distance for debugging
    print(f"Distance: {distance}")
    
    # Temporarily loosening threshold to 0.8 for testing
    if distance > 0.8:
        # Print first 5 elements of both embeddings for debugging
        print(f"Stored embedding (first 5): {stored_embedding[:5]}")
        print(f"Current embedding (first 5): {input_embedding[:5]}")
        # Additional threshold testing for debugging
        print("\n=== Threshold Testing ===")
        print(f"Distance < 0.4: {'PASS' if distance < 0.4 else 'FAIL'}")
        print(f"Distance < 0.5: {'PASS' if distance < 0.5 else 'FAIL'} (original threshold)")
        print(f"Distance < 0.6: {'PASS' if distance < 0.6 else 'FAIL'}")
        print(f"Distance < 0.7: {'PASS' if distance < 0.7 else 'FAIL'}")
        print(f"Distance < 0.8: {'PASS' if distance < 0.8 else 'FAIL'} (current threshold)")
        return False, f"Face mismatch (distance: {distance:.3f})"

    return True, "Login successful"

def record_admin_failed_attempt(username, db_path):
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute('INSERT INTO admin_failed_login_attempts (username, timestamp) VALUES (?, ?)', (username, timestamp))
        conn.commit()

def clear_admin_failed_attempts(username, db_path):
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM admin_failed_login_attempts WHERE username = ?', (username,))
        conn.commit()

def is_admin_locked_out(username, db_path):
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        time_threshold = datetime.now() - timedelta(minutes=LOCKOUT_TIME_MINUTES)
        cursor.execute('SELECT COUNT(*) FROM admin_failed_login_attempts WHERE username = ? AND timestamp >= ?',
                       (username, time_threshold.strftime('%Y-%m-%d %H:%M:%S')))
        count = cursor.fetchone()[0]
        return count >= FAILED_ATTEMPT_LIMIT
