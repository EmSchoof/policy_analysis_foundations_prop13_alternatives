import numpy as np
import pytest

from prop13_forecast.modeling.stability import stability


def test_steady_source_is_less_volatile_than_a_cyclical_one():
    fy = np.arange(2000, 2025)
    steady = 100 * 1.03 ** np.arange(25)
    cyclical = 100 * np.exp(np.cumsum(np.where(np.isin(fy, (2009, 2010, 2020)), -0.12, 0.05)))
    s, c = stability(fy, steady, (2009, 2010, 2020)), stability(fy, cyclical, (2009, 2010, 2020))
    assert s["volatility"] < c["volatility"]
    assert c["recession_mean"] == pytest.approx(-0.12)
    assert c["worst_year"] == pytest.approx(-0.12)


def test_too_few_years_returns_nan():
    out = stability(np.array([2024, 2025]), np.array([1.0, np.nan]), ())
    assert out["n_years"] == 1 and np.isnan(out["volatility"])
