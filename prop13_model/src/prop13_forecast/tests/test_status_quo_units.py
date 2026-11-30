import json

import numpy as np
import pytest

from prop13_forecast import config
from prop13_forecast.modeling import status_quo_units as sq

UNITS_CSV = config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv"
MODEL = config.MODELS_DIR / "completed_units_model.json"


def test_paths_follow_the_saved_part_1_model(tmp_path):
    csv_path = tmp_path / "u.csv"
    csv_path.write_text("year,net_new_units\n2023,100\n2024,110\n2025,121\n")
    model = tmp_path / "m.json"
    model.write_text(json.dumps({
        "target": "completed_units", "predictors": [], "coef": [0.0], "interval_halfwidth": 0.1,
        "coverage": 0.8, "trained_through_fy": 2026, "backtest_mae": 0.05,
        "backtest_errors": [-0.06, -0.02, 0.0, 0.03, 0.05],
    }))  # fmt: skip
    p = sq.paths(csv_path, model, 10, 4000, np.random.default_rng(0))
    assert p.shape == (4000, 10)
    assert np.median(p[:, 0]) == pytest.approx(121, rel=0.05)  # naive: centered around the last observed year
    assert p[:, -1].std() > p[:, 0].std()  # uncertainty widens with the horizon


def test_the_real_forecast_starts_at_the_last_observed_year_and_widens():
    last = sq.observed_units(UNITS_CSV)[-1]
    assert last == 115_165  # DOF net new housing units, 2025
    p = sq.paths(UNITS_CSV, MODEL, 10, 5000, np.random.default_rng(1))
    q = np.quantile(p, [0.1, 0.5, 0.9], axis=0)
    assert q[1, 0] == pytest.approx(last, rel=0.1)
    assert q[0, -1] < q[1, -1] < q[2, -1]
    assert (q[2, -1] - q[0, -1]) > (q[2, 0] - q[0, 0])  # the fan widens
    assert q[2, -1] < 200_000  # no 2005-style boom in the status-quo forecast
