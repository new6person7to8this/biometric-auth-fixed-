import sqlite3
import sys

def test_user_dashboard_query():
    """Test the exact query that was failing in the user dashboard"""
    
    print("=== TESTING USER DASHBOARD FIX ===")
    
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Test the exact query that was failing
        print("Testing the problematic query: SELECT full_name, email, phone FROM users WHERE username = ?")
        
        # First, check if we have any users
        cursor.execute('SELECT username FROM users LIMIT 5')
        users = cursor.fetchall()
        
        if users:
            print(f"Found {len(users)} users in database:")
            for user in users:
                print(f"  - {user[0]}")
            
            # Test the query with the first user
            test_username = users[0][0]
            print(f"\nTesting query with username: {test_username}")
            
            cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', (test_username,))
            result = cursor.fetchone()
            
            print(f"Query result: {result}")
            print("✅ SUCCESS: The user dashboard query now works!")
            
            # Show what the dashboard would display
            full_name = result[0] if result[0] else 'Not set'
            email = result[1] if result[1] else 'Not set'
            phone = result[2] if result[2] else 'Not set'
            
            print(f"\nUser profile data that would be displayed:")
            print(f"  Full Name: {full_name}")
            print(f"  Email: {email}")
            print(f"  Phone: {phone}")
            
        else:
            print("No users found in database, but testing query structure...")
            cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', ('test_user',))
            print("✅ SUCCESS: Query structure is valid!")
        
        # Verify table schema
        print("\n=== FINAL SCHEMA VERIFICATION ===")
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        
        required_columns = ['full_name', 'email', 'phone']
        existing_columns = [col[1] for col in columns]
        
        print("Users table columns:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        missing_columns = [col for col in required_columns if col not in existing_columns]
        
        if not missing_columns:
            print("✅ All required columns are present!")
        else:
            print(f"❌ Missing columns: {missing_columns}")
        
        conn.close()
        return True
        
    except sqlite3.OperationalError as e:
        if "no such column" in str(e):
            print(f"❌ FAILED: Database schema issue still exists: {e}")
            return False
        else:
            print(f"❌ FAILED: Other database error: {e}")
            return False
    except Exception as e:
        print(f"❌ FAILED: Unexpected error: {e}")
        return False

def simulate_user_dashboard_access():
    """Simulate what happens when a user accesses the dashboard"""
    
    print("\n=== SIMULATING USER DASHBOARD ACCESS ===")
    
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Get a test user
        cursor.execute('SELECT username FROM users LIMIT 1')
        user = cursor.fetchone()
        
        if not user:
            print("No users available for testing")
            return True
        
        username = user[0]
        print(f"Simulating dashboard access for user: {username}")
        
        # Execute the exact same queries as in the user_dashboard function
        
        # 1. Get user profile data (this was the failing query)
        cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', (username,))
        user_data = cursor.fetchone()
        print("✅ User profile query successful")
        
        # 2. Get attendance count
        cursor.execute('SELECT COUNT(*) FROM attendance WHERE username = ?', (username,))
        attendance_count = cursor.fetchone()[0]
        print(f"✅ Attendance count query successful: {attendance_count} records")
        
        # 3. Get today's login time
        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('SELECT login_time FROM attendance WHERE username = ? AND date = ? ORDER BY login_time DESC LIMIT 1', 
                      (username, today))
        today_login = cursor.fetchone()
        print("✅ Today's login query successful")
        
        # 4. Get recent attendance records
        cursor.execute('''SELECT date, login_time, logout_time FROM attendance 
                         WHERE username = ? ORDER BY date DESC, login_time DESC LIMIT 10''', (username,))
        attendance_records = cursor.fetchall()
        print(f"✅ Recent attendance query successful: {len(attendance_records)} records")
        
        print("\n🎉 ALL USER DASHBOARD QUERIES SUCCESSFUL!")
        print("The database schema fix has resolved the issue.")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Dashboard simulation failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing database schema fix for user dashboard...")
    
    # Test the specific query that was failing
    query_test = test_user_dashboard_query()
    
    # Simulate full dashboard access
    dashboard_test = simulate_user_dashboard_access()
    
    if query_test and dashboard_test:
        print("\n🎉 OVERALL RESULT: SUCCESS!")
        print("The database schema issue has been completely resolved.")
        print("Users should now be able to access their dashboard without errors.")
    else:
        print("\n❌ OVERALL RESULT: FAILED!")
        print("The database schema issue still needs to be addressed.")
