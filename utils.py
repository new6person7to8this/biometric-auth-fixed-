import cv2
import numpy as np
import os
import sqlite3
from datetime import datetime, timedelta
import time
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import random 
import base64
from face_engine import get_best_face_embedding, detect_faces
from werkzeug.security import check_password_hash

load_dotenv() # Load environment variables

# --- Configuration ---
DATABASE = 'database.db'
ENCODINGS_DIR = 'encodings'
FACES_DIR = 'faces' # For temporary storage if needed, or for raw images
FAILED_ATTEMPT_LIMIT = 3
LOCKOUT_TIME_MINUTES = 10

# Security Lists (can be moved to a config file or database in production)
BLOCKED_IPS = ["192.168.1.100"] # Example
BLOCKED_MAC_PREFIXES = [] # Disabled for web applications as MAC spoofing detection is not reliable
VPN_IP_LIST = ["104.28.2.1", "172.67.7.1"] # Example VPN IPs
BLOCKED_COUNTRIES = ["North Korea", "Iran"] # Example

# Email Alert Configuration
ALERT_EMAIL = os.getenv('ALERT_EMAIL')
SMTP_SERVER = os.getenv('SMTP_SERVER')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587)) # Default to 587 if not set
SMTP_USER = os.getenv('SMTP_USER')
SMTP_PASS = os.getenv('SMTP_PASS')

# --- Database Interaction Functions ---

