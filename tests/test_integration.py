import json
import numpy as np

from optimized_data_analyzer import OptimizedDataAnalyzer


def test_complete_workflow(tmp_path):
    analyzer = OptimizedDataAnalyzer(data_size=100)

    # Вычисление статистики
    statistics = analyzer.calculate_statistics()

    assert statistics.mean > 0

    # Поиск корреляций
    correlations = analyzer.find_correlations(
        sample_size=10
    )

    assert isinstance(correlations, list)

    # Сохранение результатов
    file_path = tmp_path / "results.json"

    analyzer.save_results(str(file_path))

    assert file_path.exists()

    # Чтение сохранённого файла
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert "metadata" in data
    assert "statistics" in data
    assert "top_correlations" in data


def test_numpy_and_without_numpy():
    first = OptimizedDataAnalyzer(
        data_size=100,
        use_numpy=True
    )

    second = OptimizedDataAnalyzer(
        data_size=100,
        use_numpy=False
    )

    # Используем одинаковые данные для сравнения
    second.data = first.data.copy()

    result_numpy = first.calculate_statistics()
    result_without_numpy = second.calculate_statistics()

    assert np.isclose(
        result_numpy.mean,
        result_without_numpy.mean
    )

    assert np.isclose(
        result_numpy.median,
        result_without_numpy.median
    )

    assert np.isclose(
        result_numpy.variance,
        result_without_numpy.variance
    )
