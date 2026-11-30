# %% [markdown]
# # 03 - Status-quo forecast: three statistically likely outcomes (Part 1)
#
# Effectiveness criterion, stability: how much each city revenue source swings from year to year
# (modeling/stability.py), measured from the same State Controller history.
#
# For each target: Downside (P10), Central (P50), Upside (P90) for the next `SCENARIO_HORIZON` fiscal
# years, from bootstrapped out-of-sample errors of the model chosen in 02. No policy effect is assumed:
# these are the baselines every alternative is an increment over.
#
# Outputs: outputs/tables/scenarios_summary.csv, outputs/tables/revenue_stability.csv (charted by 07), and the
# simulated paths themselves (data/warehouse/status_quo_paths.npz, not tracked), which step 04 reuses so the
# alternatives are run on the same draws as the status quo.
#
#   python analysis/03_scenarios.py      (after 02)

# %%
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")

from prop13_forecast import config
from prop13_forecast.db import load_panel, series
from prop13_forecast.modeling import scenarios, stability, worlds
from prop13_forecast.modeling.features import fit_mask
from prop13_forecast.modeling.model import GrowthForecaster
from prop13_forecast.reporting.export import write_csv

P = load_panel()
if not P or not len(P.get("fy", [])):
    print("No data loaded yet: enter figures in data/*.csv, then run ingest and transform.")
    sys.exit(0)  # not an error: nothing to do until data is loaded
rng = np.random.default_rng(config.SCENARIO_SEED)
H, N, Q = config.SCENARIO_HORIZON, config.SCENARIO_SIMS, config.SCENARIO_QUANTILES
fit_ok = fit_mask(P["fy"], config.SHOCK_FYS)

summary, paths = [], {}
for key, t in config.FORECAST_TARGETS.items():
    path = config.MODELS_DIR / f"{key}_model.json"
    if not path.exists():
        print(f"{key}: no fitted model; run analysis/02_variable_selection.py first")
        continue
    model = GrowthForecaster.load(path)
    rho = scenarios.error_persistence(model.backtest_errors)
    g = scenarios.model_growth(model, P, t["growth"], fit_ok, H, N, rng, rho=rho)
    fy, y = series(P, t)
    levels = scenarios.levels_from_growth(y[-1], g)
    paths[key] = levels
    fan = scenarios.fan(levels, int(fy[-1]) + 1, Q, len(model.backtest_errors))
    summary += fan.rows(key, "units" if key == "completed_units" else "2026 dollars", model.target)

if summary:
    write_csv(summary, config.TABLES_DIR / "scenarios_summary.csv")
    worlds.save_paths(config.STATUS_QUO_PATHS, paths)  # the same draws are reused by 04 (modeling/worlds.py)

# %% [markdown]
# ## Stability of each city revenue source (effectiveness criterion)

# %%
rows = [{"revenue_source": name, **stability.stability(P["fy"], P[col], config.RECESSION_FYS)}
        for name, col in config.STABILITY_SOURCES.items()]  # fmt: skip
if any(r["n_years"] >= 3 for r in rows):
    write_csv(rows, config.TABLES_DIR / "revenue_stability.csv")
    for r in rows:
        print(f"  {r['revenue_source']}: volatility {r['volatility']:.3f}, worst year {r['worst_year']:+.1%}")
