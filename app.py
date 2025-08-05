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
                face_embedding TEXT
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

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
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
    if 'username' not in session or 'login_type' not in session:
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

    if not username or not login_type:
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
                
                if send_otp_email(user_email, otp_code):
                    flash('Face scan successful! Please check your email for OTP.', 'info')
                    log_attempt(username, client_ip, client_mac, 'Success', 'Face Scan OK, OTP Sent', country)
                    clear_failed_attempts(username, DATABASE)
                    return {'status': 'success', 'redirect': url_for('verify_otp')}
                else:
                    flash('Face scan successful, but failed to send OTP. Please try again.', 'warning')
                    log_attempt(username, client_ip, client_mac, 'Failed', 'Face Scan OK, OTP Send Failed', country)
                    record_failed_attempt(username, DATABASE)
                    return {'status': 'error', 'message': 'Failed to send OTP.'}
            else:
                flash('Face not recognized. Please try again.', 'danger')
                log_attempt(username, client_ip, client_mac, 'Failed', 'Face Not Recognized', country)
                record_failed_attempt(username, DATABASE)
                return {'status': 'error', 'message': 'Face not recognized.'}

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
        # Clear session variables related to the current scan process unconditionally
        session.pop('username', None)
        session.pop('login_type', None)
        session.pop('client_ip', None)
        session.pop('client_mac', None)
        session.pop('country', None)
        session.pop('retry_count', None) # Clear retry count on successful registration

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
    return render_template('user_dashboard.html', username=username)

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
    app.run(debug=True)

