# show_db_schema.py - Display database schema without DB Browser
import sqlite3
import os

db_path = 'instance/users.db'

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    print("Please run the app first to create database")
    exit()

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("="*60)
print("DATABASE SCHEMA - LoanPredict Pro")
print("="*60)

for table in tables:
    table_name = table[0]
    print(f"\n📋 TABLE: {table_name}")
    print("-" * 40)
    
    # Get table schema
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    
    for col in columns:
        col_id, col_name, col_type, not_null, default_val, is_pk = col
        pk_marker = "🔑 PRIMARY KEY" if is_pk else ""
        null_marker = "NOT NULL" if not_null else ""
        print(f"   ├── {col_name} ({col_type}) {pk_marker} {null_marker}".strip())
    
    # Get row count
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"\n   📊 Row count: {count}")

conn.close()

print("\n" + "="*60)
input("Press Enter to exit...")