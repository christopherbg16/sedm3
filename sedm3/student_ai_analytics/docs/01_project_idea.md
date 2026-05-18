# Проект: AI Система за Анализ на Учебна Активност

## Идея

Система, която анализира учебната активност на ученици и предсказва техния успех.
Приложението събира данни за активността на учениците (посещаемост, домашни, тестове,
участие в час) и използва AI модел, за да класифицира учениците в три категории:
- **слаб** (underperforming)
- **среден** (average)
- **отличен** (excellent)

Системата генерира събития при откритие на ниска успеваемост, подобрение или риск от отпадане,
които се обработват от наблюдатели (Observer pattern).

## Цели

1. Проследяване на учебната активност на ученици
2. Предсказване на бъдещ успех чрез ML модел
3. Генериране на анализи и отчети
4. Ранно предупреждение за ученици в риск

## Технологии

- Python 3.x
- SQLite за база данни
- scikit-learn за ML класификация (или rule-based AI като алтернатива)
- JSON/CSV за файлови операции
- Observer pattern за събития
- List comprehensions, map, filter, sorted, groupby за LINQ-еквивалент

## Структура на проекта

```
student_ai_analytics/
├── docs/                          # Документация (Седмица 1)
│   ├── 01_project_idea.md         # Идея и описание
│   ├── 02_class_design.md         # Дизайн на класовете
│   ├── 03_database_schema.md      # Схема на базата данни
│   ├── 04_ai_approach.md          # AI подход и алгоритъм
│   ├── 05_event_design.md         # Дизайн на събития и callbacks
│   ├── 06_linq_analysis.md        # LINQ-еквивалент анализи
│   └── 07_ai_diary.md             # AI дневник
├── data/                          # Данни
│   └── sample_data.json           # Примерни данни (30+ записа)
├── src/                           # Изходен код (Седмици 2-4)
│   ├── models.py                  # Student, Activity, Prediction
│   ├── performance_model.py       # PerformanceModel (AI/ML)
│   ├── analytics_service.py       # AnalyticsService (LINQ анализи)
│   ├── event_dispatcher.py        # EventDispatcher, събития
│   ├── database_manager.py        # DatabaseManager (SQLite CRUD)
│   ├── file_handler.py            # Работа с файлове (JSON, CSV, logs)
│   └── main.py                    # Входна точка
└── README.md
```

## Екип

| Роля | Отговорности |
|------|-------------|
| ООП разработчик | Класове, Observer pattern, events |
| AI/ML разработчик | ML модел, feature engineering |
| Data/DB разработчик | База данни, файлове, анализи |
