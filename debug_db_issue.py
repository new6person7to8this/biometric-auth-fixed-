import sqlite3
import sys

def debug_database():
    try:
        print("=== DATABASE DEBUG ===")
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Check if users table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        table_exists = cursor.fetchone()
        print(f"Users table exists: {table_exists is not None}")
        
        if table_exists:
            # Get table schema
            cursor.execute("PRAGMA table_info(users)")
            columns = cursor.fetchall()
            print("\nUsers table columns:")
            column_names = []
            for col in columns:
                column_names.append(col[1])
                print(f"  - {col[1]} ({col[2]})")
            
            # Check if full_name column exists
            has_full_name = 'full_name' in column_names
            print(f"\nHas 'full_name' column: {has_full_name}")
            
            # Show sample data
            cursor.execute("SELECT * FROM users LIMIT 1")
            sample = cursor.fetchone()
            if sample:
                print("\nSample user data:")
                for i, col_name in enumerate(column_names):
                    value = sample[i] if i < len(sample) else 'N/A'
                    print(f"  {col_name}: {value}")
            else:
                print("\nNo users in database")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error debugging database: {e}")
        return False

if __name__ == "__main__":
    debug_database()
