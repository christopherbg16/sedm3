import json
import csv
import os
from datetime import datetime
from typing import Optional


class FileHandler:
    def __init__(self, log_file: str = "analytics.log"):
        self.log_file = log_file

    def save_json(self, data: list[dict] | dict, filepath: str) -> None:
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_json(self, filepath: str) -> list[dict] | dict:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_csv(self, data: list[dict], filepath: str) -> None:
        if not data:
            return
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        fieldnames = list(data[0].keys())
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)

    def load_csv(self, filepath: str) -> list[dict]:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)

    def log(self, message: str, level: str = "INFO") -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")

    def export_report(self, students: list[dict], filepath: str) -> None:
        self.save_csv(students, filepath)

    def export_ranked_csv(self, ranked: list[dict], filepath: str) -> None:
        csv_data = [
            {
                "Rank": r["rank"],
                "Name": r["name"],
                "Class": r["class"],
                "Score": r["score"],
                "Prediction": r["prediction"],
            }
            for r in ranked
        ]
        self.save_csv(csv_data, filepath)

    def export_risk_csv(self, risk_data: list[dict], filepath: str) -> None:
        self.save_csv(risk_data, filepath)

    def clear_log(self) -> None:
        if os.path.exists(self.log_file):
            open(self.log_file, "w").close()

    def import_predictions_from_csv(self, filepath: str) -> list[dict]:
        records = self.load_csv(filepath)
        for r in records:
            r["confidence"] = float(r.get("confidence", 0))
            r["avg_score"] = float(r.get("avg_score", 0))
            r["attendance_rate"] = float(r.get("attendance_rate", 0))
            r["student_id"] = int(r.get("student_id", 0))
        return records

    def export_full_predictions_csv(self, predictions: list[dict],
                                     filepath: str) -> None:
        csv_data = [
            {
                "Student ID": p["student_id"],
                "Name": p["name"],
                "Class": p["class_group"],
                "Prediction": p["prediction"],
                "Confidence": p["confidence"],
                "Avg Score": p["avg_score"],
                "Attendance Rate": p["attendance_rate"],
                "Probability_Excellent": p.get("proba", {}).get("отличен", 0),
                "Probability_Average": p.get("proba", {}).get("среден", 0),
                "Probability_Weak": p.get("proba", {}).get("слаб", 0),
            }
            for p in predictions
        ]
        self.save_csv(csv_data, filepath)

    def export_model_evaluation_csv(self, metrics: dict, filepath: str) -> None:
        flat = {
            "accuracy": metrics.get("accuracy", 0),
            "precision": metrics.get("precision", 0),
            "recall": metrics.get("recall", 0),
            "f1_score": metrics.get("f1_score", 0),
        }
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Metric", "Value"])
            for key, value in flat.items():
                writer.writerow([key, value])

    def export_feature_importances_csv(self, importances: dict,
                                        filepath: str) -> None:
        data = [
            {"feature": name, "importance": val}
            for name, val in importances.items()
        ]
        self.save_csv(data, filepath)
