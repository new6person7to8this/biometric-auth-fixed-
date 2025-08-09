import sqlite3

def fix_database():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Add missing columns one by one
    columns_to_add = [
        ('full_name', 'TEXT'),
        ('email', 'TEXT'),
        ('phone', 'TEXT')
    ]
    
    for column_name, column_type in columns_to_add:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}")
            print(f"Added column: {column_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"Column {column_name} already exists")
            else:
                print(f"Error adding {column_name}: {e}")
    
    conn.commit()
    
    # Test the query
    try:
        cursor.execute('SELECT full_name, email, phone FROM users LIMIT 1')
        print("SUCCESS: Query works now!")
    except Exception as e:
        print(f"Query still fails: {e}")
    
    conn.close()

if __name__ == "__main__":
    fix_database()
