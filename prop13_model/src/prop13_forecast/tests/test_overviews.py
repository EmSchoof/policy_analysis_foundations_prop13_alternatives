import numpy as np
import pytest

from prop13_forecast.reporting import overviews as ov


def test_linear_fit_recovers_an_exact_line():
    slope, intercept, r2 = ov.linear_fit([1, 2, 3, 4], [3, 5, 7, 9])
    assert slope == pytest.approx(2.0) and intercept == pytest.approx(1.0) and r2 == pytest.approx(1.0)


def test_linear_fit_r2_matches_the_squared_correlation_and_drops_with_noise():
    rng = np.random.default_rng(0)
    x = np.arange(20.0)
    y = 3 * x + rng.normal(0, 10, 20)
    slope, _, r2 = ov.linear_fit(x, y)
    assert r2 == pytest.approx(np.corrcoef(x, y)[0, 1] ** 2)
    assert 0 < r2 < 1 and slope == pytest.approx(3, abs=1.5)


def test_a_flat_series_has_zero_slope_and_r2_of_one_not_a_division_error():
    slope, _, r2 = ov.linear_fit([1, 2, 3], [5, 5, 5])
    assert slope == pytest.approx(0.0) and r2 == 1.0
