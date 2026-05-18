import sqlite3
from typing import Optional
from models import Student, Activity, DatabaseError


class DatabaseManager:
    def __init__(self, db_path: str = "student_analytics.db"):
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self) -> None:
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.connection.execute("PRAGMA foreign_keys = ON")
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to connect to database: {e}")

    def disconnect(self) -> None:
        if self.connection:
            self.connection.close()
            self.connection = None

    def create_tables(self) -> None:
        if not self.connection:
            raise DatabaseError("Not connected to database")

        try:
            self.connection.executescript("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    grade INTEGER NOT NULL CHECK(grade BETWEEN 1 AND 12),
                    class_group TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    activity_type TEXT NOT NULL CHECK(activity_type IN
                        ('homework', 'test', 'attendance', 'participation')),
                    score REAL NOT NULL CHECK(score >= 0),
                    max_score REAL NOT NULL CHECK(max_score > 0),
                    weight REAL NOT NULL DEFAULT 1.0,
                    date TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    prediction TEXT NOT NULL CHECK(prediction IN
                        ('слаб', 'среден', 'отличен')),
                    confidence REAL NOT NULL CHECK(confidence BETWEEN 0 AND 1),
                    avg_score REAL NOT NULL,
                    attendance_rate REAL NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_activities_student ON activities(student_id);
                CREATE INDEX IF NOT EXISTS idx_activities_type ON activities(activity_type);
                CREATE INDEX IF NOT EXISTS idx_predictions_student ON predictions(student_id);
                CREATE INDEX IF NOT EXISTS idx_students_class ON students(class_group);
            """)
            self.connection.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to create tables: {e}")

    def insert_student(self, student: Student) -> int:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(
                "INSERT INTO students (id, name, grade, class_group, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (student.id, student.name, student.grade, student.class_group,
                 student.created_at)
            )
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to insert student: {e}")

    def insert_activity(self, activity: Activity) -> int:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(
                "INSERT INTO activities (student_id, activity_type, score, max_score, "
                "weight, date, completed) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (activity.student_id, activity.activity_type, activity.score,
                 activity.max_score, activity.weight, activity.date,
                 1 if activity.completed else 0)
            )
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to insert activity: {e}")

    def insert_prediction(self, student_id: int, prediction: str,
                          confidence: float, avg_score: float = 0.0,
                          attendance_rate: float = 0.0) -> int:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(
                "INSERT INTO predictions (student_id, prediction, confidence, "
                "avg_score, attendance_rate) VALUES (?, ?, ?, ?, ?)",
                (student_id, prediction, confidence, avg_score, attendance_rate)
            )
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to insert prediction: {e}")

    def get_all_students(self) -> list[Student]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("SELECT * FROM students")
            rows = cursor.fetchall()
            students = []
            for row in rows:
                students.append(Student(
                    id=row[0], name=row[1], grade=row[2],
                    class_group=row[3], created_at=row[4]
                ))
            return students
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get students: {e}")

    def get_student_by_id(self, student_id: int) -> Optional[Student]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(
                "SELECT * FROM students WHERE id = ?", (student_id,))
            row = cursor.fetchone()
            if row:
                return Student(
                    id=row[0], name=row[1], grade=row[2],
                    class_group=row[3], created_at=row[4]
                )
            return None
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get student: {e}")

    def get_activities_by_student(self, student_id: int) -> list[Activity]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(
                "SELECT * FROM activities WHERE student_id = ?", (student_id,))
            rows = cursor.fetchall()
            return [
                Activity(
                    id=row[0], student_id=row[1], activity_type=row[2],
                    score=row[3], max_score=row[4], weight=row[5],
                    date=row[6], completed=bool(row[7])
                )
                for row in rows
            ]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get activities: {e}")

    def get_predictions_by_student(self, student_id: int) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(
                "SELECT * FROM predictions WHERE student_id = ?", (student_id,))
            rows = cursor.fetchall()
            return [
                {
                    "id": row[0], "student_id": row[1],
                    "prediction": row[2], "confidence": row[3],
                    "avg_score": row[4], "attendance_rate": row[5],
                    "created_at": row[6],
                }
                for row in rows
            ]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get predictions: {e}")

    def update_student(self, student: Student) -> None:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            self.connection.execute(
                "UPDATE students SET name = ?, grade = ?, class_group = ? "
                "WHERE id = ?",
                (student.name, student.grade, student.class_group, student.id)
            )
            self.connection.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update student: {e}")

    def delete_student(self, student_id: int) -> None:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            self.connection.execute(
                "DELETE FROM students WHERE id = ?", (student_id,))
            self.connection.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to delete student: {e}")

    def save_all_students(self, students: list[Student]) -> None:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            for student in students:
                self.connection.execute(
                    "INSERT OR REPLACE INTO students "
                    "(id, name, grade, class_group, created_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (student.id, student.name, student.grade,
                     student.class_group, student.created_at)
                )
                for activity in student.activities:
                    self.connection.execute(
                        "INSERT OR REPLACE INTO activities "
                        "(id, student_id, activity_type, score, max_score, "
                        "weight, date, completed) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (activity.id, activity.student_id, activity.activity_type,
                         activity.score, activity.max_score, activity.weight,
                         activity.date, 1 if activity.completed else 0)
                    )
            self.connection.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save students: {e}")

    def get_students_with_predictions(self) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("""
                SELECT
                    s.id, s.name, s.grade, s.class_group,
                    p.prediction, p.confidence, p.avg_score,
                    p.attendance_rate, p.created_at as predicted_at
                FROM students s
                LEFT JOIN predictions p ON s.id = p.student_id
                ORDER BY s.name
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get students with predictions: {e}")

    def get_students_with_latest_prediction(self) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("""
                SELECT
                    s.id, s.name, s.grade, s.class_group,
                    p.prediction, p.confidence,
                    p.avg_score, p.attendance_rate
                FROM students s
                LEFT JOIN (
                    SELECT student_id, prediction, confidence,
                           avg_score, attendance_rate,
                           ROW_NUMBER() OVER (
                               PARTITION BY student_id ORDER BY created_at DESC
                           ) as rn
                    FROM predictions
                ) p ON s.id = p.student_id AND p.rn = 1
                ORDER BY s.class_group, s.name
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get latest predictions: {e}")

    def get_prediction_summary(self) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("""
                SELECT
                    prediction,
                    COUNT(*) as count,
                    ROUND(AVG(confidence), 4) as avg_confidence,
                    ROUND(AVG(avg_score), 2) as avg_score,
                    ROUND(AVG(attendance_rate), 4) as avg_attendance
                FROM predictions
                GROUP BY prediction
                ORDER BY count DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get prediction summary: {e}")

    def get_class_performance_stats(self) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("""
                SELECT
                    s.class_group,
                    COUNT(DISTINCT s.id) as student_count,
                    ROUND(AVG(a.score * 100.0 / a.max_score), 2) as avg_score,
                    ROUND(SUM(CASE WHEN a.activity_type = 'attendance'
                              THEN a.score ELSE 0 END) * 100.0 /
                          NULLIF(SUM(CASE WHEN a.activity_type = 'attendance'
                              THEN a.max_score ELSE 0 END), 0), 2) as attendance_pct,
                    ROUND(SUM(CASE WHEN a.activity_type = 'homework' AND a.completed
                              THEN 1 ELSE 0 END) * 100.0 /
                          NULLIF(SUM(CASE WHEN a.activity_type = 'homework'
                              THEN 1 ELSE 0 END), 0), 2) as homework_completion_pct
                FROM students s
                JOIN activities a ON s.id = a.student_id
                GROUP BY s.class_group
                ORDER BY avg_score DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get class performance stats: {e}")

    def get_students_by_criteria(self, min_score: float = 0.0,
                                  min_attendance: float = 0.0) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("""
                SELECT
                    s.id, s.name, s.grade, s.class_group,
                    ROUND(AVG(CASE WHEN a.activity_type != 'attendance'
                              THEN a.score * 100.0 / a.max_score END), 2) as avg_score,
                    ROUND(SUM(CASE WHEN a.activity_type = 'attendance'
                              THEN a.score ELSE 0 END) * 100.0 /
                          NULLIF(SUM(CASE WHEN a.activity_type = 'attendance'
                              THEN a.max_score ELSE 0 END), 0), 2) as attendance_pct
                FROM students s
                JOIN activities a ON s.id = a.student_id
                GROUP BY s.id
                HAVING avg_score >= ? AND attendance_pct >= ?
                ORDER BY avg_score DESC
            """, (min_score, min_attendance))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to query students by criteria: {e}")

    def get_grade_summary(self) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute("""
                SELECT
                    s.grade,
                    COUNT(DISTINCT s.id) as student_count,
                    COUNT(DISTINCT s.class_group) as class_count,
                    ROUND(AVG(p.avg_score), 2) as avg_predicted_score
                FROM students s
                LEFT JOIN predictions p ON s.id = p.student_id
                GROUP BY s.grade
                ORDER BY s.grade
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get grade summary: {e}")

    def execute_custom_query(self, query: str, params: tuple = ()) -> list[dict]:
        if not self.connection:
            raise DatabaseError("Not connected to database")
        try:
            cursor = self.connection.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Custom query failed: {e}")
