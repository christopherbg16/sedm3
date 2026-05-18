# AI Подход и Алгоритъм

## Цел

Класификация на ученици в 3 категории според учебната им активност:
- **слаб** (underperforming) — риск от отпадане или ниски резултати
- **среден** (average) — нормална успеваемост
- **отличен** (excellent) — високи резултати и активност

---

## Подход: Двуетапен

### Етап 1: Rule-Based AI (първоначална версия)

Използва прозрачни правила за класификация:

```
function classify(student):
    avg_score = student.get_average_score()
    attendance = student.get_attendance_rate()
    homework_completion = student.get_homework_completion_rate()

    weighted = (avg_score * 0.5) + (attendance * 30 * 0.3) + (homework_completion * 100 * 0.2)

    if weighted >= 75:
        return "отличен"
    elif weighted >= 50:
        return "среден"
    else:
        return "слаб"
```

**Предимства:**
- Напълно обясним (no black box)
- Не изисква тренировъчни данни
- Лесен за промяна и демонстрация

### Етап 2: ML Модел (scikit-learn)

Използва Decision Tree Classifier:

```python
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

features = [avg_score, attendance_rate, homework_completion_rate,
            test_average, participation_rate, activity_count]

# Label encoding: слаб=0, среден=1, отличен=2
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
```

**Предимства:**
- По-точен при повече данни
- Автоматично открива pattern-и
- Feature importance за обяснение

---

## Feature Engineering

| Feature | Изчисление | Обхват |
|---------|------------|--------|
| avg_score | Средно от всички активности | 0-100 |
| attendance_rate | % присъствени активности | 0.0-1.0 |
| homework_completion | % завършени домашни | 0.0-1.0 |
| test_average | Средно от тестове | 0-100 |
| participation_rate | % участия в час | 0.0-1.0 |
| activity_count | Брой общо активности | 0+ |

---

## Оценка на Модела

| Метрика | Описание | Цел |
|---------|----------|-----|
| Accuracy | % правилни предсказания | > 75% |
| Precision | Точност на положителните | > 70% |
| Recall | Покритие на класовете | > 70% |
| F1-Score | Хармонично средно | > 70% |

---

## Ограничения

1. **Малък dataset** — само 30+ записа; моделът може да overfit-не
2. **Субективни граници** — правилата за rule-based са зададени ръчно
3. **Липса на исторически данни** — няма предишни семестри за валидация
4. **Прости features** — не включва социални/емоционални фактори
5. **Статичен модел** — не се адаптира в реално време

---

## AI Дневник (какво ще се попълва)

| Дата | Действие | Библиотека | Резултат |
|------|----------|------------|----------|
| Седмица 3 | Създаване на rule-based класификатор | - | Базова логика |
| Седмица 3 | Трениране на Decision Tree | scikit-learn | Модел с X% accuracy |
| Седмица 4 | Оценка и tuning | sklearn.metrics | Подобрение до Y% |
| Седмица 4 | Feature importance анализ | sklearn.tree | Топ 3 features |

---

## Как Моделът Ще Бъде Обяснен при Защита

1. **Показване на входните данни** — кои features се използват
2. **Демонстрация на предсказание** — live въвеждане на ученик → резултат
3. **Обяснение на решението**:
   - Rule-based: показване на формулата и изчисленията
   - ML: feature importance от Decision Tree
4. **Live промяна** — промяна на теглата/параметрите и повторно предсказание
5. **Показване на грешките** — кои ученици са сбъркани и защо
