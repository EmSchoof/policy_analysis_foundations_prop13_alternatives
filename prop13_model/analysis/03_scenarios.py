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
# Outputs: outputs/charts/<target>_scenarios.png/.svg, scenarios.pdf, outputs/tables/scenarios_summary.csv,
# outputs/tables/revenue_stability.csv
#
#   python analysis/03_scenarios.py      (after 02)

# %%
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")

from prop13_forecast import config  # noqa: E402
from prop13_forecast.db import load_panel, series  # noqa: E402
from prop13_forecast.modeling import scenarios, stability  # noqa: E402
from prop13_forecast.modeling.features import fit_mask  # noqa: E402
from prop13_forecast.modeling.model import GrowthForecaster  # noqa: E402
from prop13_forecast.reporting.charts import fan_chart, usd  # noqa: E402
from prop13_forecast.reporting.export import export_figures, write_csv  # noqa: E402

P = load_panel()
if not P or not len(P.get("fy", [])):
    print("No data loaded yet: enter figures in data/*.csv, then run ingest and transform.")
    sys.exit(0)  # not an error: the skeleton runs end to end before any data exists
rng = np.random.default_rng(config.SCENARIO_SEED)
H, N, Q = config.SCENARIO_HORIZON, config.SCENARIO_SIMS, config.SCENARIO_QUANTILES
fit_ok = fit_mask(P["fy"], config.SHOCK_FYS)
fy_label = lambda v: f"FY{int(v) % 100:02d}"  # noqa: E731
units = lambda v: f"{v / 1e3:,.0f}K"  # noqa: E731

pages, summary = [], []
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
    fan = scenarios.fan(levels, int(fy[-1]) + 1, Q, len(model.backtest_errors))
    summary += fan.rows(key, "units" if key == "completed_units" else "real FY dollars", model.target)
    fmt = units if key == "completed_units" else usd
    pages.append((f"{key}_scenarios", fan_chart(
        fan, fy, y, title=f"California status quo: {t['label']}",
        subtitle="If nothing changes. Three likely outcomes from the model's own out-of-sample errors.",
        fmt=fmt, source=t["source"], x_label=fy_label)))  # fmt: skip

if pages:
    write_csv(summary, config.TABLES_DIR / "scenarios_summary.csv")
    export_figures(pages, config.CHARTS_DIR, suffix="", pdf_name="scenarios.pdf")

# %% [markdown]
# ## Stability of each city revenue source (effectiveness criterion)

# %%
rows = [{"revenue_source": name, **stability.stability(P["fy"], P[col], config.RECESSION_FYS)}
        for name, col in config.STABILITY_SOURCES.items()]  # fmt: skip
if any(r["n_years"] >= 3 for r in rows):
    write_csv(rows, config.TABLES_DIR / "revenue_stability.csv")
    for r in rows:
        print(f"  {r['revenue_source']}: volatility {r['volatility']:.3f}, worst year {r['worst_year']:+.1%}")
