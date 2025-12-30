import sqlite3

DB_NAME = "university.db"

# GLOBAL CONNECTION (simple + safe for GUI)
conn = sqlite3.connect(DB_NAME)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

DEPARTMENTS = ["AES", "USNC", "RASD"]


def init_database():

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Department(
        department_id INTEGER PRIMARY KEY AUTOINCREMENT,
        department_name TEXT UNIQUE NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Student(
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT,
        last_name TEXT,
        gender TEXT,
        date_of_birth TEXT,
        email TEXT UNIQUE,
        department_name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Teacher(
        teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT,
        last_name TEXT,
        email TEXT UNIQUE,
        department_name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Course(
        course_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_name TEXT,
        credit INTEGER,
        department_name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Enrollment(
        enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        course_id INTEGER,
        enrollment_date TEXT,
        FOREIGN KEY(student_id) REFERENCES Student(student_id),
        FOREIGN KEY(course_id) REFERENCES Course(course_id)
    )
    """)

    # Insert departments
    for d in DEPARTMENTS:
        cursor.execute("INSERT OR IGNORE INTO Department(department_name) VALUES(?)", (d,))

    # Teachers
    cursor.execute("""
    INSERT OR IGNORE INTO Teacher(first_name,last_name,email,department_name)
    VALUES ('M','M','hxc@gmail.com','AES')
    """)

    cursor.execute("""
    INSERT OR IGNORE INTO Teacher(first_name,last_name,email,department_name)
    VALUES ('Y','M','yml@gmail.com','USNC')
    """)

    # Course
    cursor.execute("""
    INSERT OR IGNORE INTO Course(course_name,credit,department_name)
    VALUES('Database Systems',3,'AES')
    """)

    conn.commit()
