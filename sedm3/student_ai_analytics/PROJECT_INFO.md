# PROJECT: AI Система за Анализ на Учебна Активност

## Overview
Проект за 11 клас, „Програмиране на ИИ" — ООП на Python
Продължителност: 4 седмици × 4 часа = 16 часа
Автор: krist
Проект номер: 5 (Задание 5)

## Scenario
Система, която анализира ученици и предсказва успех (слаб / среден / отличен).

## Обязателни изисквания
1. ООП — минимум 6 класа
2. Observer pattern — минимум 2 слушателя на едно събитие
3. Delegates/events (Python callbacks)
4. LINQ еквивалент — list comprehensions, map, filter, reduce, sorted, groupby
5. Файлове — JSON, CSV, логове
6. Изключения — try/except, custom exceptions
7. База данни — SQLite, минимум 3 таблици, CRUD
8. AI компонент — класификация (rule-based + ML)
9. Минимум 30 записа собствени данни

---

## Project Structure

```
student_ai_analytics/
├── docs/
│   ├── 01_project_idea.md          # Идея и описание
│   ├── 02_class_design.md          # Дизайн на класовете
│   ├── 03_database_schema.md       # Схема на БД
│   ├── 04_ai_approach.md           # AI подход
│   ├── 05_event_design.md          # Дизайн на събития
│   ├── 06_linq_analysis.md         # LINQ анализи
│   ├── 07_ai_diary.md              # AI дневник
│   └── 08_week2_summary.md         # Седмица 2 резюме
├── data/
│   └── sample_data.json            # 35 ученика, 140 активности
├── src/
│   ├── models.py                   # Student, Activity, exceptions
│   ├── event_dispatcher.py         # EventDispatcher, EventArgs
│   ├── performance_model.py        # PerformanceModel (rule-based AI)
│   ├── analytics_service.py        # AnalyticsService (LINQ)
│   ├── database_manager.py         # DatabaseManager (SQLite)
│   ├── file_handler.py             # FileHandler (JSON/CSV/log)
│   └── main.py                     # Entry point
├── analytics.log                   # Generated log
├── predictions.json                # Generated predictions
├── ranked_students.csv             # Generated rankings
├── risk_report.csv                 # Generated risk report
└── student_analytics.db            # SQLite database (generated)
```

---

## Key Classes (8 total)

| Class | File | Purpose |
|-------|------|---------|
| `Student` | models.py | Student data model with computed properties |
| `Activity` | models.py | Activity data model (homework/test/attendance/participation) |
| `PerformanceModel` | performance_model.py | Rule-based AI classifier |
| `AnalyticsService` | analytics_service.py | LINQ analysis + orchestration |
| `EventDispatcher` | event_dispatcher.py | Observer pattern implementation |
| `EventArgs` | event_dispatcher.py | Custom event data |
| `DatabaseManager` | database_manager.py | SQLite CRUD operations |
| `FileHandler` | file_handler.py | JSON/CSV/log file operations |

## Custom Exceptions
`StudentAnalyticsError`, `ModelNotTrainedError`, `StudentNotFoundError`, `InvalidDataError`, `DatabaseError`

## Events (3 events × 2 listeners each)
- `on_low_performance` → log + console alert
- `on_improvement_detected` → log + DB insert
- `on_dropout_risk` → log + CSV export

## AI Model
- Rule-based weighted score: avg_score×0.50 + attendance×100×0.30 + homework_completion×100×0.20
- Thresholds: excellent ≥ 75, average ≥ 50, weak < 50
- Also supports predict_proba (probability distribution)

---

## Weekly Plan

### Week 1 — Analysis and Design ✅ DONE
Delivered:
- Project idea document
- Class design (8 classes)
- Database schema (3 tables: students, activities, predictions)
- AI approach document
- Event/callback design
- LINQ analysis design
- AI diary template
- Sample data (35 students, 140 activities)

### Week 2 — OOP + Events ✅ DONE
Delivered:
- All 8 classes implemented
- Observer pattern with 3 events, 6 listeners
- Callback functions
- Rule-based AI model (rule-based AI)
- Primary logic (load data, predict, analyze)
- SQLite database with CRUD
- File handling (JSON, CSV, logs)
- LINQ equivalents (sorted, filter, groupby, reduce, map)
- Generated reports and exports

### Week 3 — AI + Data + DB (TODO)
Planned:
- Replace rule-based AI with scikit-learn DecisionTreeClassifier
- Train model on sample data
- Evaluate model (accuracy, precision, recall, F1)
- Feature importance analysis
- Save/load model (pickle/json)
- More database operations (queries, joins)
- File operations (export predictions, import data)
- Python analysis with pandas/matplotlib (optional)

### Week 4 — Finalization (TODO)
Planned:
- Polish and fix bugs
- Final presentation slides
- AI demonstration
- Model explanation
- Limitations and errors discussion
- Complete AI diary
- Documentation
- Live demo: change parameters and re-predict

---

## How to Run
```bash
cd student_ai_analytics/src
python main.py
```

## Key Dependencies
- Python 3.10+ (built-in: sqlite3, json, csv, datetime, itertools, functools)
- Week 3: scikit-learn >= 1.0 (for ML model)
- Optional: pandas, matplotlib (for analysis)

---

## What to Remember When Continuing
1. All code is in `student_ai_analytics/src/`
2. Documentation is in `student_ai_analytics/docs/`
3. Sample data is in `student_ai_analytics/data/sample_data.json`
4. The AI model is currently rule-based — needs to be upgraded to scikit-learn in Week 3
5. The database is SQLite (`student_analytics.db` in `src/` after running)
6. All 8 classes are implemented and working
7. Observer pattern is working with 3 events and 6 listeners
8. LINQ analyses use: sorted(), filter(), groupby(), reduce(), map(), list comprehensions
