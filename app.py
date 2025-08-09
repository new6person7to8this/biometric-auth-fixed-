from flask import Flask, render_template, request, redirect, session, flash, url_for
import sqlite3
import os
import random
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import json
import cv2
import numpy as np
import base64
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from face_engine import get_best_face_embedding

# Load environment variables from .env file
load_dotenv()

# Assuming utils.py and admin_auth.py are in the same directory
from utils import (
    verify_user_face, register_user_face,
    log_attempt, get_login_logs, is_locked_out, record_failed_attempt,
    clear_failed_attempts, send_alert_email, get_client_ip, get_client_mac,
    is_vpn, is_spoofed_ip, is_spoofed_mac, get_country_from_ip,
    BLOCKED_IPS, BLOCKED_MAC_PREFIXES, VPN_IP_LIST, BLOCKED_COUNTRIES,
    validate_password, verify_user_credentials # Add this import
)
from admin_auth import (
    register_admin_credentials, verify_admin_credentials,
    is_admin_locked_out, record_admin_failed_attempt, clear_admin_failed_attempts,
    verify_admin_password # Add this import
)

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'a_very_secret_key_for_development_only')

# Ensure necessary directories exist
os.makedirs('faces', exist_ok=True)
os.makedirs('encodings', exist_ok=True)

