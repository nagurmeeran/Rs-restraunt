import sqlite3
import os

DB_PATH = 'users.db'

def update_db():
    if not os.path.exists(DB_PATH):
        print("Database not found. Make sure app.py has run once.")
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Check if status column already exists
        cursor.execute("PRAGMA table_info(orders)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'status' not in columns:
            print("Adding status column to orders table...")
            cursor.execute("ALTER TABLE orders ADD COLUMN status TEXT DEFAULT 'Processing'")
            conn.commit()
            print("Database updated successfully!")
        else:
            print("Status column already exists. Database is up to date.")
    except Exception as e:
        print(f"Error updating database: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    update_db()
