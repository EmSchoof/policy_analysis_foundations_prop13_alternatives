# %% [markdown]
# # 02 - Model selection for the status-quo forecasts (Part 1)
#
# Targets (config.FORECAST_TARGETS): real log-growth of California cities' property tax revenue (incl.
# VLF in-lieu) and sales tax revenue, and of housing units completed statewide.
#
# Guardrails (same as the final Ontario model):
# * **Pre-specified candidates** (modeling/selection.py), never a search over many variables.
# * **Growth rates, not levels**, and **lag-1 drivers only** (no peeking at the forecast year).
# * **Selection by out-of-sample error** on the same years for every model, never in-sample fit.
# * **Naive must be beaten by `config.SELECTION_MIN_GAIN`**, with and without shock years.
# * **Shock years** (`config.SHOCK_FYS`) are left out of fitting but still scored.
#
#   python analysis/02_variable_selection.py      (after transform)

# %%
import csv
import sys

import numpy as np

from prop13_forecast import config
from prop13_forecast.db import load_panel
from prop13_forecast.modeling import selection
from prop13_forecast.modeling.features import fit_mask, shock_mask
from prop13_forecast.modeling.model import GrowthForecaster

P = load_panel()
if not P or not len(P.get("fy", [])):
    print("No data loaded yet: enter figures in data/*.csv, then run ingest and transform.")
    sys.exit(0)  # not an error: the skeleton runs end to end before any data exists
fy = P["fy"]
fit_ok = fit_mask(fy, config.SHOCK_FYS)
scored = ~shock_mask(fy, config.SHOCK_FYS)

# %% [markdown]
# ## Select and save one model per target

# %%
rows = []
for key, t in config.FORECAST_TARGETS.items():
    g = np.asarray(P[t["growth"]], float)
    n = int(np.isfinite(g).sum())
    if n < config.MIN_TRAIN_YEARS + 5:
        print(f"{key}: {n} growth year(s); need {config.MIN_TRAIN_YEARS + 5}+ to backtest. Skipped.")
        continue
    c = selection.select(g, fit_ok, scored, config.MIN_TRAIN_YEARS, config.SELECTION_MIN_GAIN, t["growth"])
    for name, s in c.scores.items():
        rows.append({"target": key, "model": name, **s, "selected": name == c.model})
    model = GrowthForecaster(target=t["level_real"], predictors=c.predictors, coverage=0.8)
    model.calibrate(c.coef, c.errors, last_fy=int(fy[np.isfinite(g)].max()))
    model.save(config.MODELS_DIR / f"{key}_model.json")
    print(f"{key}: selected {c.model} (out-of-sample MAE {c.scores[c.model]['mae_ex_shock']:.4f} ex-shock)")

if rows:
    config.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    with open(config.TABLES_DIR / "variable_selection.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