DATABASE = 'database.db'

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                ip_address TEXT,
                mac_address TEXT,
                status TEXT NOT NULL,
                reason TEXT,
                country TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                face_encoding_path TEXT,
                face_embedding TEXT,
                full_name TEXT,
                email TEXT,
                phone TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                face_encoding_path TEXT,
                face_embedding TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS failed_login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_failed_login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                login_time TEXT NOT NULL,
                logout_time TEXT,
                date TEXT NOT NULL,
                FOREIGN KEY (username) REFERENCES users (username)
            )
        ''')
        conn.commit()

init_db()

# --- Helper Functions for OTP ---
def generate_otp():
    return "".join(random.choices(string.digits, k=6))

def send_otp_email(recipient_email, otp_code):
    sender_email = os.getenv('SMTP_USER')
    sender_password = os.getenv('SMTP_PASS')
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = int(os.getenv('SMTP_PORT'))

    if not all([sender_email, sender_password, smtp_server, smtp_port]):
        print("SMTP credentials not fully configured in .env. OTP email cannot be sent.")
        return False

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = "Your Biometric Authentication OTP"

    body = f"Your One-Time Password (OTP) is: {otp_code}\n\nThis OTP is valid for 5 minutes."
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL(smtp_server, 465) as server: # Use SMTP_SSL for port 465
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print(f"OTP sent successfully to {recipient_email}")
        return True
    except Exception as e:
        print(f"Failed to send OTP email: {e}")
        return False

# --- Routes ---

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/skip-to-dashboard', methods=['POST'])
def skip_to_dashboard():
    """Generic skip to dashboard route that creates a guest session"""
    # Create a generic guest session
    guest_username = f"guest_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    session['username'] = guest_username
    session['logged_in'] = True
    
    # Record attendance for the day
    today = datetime.now().strftime('%Y-%m-%d')
    login_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        
        # Create a basic guest user entry
        default_password_hash = generate_password_hash('guest123')
        try:
            cursor.execute('INSERT INTO users (username, password_hash, face_encoding_path) VALUES (?, ?, ?)',
                         (guest_username, default_password_hash, ''))
            
            # Create attendance record
            cursor.execute('INSERT INTO attendance (username, login_time, date) VALUES (?, ?, ?)',
                         (guest_username, login_time, today))
            conn.commit()
            print(f"Created guest user {guest_username} and attendance record")
        except Exception as e:
            print(f"Error creating guest user: {e}")
            return {'status': 'error', 'message': 'Failed to create guest session'}
    
    return {'status': 'success', 'redirect': url_for('user_dashboard')}

@app.route('/quick-access/<username>')
def quick_access(username):
    """Quick access route to bypass authentication for development/testing"""
    # Set session variables to simulate successful login
    session['username'] = username
    session['logged_in'] = True
    
    # Record attendance for the day
    today = datetime.now().strftime('%Y-%m-%d')
    login_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        
        # Check if user exists, if not create a basic user entry
        cursor.execute('SELECT username FROM users WHERE username = ?', (username,))
        user_exists = cursor.fetchone()
        
        if not user_exists:
            # Create a basic user entry with default password hash for bypass
            default_password_hash = generate_password_hash('bypass123')
            try:
                cursor.execute('INSERT INTO users (username, password_hash, face_encoding_path) VALUES (?, ?, ?)',
                             (username, default_password_hash, ''))
                conn.commit()
                print(f"Created user {username} for quick access")
            except Exception as e:
                print(f"Error creating user: {e}")
                flash(f'Error creating user {username}. Please check the logs.', 'danger')
                return redirect(url_for('home'))
        
        # Check if user already has an attendance record for today
        cursor.execute('SELECT id FROM attendance WHERE username = ? AND date = ? AND logout_time IS NULL', 
                     (username, today))
        existing_record = cursor.fetchone()
        
        if not existing_record:
            # Create new attendance record
            try:
                cursor.execute('INSERT INTO attendance (username, login_time, date) VALUES (?, ?, ?)',
                             (username, login_time, today))
                conn.commit()
                print(f"Created attendance record for {username}")
            except Exception as e:
                print(f"Error creating attendance record: {e}")
    
    flash(f'Quick access granted for {username}!', 'success')
    return redirect(url_for('user_dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Check if this is a direct face login request
        if 'face_login' in request.form:
            client_ip = get_client_ip()
            client_mac = get_client_mac()
            country = get_country_from_ip(client_ip)
            
            # Security Checks
            if client_ip in BLOCKED_IPS or country in BLOCKED_COUNTRIES:
                flash('Access denied: Your IP address or country is blocked.', 'danger')
                return redirect(url_for('login'))
            if is_vpn(client_ip):
                flash('Access denied: VPN detected.', 'danger')
                return redirect(url_for('login'))
            
            # Set session for direct face login
            session['login_type'] = 'direct_face_login'
            session['client_ip'] = client_ip
            session['client_mac'] = client_mac
            session['country'] = country
            return redirect(url_for('scan_face', role='user'))
        
        # Original username-based login
        username = request.form['username']
        client_ip = get_client_ip()
        client_mac = get_client_mac()
        country = get_country_from_ip(client_ip)

        # Security Checks
        if client_ip in BLOCKED_IPS or country in BLOCKED_COUNTRIES:
            log_attempt(username, client_ip, client_mac, 'Blocked', 'IP/Country Blocked', country)
            flash('Access denied: Your IP address or country is blocked.', 'danger')
            return redirect(url_for('login'))
        if is_vpn(client_ip):
            log_attempt(username, client_ip, client_mac, 'Blocked', 'VPN Detected', country)
            flash('Access denied: VPN detected.', 'danger')
            return redirect(url_for('login'))
        if is_spoofed_ip(client_ip): # This check is largely conceptual for web
            log_attempt(username, client_ip, client_mac, 'Blocked', 'IP Spoofing Detected', country)
            flash('Access denied: IP spoofing detected.', 'danger')
            return redirect(url_for('login'))
        if is_spoofed_mac(client_mac): # This check is largely conceptual for web
            log_attempt(username, client_ip, client_mac, 'Blocked', 'MAC Spoofing Detected', country)
            flash('Access denied: MAC spoofing detected.', 'danger')
            return redirect(url_for('login'))

        # Check if user exists in database
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT username, face_encoding_path FROM users WHERE username = ?', (username,))
            user_data = cursor.fetchone()

        if user_data:
            # User exists, proceed to face scan
            session['username'] = username
            session['login_type'] = 'user'
            session['client_ip'] = client_ip
            session['client_mac'] = client_mac
            session['country'] = country
            clear_failed_attempts(username, DATABASE) # Clear attempts after successful login attempt
            return redirect(url_for('scan_face', role='user'))
        else:
            flash('Invalid username.', 'danger')
            log_attempt(username, client_ip, client_mac, 'Failed', 'Invalid Username', country)
            record_failed_attempt(username, DATABASE)
            return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/register-user', methods=['GET', 'POST'])
def register_user():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password'].strip()  # Trim whitespace
        client_ip = get_client_ip()
        client_mac = get_client_mac()
        country = get_country_from_ip(client_ip)

        # Debug logging for password validation
        print(f"Password received for validation: '{password}' (length: {len(password)})")
        password_validation_results = validate_password(password)
        print(f"Password validation results: {password_validation_results}")

        if not password_validation_results["overall_valid"]:
            flash('Password does not meet criteria: must be 8-64 characters, include uppercase, special character, and number.', 'danger')
            return redirect(url_for('register_user'))

        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
            if cursor.fetchone():
                flash('Username already exists. Please choose a different one.', 'danger')
                return redirect(url_for('register_user'))

            # Hash the password before storing
            hashed_password = generate_password_hash(password)
            
            # Store username and hashed password in session for face registration
            session['username'] = username
            session['password_hash'] = hashed_password
            session['login_type'] = 'user_registration'
            session['client_ip'] = client_ip
            session['client_mac'] = client_mac
            session['country'] = country
            
            return redirect(url_for('scan_face', role='user'))
    return render_template('register_user.html')


@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password'].strip() # Get password from form and strip whitespace
        client_ip = get_client_ip()
        client_mac = get_client_mac()
        country = get_country_from_ip(client_ip)

        # Security Checks
        if client_ip in BLOCKED_IPS or country in BLOCKED_COUNTRIES:
            log_attempt(username, client_ip, client_mac, 'Blocked', 'IP/Country Blocked (Admin)', country)
            flash('Access denied: Your IP address or country is blocked.', 'danger')
            return redirect(url_for('admin_login'))
        if is_vpn(client_ip):
            log_attempt(username, client_ip, client_mac, 'Blocked', 'VPN Detected (Admin)', country)
            flash('Access denied: VPN detected.', 'danger')
            return redirect(url_for('admin_login'))
        if is_spoofed_ip(client_ip):
            log_attempt(username, client_ip, client_mac, 'Blocked', 'IP Spoofing Detected (Admin)', country)
            flash('Access denied: IP spoofing detected.', 'danger')
            return redirect(url_for('admin_login'))
        if is_spoofed_mac(client_mac):
            log_attempt(username, client_ip, client_mac, 'Blocked', 'MAC Spoofing Detected (Admin)', country)
            flash('Access denied: MAC spoofing detected.', 'danger')
            return redirect(url_for('admin_login'))

        if is_admin_locked_out(username, DATABASE):
            flash('Admin account locked due to too many failed attempts. Please try again later.', 'warning')
            log_attempt(username, client_ip, client_mac, 'Blocked', 'Admin Account Locked', country)
            return redirect(url_for('admin_login'))

        # Verify admin username and password
        if verify_admin_password(username, password, DATABASE):
            # Password is correct, now proceed to face scan
            session['username'] = username
            session['login_type'] = 'admin'
            session['client_ip'] = client_ip
            session['client_mac'] = client_mac
            session['country'] = country
            clear_admin_failed_attempts(username, DATABASE) # Clear attempts after successful password login
            return redirect(url_for('scan_face', role='admin')) # Proceed to face scan for 2FA
        else:
            flash('Invalid admin username or password.', 'danger')
            log_attempt(username, client_ip, client_mac, 'Failed', 'Invalid Credentials (Admin)', country)
            record_admin_failed_attempt(username, DATABASE)
            return redirect(url_for('admin_login'))
    return render_template('admin_login.html')

@app.route('/register-admin', methods=['GET', 'POST'])
def register_admin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password'].strip() # Get password from form and strip whitespace
        client_ip = get_client_ip()
        client_mac = get_client_mac()
        country = get_country_from_ip(client_ip)

        # Validate password
        password_validation_results = validate_password(password)
        if not password_validation_results["overall_valid"]:
            flash('Password does not meet criteria: must be 8-64 characters, include uppercase, special character, and number.', 'danger')
            return redirect(url_for('register_admin'))

        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM admins WHERE username = ?', (username,))
            if cursor.fetchone():
                flash('Admin username already exists. Please choose a different one.', 'danger')
                return redirect(url_for('register_admin'))

        session['username'] = username
        session['password'] = password # Temporarily store password for registration
        session['login_type'] = 'admin_registration'
        session['client_ip'] = client_ip
        session['client_mac'] = client_mac
        session['country'] = country
        return redirect(url_for('scan_face', role='admin'))
    return render_template('register_admin.html')

@app.route('/scan-face/<role>')
def scan_face(role):
    if 'login_type' not in session:
        flash('Session expired or invalid access.', 'danger')
        return redirect(url_for('home'))
    
    # For direct face login, we don't need username in session yet
    if session.get('login_type') != 'direct_face_login' and 'username' not in session:
        flash('Session expired or invalid access.', 'danger')
        return redirect(url_for('home'))
    
    session['retry_count'] = 0 # Initialize retry count
    return render_template('scan_face.html', role=role)

@app.route('/scan-face')
def scan_face_old(): # Renamed to avoid conflict, will be removed later if not used
    if 'username' not in session or 'login_type' not in session:
        flash('Session expired or invalid access.', 'danger')
        return redirect(url_for('home'))
    session['retry_count'] = 0 # Initialize retry count
    return render_template('scan_face.html')

@app.route('/perform-face-scan', methods=['POST'])
def perform_face_scan():
    username = session.get('username')
    login_type = session.get('login_type')
    client_ip = session.get('client_ip')
    client_mac = session.get('client_mac')
    country = session.get('country')
    
    # Get face frames from request
    data = request.get_json()
    face_frames = data.get('face_frames', []) if data else []

    # For direct face login, we don't need username initially
    if not login_type:
        return {'status': 'error', 'message': 'Session expired or invalid request.'}
    
    # For non-direct face login, we need username
    if login_type != 'direct_face_login' and not username:
        return {'status': 'error', 'message': 'Session expired or invalid request.'}

    try:
        if login_type == 'user_registration':
            face_encoding_path = register_user_face(username, face_frames)
            if face_encoding_path:
                password_hash = session.get('password_hash')
                if not password_hash:
                    flash('Password hash not found in session. Please try registering again.', 'danger')
                    return {'status': 'error', 'message': 'Password hash missing.'}

                with sqlite3.connect(DATABASE) as conn:
                    cursor = conn.cursor()
                    cursor.execute('INSERT INTO users (username, password_hash, face_encoding_path) VALUES (?, ?, ?)',
                                   (username, password_hash, face_encoding_path))
                    conn.commit()
                flash('User registered successfully! Please log in.', 'success')
                session.pop('password_hash', None) # Clear password hash from session
                return {'status': 'success', 'redirect': url_for('login')}
            else:
                flash('Face registration failed. Please ensure good lighting and clear face.', 'danger')
                session['retry_count'] = session.get('retry_count', 0) + 1
                if session['retry_count'] < 3:
                    return {'status': 'error', 'message': f'Face registration failed. You have {3 - session["retry_count"]} retries left.', 'redirect': url_for('scan_face', role='user')}
                else:
                    flash('Face registration failed after multiple attempts. Please try registering again.', 'danger')
                    session.pop('retry_count', None)
                    return {'status': 'error', 'message': 'Face registration failed after multiple attempts.', 'redirect': url_for('register_user')}


        elif login_type == 'admin_registration':
            password = session.get('password')
            if not password:
                flash('Admin password not found in session. Please try registering again.', 'danger')
                return {'status': 'error', 'message': 'Admin password missing.'}

            face_encoding_path = register_user_face(username, face_frames) # Re-using user face registration for admin
            if face_encoding_path:
                if register_admin_credentials(username, password, face_encoding_path, DATABASE):
                    flash('Admin registered successfully! Please log in.', 'success')
                    session.pop('password', None) # Remove temporary password
                    return {'status': 'success', 'redirect': url_for('admin_login')}
                else:
                    flash('Admin registration failed. Database error.', 'danger')
                    return {'status': 'error', 'message': 'Admin registration failed.'}
            else:
                flash('Admin face registration failed. Please ensure good lighting and clear face.', 'danger')
                session['retry_count'] = session.get('retry_count', 0) + 1
                if session['retry_count'] < 3:
                    return {'status': 'error', 'message': f'Admin face registration failed. You have {3 - session["retry_count"]} retries left.', 'redirect': url_for('scan_face', role='admin')}
                else:
                    flash('Admin face registration failed after multiple attempts. Please try registering again.', 'danger')
                    session.pop('retry_count', None)
                    return {'status': 'error', 'message': 'Admin face registration failed after multiple attempts.', 'redirect': url_for('register_admin')}


        elif login_type == 'user':
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT face_encoding_path FROM users WHERE username = ?', (username,))
                user_data = cursor.fetchone()
            
            if user_data and verify_user_face(username, user_data[0], face_frames):
                # OTP for user login
                otp_code = generate_otp()
                session['otp'] = otp_code
                session['otp_timestamp'] = datetime.now().isoformat()
                session['otp_username'] = username # Store username for OTP verification
                
                # In a real application, you'd fetch the user's email from the database
                # For this example, let's assume a dummy email or a pre-configured one
                user_email = f"{username}@example.com" # Replace with actual user email
                
                # Skip OTP email sending - just log success and show welcome message
                print(f"[TERMINAL] Face verification successful for user: {username}")
                # Removed alert popup here to avoid "hello hello" popup
                # flash(f'Hello {username}! Face verification successful!', 'success')
                log_attempt(username, client_ip, client_mac, 'Success', 'Face Scan OK', country)
                clear_failed_attempts(username, DATABASE)
                session['logged_in'] = True
                return {'status': 'success', 'redirect': url_for('greeting')}
            else:
                flash('Face not recognized. Please try again.', 'danger')
                log_attempt(username, client_ip, client_mac, 'Failed', 'Face Not Recognized', country)
                record_failed_attempt(username, DATABASE)
                return {'status': 'error', 'message': 'Face not recognized.'}

        elif login_type == 'direct_face_login':
            # Direct face login - identify user by face without username
            if not face_frames:
                return {'status': 'error', 'message': 'No face frames provided.'}
            
            # Get all users with face encodings
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT username, face_encoding_path FROM users WHERE face_encoding_path IS NOT NULL AND face_encoding_path != ""')
                all_users = cursor.fetchall()
            
            if not all_users:
                return {'status': 'error', 'message': 'No registered users found. Please register first.'}
            
            # Try to match face against all registered users
            matched_username = None
            for user_username, face_encoding_path in all_users:
                if verify_user_face(user_username, face_encoding_path, face_frames):
                    matched_username = user_username
                    break
            
            if matched_username:
                # Record attendance
                today = datetime.now().strftime('%Y-%m-%d')
                login_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                with sqlite3.connect(DATABASE) as conn:
                    cursor = conn.cursor()
                    # Check if user already has an attendance record for today
                    cursor.execute('SELECT id FROM attendance WHERE username = ? AND date = ? AND logout_time IS NULL', 
                                 (matched_username, today))
                    existing_record = cursor.fetchone()
                    
                    if not existing_record:
                        # Create new attendance record
                        cursor.execute('INSERT INTO attendance (username, login_time, date) VALUES (?, ?, ?)',
                                     (matched_username, login_time, today))
                        conn.commit()
                
                # Set session and redirect to dashboard
                session['username'] = matched_username
                session['logged_in'] = True
                
                print(f"[TERMINAL] Direct face login successful for user: {matched_username}")
                log_attempt(matched_username, client_ip, client_mac, 'Success', 'Direct Face Login OK', country)
                clear_failed_attempts(matched_username, DATABASE)
                
                return {'status': 'success', 'redirect': url_for('user_dashboard')}
            else:
                log_attempt('Unknown', client_ip, client_mac, 'Failed', 'Direct Face Login - No Match', country)
                return {'status': 'error', 'message': 'Face not recognized. Please try again or register first.'}

        elif login_type == 'admin':
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT face_encoding_path FROM admins WHERE username = ?', (username,))
                admin_data = cursor.fetchone()

            if admin_data and verify_user_face(username, admin_data[0], face_frames):
                flash('Admin face verification successful!', 'success')
                log_attempt(username, client_ip, client_mac, 'Success', 'Admin Face Scan OK', country)
                clear_admin_failed_attempts(username, DATABASE)
                session['is_admin'] = True # Mark as authenticated admin
                return {'status': 'success', 'redirect': url_for('admin_dashboard')}
            else:
                flash('Admin face not recognized. Please try again.', 'danger')
                log_attempt(username, client_ip, client_mac, 'Failed', 'Admin Face Not Recognized', country)
                record_admin_failed_attempt(username, DATABASE)
                return {'status': 'error', 'message': 'Admin face not recognized.'}

    except Exception as e:
        print(f"Error during face scan: {e}")
        flash(f'An error occurred during face scan: {e}', 'danger')
        if login_type == 'user':
            record_failed_attempt(username, DATABASE)
        elif login_type == 'admin':
            record_admin_failed_attempt(username, DATABASE)
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}
    finally:
        # Only clear registration-related session variables, keep username for dashboard
        if login_type in ['user_registration', 'admin_registration']:
            session.pop('username', None)
        session.pop('login_type', None)
        session.pop('client_ip', None)
        session.pop('client_mac', None)
        session.pop('country', None)
        session.pop('retry_count', None) # Clear retry count on successful registration

@app.route('/greeting')
def greeting():
    if 'logged_in' not in session or not session['logged_in']:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))
    
    username = session.get('username', 'Guest')
    return render_template('greeting.html', username=username)

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'otp_username' not in session or 'otp' not in session or 'otp_timestamp' not in session:
        flash('Invalid OTP verification attempt. Please log in again.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        user_otp = request.form['otp']
        stored_otp = session.get('otp')
        otp_time = datetime.fromisoformat(session.get('otp_timestamp'))
        
        if datetime.now() - otp_time > timedelta(minutes=5):
            flash('OTP has expired. Please try logging in again.', 'danger')
            session.pop('otp', None)
            session.pop('otp_timestamp', None)
            session.pop('otp_username', None)
            return redirect(url_for('login'))

        if user_otp == stored_otp:
            username = session.get('otp_username')
            session['username'] = username # Re-establish username in session for dashboard
            session['logged_in'] = True
            flash('OTP verified successfully! Welcome.', 'success')
            
            # Clear OTP related session data
            session.pop('otp', None)
            session.pop('otp_timestamp', None)
            session.pop('otp_username', None)
            
            return redirect(url_for('user_dashboard'))
        else:
            flash('Wrong OTP.', 'danger') # Change message to "Wrong OTP"
            return render_template('verify_otp.html')
    
    return render_template('verify_otp.html')

@app.route('/user-dashboard')
def user_dashboard():
    if 'logged_in' not in session or not session['logged_in']:
        flash('Please log in to access the dashboard.', 'warning')
        return redirect(url_for('login'))
    
    username = session.get('username', 'Guest')
    
    # Get user data and attendance information
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        
        # Get user profile data
        cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', (username,))
        user_data = cursor.fetchone()
        
        # Get attendance count
        cursor.execute('SELECT COUNT(*) FROM attendance WHERE username = ?', (username,))
        attendance_count = cursor.fetchone()[0]
        
        # Get today's login time
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('SELECT login_time FROM attendance WHERE username = ? AND date = ? ORDER BY login_time DESC LIMIT 1', 
                      (username, today))
        today_login = cursor.fetchone()
        today_login_time = today_login[0].split(' ')[1] if today_login else 'N/A'
        
        # Get recent attendance records
        cursor.execute('''SELECT date, login_time, logout_time FROM attendance 
                         WHERE username = ? ORDER BY date DESC, login_time DESC LIMIT 10''', (username,))
        attendance_records = cursor.fetchall()
        
        # Convert to list of dicts for easier template access
        attendance_list = []
        for record in attendance_records:
            attendance_list.append({
                'date': record[0],
                'login_time': record[1],
                'logout_time': record[2],
                'duration': 'In Progress' if not record[2] else 'Complete'
            })
    
    # Calculate profile completion
    profile_completion = 0
    if user_data:
        fields = [user_data[0], user_data[1], user_data[2]]  # full_name, email, phone
        completed_fields = sum(1 for field in fields if field and field.strip())
        profile_completion = int((completed_fields / 3) * 100)
    
    user_profile = {
        'full_name': user_data[0] if user_data else '',
        'email': user_data[1] if user_data else '',
        'phone': user_data[2] if user_data else ''
    } if user_data else {}
    
    return render_template('user_dashboard_animated.html', 
                         username=username,
                         user_data=user_profile,
                         attendance_count=attendance_count,
                         today_login_time=today_login_time,
                         profile_completion=profile_completion,
                         attendance_records=attendance_list)

@app.route('/update-profile', methods=['POST'])
def update_profile():
    if 'logged_in' not in session or not session['logged_in']:
        return {'status': 'error', 'message': 'Not logged in'}
    
    username = session.get('username')
    data = request.get_json()
    
    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('''UPDATE users SET full_name = ?, email = ?, phone = ? 
                             WHERE username = ?''', (full_name, email, phone, username))
            conn.commit()
        
        return {'status': 'success', 'message': 'Profile updated successfully'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@app.route('/change-password', methods=['POST'])
def change_password():
    if 'logged_in' not in session or not session['logged_in']:
        return {'status': 'error', 'message': 'Not logged in'}
    
    username = session.get('username')
    data = request.get_json()
    
    current_password = data.get('current_password', '').strip()
    new_password = data.get('new_password', '').strip()
    
    # Validate new password
    password_validation = validate_password(new_password)
    if not password_validation["overall_valid"]:
        return {'status': 'error', 'message': 'New password does not meet criteria'}
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT password_hash FROM users WHERE username = ?', (username,))
            user_data = cursor.fetchone()
            
            if not user_data or not check_password_hash(user_data[0], current_password):
                return {'status': 'error', 'message': 'Current password is incorrect'}
            
            # Update password
            new_password_hash = generate_password_hash(new_password)
            cursor.execute('UPDATE users SET password_hash = ? WHERE username = ?', 
                          (new_password_hash, username))
            conn.commit()
        
        return {'status': 'success', 'message': 'Password changed successfully'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@app.route('/get-attendance')
def get_attendance():
    if 'logged_in' not in session or not session['logged_in']:
        return {'status': 'error', 'message': 'Not logged in'}
    
    username = session.get('username')
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT date, login_time, logout_time FROM attendance 
                             WHERE username = ? ORDER BY date DESC, login_time DESC LIMIT 20''', (username,))
            records = cursor.fetchall()
            
            attendance_list = []
            for record in records:
                attendance_list.append({
                    'date': record[0],
                    'login_time': record[1],
                    'logout_time': record[2],
                    'duration': 'In Progress' if not record[2] else 'Complete'
                })
        
        return {'status': 'success', 'records': attendance_list}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@app.route('/admin-dashboard')
