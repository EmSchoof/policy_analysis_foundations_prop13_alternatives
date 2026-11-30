"""Part 1 feeds A4: simulated paths of statewide net new housing units from the status-quo forecast.

A4's allocation depends on how many homes are built. Rather than a separate range, A4 uses the same
"if nothing changes" forecast as Part 1 (the model selected in analysis/02 and its out-of-sample errors,
as simulated in analysis/03), so the two parts agree. Year k after implementation uses the forecast k years
after the last year of data, i.e. implementation is taken to start at the first forecast year.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from prop13_forecast.modeling import scenarios
from prop13_forecast.modeling.model import GrowthForecaster

GROWTH_COL = "dlog_completed_units"


def observed_units(units_csv: Path) -> np.ndarray:
    """Net new housing units by year (data/status_quo/dof_net_new_housing_units.csv), oldest first."""
    with open(units_csv, newline="") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["year"]))
    return np.array([float(r["net_new_units"]) for r in rows])


def paths(units_csv: Path, model_path: Path, horizon: int, n: int, rng: np.random.Generator) -> np.ndarray:
    """(n, horizon) simulated net new units per year, from the saved Part 1 housing model."""
    units = observed_units(units_csv)
    model = GrowthForecaster.load(model_path)
    growth = np.diff(np.log(units))
    rho = scenarios.error_persistence(model.backtest_errors)
    g = scenarios.model_growth(
        model, {GROWTH_COL: growth}, GROWTH_COL, np.ones(len(growth), bool), horizon, n, rng, rho=rho
    )
    return scenarios.levels_from_growth(units[-1], g)
