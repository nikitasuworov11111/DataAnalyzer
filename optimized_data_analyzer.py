"""Optimized DataAnalyzer module.

Provides :class:`AnalysisResult` and :class:`OptimizedDataAnalyzer` for
generating random data, computing statistics and searching for correlations.

Two computation modes are supported through ``use_numpy``:

* ``use_numpy=True``  -- statistics are computed with NumPy.
* ``use_numpy=False`` -- statistics are computed with pure Python
  (:func:`statistics.mean`, explicit median / variance formulas).

Expensive correlation computations are cached with :func:`functools.lru_cache`
and timing helpers from :mod:`time` are used to report performance.
"""

from __future__ import annotations

import json
import math
import random
import time
from dataclasses import dataclass
from functools import lru_cache
from statistics import mean as stats_mean
from typing import Dict, List, Tuple

import numpy as np

__all__ = ["AnalysisResult", "CorrelationResult", "OptimizedDataAnalyzer"]

#: Single correlation pair returned by ``find_correlations``.
CorrelationResult = Dict[str, float]

DEFAULT_DATA_SIZE = 1000
DATA_MIN = 0.0
DATA_MAX = 1000.0
OUTLIER_SIGMA = 3.0
TOP_CORRELATIONS_LIMIT = 10


@dataclass
class AnalysisResult:
    """Container for descriptive statistics of a data set."""

    mean: float
    median: float
    std_dev: float
    variance: float
    min_val: float
    max_val: float
    range_val: float
    outlier_percentage: float

    def to_dict(self) -> Dict[str, float]:
        """Return the result as a plain dictionary (JSON-serializable)."""
        return {
            "mean": self.mean,
            "median": self.median,
            "std_dev": self.std_dev,
            "variance": self.variance,
            "min": self.min_val,
            "max": self.max_val,
            "range": self.range_val,
            "outlier_percentage": self.outlier_percentage,
        }


@lru_cache(maxsize=256)
def _correlation_cached(
    x: Tuple[float, ...],
    y: Tuple[float, ...],
) -> float:
    """Pearson correlation for hashable tuples (cached)."""
    n = len(x)
    if n != len(y) or n < 2:
        return 0.0

    mean_x = stats_mean(x)
    mean_y = stats_mean(y)
    dx = [a - mean_x for a in x]
    dy = [b - mean_y for b in y]

    sum_dx2 = sum(v * v for v in dx)
    sum_dy2 = sum(v * v for v in dy)
    if sum_dx2 == 0.0 or sum_dy2 == 0.0:
        # Constant input has zero variance: correlation is undefined.
        return 0.0

    denominator = math.sqrt(sum_dx2 * sum_dy2)
    if denominator == 0.0 or not math.isfinite(denominator):
        return 0.0

    correlation = sum(a * b for a, b in zip(dx, dy)) / denominator
    if not math.isfinite(correlation):
        return 0.0

    # Guard against floating point drift outside [-1, 1].
    return max(-1.0, min(1.0, correlation))


