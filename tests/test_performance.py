import time
import pytest

from optimized_data_analyzer import OptimizedDataAnalyzer


@pytest.mark.parametrize(
    "data_size",
    [1000, 10000, 50000]
)
def test_statistics_performance(data_size):
    analyzer = OptimizedDataAnalyzer(
        data_size=data_size
    )

    start_time = time.perf_counter()

    analyzer.calculate_statistics()

    execution_time = time.perf_counter() - start_time

    print(
        f"Размер данных: {data_size}"
    )

    print(
        f"Время выполнения: {execution_time:.4f} сек"
    )

    assert execution_time < 10


def test_correlation_performance():
    analyzer = OptimizedDataAnalyzer(
        data_size=10000
    )

    start_time = time.perf_counter()

    analyzer.find_correlations(sample_size=100)

    execution_time = time.perf_counter() - start_time

    print (
        f"Время поиска корреляций: {execution_time:.4f} сек"
    )

    assert execution_time <10
