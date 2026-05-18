from datetime import datetime
from typing import Callable, Any, Optional
from models import Student


EVENT_LOW_PERFORMANCE = "on_low_performance"
EVENT_IMPROVEMENT = "on_improvement_detected"
EVENT_DROPOUT_RISK = "on_dropout_risk"


class EventArgs:
    def __init__(self, student: Student, prediction: str = "",
                 confidence: float = 0.0, **kwargs):
        self.student = student
        self.prediction = prediction
        self.confidence = confidence
        self.timestamp = datetime.now()
        for key, value in kwargs.items():
            setattr(self, key, value)

    def __repr__(self):
        return (f"EventArgs(student='{self.student.name}', "
                f"prediction='{self.prediction}', "
                f"confidence={self.confidence:.2f})")


class EventDispatcher:
    def __init__(self):
        self._listeners: dict[str, list[Callable]] = {}

    def subscribe(self, event_name: str, callback: Callable) -> None:
        if event_name not in self._listeners:
            self._listeners[event_name] = []
        self._listeners[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: Callable) -> None:
        if event_name in self._listeners:
            try:
                self._listeners[event_name].remove(callback)
            except ValueError:
                pass

    def emit(self, event_name: str, event_args: EventArgs) -> None:
        if event_name in self._listeners:
            for callback in self._listeners[event_name]:
                try:
                    callback(event_args)
                except Exception as e:
                    print(f"[EventDispatcher] Error in listener for '{event_name}': {e}")

    def get_event_names(self) -> list[str]:
        return list(self._listeners.keys())

    def get_listener_count(self, event_name: str) -> int:
        return len(self._listeners.get(event_name, []))

    def __repr__(self):
        counts = {k: len(v) for k, v in self._listeners.items()}
        return f"EventDispatcher(events={counts})"
