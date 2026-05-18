from itertools import groupby
from functools import reduce
from typing import Optional
from models import Student
from performance_model import PerformanceModel
from event_dispatcher import EventDispatcher, EventArgs, EVENT_LOW_PERFORMANCE, EVENT_IMPROVEMENT, EVENT_DROPOUT_RISK


class AnalyticsService:
    def __init__(self, model: PerformanceModel,
                 event_dispatcher: EventDispatcher):
        self.students: list[Student] = []
        self.model = model
        self.dispatcher = event_dispatcher
        self._predictions: dict[int, str] = {}

    def load_data(self, students: list[Student]) -> None:
        self.students = students

    def run_predictions(self) -> list[dict]:
        results = []
        for student in self.students:
            prediction = self.model.predict(student)
            proba = self.model.predict_proba(student)
            previous = self.model.get_previous_prediction(student.id)

            self._predictions[student.id] = prediction

            result = {
                "student_id": student.id,
                "name": student.name,
                "class_group": student.class_group,
                "prediction": prediction,
                "confidence": proba.get(prediction, 0.0),
                "avg_score": round(student.get_average_score(), 2),
                "attendance_rate": round(student.get_attendance_rate(), 2),
                "proba": proba,
            }
            results.append(result)

            if prediction == "слаб":
                self.dispatcher.emit(
                    EVENT_LOW_PERFORMANCE,
                    EventArgs(student, prediction,
                              confidence=proba.get(prediction, 0.0)))

                if student.get_attendance_rate() < 0.5:
                    self.dispatcher.emit(
                        EVENT_DROPOUT_RISK,
                        EventArgs(student, prediction,
                                  confidence=proba.get(prediction, 0.0),
                                  risk_level="HIGH"))

            if (previous == "слаб" and prediction in ("среден", "отличен")) or \
               (previous == "среден" and prediction == "отличен"):
                self.dispatcher.emit(
                    EVENT_IMPROVEMENT,
                    EventArgs(student, prediction,
                              confidence=proba.get(prediction, 0.0),
                              old_prediction=previous,
                              new_prediction=prediction))

        return results

    def get_top_students(self, n: int = 10) -> list[Student]:
        return sorted(
            self.students,
            key=lambda s: s.get_average_score(),
            reverse=True
        )[:n]

    def get_at_risk_students(self) -> list[Student]:
        return [
            s for s in self.students
            if s.get_average_score() < 50 or s.get_attendance_rate() < 0.6
        ]

    def group_by_class(self) -> dict[str, list[Student]]:
        groups: dict[str, list[Student]] = {}
        for s in self.students:
            groups.setdefault(s.class_group, []).append(s)
        return groups

    def get_class_statistics(self) -> dict[str, dict]:
        grouped = self.group_by_class()
        stats = {}
        for class_group, students in grouped.items():
            scores = [s.get_average_score() for s in students]
            attendances = [s.get_attendance_rate() for s in students]
            avg_score = sum(scores) / len(scores) if scores else 0
            avg_attendance = sum(attendances) / len(attendances) if attendances else 0
            excellent = len([s for s in students if s.get_average_score() >= 75])
            at_risk = len([s for s in students if s.get_average_score() < 50])

            stats[class_group] = {
                "count": len(students),
                "avg_score": round(avg_score, 2),
                "avg_attendance": round(avg_attendance, 2),
                "excellent_count": excellent,
                "at_risk_count": at_risk,
            }
        return stats

    def overall_average(self) -> float:
        if not self.students:
            return 0.0
        total = reduce(
            lambda acc, s: acc + s.get_average_score(),
            self.students, 0
        )
        return total / len(self.students)

    def get_ranked_students(self) -> list[dict]:
        sorted_students = sorted(
            self.students, key=lambda s: s.get_average_score(), reverse=True
        )
        return [
            {
                "rank": i + 1,
                "name": s.name,
                "score": round(s.get_average_score(), 2),
                "class": s.class_group,
                "prediction": self._predictions.get(s.id, "N/A"),
            }
            for i, s in enumerate(sorted_students)
        ]

    def get_students_by_activity_type(self, activity_type: str) -> list[Student]:
        return [
            s for s in self.students
            if any(a.activity_type == activity_type for a in s.activities)
        ]

    def generate_report(self) -> str:
        stats = self.get_class_statistics()
        ranked = self.get_ranked_students()
        at_risk = self.get_at_risk_students()

        lines = [
            "=" * 60,
            "  REPORT — AI Student Analytics",
            "=" * 60,
            f"\nTotal students: {len(self.students)}",
            f"Overall average score: {self.overall_average():.2f}%",
            f"\n--- CLASS STATISTICS ---",
        ]

        for class_group, stat in sorted(stats.items()):
            lines.append(
                f"\n  Class {class_group}: {stat['count']} students | "
                f"Avg: {stat['avg_score']}% | "
                f"Att: {stat['avg_attendance']*100:.0f}% | "
                f"Excellent: {stat['excellent_count']} | "
                f"At Risk: {stat['at_risk_count']}"
            )

        lines.append(f"\n--- TOP 5 STUDENTS ---")
        for r in ranked[:5]:
            lines.append(
                f"  #{r['rank']} {r['name']} ({r['class']}) — "
                f"{r['score']}% [{r['prediction']}]"
            )

        lines.append(f"\n--- AT RISK STUDENTS ({len(at_risk)}) ---")
        for s in at_risk:
            lines.append(
                f"  ! {s.name} ({s.class_group}) — "
                f"Score: {s.get_average_score():.1f}%, "
                f"Attendance: {s.get_attendance_rate()*100:.0f}%"
            )

        lines.append("=" * 60)
        return "\n".join(lines)
