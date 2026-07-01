
import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

# -------------------------
# Students Table
# -------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS students(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    student_name TEXT NOT NULL,

    roll_number INTEGER UNIQUE,

    course TEXT,

    marks INTEGER,

    photo TEXT

)
""")

# -------------------------
# Users Table
# -------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL

)
""")

# -------------------------
# Default Admin User
# -------------------------

cursor.execute("""
INSERT OR IGNORE INTO users
(username, password)
VALUES (?, ?)
""", ("admin", generate_password_hash("admin123")))

conn.commit()
conn.close()

print("Database and tables created successfully!")
