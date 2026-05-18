# Дизайн на Събития и Callback-и (Observer Pattern)

## Събития

| Събитие | Кога се активира | Data в EventArgs |
|---------|------------------|------------------|
| `on_low_performance` | Ученик е предсказан като "слаб" | student, prediction, confidence, avg_score |
| `on_improvement_detected` | Ученик се е подобрил спрямо преди | student, old_pred, new_pred, improvement_delta |
| `on_dropout_risk` | Ученик е "слаб" + attendance < 50% | student, attendance, avg_score, risk_level |

---

## EventArgs Клас

```python
class EventArgs:
    def __init__(self, student: Student, prediction: str = "",
                 confidence: float = 0.0, **kwargs):
        self.student = student
        self.prediction = prediction
        self.confidence = confidence
        self.timestamp = datetime.now()
        # extra kwargs stored as attributes
        for key, value in kwargs.items():
            setattr(self, key, value)
```

---

## EventDispatcher

```python
class EventDispatcher:
    def __init__(self):
        self._listeners: dict[str, list[callable]] = {}

    def subscribe(self, event_name: str, callback: callable) -> None:
        if event_name not in self._listeners:
            self._listeners[event_name] = []
        self._listeners[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: callable) -> None:
        if event_name in self._listeners:
            self._listeners[event_name].remove(callback)

    def emit(self, event_name: str, event_args: EventArgs) -> None:
        if event_name in self._listeners:
            for callback in self._listeners[event_name]:
                callback(event_args)
```

---

## Listeners (мин. 2 на събитие)

### on_low_performance

| Listener | Действие | Модул |
|----------|----------|-------|
| `log_low_performance` | Записва в log файла | FileHandler |
| `alert_console` | Принтира предупреждение в конзолата | main.py |

### on_improvement_detected

| Listener | Действие | Модул |
|----------|----------|-------|
| `log_improvement` | Записва в log файла | FileHandler |
| `save_improvement_to_db` | Записва в predictions таблица | DatabaseManager |

### on_dropout_risk

| Listener | Действие | Модул |
|----------|----------|-------|
| `log_dropout_risk` | Записва в log файла | FileHandler |
| `export_risk_report` | Генерира CSV отчет за рискови ученици | FileHandler |

---

## Примерен Flow

```
AnalyticsService.run_predictions()
  │
  ├─► model.predict(student) → "слаб"
  │
  ├─► if prediction == "слаб":
  │     dispatcher.emit("on_low_performance", EventArgs(student, "слаб", 0.85))
  │       │
  │       ├─► log_low_performance(args)  → file_handler.log("LOW: Ivan, 85%")
  │       └─► alert_console(args)        → print("⚠ Ivan is underperforming!")
  │
  ├─► if prediction == "слаб" and attendance < 0.5:
  │     dispatcher.emit("on_dropout_risk", EventArgs(student, risk="HIGH"))
  │       │
  │       ├─► log_dropout_risk(args)     → file_handler.log("RISK: Ivan, 40%")
  │       └─► export_risk_report(args)   → file_handler.save_csv(risk_data)
  │
  └─► if previous == "слаб" and new == "среден":
        dispatcher.emit("on_improvement_detected", ...)
```

---

## Регистрация на Listeners

```python
def setup_events(dispatcher: EventDispatcher, db: DatabaseManager,
                 fh: FileHandler):

    # on_low_performance — 2 listeners
    dispatcher.subscribe("on_low_performance",
        lambda args: fh.log(f"LOW: {args.student.name}, conf={args.confidence}"))
    dispatcher.subscribe("on_low_performance",
        lambda args: print(f"⚠ Внимание: {args.student.name} е с ниска успеваемост!"))

    # on_improvement_detected — 2 listeners
    dispatcher.subscribe("on_improvement_detected",
        lambda args: fh.log(f"IMPROVE: {args.student.name}"))
    dispatcher.subscribe("on_improvement_detected",
        lambda args: db.insert_prediction(args.student.id,
                                          args.prediction, args.confidence))

    # on_dropout_risk — 2 listeners
    dispatcher.subscribe("on_dropout_risk",
        lambda args: fh.log(f"DROPOUT RISK: {args.student.name}"))
    dispatcher.subscribe("on_dropout_risk",
        lambda args: export_risk_csv(args))
```
