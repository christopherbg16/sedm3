import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')

from models import Student, Activity, StudentAnalyticsError
from event_dispatcher import (
    EventDispatcher, EventArgs,
    EVENT_LOW_PERFORMANCE, EVENT_IMPROVEMENT, EVENT_DROPOUT_RISK
)
from performance_model import PerformanceModel
from analytics_service import AnalyticsService
from database_manager import DatabaseManager
from file_handler import FileHandler

ML_MODEL_PATH = "decision_tree_model.pkl"


def log_low_performance(args: EventArgs):
    file_handler.log(
        f"LOW PERFORMANCE: {args.student.name} (ID={args.student.id}) "
        f"predicted='{args.prediction}' confidence={args.confidence:.2f} "
        f"avg_score={args.student.get_average_score():.1f}%"
    )


def alert_console(args: EventArgs):
    print(f"  ⚠ {args.student.name} ({args.student.class_group}) "
          f"- ниска успеваемост! ({args.confidence:.0%})")


def log_improvement(args: EventArgs):
    old = getattr(args, "old_prediction", "unknown")
    new = getattr(args, "new_prediction", args.prediction)
    file_handler.log(
        f"IMPROVEMENT: {args.student.name} (ID={args.student.id}) "
        f"improved from '{old}' to '{new}'"
    )


def save_improvement_to_db(args: EventArgs):
    db.insert_prediction(
        args.student.id, args.prediction, args.confidence,
        args.student.get_average_score(),
        args.student.get_attendance_rate()
    )


def log_dropout_risk(args: EventArgs):
    risk = getattr(args, "risk_level", "UNKNOWN")
    file_handler.log(
        f"DROPOUT RISK [{risk}]: {args.student.name} (ID={args.student.id}) "
        f"attendance={args.student.get_attendance_rate()*100:.0f}%"
    )


def export_risk_csv(args: EventArgs):
    risk_data = [{
        "student_id": args.student.id,
        "name": args.student.name,
        "class_group": args.student.class_group,
        "avg_score": round(args.student.get_average_score(), 2),
        "attendance_rate": round(args.student.get_attendance_rate(), 2),
        "risk_level": getattr(args, "risk_level", "HIGH"),
        "timestamp": args.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
    }]
    file_handler.save_csv(risk_data, "risk_report.csv")


def load_sample_data(fh: FileHandler) -> list[Student]:
    data = fh.load_json("../data/sample_data.json")
    students = []
    for entry in data:
        student_data = entry["student"].copy()
        activities = []
        for act in entry["activities"]:
            act_with_student = act.copy()
            act_with_student["student_id"] = student_data["id"]
            activities.append(act_with_student)
        student_data["activities"] = activities
        student = Student.from_dict(student_data)
        students.append(student)
    return students


def display_prediction_summary(predictions: list[dict]):
    counts = {"отличен": 0, "среден": 0, "слаб": 0}
    for p in predictions:
        pred = p["prediction"]
        if pred in counts:
            counts[pred] += 1
    total = len(predictions)
    print(f"    Общо: {total} | Отлични: {counts['отличен']} "
          f"({counts['отличен']/total*100:.0f}%) | "
          f"Средни: {counts['среден']} ({counts['среден']/total*100:.0f}%) | "
          f"Слаби: {counts['слаб']} ({counts['слаб']/total*100:.0f}%)")


