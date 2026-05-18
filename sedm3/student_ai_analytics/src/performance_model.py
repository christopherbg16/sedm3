import json
import pickle
import os
from typing import Optional
import numpy as np
from models import Student


class PerformanceModel:
    THRESHOLD_EXCELLENT = 75
    THRESHOLD_AVERAGE = 50

    WEIGHT_AVG_SCORE = 0.50
    WEIGHT_ATTENDANCE = 0.30
    WEIGHT_HOMEWORK = 0.20

    def __init__(self):
        self.is_trained = False
        self.model_type = "rule-based"
        self.feature_names = [
            "avg_score", "attendance_rate", "homework_completion_rate",
            "test_average", "participation_rate"
        ]
        self._prediction_history: dict[int, str] = {}
        self._ml_model = None
        self._feature_importances = None
        self._label_encoder = {"слаб": 0, "среден": 1, "отличен": 2}
        self._reverse_labels = {0: "слаб", 1: "среден", 2: "отличен"}
        self._X_test = None
        self._y_test = None

    def extract_features(self, student: Student) -> list[float]:
        return [
            student.get_average_score(),
            student.get_attendance_rate(),
            student.get_homework_completion_rate(),
            student.get_test_average(),
            student.get_participation_average(),
        ]

    def _rule_based_predict(self, student: Student) -> str:
        avg_score = student.get_average_score()
        attendance = student.get_attendance_rate()
        homework_completion = student.get_homework_completion_rate()

        weighted_score = (
            avg_score * self.WEIGHT_AVG_SCORE
            + attendance * 100 * self.WEIGHT_ATTENDANCE
            + homework_completion * 100 * self.WEIGHT_HOMEWORK
        )

        if weighted_score >= self.THRESHOLD_EXCELLENT:
            return "отличен"
        elif weighted_score >= self.THRESHOLD_AVERAGE:
            return "среден"
        return "слаб"

    def predict(self, student: Student) -> str:
        if self.model_type == "ml" and self._ml_model is not None:
            features = np.array([self.extract_features(student)])
            pred_idx = int(self._ml_model.predict(features)[0])
            prediction = self._reverse_labels[pred_idx]
        else:
            prediction = self._rule_based_predict(student)

        self._prediction_history[student.id] = prediction
        return prediction

    def predict_proba(self, student: Student) -> dict[str, float]:
        if self.model_type == "ml" and self._ml_model is not None:
            features = np.array([self.extract_features(student)])
            proba_array = self._ml_model.predict_proba(features)[0]
            return {
                self._reverse_labels[i]: round(float(proba_array[i]), 3)
                for i in range(len(proba_array))
            }

        avg_score = student.get_average_score()
        attendance = student.get_attendance_rate()
        homework_completion = student.get_homework_completion_rate()

        weighted_score = (
            avg_score * self.WEIGHT_AVG_SCORE
            + attendance * 100 * self.WEIGHT_ATTENDANCE
            + homework_completion * 100 * self.WEIGHT_HOMEWORK
        )

        dist_excellent = max(0, min(1, (weighted_score - self.THRESHOLD_EXCELLENT) / 25))
        dist_average = max(0, min(1, 1 - abs(weighted_score - 62.5) / 25))
        dist_weak = max(0, min(1, (self.THRESHOLD_AVERAGE - weighted_score) / 25))

        total = dist_excellent + dist_average + dist_weak
        if total == 0:
            total = 1.0

        return {
            "отличен": round(dist_excellent / total, 3),
            "среден": round(dist_average / total, 3),
            "слаб": round(dist_weak / total, 3),
        }

    def get_previous_prediction(self, student_id: int) -> Optional[str]:
        return self._prediction_history.get(student_id)

    def train(self, students: list[Student],
              labels: Optional[list[str]] = None) -> dict:
        from sklearn.model_selection import train_test_split
        from sklearn.tree import DecisionTreeClassifier

        if labels is None:
            labels = [self._rule_based_predict(s) for s in students]

        X = np.array([self.extract_features(s) for s in students])
        y = np.array([self._label_encoder[l] for l in labels])

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        self._ml_model = DecisionTreeClassifier(
            random_state=42, max_depth=5,
            class_weight="balanced"
        )
        self._ml_model.fit(X_train, y_train)

        self._feature_importances = {
            name: round(float(imp), 4)
            for name, imp in zip(self.feature_names, self._ml_model.feature_importances_)
        }

        self._X_test = X_test
        self._y_test = y_test
        self.is_trained = True
        self.model_type = "ml"

        return self.evaluate()

    def evaluate(self) -> dict:
        if self._ml_model is None or self._X_test is None:
            return {"error": "Model not trained yet"}

        from sklearn.metrics import (
            accuracy_score, precision_score, recall_score, f1_score,
            classification_report, confusion_matrix
        )

        y_pred = self._ml_model.predict(self._X_test)

        return {
            "accuracy": round(float(accuracy_score(self._y_test, y_pred)), 4),
            "precision": round(float(precision_score(
                self._y_test, y_pred, average="weighted", zero_division=0)), 4),
            "recall": round(float(recall_score(
                self._y_test, y_pred, average="weighted", zero_division=0)), 4),
            "f1_score": round(float(f1_score(
                self._y_test, y_pred, average="weighted", zero_division=0)), 4),
            "classification_report": classification_report(
                self._y_test, y_pred,
                target_names=["слаб", "среден", "отличен"],
                zero_division=0
            ),
            "confusion_matrix": confusion_matrix(self._y_test, y_pred).tolist(),
        }

    def get_feature_importances(self) -> dict:
        if self._feature_importances is None:
            return {}
        return dict(sorted(
            self._feature_importances.items(),
            key=lambda x: x[1], reverse=True
        ))

    def save_model(self, path: str) -> None:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

        config_path = path.replace(".pkl", ".json")
        config = {
            "model_type": self.model_type,
            "is_trained": self.is_trained,
            "feature_names": self.feature_names,
            "threshold_excellent": self.THRESHOLD_EXCELLENT,
            "threshold_average": self.THRESHOLD_AVERAGE,
        }
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

        if self._ml_model:
            with open(path, "wb") as f:
                pickle.dump(self._ml_model, f)

    def load_model(self, path: str) -> None:
        if path.endswith(".pkl"):
            with open(path, "rb") as f:
                self._ml_model = pickle.load(f)
            self.is_trained = True
            self.model_type = "ml"
            self._feature_importances = {
                name: round(float(imp), 4)
                for name, imp in zip(self.feature_names, self._ml_model.feature_importances_)
            }
        else:
            with open(path, "r", encoding="utf-8") as f:
                config = json.load(f)
            self.THRESHOLD_EXCELLENT = config["threshold_excellent"]
            self.THRESHOLD_AVERAGE = config["threshold_average"]
            self.model_type = config.get("model_type", "rule-based")
            self.is_trained = config.get("is_trained", True)

    def __repr__(self):
        return (f"PerformanceModel(type='{self.model_type}', "
                f"trained={self.is_trained})")
