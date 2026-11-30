"""Analysis-time statistics: the stationarity check (ADF and KPSS) used by analysis/03.

Targeted imports only (no `statsmodels.api`). Never imported by the deployed model (`model.py`), which stays
numpy + json. The result carries its sample size n, because n~20 here.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
from statsmodels.tools.sm_exceptions import InterpolationWarning
from statsmodels.tsa.stattools import adfuller, kpss

# ---- Stationarity --------------------------------------------------------------


@dataclass(frozen=True)
class UnitRoot:
    adf_stat: float
    adf_p: float  # H0: unit root
    kpss_stat: float
    kpss_p: float  # H0: stationary (p bounded to [0.01, 0.10] by statsmodels' table)
    n: int
    verdict: str


def unit_root(x: np.ndarray, adf_maxlag: int = 2) -> UnitRoot:
    """ADF + KPSS together; low power at n~20, so treat as supporting evidence only."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    # result_object=False pins the tuple return (statsmodels >= 0.15 asks callers to choose).
    adf_stat, adf_p, *_ = adfuller(x, maxlag=adf_maxlag, autolag="AIC", result_object=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InterpolationWarning)
        kpss_stat, kpss_p, *_ = kpss(x, regression="c", nlags="auto", result_object=False)
    verdict = (
        "stationary"
        if adf_p < 0.10 and kpss_p > 0.05
        else "non-stationary"
        if adf_p >= 0.10 and kpss_p <= 0.05
        else "inconclusive"
    )
    return UnitRoot(float(adf_stat), float(adf_p), float(kpss_stat), float(kpss_p), len(x), verdict)
