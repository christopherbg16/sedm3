# Седмица 3 — AI + Data + DB

## Предадени компоненти

### ML модел (DecisionTreeClassifier)

- **Библиотека:** scikit-learn (`sklearn.tree.DecisionTreeClassifier`)
- **Хиперпараметри:** `random_state=42`, `max_depth=5`, `class_weight="balanced"`
- **Train/Test split:** 80/20, stratify, `random_state=42`
- **Pseudo-labels:** Генерирани от rule-based модела (expert knowledge)

### Метрики

| Метрика | Стойност |
|---------|----------|
| Accuracy | 0.8571 |
| Precision (weighted) | 0.7619 |
| Recall (weighted) | 0.8571 |
| F1-Score (weighted) | 0.8000 |

### Feature Importance

| Feature | Importance |
|---------|-----------|
| `test_average` | 0.5000 |
| `participation_rate` | 0.5000 |
| `avg_score` | 0.0000 |
| `attendance_rate` | 0.0000 |
| `homework_completion_rate` | 0.0000 |

### Сравнение: Rule-based vs ML

- **Съвпадение:** 34/35 (97.1%)
- Само едно разминаване: Ния Стоянова — rule-based = "среден", ML = "слаб"

### Запазване/Зареждане на модел

- **Pickle:** `decision_tree_model.pkl` — целият обучен модел
- **JSON:** `decision_tree_model.json` — конфигурация на модела

### Разширени заявки към базата данни

| Метод | Описание |
|-------|----------|
| `get_students_with_predictions()` | JOIN students + predictions |
| `get_students_with_latest_prediction()` | Latest prediction per student (window function) |
| `get_prediction_summary()` | GROUP BY с AVG агрегация |
| `get_class_performance_stats()` | JOIN + multiple aggregations |
| `get_students_by_criteria()` | Филтриране с HAVING (min_score, min_attendance) |
| `get_grade_summary()` | Обобщение по клас/паралелка |

### Файлови операции

| Метод | Файл |
|-------|------|
| `export_full_predictions_csv()` | `ml_predictions.csv` |
| `export_model_evaluation_csv()` | `model_evaluation.csv` |
| `export_feature_importances_csv()` | `feature_importances.csv` |

### Първична логика (15 стъпки)

1. Зареждане на 35 ученика от JSON
2. Запазване в SQLite (students, activities, predictions)
3. Rule-based предсказания с Observer събития
4. Запис на предсказания в БД
5. LINQ анализи (top, filter, groupby, reduce)
6. Експорт на rule-based резултати (JSON, CSV)
7. Обучение на DecisionTreeClassifier
8. Оценка на модела (accuracy, precision, recall, F1)
9. Feature importance анализ
10. Сравнение Rule-based vs ML
11. Запазване на модел с pickle
12. Зареждане на модел от pickle (верификация)
13. Разширени SQL заявки (JOIN, GROUP BY, филтриране)
14. Експорт на ML резултати в CSV
15. Observer pattern — 3 събития, 6 listeners
