import sqlite3
import os

DATABASE = 'database.db'

def fix_users_table_schema():
    """Fix the users table schema by adding missing columns"""
    
    print("=== FIXING USERS TABLE SCHEMA ===")
    
    if not os.path.exists(DATABASE):
        print(f"Database {DATABASE} does not exist. Creating new database...")
        # Import and run init_db to create the database with correct schema
        from app import init_db
        init_db()
        print("Database created successfully with correct schema.")
        return True
    
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Check current schema
        print("Checking current users table schema...")
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        
        existing_columns = [col[1] for col in columns]
        print(f"Existing columns: {existing_columns}")
        
        # Define required columns
        required_columns = {
            'full_name': 'TEXT',
            'email': 'TEXT', 
            'phone': 'TEXT'
        }
        
        # Add missing columns
        columns_added = []
        for column_name, column_type in required_columns.items():
            if column_name not in existing_columns:
                try:
                    alter_sql = f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"
                    cursor.execute(alter_sql)
                    columns_added.append(column_name)
                    print(f"✅ Added column: {column_name}")
                except sqlite3.OperationalError as e:
                    print(f"❌ Error adding column {column_name}: {e}")
            else:
                print(f"ℹ️  Column {column_name} already exists")
        
        # Commit changes
        conn.commit()
        
        # Verify the fix
        print("\nVerifying updated schema...")
        cursor.execute("PRAGMA table_info(users)")
        updated_columns = cursor.fetchall()
        
        print("Updated users table schema:")
        for col in updated_columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Test the problematic query
        print("\nTesting the problematic query...")
        try:
            cursor.execute('SELECT full_name, email, phone FROM users LIMIT 1')
            print("✅ Query executed successfully - schema fix complete!")
        except sqlite3.OperationalError as e:
            print(f"❌ Query still failing: {e}")
            return False
        
        conn.close()
        
        if columns_added:
            print(f"\n🎉 Successfully added {len(columns_added)} missing columns: {', '.join(columns_added)}")
        else:
            print("\n✅ All required columns were already present")
        
        return True
        
    except Exception as e:
        print(f"❌ Error fixing database schema: {e}")
        return False

def test_user_dashboard_query():
    """Test the specific query that was failing"""
    
    print("\n=== TESTING USER DASHBOARD QUERY ===")
    
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Test with a sample username (if any users exist)
        cursor.execute('SELECT username FROM users LIMIT 1')
        sample_user = cursor.fetchone()
        
        if sample_user:
            username = sample_user[0]
            print(f"Testing query with user: {username}")
            
            cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', (username,))
            result = cursor.fetchone()
            
            print(f"Query result: {result}")
            print("✅ User dashboard query test passed!")
        else:
            print("No users found in database - testing query structure only")
            cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', ('test_user',))
            print("✅ Query structure test passed!")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ User dashboard query test failed: {e}")
        return False

if __name__ == "__main__":
    print("Starting database schema fix...")
    
    # Fix the schema
    schema_fixed = fix_users_table_schema()
    
    if schema_fixed:
        # Test the fix
        test_passed = test_user_dashboard_query()
        
        if test_passed:
            print("\n🎉 DATABASE SCHEMA FIX COMPLETED SUCCESSFULLY!")
            print("The user dashboard should now work without errors.")
        else:
            print("\n❌ Schema fix completed but tests failed.")
    else:
        print("\n❌ Failed to fix database schema.")