class OptimizedDataAnalyzer:
    """Analyze randomly generated data with NumPy or pure Python."""

    def __init__(
        self,
        data_size: int = DEFAULT_DATA_SIZE,
        use_numpy: bool = True,
    ) -> None:
        if not isinstance(data_size, int) or isinstance(data_size, bool):
            raise ValueError("data_size must be a positive integer")
        if data_size <= 0:
            raise ValueError("data_size must be a positive integer")

        self.data_size = data_size
        self.use_numpy = use_numpy
        self.data: np.ndarray = self._generate_data()

    # ------------------------------------------------------------------
    # Data generation
    # ------------------------------------------------------------------
    def _generate_data(self) -> np.ndarray:
        """Generate ``data_size`` random floats in [DATA_MIN, DATA_MAX]."""
        if self.use_numpy:
            rng = np.random.default_rng()
            return rng.uniform(DATA_MIN, DATA_MAX, size=self.data_size)

        rng = random.Random()
        size = self.data_size
        values = [rng.uniform(DATA_MIN, DATA_MAX) for _ in range(size)]
        return np.array(values, dtype=float)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _as_float_array(data: object) -> np.ndarray:
        """Convert arbitrary numeric input to a flat float ndarray."""
        return np.asarray(data, dtype=float).ravel()

    @staticmethod
    def _as_float_list(data: object) -> List[float]:
        """Convert arbitrary numeric input to a flat list of floats."""
        return [float(v) for v in OptimizedDataAnalyzer._as_float_array(data)]

    @staticmethod
    def _outlier_pct(
        values: np.ndarray,
        mean_val: float,
        std_dev: float,
    ) -> float:
        """Percentage of values outside mean +/- OUTLIER_SIGMA * std_dev."""
        n = values.size
        if n == 0 or std_dev == 0.0 or not math.isfinite(std_dev):
            return 0.0
        lower = mean_val - OUTLIER_SIGMA * std_dev
        upper = mean_val + OUTLIER_SIGMA * std_dev
        outliers = int(np.count_nonzero((values < lower) | (values > upper)))
        return outliers / n * 100.0

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    def calculate_statistics(self) -> AnalysisResult:
        """Compute descriptive statistics for ``self.data``."""
        values = self._as_float_array(self.data)
        n = values.size
        if n == 0:
            raise ValueError("cannot compute statistics of empty data")

        if self.use_numpy:
            mean_val = float(np.mean(values))
            median_val = float(np.median(values))
            variance = float(np.var(values))  # population variance (ddof=0)
            std_dev = float(np.std(values))
            min_val = float(np.min(values))
            max_val = float(np.max(values))
        else:
            data_list = [float(v) for v in values]
            ordered = sorted(data_list)
            mean_val = float(stats_mean(data_list))
            mid = n // 2
            if n % 2 == 1:
                median_val = ordered[mid]
            else:
                median_val = (ordered[mid - 1] + ordered[mid]) / 2.0
            variance = sum((v - mean_val) ** 2 for v in data_list) / n
            std_dev = math.sqrt(variance)
            min_val = ordered[0]
            max_val = ordered[-1]

        range_val = max_val - min_val
        outlier_percentage = self._outlier_pct(values, mean_val, std_dev)

        return AnalysisResult(
            mean=mean_val,
            median=median_val,
            std_dev=std_dev,
            variance=variance,
            min_val=min_val,
            max_val=max_val,
            range_val=range_val,
            outlier_percentage=outlier_percentage,
        )

    # ------------------------------------------------------------------
    # Correlations
    # ------------------------------------------------------------------
    def _calculate_correlation(
        self,
        x: object,
        y: object,
    ) -> float:
        """Pearson correlation coefficient between two samples.

        Returns a finite value in [-1, 1]. Constant (zero-variance) input
        yields 0.0 because correlation is undefined.
        """
        xs = tuple(self._as_float_list(x))
        ys = tuple(self._as_float_list(y))
        return _correlation_cached(xs, ys)

    def find_correlations(self, sample_size: int = 10) -> list[CorrelationResult]:
        """Search for correlations between random k-sized sample pairs.

        ``sample_size`` (k) is the number of elements drawn (without
        replacement) for each side of a pair. Up to
        ``TOP_CORRELATIONS_LIMIT`` pairs are tested and the strongest
        correlations (by absolute value) are returned.

        Returns an empty list when ``sample_size`` < 1 or there is not
        enough data (``len(data) < sample_size + 1``).

        Raises:
            ValueError: if ``sample_size`` is negative.
        """
        if sample_size < 0:
            raise ValueError("sample_size must be non-negative")

        k = int(sample_size)
        values = self._as_float_array(self.data)
        n = values.size
        if k < 1 or n < k + 1:
            return []

        num_pairs = min(k, TOP_CORRELATIONS_LIMIT)
        rng = np.random.default_rng(seed=0)
        results: List[Dict[str, float]] = []

        for _ in range(num_pairs):
            idx_x = np.sort(rng.choice(n, size=k, replace=False))
            idx_y = np.sort(rng.choice(n, size=k, replace=False))
            x = values[idx_x]
            y = values[idx_y]
            correlation = self._calculate_correlation(x, y)
            results.append(
                {
                    "correlation": correlation,
                    "sample_size": float(k),
                    "x_mean": sum(float(v) for v in x) / k,
                    "y_mean": sum(float(v) for v in y) / k,
                }
            )

        results.sort(key=lambda item: abs(item["correlation"]), reverse=True)
        return results[:TOP_CORRELATIONS_LIMIT]

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def save_results(self, filename: str = "results.json") -> None:
        """Save statistics and top correlations to a JSON file."""
        start = time.perf_counter()
        statistics = self.calculate_statistics()
        correlations = self.find_correlations(TOP_CORRELATIONS_LIMIT)
        duration = time.perf_counter() - start

        payload = {
            "metadata": {
                "data_size": self.data_size,
                "use_numpy": self.use_numpy,
                "data_min": DATA_MIN,
                "data_max": DATA_MAX,
                "generated_at_unix": time.time(),
                "analysis_duration_seconds": duration,
            },
            "statistics": statistics.to_dict(),
            "top_correlations": correlations,
        }

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
