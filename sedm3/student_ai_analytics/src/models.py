from datetime import datetime
from typing import Optional


class StudentAnalyticsError(Exception):
    pass


class ModelNotTrainedError(StudentAnalyticsError):
    pass


class StudentNotFoundError(StudentAnalyticsError):
    pass


class InvalidDataError(StudentAnalyticsError):
    pass


class DatabaseError(StudentAnalyticsError):
    pass


class Activity:
    def __init__(self, id: int, student_id: int, activity_type: str,
                 score: float, max_score: float, weight: float = 1.0,
                 date: Optional[str] = None, completed: bool = True):
        if activity_type not in ("homework", "test", "attendance", "participation"):
            raise InvalidDataError(f"Invalid activity type: {activity_type}")
        if score < 0:
            raise InvalidDataError("Score cannot be negative")
        if max_score <= 0:
            raise InvalidDataError("Max score must be positive")

        self.id = id
        self.student_id = student_id
        self.activity_type = activity_type
        self.score = score
        self.max_score = max_score
        self.weight = weight
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.completed = completed

    def get_percentage(self) -> float:
        return (self.score / self.max_score) * 100 if self.max_score > 0 else 0.0

    def weighted_score(self) -> float:
        return self.get_percentage() * self.weight

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "activity_type": self.activity_type,
            "score": self.score,
            "max_score": self.max_score,
            "weight": self.weight,
            "date": self.date,
            "completed": self.completed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Activity":
        return cls(
            id=data["id"],
            student_id=data["student_id"],
            activity_type=data["activity_type"],
            score=data["score"],
            max_score=data["max_score"],
            weight=data.get("weight", 1.0),
            date=data.get("date"),
            completed=data.get("completed", True),
        )

    def __repr__(self):
        return (f"Activity(id={self.id}, type={self.activity_type}, "
                f"score={self.score}/{self.max_score})")


class Student:
    def __init__(self, id: int, name: str, grade: int, class_group: str,
                 created_at: Optional[str] = None):
        if not name.strip():
            raise InvalidDataError("Student name cannot be empty")
        if not (1 <= grade <= 12):
            raise InvalidDataError("Grade must be between 1 and 12")

        self.id = id
        self.name = name
        self.grade = grade
        self.class_group = class_group
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activities: list[Activity] = []

    def add_activity(self, activity: Activity) -> None:
        if activity.student_id != self.id:
            raise InvalidDataError(
                f"Activity student_id ({activity.student_id}) "
                f"does not match student id ({self.id})")
        self.activities.append(activity)

    def get_average_score(self) -> float:
        score_activities = [
            a for a in self.activities if a.activity_type != "attendance"
        ]
        if not score_activities:
            return 0.0
        total = sum(a.get_percentage() for a in score_activities)
        return total / len(score_activities)

    def get_attendance_rate(self) -> float:
        attendance_activities = [
            a for a in self.activities if a.activity_type == "attendance"
        ]
        if not attendance_activities:
            return 0.0
        return sum(a.get_percentage() / 100 for a in attendance_activities) / len(attendance_activities)

    def get_homework_completion_rate(self) -> float:
        homeworks = [a for a in self.activities if a.activity_type == "homework"]
        if not homeworks:
            return 0.0
        completed = sum(1 for a in homeworks if a.completed)
        return completed / len(homeworks)

    def get_test_average(self) -> float:
        tests = [a for a in self.activities if a.activity_type == "test"]
        if not tests:
            return 0.0
        return sum(a.get_percentage() for a in tests) / len(tests)

    def get_participation_average(self) -> float:
        participations = [a for a in self.activities if a.activity_type == "participation"]
        if not participations:
            return 0.0
        return sum(a.get_percentage() for a in participations) / len(participations)

    def get_completion_rate(self) -> float:
        if not self.activities:
            return 0.0
        completed = sum(1 for a in self.activities if a.completed)
        return completed / len(self.activities)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "grade": self.grade,
            "class_group": self.class_group,
            "created_at": self.created_at,
            "activities": [a.to_dict() for a in self.activities],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        student = cls(
            id=data["id"],
            name=data["name"],
            grade=data["grade"],
            class_group=data["class_group"],
            created_at=data.get("created_at"),
        )
        for act_data in data.get("activities", []):
            student.add_activity(Activity.from_dict(act_data))
        return student

    def __repr__(self):
        return (f"Student(id={self.id}, name='{self.name}', "
                f"grade={self.grade}, class='{self.class_group}')")
