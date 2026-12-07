import pytest
import numpy as np

from optimized_data_analyzer import (
    OptimizedDataAnalyzer,
    AnalysisResult
)


def test_initialization():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    assert analyzer.data_size == 100
    assert len(analyzer.data) == 100


def test_data_generation():
    analyzer = OptimizedDataAnalyzer(data_size=500)

    assert isinstance(analyzer.data, np.ndarray)
    assert len(analyzer.data) == 500


def test_data_range():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    assert np.all(analyzer.data >= 0)
    assert np.all(analyzer.data <= 1000)


def test_statistics_type():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    result = analyzer.calculate_statistics()

    assert isinstance(result, AnalysisResult)


def test_statistics_fields():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    result = analyzer.calculate_statistics()

    assert result.mean >= 0
    assert result.min_val <= result.max_val
    assert result.variance >= 0


def test_mean_and_median():
    analyzer = OptimizedDataAnalyzer(data_size=4)

    analyzer.data = np.array([10, 20, 30, 40])

    result = analyzer.calculate_statistics()

    assert result.mean == 25
    assert result.median == 25


def test_min_max_range():
    analyzer = OptimizedDataAnalyzer(data_size=4)

    analyzer.data = np.array([10, 20, 30, 40])

    result = analyzer.calculate_statistics()

    assert result.min_val == 10
    assert result.max_val == 40
    assert result.range_val == 30


def test_to_dict():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    result = analyzer.calculate_statistics()
    data = result.to_dict()

    assert "mean" in data
    assert "median" in data
    assert "std_dev" in data
    assert "variance" in data
    assert "min" in data
    assert "max" in data


def test_outlier_percentage():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    result = analyzer.calculate_statistics()

    assert 0 <= result.outlier_percentage <= 100


def test_correlation_range():
    analyzer = OptimizedDataAnalyzer(data_size=100)

    correlations = analyzer.find_correlations(
        sample_size=10
    )

    for item in correlations:
        assert -1 <= item["correlation"] <= 1
