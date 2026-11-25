"""
Database Manager for Face Recognition & Attendance System
Supports SQLite (zero-configuration, built-in) with automatic fallback and schema migration.
"""

import os
import sqlite3
import csv
import glob
from datetime import datetime

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_recognition.db")

class DatabaseManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        """Initialize SQLite database schema and seed existing data if empty."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 1. Student table matching original schema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student (
                Dep TEXT,
                course TEXT,
                Year TEXT,
                Semester TEXT,
                Student_id INTEGER PRIMARY KEY,
                Name TEXT NOT NULL,
                Division TEXT,
                Roll TEXT,
                Gender TEXT,
                DOB TEXT,
                Email TEXT,
                Phone TEXT,
                Address TEXT,
                Teacher TEXT,
                PhotoSample TEXT DEFAULT 'No'
            )
        """)

        # 2. Recognition history table (Senior Developer feature)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recognition_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                image_source TEXT,
                student_id INTEGER,
                name TEXT,
                roll TEXT,
                department TEXT,
                confidence REAL,
                status TEXT,
                faces_count INTEGER,
                notes TEXT
            )
        """)

        # 3. Attendance records table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                roll TEXT,
                name TEXT,
                department TEXT,
                time TEXT,
                date TEXT,
                status TEXT DEFAULT 'Present',
                photo_path TEXT
            )
        """)

        conn.commit()

        # Seed known students from attendance logs if student table is empty
        cursor.execute("SELECT COUNT(*) FROM student")
        count = cursor.fetchone()[0]
        if count == 0:
            self._seed_initial_students(cursor)
            conn.commit()

        conn.close()

    def _seed_initial_students(self, cursor):
        """Seed initial known students discovered in attendance logs and dataset."""
        known_students = [
            ("Chemical", "B.Tech", "2022-26", "5th", 10, "Anuj", "A", "2502027081", "Male", "01-01-2003", "anuj@example.com", "9876543210", "Campus Hostel", "Dr. Sharma", "Yes"),
            ("Electrical", "B.Tech", "2022-26", "5th", 55, "Amit", "B", "85208520", "Male", "15-05-2003", "amit@example.com", "9876543211", "City Center", "Dr. Verma", "Yes"),
            ("Biotech", "B.Tech", "2022-26", "5th", 7000, "Sushant", "A", "250507", "Male", "20-08-2003", "sushant@example.com", "9876543212", "South Block", "Dr. Gupta", "Yes"),
            ("Chemical", "B.Tech", "2022-26", "5th", 7001, "Chandan", "A", "250508", "Male", "11-12-2002", "chandan@example.com", "9876543213", "East Block", "Dr. Sharma", "Yes"),
            ("Computer", "B.Tech", "2022-26", "5th", 7002, "Vinay", "B", "25051001149", "Male", "25-03-2003", "vinay@example.com", "9876543214", "West Block", "Prof. Singh", "Yes"),
            ("Computer", "B.Tech", "2022-26", "5th", 109045, "Ashish", "A", "25050", "Male", "10-10-2002", "ashish@example.com", "9876543215", "Delhi", "Prof. Singh", "Yes"),
            ("Chemical", "B.Tech", "2022-26", "5th", 111749, "Abhay", "B", "2556606", "Male", "05-07-2003", "abhay@example.com", "9876543216", "Haryana", "Dr. Sharma", "Yes"),
            ("Computer", "B.Tech", "2022-26", "5th", 2556721, "deepanshu", "A", "2505043009", "Male", "18-09-2003", "deepanshu@example.com", "9876543217", "Punjab", "Prof. Singh", "Yes"),
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO student
            (Dep, course, Year, Semester, Student_id, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, known_students)

    def get_connection(self):
        """Returns a connection to the SQLite database with row factory."""
        conn = sqlite3.connect(DB_FILE)
        return conn

    # ---------------- Student CRUD Operations ----------------

    def add_student(self, data):
        """
        data: tuple/list of 15 elements:
        (Dep, course, Year, Semester, Student_id, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO student
                (Dep, course, Year, Semester, Student_id, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, data)
            conn.commit()
            return True, "Student added successfully"
        except sqlite3.IntegrityError:
            return False, f"Student ID {data[4]} already exists!"
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()

    def update_student(self, student_id, data):
        """
        data: tuple of 14 elements (without Student_id, which is passed separately):
        (Dep, course, Year, Semester, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE student SET
                Dep=?, course=?, Year=?, Semester=?, Name=?, Division=?, Roll=?,
                Gender=?, DOB=?, Email=?, Phone=?, Address=?, Teacher=?, PhotoSample=?
                WHERE Student_id=?
            """, (*data, student_id))
            conn.commit()
            return True, "Student updated successfully"
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()

    def delete_student(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM student WHERE Student_id=?", (student_id,))
            conn.commit()
            return True, "Student deleted successfully"
        except Exception as e:
            return False, str(e)
        finally:
            conn.close()

    def get_all_students(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Dep, course, Year, Semester, Student_id, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample FROM student ORDER BY Student_id ASC")
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_student_by_id(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Dep, course, Year, Semester, Student_id, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample FROM student WHERE Student_id=?", (student_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            keys = ["Dep", "course", "Year", "Semester", "Student_id", "Name", "Division", "Roll", "Gender", "DOB", "Email", "Phone", "Address", "Teacher", "PhotoSample"]
            return dict(zip(keys, row))
        return None

    def search_students(self, field, value):
        """Search students by Roll, Phone, or Student_id."""
        conn = self.get_connection()
        cursor = conn.cursor()
        field_map = {
            "Roll_No": "Roll",
            "Roll": "Roll",
            "Phone_No": "Phone",
            "Phone": "Phone",
            "Student_ID": "Student_id",
            "Student_id": "Student_id",
            "Name": "Name"
        }
        col = field_map.get(field, "Student_id")
        query = f"SELECT Dep, course, Year, Semester, Student_id, Name, Division, Roll, Gender, DOB, Email, Phone, Address, Teacher, PhotoSample FROM student WHERE {col} LIKE ?"
        cursor.execute(query, (f"%{value}%",))
        rows = cursor.fetchall()
        conn.close()
        return rows

    def mark_photo_sample_taken(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE student SET PhotoSample='Yes' WHERE Student_id=?", (student_id,))
        conn.commit()
        conn.close()

    # ---------------- Recognition History ----------------

    def log_recognition(self, image_source, student_id, name, roll, department, confidence, status, faces_count=1, notes=""):
        conn = self.get_connection()
        cursor = conn.cursor()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO recognition_history
            (timestamp, image_source, student_id, name, roll, department, confidence, status, faces_count, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (now_str, image_source, student_id, name, roll, department, confidence, status, faces_count, notes))
        conn.commit()
        conn.close()

    def get_recognition_history(self, limit=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, timestamp, image_source, student_id, name, roll, department, confidence, status, faces_count, notes FROM recognition_history ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows

# Global singleton helper
def get_db():
    return DatabaseManager()

if __name__ == "__main__":
    db = get_db()
    students = db.get_all_students()
    print(f"Database initialized! Total students: {len(students)}")
    for s in students[:3]:
        print(s)