def main():
    global file_handler, db

    print("=" * 60)
    print("  AI Система за Анализ на Учебна Активност")
    print("  Седмица 3 — AI + Data + DB")
    print("=" * 60)

    file_handler = FileHandler(log_file="analytics.log")
    file_handler.clear_log()
    file_handler.log("=== Седмица 3 стартирана ===")

    db = DatabaseManager(db_path="student_analytics.db")
    db.connect()
    db.create_tables()

    rule_model = PerformanceModel()
    ml_model = PerformanceModel()
    dispatcher = EventDispatcher()

    dispatcher.subscribe(EVENT_LOW_PERFORMANCE, log_low_performance)
    dispatcher.subscribe(EVENT_LOW_PERFORMANCE, alert_console)
    dispatcher.subscribe(EVENT_IMPROVEMENT, log_improvement)
    dispatcher.subscribe(EVENT_IMPROVEMENT, save_improvement_to_db)
    dispatcher.subscribe(EVENT_DROPOUT_RISK, log_dropout_risk)
    dispatcher.subscribe(EVENT_DROPOUT_RISK, export_risk_csv)

    print("\n[1] Зареждане на данни...")
    students = load_sample_data(file_handler)
    print(f"  Заредени {len(students)} ученика")

    print("\n[2] Запазване в база данни...")
    db.save_all_students(students)
    print("  Данните са запазени в student_analytics.db")

    analytics = AnalyticsService(rule_model, dispatcher)
    analytics.load_data(students)

    print("\n[3] Rule-based AI предсказания...")
    predictions = analytics.run_predictions()
    display_prediction_summary(predictions)

    print("\n[4] Запис на предсказания в БД...")
    for p in predictions:
        db.insert_prediction(
            p["student_id"], p["prediction"], p["confidence"],
            p["avg_score"], p["attendance_rate"]
        )
    print("  Предсказанията са записани")

    print("\n[5] LINQ Анализи...")
    print("\n  --- Топ 5 ученика ---")
    top = analytics.get_top_students(5)
    for i, s in enumerate(top, 1):
        print(f"    #{i} {s.name} ({s.class_group}) — {s.get_average_score():.1f}%")

    print("\n  --- Ученици в риск ---")
    at_risk = analytics.get_at_risk_students()
    print(f"  Намерени {len(at_risk)} ученика в риск:")
    for s in at_risk:
        print(f"    ! {s.name} ({s.class_group}) — "
              f"Score: {s.get_average_score():.1f}%, "
              f"Attendance: {s.get_attendance_rate()*100:.0f}%")

    print("\n  --- Статистики по клас ---")
    stats = analytics.get_class_statistics()
    for class_group, stat in sorted(stats.items()):
        print(f"    {class_group}: avg={stat['avg_score']}%, "
              f"att={stat['avg_attendance']*100:.0f}%, "
              f"excellent={stat['excellent_count']}, "
              f"risk={stat['at_risk_count']}")

    print("\n[6] Експорт на rule-based файлове...")
    file_handler.save_json(
        [p for p in predictions], "predictions.json"
    )
    print("  Запазен predictions.json")
    ranked = analytics.get_ranked_students()
    file_handler.export_ranked_csv(ranked, "ranked_students.csv")
    print("  Запазен ranked_students.csv")

    dispatcher.unsubscribe(EVENT_LOW_PERFORMANCE, alert_console)

    print("\n" + "=" * 60)
    print("  --- СЕДМИЦА 3: ML МОДЕЛ (DecisionTreeClassifier) ---")
    print("=" * 60)

    print("\n[7] Обучение на ML модел...")
    labels = [rule_model.predict(s) for s in students]
    metrics = ml_model.train(students, labels)
    print(f"  Моделът е обучен успешно")
    print(f"  Обучителни данни: {len(students)} ученика (80/20 split)")

    print("\n[8] Оценка на ML модела:")
    print(f"  Accuracy:  {metrics['accuracy']:.4f}")
    print(f"  Precision: {metrics['precision']:.4f}")
    print(f"  Recall:    {metrics['recall']:.4f}")
    print(f"  F1-Score:  {metrics['f1_score']:.4f}")
    print(f"\n  Classification Report:")
    print(f"  {metrics['classification_report']}")
    print(f"  Confusion Matrix:")
    cm = metrics['confusion_matrix']
    print(f"    [слаб, среден, отличен]")
    for i, label in enumerate(["слаб", "среден", "отличен"]):
        print(f"    {label}: {cm[i]}")

    print("\n[9] Feature Importance Analysis:")
    importances = ml_model.get_feature_importances()
    for feature, imp in importances.items():
        bar = "#" * int(imp * 40)
        print(f"    {feature:30s} {imp:.4f}  {bar}")

    print("\n[10] Сравнение: Rule-based vs ML...")
    print(f"  {'Име':20s} {'Клас':6s} {'Rule':10s} {'ML':10s} {'Съвпадение':12s}")
    print(f"  {'-'*58}")

    analytics_ml = AnalyticsService(ml_model, dispatcher)
    analytics_ml.load_data(students)
    ml_predictions = analytics_ml.run_predictions()

    match_count = 0
    for rb, ml_pred in zip(predictions, ml_predictions):
        match = "✓" if rb["prediction"] == ml_pred["prediction"] else "✗"
        if rb["prediction"] == ml_pred["prediction"]:
            match_count += 1
        print(f"  {rb['name']:20s} {rb['class_group']:6s} "
              f"{rb['prediction']:10s} {ml_pred['prediction']:10s} {match:12s}")

    match_pct = match_count / len(predictions) * 100
    print(f"\n  Съвпадение: {match_count}/{len(predictions)} ({match_pct:.1f}%)")

    print("\n[11] Запазване на ML модел (pickle)...")
    ml_model.save_model(ML_MODEL_PATH)
    print(f"  Моделът е запазен като {ML_MODEL_PATH}")
    print(f"  Конфигурация: {ML_MODEL_PATH.replace('.pkl', '.json')}")

    print("\n[12] Зареждане на ML модел от pickle...")
    loaded_model = PerformanceModel()
    loaded_model.load_model(ML_MODEL_PATH)
    print(f"  Моделът е зареден: {loaded_model}")

    analytics_loaded = AnalyticsService(loaded_model, dispatcher)
    analytics_loaded.load_data(students)
    loaded_preds = analytics_loaded.run_predictions()
    loaded_match = sum(
        1 for a, b in zip(predictions, loaded_preds)
        if a["prediction"] == b["prediction"]
    )
    print(f"  Зареденият модел съвпада в {loaded_match}/{len(predictions)} случая")

    print("\n[13] Разширени заявки към базата данни...")
    print("\n  --- Студенти с предсказания (JOIN) ---")
    students_with_preds = db.get_students_with_predictions()
    print(f"  Намерени {len(students_with_preds)} записа с JOIN")

    print("\n  --- Статистики на предсказанията (GROUP BY) ---")
    pred_summary = db.get_prediction_summary()
    for row in pred_summary:
        print(f"    {row['prediction']}: {row['count']} ученика, "
              f"avg_confidence={row['avg_confidence']:.2f}, "
              f"avg_score={row['avg_score']}%")

    print("\n  --- Статистики по клас (JOIN + агрегация) ---")
    class_stats = db.get_class_performance_stats()
    for row in class_stats:
        print(f"    Клас {row['class_group']}: {row['student_count']} ученика, "
              f"avg={row['avg_score']}%, "
              f"attendance={row['attendance_pct']}%, "
              f"homework={row['homework_completion_pct']}%")

    print("\n  --- Филтриране по критерии ---")
    filtered = db.get_students_by_criteria(min_score=70, min_attendance=80)
    print(f"  Ученици с avg_score>=70% и attendance>=80%: {len(filtered)}")
    for row in filtered[:5]:
        print(f"    {row['name']} ({row['class_group']}) — "
              f"score={row['avg_score']}%, att={row['attendance_pct']}%")

    print("\n  --- Обобщение по класове (GRADE) ---")
    grade_summary = db.get_grade_summary()
    for row in grade_summary:
        print(f"    {row['grade']} клас: {row['student_count']} ученика, "
              f"{row['class_count']} паралелки, "
              f"avg_pred_score={row['avg_predicted_score']}%")

    print("\n[14] Експорт на ML резултати...")
    file_handler.export_full_predictions_csv(
        ml_predictions, "ml_predictions.csv"
    )
    print("  Запазен ml_predictions.csv")

    file_handler.export_model_evaluation_csv(
        metrics, "model_evaluation.csv"
    )
    print("  Запазен model_evaluation.csv")

    file_handler.export_feature_importances_csv(
        importances, "feature_importances.csv"
    )
    print("  Запазен feature_importances.csv")

    file_handler.log("=== Седмица 3 завършена ===")
    print(f"\n  Логове: analytics.log")

    print("\n[15] Observer Pattern — регистрирани събития:")
    print(f"  {dispatcher}")

    file_handler.log(
        f"Week3: ML model accuracy={metrics['accuracy']:.4f}, "
        f"f1={metrics['f1_score']:.4f}, "
        f"features={importances}"
    )

    db.disconnect()

    print("\n" + "=" * 60)
    print("  Седмица 3 завършена успешно!")
    print("  - DecisionTreeClassifier обучен и оценен")
    print("  - Feature importance анализ")
    print("  - Модел запазен/зареден с pickle")
    print("  - Разширени SQL заявки (JOIN, GROUP BY, агрегация)")
    print("  - Експорт на ML резултати в CSV")
    print("=" * 60)


if __name__ == "__main__":
    main()
