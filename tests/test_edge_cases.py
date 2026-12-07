import pytest
import numpy as np

from optimized_data_analyzer import OptimizedDataAnalyzer


def test_zero_size():
    with pytest.raises(ValueError):
        OptimizedDataAnalyzer(data_size=0)


def test_negative_size():
    with pytest.raises(ValueError):
        OptimizedDataAnalyzer(data_size=-10)


def test_one_element():
    analyzer = OptimizedDataAnalyzer(data_size=1)

    result = analyzer.calculate_statistics()

    assert np.isfinite(result.std_dev)
    assert np.isfinite(result.variance)


def test_identical_values():
    analyzer = OptimizedDataAnalyzer(data_size=10)

    analyzer.data = np.full(10, 5.0)

    result = analyzer.calculate_statistics()

    assert result.mean == 5
    assert result.min_val == 5
    assert result.max_val == 5
    assert result.variance == 0


def test_negative_sample_size():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    with pytest.raises(ValueError):
        analyzer.find_correlations(sample_size=-5)


def test_small_data_correlation():
    analyzer = OptimizedDataAnalyzer(data_size=10)

    result = analyzer.find_correlations(sample_size=10)

    assert result == []


def test_large_sample_size():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    result = analyzer.find_correlations(sample_size=2000)

    assert len(result) <= 10


def test_correlation_constant_values():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    values = np.ones(20)

    result = analyzer._calculate_correlation(
        values,
        values
    )

    assert np.isfinite(result)
