"""Status-quo model selection (Part 1): does anything beat "same as last year"?

Candidates are fixed before looking at the data, scored on the SAME out-of-sample years by an
expanding-window backtest, and a candidate replaces the naive baseline only if it cuts the error
by at least `min_gain`, both with and without shock years. With ~20 yearly points, a small edge
picked from several models is luck, not skill; if nothing clears the margin, naive is the answer.

Candidates (on real log-growth g):
    naive   g = 0                      "same as last year" in real terms
    drift   g = mean of past growth    a steady trend
    ar1     g_t = a + b g_{t-1}        growth persists (assessed value under the 2% cap does)
TODO: add lag-1 economic drivers (e.g. California home prices, interest rates) once loaded,
one at a time, each with a stated rationale and expected sign.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from prop13_forecast.modeling.evaluation import mae, rolling_origin


def _naive(y, X, x):
    return 0.0


def _drift(y, X, x):
    return float(np.mean(y))


def _ar1(y, X, x):
    b, a = np.polyfit(X[:, 0], y, 1)
    return float(a + b * x[0])


CANDIDATES = {"naive": (_naive, False), "drift": (_drift, False), "ar1": (_ar1, True)}


@dataclass(frozen=True)
class Choice:
    model: str
    coef: np.ndarray  # [intercept, slope...] as GrowthForecaster expects
    predictors: list[str]
    errors: np.ndarray  # out-of-sample growth errors on non-shock years
    scores: dict[str, dict[str, float]]  # model -> {"mae_all", "mae_ex_shock"}


def select(
    growth: np.ndarray,
    fit_ok: np.ndarray,
    scored: np.ndarray,
    min_train: int,
    min_gain: float,
    growth_col: str,
) -> Choice:
    """Pick the status-quo model for one series of real log-growth (first value may be NaN)."""
    g = np.asarray(growth, float)
    ok = np.isfinite(g)
    g, fit_ok, scored = g[ok], np.asarray(fit_ok)[ok], np.asarray(scored)[ok]
    X = np.r_[np.nan, g[:-1]][:, None]  # lag-1 growth
    has_lag = np.isfinite(X[:, 0])
    g, X, fit_ok, scored = g[has_lag], X[has_lag], fit_ok[has_lag], scored[has_lag]

    runs = {name: rolling_origin(g, X if uses_x else None, fn, min_train, fit_ok)
            for name, (fn, uses_x) in CANDIDATES.items()}  # fmt: skip
    idx = runs["naive"].test_idx
    if len(idx) < 5:
        raise ValueError(f"only {len(idx)} out-of-sample years; need more history")
    ex = scored[idx]
    scores = {n: {"mae_all": mae(r.errors), "mae_ex_shock": mae(r.errors[ex])} for n, r in runs.items()}
    base = scores["naive"]
    beat = 1 - min_gain
    winners = [n for n in ("drift", "ar1")
               if scores[n]["mae_all"] < beat * base["mae_all"]
               and scores[n]["mae_ex_shock"] < beat * base["mae_ex_shock"]]  # fmt: skip
    best = min(winners, key=lambda n: scores[n]["mae_ex_shock"]) if winners else "naive"

    fit = fit_ok
    if best == "naive":
        coef, preds = np.array([0.0]), []
    elif best == "drift":
        coef, preds = np.array([float(np.mean(g[fit]))]), []
    else:
        b, a = np.polyfit(X[fit, 0], g[fit], 1)
        coef, preds = np.array([a, b]), [f"lag1_{growth_col}"]
    return Choice(best, coef, preds, runs[best].errors[ex], scores)
