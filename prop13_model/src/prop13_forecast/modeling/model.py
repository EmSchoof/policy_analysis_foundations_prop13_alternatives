"""Deployable forecaster: numpy + json only.

Training happens in analysis/02; this class stores the fitted coefficients and out-of-sample errors. The
forecasts themselves are simulated in analysis/03 (modeling/scenarios.py).

Model: g_t = a + b' x_{t-1} + e_t   (g = real log-growth), level_t = level_{t-1} * exp(g_t)
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from prop13_forecast.modeling.evaluation import conformal_halfwidth, mae


@dataclass
class GrowthForecaster:
    target: str
    predictors: list[str] = field(default_factory=list)  # lag-1 growth drivers ([] = trend/naive)
    coef: list[float] = field(default_factory=list)  # [intercept, b1, ...]
    interval_halfwidth: float = float("inf")  # on the log-growth scale
    coverage: float = 0.8
    trained_through_fy: int | None = None
    backtest_mae: float | None = None
    backtest_errors: list[float] = field(default_factory=list)  # signed, ex-COVID, out-of-sample

    def calibrate(self, coef: np.ndarray, backtest_errors: np.ndarray, last_fy: int) -> GrowthForecaster:
        e = np.asarray(backtest_errors, float)
        self.coef = [float(c) for c in coef]
        self.backtest_errors = e.tolist()
        self.interval_halfwidth = conformal_halfwidth(e, self.coverage)
        self.backtest_mae = mae(e)
        self.trained_through_fy = int(last_fy)
        return self

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2))

    @classmethod
    def load(cls, path: Path) -> GrowthForecaster:
        return cls(**json.loads(path.read_text()))