def admin_dashboard():
    if 'is_admin' not in session or not session['is_admin']:
        flash('Unauthorized access. Admin login required.', 'danger')
        return redirect(url_for('admin_login'))

    logs = get_login_logs(DATABASE)
    
    # Prepare data for Chart.js
    login_counts = {}
    for log in logs:
        log_date = datetime.strptime(log[2], '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
        login_counts[log_date] = login_counts.get(log_date, 0) + 1
    
    # Sort dates and prepare for JSON
    sorted_dates = sorted(login_counts.keys())
    chart_labels = sorted_dates
    chart_values = [login_counts[date] for date in sorted_dates]
    
    chart_data = json.dumps({'labels': chart_labels, 'values': chart_values})

    return render_template('admin_dashboard.html', logs=logs, chart_data=chart_data)

@app.route('/admin/add-users', methods=['GET', 'POST'])
def admin_add_users():
    if 'is_admin' not in session or not session['is_admin']:
        flash('Unauthorized access. Admin login required.', 'danger')
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        usernames_raw = request.form['usernames']
        usernames = [u.strip() for u in usernames_raw.split(',') if u.strip()]
        
        added_count = 0
        skipped_count = 0
        skipped_users = []

        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            for username in usernames:
                try:
                    # For simplicity, admin adding users will not require face scan at this point.
                    # A real system would require the user to register their face later.
                    # Here, we just create a placeholder entry.
                    cursor.execute('INSERT INTO users (username, face_encoding_path) VALUES (?, ?)',
                                   (username, '')) # Empty path, user must register face later
                    conn.commit()
                    added_count += 1
                except sqlite3.IntegrityError:
                    skipped_count += 1
                    skipped_users.append(username)
                    conn.rollback() # Rollback if username already exists

        if added_count > 0:
            flash(f'Successfully added {added_count} user(s).', 'success')
        if skipped_count > 0:
            flash(f'Skipped {skipped_count} user(s) (already exist): {", ".join(skipped_users)}', 'warning')
        
        return redirect(url_for('admin_dashboard')) # Redirect back to dashboard or a confirmation page
    
    return render_template('admin_add_users.html') # You'll need to create this template

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/admin_logout', methods=['POST'])
def admin_logout():
    session.clear()
    flash('You have been logged out from admin panel.', 'info')
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    app.run(debug=True)  # Set debug=True for development, remove in production
