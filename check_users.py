import sqlite3

# Connect to the database
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Get all users
cursor.execute("SELECT * FROM users;")
users = cursor.fetchall()

print("Users in the database:")
for user in users:
    print(f"- ID: {user[0]}, Username: {user[1]}, Face Encoding Path: {user[2]}, Password Hash: {user[3]}")

conn.close()
