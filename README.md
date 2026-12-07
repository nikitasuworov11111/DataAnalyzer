# DataAnalyzer

[![DataAnalyzer CI](https://github.com/nikitasuworov11111/DataAnalyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/nikitasuworov11111/DataAnalyzer/actions/workflows/ci.yml)

Учебный проект: генерация случайных данных, вычисление статистики,
поиск корреляций и сохранение результатов в JSON.

## Структура проекта

```
DataAnalyzer/
├── optimized_data_analyzer.py   # основной модуль: AnalysisResult, OptimizedDataAnalyzer
├── main_optimized.py            # точка входа, демонстрация возможностей
├── requirements.txt             # зависимости
├── README.md                    # эта документация
├── tests/
│   ├── test_optimized.py        # модульные тесты
│   ├── test_edge_cases.py       # граничные значения
│   ├── test_integration.py      # интеграционные тесты
│   ├── test_performance.py      # тесты производительности
│   └── conftest.py              # добавляет корень проекта в sys.path
├── docs/
│   ├── code_review_report.md    # отчёт о ревью кода
│   ├── documentation_review.md  # отчёт о ревью документации
│   └── final_report.md          # итоговый отчёт
├── .github/workflows/ci.yml     # CI/CD (GitHub Actions)
└── .flake8                      # настройки flake8 (max-line-length=88)
```

## Основные возможности

- Генерация `data_size` случайных чисел в диапазоне **[0, 1000]**.
- Два режима вычислений: `use_numpy=True` (NumPy) и `use_numpy=False`
  (чистый Python на базе `statistics.mean`, ручные формулы медианы и дисперсии).
- `AnalysisResult` (`@dataclass`): `mean`, `median`, `std_dev`, `variance`,
  `min_val`, `max_val`, `range_val`, `outlier_percentage`, `to_dict()`.
- `calculate_statistics()` — дисперсия **популяционная** (ddof=0);
  выбросы — значения вне `mean ± 3·std_dev`.
- `find_correlations(sample_size=k)` — коэффициент Пирсона между парами
  случайных k-элементных подвыборок; до **10** сильнейших пар;
  `[]` при `k < 1` или `len(data) < k + 1`; `ValueError` при `k < 0`.
  Корреляция константного ряда = `0.0` (дисперсия нулевая).
  Генератор пар детерминирован (`seed=0`).
- Кэширование корреляций: `functools.lru_cache`.
- `save_results(filename)` — JSON с ключами `metadata`, `statistics`,
  `top_correlations`.
- `ValueError` при `data_size <= 0`.

## Установка

```bash
py -m pip install -r requirements.txt
```

## Запуск

```bash
python main_optimized.py
```

Программа генерирует 1000 случайных значений, считает статистику,
ищет корреляции и создаёт файл `analysis_results.json`.

## Тестирование

Из корня проекта:

```bash
python -m pytest -v
python -m pytest tests/test_optimized.py -v
python -m pytest tests/test_edge_cases.py -v
python -m pytest tests/test_integration.py -v
python -m pytest tests/test_performance.py -v -s
```

С измерением покрытия (как в CI):

```bash
python -m pytest --cov=optimized_data_analyzer --cov-report=xml
```

Проверки стиля (как в CI):

```bash
python -m black --check optimized_data_analyzer.py
python -m flake8 optimized_data_analyzer.py
```

## CI/CD

`.github/workflows/ci.yml` запускает на GitHub Actions
(Python 3.10 / 3.11 / 3.12): установку зависимостей, `pytest` с покрытием,
`black --check`, `flake8`.
