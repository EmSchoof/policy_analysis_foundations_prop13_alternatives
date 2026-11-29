# %% [markdown]
# # 01 - Exploratory analysis of the status-quo series
#
# Question: what do California cities' property tax and sales tax revenue and the state's housing
# completions look like over time, and are their growth rates stable enough to forecast?
#
# SKELETON: runs on an empty warehouse and says what is missing. Once data is loaded it plots each
# target's real level and real growth (shock years marked) and tests growth for a unit root.
#
#   python analysis/01_eda.py      (after ingest + transform)

# %%
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from prop13_forecast import config
from prop13_forecast.db import load_panel, series
from prop13_forecast.modeling import stats
from prop13_forecast.modeling.features import shock_mask

P = load_panel()
if not P or not len(P.get("fy", [])):
    print("No data loaded yet: enter figures in data/*.csv, then run ingest and transform.")
    sys.exit(0)  # not an error: the skeleton runs end to end before any data exists

config.EDA_DIR.mkdir(parents=True, exist_ok=True)

# %% [markdown]
# ## 1. Levels and growth, with shock years marked

# %%
for key, t in config.FORECAST_TARGETS.items():
    fy, y = series(P, t)
    if len(fy) < 3:
        print(f"{key}: {len(fy)} year(s) loaded; skipping")
        continue
    g = np.diff(np.log(y))
    shock = shock_mask(fy[1:], config.SHOCK_FYS)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    a1.plot(fy, y, lw=2)
    a1.set_title(f"{t['label']} (real)")
    a2.bar(fy[1:], g, color=np.where(shock, "#e34948", "#2a78d6"))
    a2.axhline(0, color="k", lw=0.8)
    a2.set_title("Real log-growth (red = shock year)")
    fig.tight_layout()
    fig.savefig(config.EDA_DIR / f"01_{key}.png", dpi=150)
    plt.close(fig)

    # %% [markdown]
    # ## 2. Is growth stationary? (low power at n~20: supporting evidence only)

    # %%
    if len(g) >= 10:
        ur = stats.unit_root(g[~shock])
        print(f"{key}: n={ur.n}, ADF p={ur.adf_p:.2f}, KPSS p={ur.kpss_p:.2f} -> {ur.verdict}")
