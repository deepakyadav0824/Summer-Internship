import sqlite3
from config import DATABASE_PATH

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

def add_column(column_sql):
    try:
        cursor.execute(f"ALTER TABLE movies ADD COLUMN {column_sql}")
        print(f"Added: {column_sql}")
    except sqlite3.OperationalError:
        print(f"Already exists: {column_sql}")

add_column("language TEXT")
add_column("duration TEXT")
add_column("rating REAL")
add_column("description TEXT")

conn.commit()
conn.close()

print("Database upgrade completed successfully!")