# show_user_table.py - Display user table data
import sqlite3
from datetime import datetime

db_path = 'instance/users.db'

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get user table data
cursor.execute("SELECT id, username, email, created_at, is_admin FROM user")
users = cursor.fetchall()

print("="*60)
print("USER TABLE DATA")
print("="*60)
print(f"{'ID':<5} {'Username':<15} {'Email':<25} {'Created At':<20} {'Admin':<6}")
print("-" * 80)

for user in users:
    id, username, email, created_at, is_admin = user
    admin_status = "Yes" if is_admin else "No"
    print(f"{id:<5} {username:<15} {email:<25} {created_at:<20} {admin_status:<6}")

print("-" * 80)
print(f"Total Users: {len(users)}")
conn.close()

input("\nPress Enter to exit...")