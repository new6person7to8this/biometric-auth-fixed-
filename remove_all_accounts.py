import sqlite3
import os
import shutil

# Database file
DATABASE = 'database.db'

def remove_all_accounts():
    """
    Remove all accounts from the database and delete associated face encoding files.
    """
    try:
        # Connect to the database
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Get all users to delete their face encoding files
        cursor.execute('SELECT username, face_encoding_path FROM users')
        users = cursor.fetchall()
        
        # Delete face encoding files
        for username, face_encoding_path in users:
            if face_encoding_path and os.path.exists(face_encoding_path):
                try:
                    os.remove(face_encoding_path)
                    print(f"Deleted face encoding file: {face_encoding_path}")
                except Exception as e:
                    print(f"Error deleting face encoding file {face_encoding_path}: {e}")
        
        # Delete all users from the database
        cursor.execute('DELETE FROM users')
        deleted_users = cursor.rowcount
        
        # Delete all admins from the database
        cursor.execute('DELETE FROM admins')
        deleted_admins = cursor.rowcount
        
        # Delete all login attempts
        cursor.execute('DELETE FROM login_attempts')
        deleted_attempts = cursor.rowcount
        
        # Delete all failed login attempts
        cursor.execute('DELETE FROM failed_login_attempts')
        deleted_failed_attempts = cursor.rowcount
        
        # Delete all admin failed login attempts
        cursor.execute('DELETE FROM admin_failed_login_attempts')
        deleted_admin_failed_attempts = cursor.rowcount
        
        # Commit changes
        conn.commit()
        conn.close()
        
        print(f"Successfully removed {deleted_users} users and {deleted_admins} admins from the database.")
        print(f"Also cleaned up {deleted_attempts} login attempts, {deleted_failed_attempts} failed login attempts, and {deleted_admin_failed_attempts} admin failed login attempts.")
        
        # Also remove any remaining face encoding files that might not be in the database
        if os.path.exists('encodings') and os.path.isdir('encodings'):
            try:
                shutil.rmtree('encodings')
                os.makedirs('encodings', exist_ok=True)
                print("Deleted encodings directory and recreated it.")
            except Exception as e:
                print(f"Error deleting encodings directory: {e}")
        
        print("All accounts and associated data have been removed successfully.")
        
    except Exception as e:
        print(f"Error removing accounts: {e}")

if __name__ == '__main__':
    remove_all_accounts()
