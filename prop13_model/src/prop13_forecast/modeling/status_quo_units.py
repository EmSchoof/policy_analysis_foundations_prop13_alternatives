"""Net new housing units observed by DOF (the Part 1 housing series).

A4's simulated housing paths are not made here: they are the Part 1 status-quo forecast, drawn once in
`analysis/03_scenarios.py` and shared with every alternative (`modeling/worlds.py`), so the two parts agree
draw by draw.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np


def observed_units(units_csv: Path) -> np.ndarray:
    """Net new housing units by year (data/status_quo/dof_net_new_housing_units.csv), oldest first."""
    with open(units_csv, newline="") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["year"]))
    return np.array([float(r["net_new_units"]) for r in rows])
