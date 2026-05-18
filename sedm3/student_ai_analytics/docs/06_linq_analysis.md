# LINQ-Еквивалент Анализи в Python

## Изисквани Анализи

### 1. Топ Ученици (Top Students)

**LINQ еквивалент:** `OrderByDescending().Take(n)`
**Python:** `sorted() + slicing` или list comprehension

```python
def get_top_students(students: list[Student], n: int = 10) -> list[Student]:
    # Сортиране по среден резултат (низходящо) и вземане на топ N
    return sorted(students, key=lambda s: s.get_average_score(), reverse=True)[:n]
```

**Допълнително с filter:**
```python
# Топ ученици които са завършили всички активности
top_complete = [
    s for s in sorted(students, key=lambda s: s.get_average_score(), reverse=True)[:n]
    if s.get_completion_rate() == 1.0
]
```

---

### 2. Ученици в Риск (At-Risk Students)

**LINQ еквивалент:** `Where(x => condition)`
**Python:** `filter()` или list comprehension

```python
def get_at_risk_students(students: list[Student]) -> list[Student]:
    # Ученици със среден резултат < 50% ИЛИ посещаемост < 60%
    return [
        s for s in students
        if s.get_average_score() < 50 or s.get_attendance_rate() < 0.6
    ]
```

**С map за трансформация:**
```python
# Връща dict с име и risk score
risk_data = list(map(
    lambda s: {"name": s.name, "risk_score": calculate_risk(s)},
    filter(lambda s: s.get_average_score() < 50, students)
))
```

---

### 3. Групиране по Клас (Group by Class)

**LINQ еквивалент:** `GroupBy(x => x.class_group)`
**Python:** `itertools.groupby` или dict comprehension

```python
from itertools import groupby

def group_by_class(students: list[Student]) -> dict[str, list[Student]]:
    # Трябва да е сортирано преди groupby
    sorted_students = sorted(students, key=lambda s: s.class_group)
    result = {}
    for key, group in groupby(sorted_students, key=lambda s: s.class_group):
        result[key] = list(group)
    return result
```

**С dict comprehension (по-питоничен):**
```python
def group_by_class_simple(students: list[Student]) -> dict[str, list[Student]]:
    groups = {}
    for s in students:
        groups.setdefault(s.class_group, []).append(s)
    return groups
```

---

## Допълнителни LINQ Анализи

### 4. Статистики по Клас

```python
def get_class_statistics(students: list[Student]) -> dict[str, dict]:
    grouped = group_by_class(students)
    return {
        class_group: {
            "count": len(group),
            "avg_score": sum(s.get_average_score() for s in group) / len(group),
            "avg_attendance": sum(s.get_attendance_rate() for s in group) / len(group),
            "excellent_count": len([s for s in group if s.get_average_score() >= 75]),
            "at_risk_count": len([s for s in group if s.get_average_score() < 50]),
        }
        for class_group, group in grouped.items()
    }
```

### 5. Reduce — Общ Среден Успех

```python
from functools import reduce

def overall_average(students: list[Student]) -> float:
    total = reduce(
        lambda acc, s: acc + s.get_average_score(),
        students, 0
    )
    return total / len(students) if students else 0
```

### 6. Филтриране по Тип Активност

```python
def get_students_by_activity_type(students: list[Student],
                                   activity_type: str) -> list[Student]:
    # Ученици които имат поне една активност от дадения тип
    return [
        s for s in students
        if any(a.activity_type == activity_type for a in s.activities)
    ]
```

### 7. Ранглиста (Ranked List)

```python
def get_ranked_students(students: list[Student]) -> list[dict]:
    sorted_s = sorted(students, key=lambda s: s.get_average_score(), reverse=True)
    return [
        {"rank": i + 1, "name": s.name, "score": s.get_average_score(),
         "class": s.class_group}
        for i, s in enumerate(sorted_s)
    ]
```

---

## Summary на Използваните Python Конструкции

| LINQ операция | Python еквивалент | Използван в |
|---------------|-------------------|-------------|
| Where() | `filter()` / list comprehension | Ученици в риск |
| OrderBy() | `sorted(key=)` | Топ ученици, ранглиста |
| OrderByDescending() | `sorted(key=, reverse=True)` | Топ ученици |
| Take() | `[:n]` slicing | Топ N |
| GroupBy() | `itertools.groupby` / dict | Групиране по клас |
| Select() | `map()` / list comprehension | Трансформация |
| Aggregate() | `functools.reduce()` | Общ среден успех |
| Any() | `any()` | Филтър по активност |
| Count() | `len()` | Статистики |
| Average() | `sum()/len()` | Статистики |
