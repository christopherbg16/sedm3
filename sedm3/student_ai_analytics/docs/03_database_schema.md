# Схема на Базата Данни (SQLite)

## Преглед

База данни: `student_analytics.db`

Таблиците са 3 (минимум изисквани):
1. `students` — основна информация за ученици
2. `activities` — учебни активности
3. `predictions` — AI предсказания

---

## Таблица 1: students

| Колона | Тип | Constraints | Описание |
|--------|-----|-------------|----------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Уникален ID |
| name | TEXT | NOT NULL | Име на ученик |
| grade | INTEGER | NOT NULL, CHECK(1-12) | Клас (година) |
| class_group | TEXT | NOT NULL | Паралелка (A, B, C) |
| created_at | TEXT | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Дата на създаване |

```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    grade INTEGER NOT NULL CHECK(grade BETWEEN 1 AND 12),
    class_group TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

---

## Таблица 2: activities

| Колона | Тип | Constraints | Описание |
|--------|-----|-------------|----------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Уникален ID |
| student_id | INTEGER | NOT NULL, FK → students.id | Собственик |
| activity_type | TEXT | NOT NULL | homework/test/attendance/participation |
| score | REAL | NOT NULL, CHECK(>=0) | Получен резултат |
| max_score | REAL | NOT NULL, CHECK(>0) | Максимален резултат |
| weight | REAL | NOT NULL, DEFAULT 1.0 | Тежест |
| date | TEXT | NOT NULL | Дата на активността |
| completed | INTEGER | NOT NULL, DEFAULT 1 | Завършена (0/1) |

```sql
CREATE TABLE activities (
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
```

---

## Таблица 3: predictions

| Колона | Тип | Constraints | Описание |
|--------|-----|-------------|----------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Уникален ID |
| student_id | INTEGER | NOT NULL, FK → students.id | Ученик |
| prediction | TEXT | NOT NULL | слаб/среден/отличен |
| confidence | REAL | NOT NULL, CHECK(0-1) | Сигурност на модела |
| avg_score | REAL | NOT NULL | Среден резултат при предсказание |
| attendance_rate | REAL | NOT NULL | Процент посещения |
| created_at | TEXT | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Дата на предсказание |

```sql
CREATE TABLE predictions (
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
```

---

## CRUD Операции

| Операция | Студенти | Активности | Предсказания |
|----------|----------|------------|--------------|
| **Create** | insert_student() | insert_activity() | insert_prediction() |
| **Read** | get_all_students(), get_student_by_id() | get_activities_by_student() | get_predictions_by_student() |
| **Update** | update_student() | (чрез activity) | - |
| **Delete** | delete_student() | (cascade) | (cascade) |

---

## Индекси (за оптимизация)

```sql
CREATE INDEX idx_activities_student ON activities(student_id);
CREATE INDEX idx_activities_type ON activities(activity_type);
CREATE INDEX idx_predictions_student ON predictions(student_id);
CREATE INDEX idx_students_class ON students(class_group);
```