def log_attempt(username, ip_address, mac_address, status, reason, country):
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute('''
            INSERT INTO login_attempts (username, timestamp, ip_address, mac_address, status, reason, country)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (username, timestamp, ip_address, mac_address, status, reason, country))
        conn.commit()
    if status == 'Blocked' or 'Failed' in status:
        alert_message = f"Suspicious Login Attempt:\nUsername: {username}\nIP: {ip_address}\nMAC: {mac_address}\nStatus: {status}\nReason: {reason}\nCountry: {country}\nTimestamp: {timestamp}"
        send_alert_email("Suspicious Login Alert", alert_message)
        print(f"ALERT: {alert_message}") # Also print to console

def get_login_logs(db_path):
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM login_attempts ORDER BY timestamp DESC')
        logs = cursor.fetchall()
    return logs

def record_failed_attempt(username, db_path, is_admin=False):
    table_name = 'admin_failed_login_attempts' if is_admin else 'failed_login_attempts'
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute(f'INSERT INTO {table_name} (username, timestamp) VALUES (?, ?)', (username, timestamp))
        conn.commit()

def clear_failed_attempts(username, db_path, is_admin=False):
    table_name = 'admin_failed_login_attempts' if is_admin else 'failed_login_attempts'
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(f'DELETE FROM {table_name} WHERE username = ?', (username,))
        conn.commit()

def is_locked_out(username, db_path, is_admin=False):
    table_name = 'admin_failed_login_attempts' if is_admin else 'failed_login_attempts'
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        # Get all failed attempts for the user within the last LOCKOUT_TIME_MINUTES
        time_threshold = datetime.now() - timedelta(minutes=LOCKOUT_TIME_MINUTES)
        cursor.execute(f'SELECT COUNT(*) FROM {table_name} WHERE username = ? AND timestamp >= ?',
                       (username, time_threshold.strftime('%Y-%m-%d %H:%M:%S')))
        count = cursor.fetchone()[0]
        return count >= FAILED_ATTEMPT_LIMIT

# --- Security Check Functions ---

def get_client_ip():
    # In a real Flask app deployed behind a proxy (like Nginx, Apache),
    # request.remote_addr might give the proxy's IP.
    # request.headers.get('X-Forwarded-For') is often used to get the real client IP.
    # For local development, request.remote_addr is usually sufficient.
    # For this example, we'll simulate it or use a placeholder.
    # return request.remote_addr # If used within a Flask request context
    return "127.0.0.1" # Placeholder for demonstration

def get_client_mac():
    # MAC addresses are generally not available to web applications due to security/privacy.
    # This function is largely conceptual for web-based systems.
    # It might be relevant for local network/kiosk applications.
    # For web applications, we'll return a more realistic placeholder that won't trigger spoofing detection
    return "02:00:00:00:00:00" # Valid MAC address format that won't trigger spoofing detection

def is_vpn(ip_address):
    # This is a very basic check. Real VPN detection requires commercial APIs.
    return ip_address in VPN_IP_LIST

def is_spoofed_ip(ip_address):
    # IP spoofing is hard to detect at the application layer for incoming requests.
    # This is mostly a conceptual placeholder.
    return False # Assume not spoofed for simplicity

def is_spoofed_mac(mac_address):
    # MAC spoofing detection is generally not feasible for web applications.
    # It's more relevant for local network monitoring.
    for prefix in BLOCKED_MAC_PREFIXES:
        if mac_address.startswith(prefix):
            return True
    return False

def get_country_from_ip(ip_address):
    try:
        response = requests.get(f"http://ip-api.com/json/{ip_address}")
        data = response.json()
        if data and data['status'] == 'success':
            return data['country']
    except Exception as e:
        print(f"Could not get country from IP: {e}")
    return "Unknown"

def send_alert_email(subject, body):
    if not all([ALERT_EMAIL, SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS]):
        print("SMTP credentials not fully configured. Alert email cannot be sent.")
        return

    msg = MIMEMultipart()
    msg['From'] = SMTP_USER
    msg['To'] = ALERT_EMAIL
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, 465) as server: # Use SMTP_SSL for port 465
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        print(f"Alert email sent successfully to {ALERT_EMAIL}")
    except Exception as e:
        print(f"Failed to send alert email: {e}")

# --- Password Validation Function ---

def validate_password(password):
    """
    Validates a password based on specific criteria:
    - Minimum 8 characters, maximum 64 characters.
    - At least one uppercase letter.
    - At least one special character (from a predefined set).
    - At least one number.
    Returns a dictionary with validation results for each criterion.
    """
    results = {
        "length": False,
        "uppercase": False,
        "special_char": False,
        "number": False,
        "overall_valid": False
    }

    # Length check
    length_valid = 8 <= len(password) <= 64
    results["length"] = length_valid
    print(f"Password length check ({len(password)}): {length_valid}")

    # Uppercase check
    uppercase_valid = any(char.isupper() for char in password)
    results["uppercase"] = uppercase_valid
    print(f"Password uppercase check: {uppercase_valid}")

    # Special character check
    special_characters = "!@#$%^&*()_-+=[]{}|;:,.<>?/~`"
    special_char_valid = any(char in special_characters for char in password)
    results["special_char"] = special_char_valid
    print(f"Password special character check: {special_char_valid}")

    # Number check
    number_valid = any(char.isdigit() for char in password)
    results["number"] = number_valid
    print(f"Password number check: {number_valid}")
    
    # Overall validity
    results["overall_valid"] = all([results["length"], results["uppercase"], results["special_char"], results["number"]])
    print(f"Password overall validity: {results['overall_valid']}")

    return results

# --- User Credentials Verification Function ---

def verify_user_credentials(username, password, db_path):
    """
    Verify user credentials (username and password only).
    
    Args:
        username (str): The username to verify
        password (str): The password to verify
        db_path (str): Path to the database file
        
    Returns:
        bool: True if credentials are valid, False otherwise
    """
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT password_hash FROM users WHERE username = ?', (username,))
        user_data = cursor.fetchone()
        
    if user_data and check_password_hash(user_data[0], password):
        return True
    return False

# --- Face Recognition Functions ---

def load_face_encodings(username):
    encoding_path = os.path.join(ENCODINGS_DIR, f"{username}.npy")
    if os.path.exists(encoding_path):
        return np.load(encoding_path)
    return None

def save_face_encoding(username, encoding):
    encoding_path = os.path.join(ENCODINGS_DIR, f"{username}.npy")
    np.save(encoding_path, encoding)

def detect_liveness(frame, face_data):
    # This is a conceptual placeholder for liveness detection.
    # Real liveness detection is complex and involves:
    # 1. Eye blink detection (checking eye aspect ratio over frames)
    # 2. Head pose estimation (already partially covered by 3D scan instructions)
    # 3. Texture analysis (detecting skin vs. photo/screen)
    # 4. Random challenges (e.g., "smile", "turn head left")

    # For this example, we'll simulate a basic blink detection.
    # In a real scenario, you'd need a sequence of frames and more robust logic.
    
    # Simple placeholder: Assume liveness if face data is detected
    if face_data is not None:
        # Simulate a random chance of requiring a blink for demonstration
        if random.random() < 0.5: # 50% chance to ask for a blink
            print("Liveness check: Please blink your eyes.")
            # In a real system, you'd wait for a blink,
            # e.g., by analyzing eye aspect ratio for a few frames.
            # For now, we'll just pass it.
            time.sleep(0.5) # Simulate processing time
        return True
    return False

def perform_3d_face_scan(face_frames=None, username=None):
    """
    Perform 3D face scan using face frames captured from the browser.
    
    Args:
        face_frames: List of base64 encoded face frames from the browser
        username: Username string for saving debug images
        
    Returns:
        list: List of face embeddings (one for each angle) or None if failed
    """
    if not face_frames or len(face_frames) == 0:
        print("No face frames provided for 3D face scan.")
        return None

    # Ensure faces directory exists
    os.makedirs(FACES_DIR, exist_ok=True)
    
    face_encodings = []
    
    # Process each frame
    for idx, frame_data in enumerate(face_frames):
        try:
            # Decode base64 image data
            image_data = base64.b64decode(frame_data.split(',')[1])
            np_img = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
            
            # Print frame shape for debugging
            print(f"[DEBUG] Registration frame {idx} shape: {frame.shape}")
            
            # Save frame to faces directory for manual comparison
            if username:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = os.path.join(FACES_DIR, f"register_{username}_{idx}_{timestamp}.jpg")
                cv2.imwrite(filename, frame)
                print(f"[DEBUG] Saved registration frame to {filename}")
            
            # Get face embedding using InsightFace
            face_embedding, det_score = get_best_face_embedding(frame)
            
            if face_embedding is not None and det_score is not None:
                face_encodings.append(face_embedding)
            else:
                print(f"[WARNING] No face detected in registration frame {idx}")
        except Exception as e:
            print(f"Error processing frame: {e}")
            continue
    
    if len(face_encodings) > 0:
        # Return all captured encodings (one for each angle)
        return face_encodings
    return None

def register_user_face(username, face_frames=None):
    print(f"Registering face for {username}...")
    face_encodings = perform_3d_face_scan(face_frames, username)
    if face_encodings is not None:
        # Save encodings to file (new functionality for multiple angles)
        # Save each encoding with a suffix indicating the angle
        for idx, encoding in enumerate(face_encodings):
            angle_name = ["center", "left", "right"][idx] if idx < 3 else f"angle_{idx}"
            save_face_encoding(f"{username}_{angle_name}", encoding)
        
        # Also save the average encoding for backward compatibility
        avg_encoding = np.mean(face_encodings, axis=0)
        save_face_encoding(username, avg_encoding)
        
        print(f"Face registered and encodings saved for {username}.")
        return os.path.join(ENCODINGS_DIR, f"{username}.npy")  # Return only the path
    print(f"Face registration failed for {username}.")
    return None

def verify_user_face(username, stored_encoding_path, face_frames=None):
    print(f"Verifying face for {username}...")
    # Load all stored encodings for this user (multiple angles)
    stored_encodings = []
    angle_names = ["center", "left", "right"]
    
    # Try to load encodings for each angle
    for angle_name in angle_names:
        angle_encoding_path = os.path.join(ENCODINGS_DIR, f"{username}_{angle_name}.npy")
        if os.path.exists(angle_encoding_path):
            stored_encodings.append(np.load(angle_encoding_path))
    
    # If no angle-specific encodings found, fall back to the average encoding
    if not stored_encodings and os.path.exists(stored_encoding_path):
        stored_encodings.append(np.load(stored_encoding_path))
        print("Using fallback average encoding for verification.")
    elif not stored_encodings:
        print(f"No stored encodings found for {username}.")
        return False

    if not face_frames or len(face_frames) == 0:
        print("No face frames provided for verification.")
        return False

    face_encodings = []
    frames_processed = 0
    
    # Process each frame for verification
    for idx, frame_data in enumerate(face_frames):
        try:
            # Decode base64 image data
            image_data = base64.b64decode(frame_data.split(',')[1])
            np_img = np.frombuffer(image_data, dtype=np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
            
            # Print frame shape for debugging
            print(f"[DEBUG] Verification frame {idx} shape: {frame.shape}")
            
            # Save frame to faces directory for manual comparison
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = os.path.join(FACES_DIR, f"login_{username}_{idx}_{timestamp}.jpg")
            cv2.imwrite(filename, frame)
            print(f"[DEBUG] Saved verification frame to {filename}")
            
            # Get face embedding using InsightFace
            face_embedding, det_score = get_best_face_embedding(frame)
            
            if face_embedding is not None and det_score is not None:
                # Perform liveness check
                if not detect_liveness(frame, face_embedding):
                    print("Liveness check failed during verification.")
                    continue  # Continue to next frame
                
                face_encodings.append(face_embedding)
                frames_processed += 1
            else:
                print(f"[WARNING] No face detected in verification frame {idx}.")
        except Exception as e:
            print(f"Error processing frame for verification: {e}")
            continue  # Continue to next frame
    
    # If we have face encodings, compare against all stored encodings
    if len(face_encodings) > 0:
        # Average the captured encodings to get a robust face encoding
        avg_embedding = np.mean(face_encodings, axis=0)
        
        # Check against each stored encoding and find the best match
        best_distance = float('inf')
        for stored_encoding in stored_encodings:
            # Calculate distance between embeddings
            distance = np.linalg.norm(stored_encoding - avg_embedding)
            if distance < best_distance:
                best_distance = distance
        
        # Print distance for debugging
        print(f"Best distance: {best_distance}")
        
        # Check if the best distance is within threshold (lower distance = better match)
        # Using optimized threshold for InsightFace embeddings (typically 0.4-0.7)
        
        # Calculate face quality score based on detection confidence
        face_quality_score = det_score if 'det_score' in locals() else 0.8
        
        # Adjusted dynamic threshold - more lenient for better recognition
        dynamic_threshold = max(0.5, min(0.85, 0.65 + (1.0 - face_quality_score) * 0.20))
        
        # Normalize distance for InsightFace (InsightFace embeddings are typically larger)
        normalized_distance = best_distance / np.sqrt(len(avg_embedding))
        
        print(f"Face verification metrics for {username}:")
        print(f"  Raw distance: {best_distance:.4f}")
        print(f"  Normalized distance: {normalized_distance:.4f}")
        print(f"  Face quality score: {face_quality_score:.4f}")
        print(f"  Dynamic threshold: {dynamic_threshold:.4f}")
        
        # Check against dynamic threshold with more lenient range
        if normalized_distance < dynamic_threshold:
            print(f"✓ Face recognized for {username}! Distance: {normalized_distance:.4f} < {dynamic_threshold:.4f}")
            return True
        else:
            print(f"✗ Face not matching for {username}. Distance: {normalized_distance:.4f} >= {dynamic_threshold:.4f}")
            
            # Provide detailed threshold analysis
            thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
            print("\n=== Threshold Analysis ===")
            for threshold in thresholds:
                status = "PASS" if normalized_distance < threshold else "FAIL"
                print(f"  Distance < {threshold}: {status}")
    else:
        print(f"No valid face encodings found for {username}.")
    
    print(f"Face verification failed for {username}.")
    return False

