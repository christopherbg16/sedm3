# Дизайн на Класовете

## Преглед

Проектът съдържа 8 класа, които покриват всички задължителни изисквания:

```
┌─────────────────────────────────────────────────────────┐
│                    EventDispatcher                       │
│  + subscribe(event, callback)                            │
│  + unsubscribe(event, callback)                          │
│  + emit(event, event_args)                               │
└───────┬──────────────────────┬──────────────────┬────────┘
        │                      │                  │
        ▼                      ▼                  ▼
┌───────────────┐    ┌──────────────────┐   ┌──────────────┐
│  Student      │    │ PerformanceModel │   │  DatabaseMgr │
│  + add_act()  │    │ + train()        │   │ + create()   │
│  + get_avg()  │    │ + predict()      │   │ + read()     │
│  + to_dict()  │    │ + evaluate()     │   │ + update()   │
└───────┬───────┘    └────────┬─────────┘   │ + delete()   │
        │                     │             └──────┬───────┘
        ▼                     ▼                    │
┌───────────────┐    ┌──────────────────┐          │
│  Activity     │    │ AnalyticsService │          │
│  + score()    │    │ + top_students() │          │
│  + is_complete│    │ + at_risk()      │◄─────────┘
└───────────────┘    │ + group_by_cls() │
                     └──────────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ FileHandler  │
                     │ + save_json()│
                     │ + save_csv() │
                     │ + log()      │
                     └──────────────┘
```

---

## 1. Student (Модел — данни)

Представя ученик с неговите основни данни и активност.

```python
class Student:
    id: int
    name: str
    grade: int           # клас (8, 9, 10, 11, 12)
    class_group: str     # паралелка (A, B, C)
    activities: list[Activity]
    created_at: datetime

    def add_activity(activity: Activity) -> None
    def get_average_score() -> float
    def get_attendance_rate() -> float
    def to_dict() -> dict
    @classmethod from_dict(data: dict) -> Student
```

---

## 2. Activity (Модел — данни)

Представя една учебна активност.

```python
class Activity:
    id: int
    student_id: int
    activity_type: str   # "homework", "test", "attendance", "participation"
    score: float         # 0-100
    max_score: float
    weight: float        # тежест за изчисление
    date: datetime
    completed: bool

    def get_percentage() -> float
    def weighted_score() -> float
    def to_dict() -> dict
    @classmethod from_dict(data: dict) -> Activity
```

---

## 3. PerformanceModel (AI/ML логика)

Класификационен модел за предсказване на успеваемост.

```python
class PerformanceModel:
    model: object          # scikit-learn модел или rule-based
    is_trained: bool
    feature_names: list[str]

    def extract_features(student: Student) -> list[float]
    def train(students: list[Student]) -> None
    def predict(student: Student) -> str     # "слаб" | "среден" | "отличен"
    def predict_proba(student: Student) -> dict[str, float]
    def evaluate(test_data: list) -> dict    # accuracy, precision, recall
    def save_model(path: str) -> None
    def load_model(path: str) -> None
```

**AI подход:** Използва комбинация от:
- Rule-based система (първоначална версия)
- Decision Tree / Random Forest (scikit-learn)
- Features: avg_score, attendance_rate, homework_completion, test_avg, participation_avg

---

## 4. AnalyticsService (Контролер/мениджър + LINQ анализи)

Основният сервис за анализи и LINQ-еквивалентни операции.

```python
class AnalyticsService:
    students: list[Student]
    model: PerformanceModel
    event_dispatcher: EventDispatcher

    def load_data(students: list[Student]) -> None
    def run_predictions() -> list[dict]
    def get_top_students(n: int = 10) -> list[Student]          # LINQ: top
    def get_at_risk_students() -> list[Student]                 # LINQ: filter
    def group_by_class() -> dict[str, list[Student]]            # LINQ: groupby
    def get_class_statistics() -> dict[str, dict]
    def generate_report() -> str
    def trigger_events(predictions: list[dict]) -> None
```

---

## 5. EventDispatcher (Събития/наблюдение)

Реализира Observer pattern за събития.

```python
class EventArgs:
    student: Student
    prediction: str
    confidence: float
    timestamp: datetime

class EventDispatcher:
    _listeners: dict[str, list[callable]]

    def subscribe(event_name: str, callback: callable) -> None
    def unsubscribe(event_name: str, callback: callable) -> None
    def emit(event_name: str, event_args: EventArgs) -> None
    def get_event_names() -> list[str]

# Събития:
EVENT_LOW_PERFORMANCE    = "on_low_performance"
EVENT_IMPROVEMENT        = "on_improvement_detected"
EVENT_DROPOUT_RISK       = "on_dropout_risk"
```

**Listeners (мин. 2 на събитие):**
- `on_low_performance`: логване в файл + изпращане на предупреждение (конзола)
- `on_improvement_detected`: запис в БД + логване
- `on_dropout_risk`: логване + генериране на CSV отчет

---

## 6. DatabaseManager (Работа с база данни)

Управление на SQLite база данни с CRUD операции.

```python
class DatabaseManager:
    connection: sqlite3.Connection
    db_path: str

    def connect() -> None
    def disconnect() -> None
    def create_tables() -> None
    def insert_student(student: Student) -> int
    def insert_activity(activity: Activity) -> int
    def insert_prediction(student_id: int, prediction: str, confidence: float) -> int
    def get_all_students() -> list[Student]
    def get_student_by_id(id: int) -> Student
    def get_activities_by_student(student_id: int) -> list[Activity]
    def get_predictions_by_student(student_id: int) -> list[dict]
    def update_student(student: Student) -> None
    def delete_student(id: int) -> None
    def save_all_students(students: list[Student]) -> None
```

---

## 7. FileHandler (Работа с файлове)

Запис и четене на JSON, CSV и логове.

```python
class FileHandler:
    log_file: str

    def save_json(data: list[dict], filepath: str) -> None
    def load_json(filepath: str) -> list[dict]
    def save_csv(data: list[dict], filepath: str) -> None
    def load_csv(filepath: str) -> list[dict]
    def log(message: str, level: str = "INFO") -> None
    def export_report(students: list[Student], filepath: str) -> None
```

---

## 8. Custom Exceptions

```python
class StudentAnalyticsError(Exception)
class ModelNotTrainedError(StudentAnalyticsError)
class StudentNotFoundError(StudentAnalyticsError)
class InvalidDataError(StudentAnalyticsError)
class DatabaseError(StudentAnalyticsError)
```

---

## Комуникация между обекти

```
main.py
  │
  ├─► DatabaseManager ───► зарежда students + activities от SQLite
  │
  ├─► FileHandler ───────► зарежда/записва JSON/CSV + логва
  │
  ├─► EventDispatcher ◄── регистрира callback-и (listeners)
  │       │
  │       ├─► log_low_performance()   [FileHandler]
  │       ├─► alert_console()          [конзола]
  │       └─► export_risk_csv()        [FileHandler]
  │
  ├─► PerformanceModel ──► тренира се с данни, предсказва
  │
  └─► AnalyticsService ──► използва всички компоненти
          │
          ├─► LINQ анализи (top, filter, groupby)
          ├─► извиква PerformanceModel.predict()
          └─► emit() събития през EventDispatcher
```
