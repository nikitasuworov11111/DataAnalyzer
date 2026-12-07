# DataAnalyzer

[![DataAnalyzer CI](https://github.com/nikitasuworov11111/DataAnalyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/nikitasuworov11111/DataAnalyzer/actions/workflows/ci.yml)

Учебный проект: анализ массива случайных данных (статистика, поиск корреляций, сохранение результатов в JSON).

## Структура проекта

```
DataAnalyzer/
├── optimized_data_analyzer.py   # основной модуль: AnalysisResult, OptimizedDataAnalyzer
├── main_optimized.py            # точка входа, демонстрация возможностей
├── requirements.txt             # зависимости
├── README.md                    # описание проекта
├── tests/
│   ├── test_optimized.py        # модульные тесты
│   ├── test_edge_cases.py       # граничные случаи
│   ├── test_integration.py      # интеграционные тесты
│   ├── test_performance.py      # тесты производительности
│   └── conftest.py              # общая настройка sys.path
├── docs/
│   ├── code_review_report.md    # отчёт о code review
│   ├── documentation_review.md  # отчёт о ревью документации
│   ├── final_report.md          # итоговый отчёт
│   └── screenshots/             # скриншоты результатов
├── .github/workflows/ci.yml     # CI/CD (GitHub Actions)
└── .flake8                      # настройки flake8 (max-line-length=88)
```

## Основные возможности

- Генерация `data_size` случайных чисел в диапазоне **[0, 1000]**.
- Два режима вычислений: `use_numpy=True` (NumPy) и `use_numpy=False` (чистый Python через `statistics.mean`).
- `AnalysisResult` (`@dataclass`): `mean`, `median`, `std_dev`, `variance`, `min_val`, `max_val`, `range_val`, `cv_percentage`, `outlier_count`, `outlier_percentage`, `to_dict()`.
- `calculate_statistics()` — вычисляет показатели (включая дисперсию/СКО) и считает выбросы по правилу `mean ± 3*std_dev`.
- `find_correlations(sample_size=k)` — ищет корреляции между случайными выборками; возвращает топ-10 по модулю корреляции.
- Кэширование результатов: `functools.lru_cache`.
- `save_results(filename)` — сохраняет JSON с блоками `metadata`, `statistics`, `top_correlations`.
- `ValueError` при `data_size <= 0`.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main_optimized.py
```

Программа генерирует 1000 случайных значений, выводит статистику, ищет корреляции и сохраняет файл `analysis_results.json`.

## Тестирование

Запуск всех тестов:

```bash
python -m pytest -v
python -m pytest tests/test_optimized.py -v
python -m pytest tests/test_edge_cases.py -v
python -m pytest tests/test_integration.py -v
python -m pytest tests/test_performance.py -v -s
```

С покрытием (как в CI):

```bash
python -m pytest --cov=optimized_data_analyzer --cov-report=term-missing
```

Проверка стиля (как в CI):

```bash
python -m black --check optimized_data_analyzer.py
python -m flake8 optimized_data_analyzer.py
```

## CI/CD

`.github/workflows/ci.yml` запускается в GitHub Actions (Python 3.10 / 3.11 / 3.12): установка зависимостей, `pytest` с покрытием, `black --check`, `flake8`.

## Скриншоты

### Запуск тестов (24 passed)
![Тесты](docs/screenshots/01_tests.png)

### Покрытие тестами (96%)
![Покрытие](docs/screenshots/02_coverage.png)

### Запуск программы
![Запуск](docs/screenshots/03_run.png)

### Проверка стиля (black / flake8)
![Линт](docs/screenshots/04_lint.png)
