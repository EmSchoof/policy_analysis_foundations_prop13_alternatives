"""Wrapper test: we trust statsmodels' math; we test OUR wiring (the verdict rule)."""

import numpy as np

from prop13_forecast.modeling import stats


def test_unit_root_verdicts():
    rng = np.random.default_rng(42)
    assert stats.unit_root(rng.normal(size=300)).verdict == "stationary"
    assert stats.unit_root(np.cumsum(rng.normal(size=300))).verdict != "stationary"
