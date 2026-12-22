
import sqlite3

def connect():
    return sqlite3.connect("students.db")

def create_table():
    db = connect()
    cursor = db.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        course TEXT,
        phone TEXT,
        email TEXT
    )
    """)

    db.commit()
    db.close()

def add_student(name, course, phone, email):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO students(name,course,phone,email) VALUES(?,?,?,?)",
        (name, course, phone, email)
    )

    db.commit()
    db.close()

def get_students():
    db = connect()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    data = cursor.fetchall()

    db.close()
    return data

def search_student(keyword):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ?",
        (f"%{keyword}%",)
    )

    data = cursor.fetchall()
    db.close()
    return data

def update_student(student_id, name, course, phone, email):
    db = connect()
    cursor = db.cursor()

    cursor.execute("""
    UPDATE students
    SET name=?, course=?, phone=?, email=?
    WHERE id=?
    """, (name, course, phone, email, student_id))

    db.commit()
    db.close()

def delete_student(student_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (student_id,)
    )

    db.commit()
    db.close()

create_table()
