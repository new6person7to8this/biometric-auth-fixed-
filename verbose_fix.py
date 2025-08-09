import sqlite3
import sys
import traceback

print("Starting database fix...")
print(f"Python version: {sys.version}")

try:
    print("Connecting to database...")
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    print("Connected successfully!")
    
    # Check if users table exists
    print("Checking if users table exists...")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    table_exists = cursor.fetchone()
    print(f"Users table exists: {table_exists is not None}")
    
    if not table_exists:
        print("Creating users table...")
        cursor.execute('''
            CREATE TABLE users (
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
        print("Users table created!")
    else:
        print("Users table already exists, checking schema...")
        
        # Get current columns
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        existing_columns = [col[1] for col in columns]
        print(f"Existing columns: {existing_columns}")
        
        # Add missing columns
        required_columns = ['full_name', 'email', 'phone']
        for col in required_columns:
            if col not in existing_columns:
                print(f"Adding missing column: {col}")
                try:
                    cursor.execute(f"ALTER TABLE users ADD COLUMN {col} TEXT")
                    print(f"Successfully added {col}")
                except Exception as e:
                    print(f"Error adding {col}: {e}")
            else:
                print(f"Column {col} already exists")
    
    # Commit changes
    conn.commit()
    print("Changes committed!")
    
    # Test the problematic query
    print("Testing the problematic query...")
    cursor.execute('SELECT full_name, email, phone FROM users WHERE username = ?', ('test',))
    print("Query executed successfully!")
    
    # Show final schema
    print("Final schema:")
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    conn.close()
    print("Database connection closed.")
    print("SUCCESS: Database schema fixed!")
    
except Exception as e:
    print(f"ERROR: {e}")
    print("Traceback:")
    traceback.print_exc()
