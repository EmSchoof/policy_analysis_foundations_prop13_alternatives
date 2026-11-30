# %% [markdown]
# # 06 - Exploratory: who could bear A4's cost? (not part of the report)
#
# A4's extra 0.1% could be paid by the state, counties and special districts in different proportions.
# This writes every split on a grid, a few named splits (including the one the model solves for: every payer
# bears the same share of its own base) and a sweep of the state's share, each with what every payer bears
# against its own yardstick: the state against the LAO deficit, counties and districts
# against their statewide property tax revenue (BOE). It does not score political feasibility: how much
# opposition a burden draws cannot be measured from data.
#
# The allocation is year 10 of A4 (median of the simulation), in 2026 dollars.
#
#   python analysis/06_cost_splits.py      (after analysis/02 and 03, which fit the housing model)

# %%
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")

from prop13_forecast import config
from prop13_forecast.modeling import cost_splits as cs
from prop13_forecast.modeling import impact, prices, status_quo_units
from prop13_forecast.reporting.charts import BASELINE, lines_chart, usd
from prop13_forecast.reporting.export import export_figures, write_csv

A = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
units_model = config.MODELS_DIR / "completed_units_model.json"
if not units_model.exists():
    print("no housing model; run analysis/02_variable_selection.py first")
    sys.exit(1)
years = np.arange(1, config.IMPACT_YEARS + 1)
units_file = config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv"
a4_units = status_quo_units.paths(units_file, units_model, len(years), config.IMPACT_SIMS,
                                  np.random.default_rng(config.IMPACT_SEED))  # fmt: skip
res = impact.simulate(A, years, config.IMPACT_SIMS, np.random.default_rng(config.IMPACT_SEED),
                      allocation_years=config.ALLOCATION_YEARS,
                      a4_units=a4_units)  # fmt: skip
allocation = float(np.median(res.series["A4_local_revenue"][:, -1]))

# %%
B = config.BENCHMARKS


bases = cs.Bases(
    deficit=B["state_deficit_per_year"][1],
    county_revenue=prices.to_2026(
        B["counties_property_tax_revenue"][1], B["counties_property_tax_revenue"][0]
    ),
    other_revenue=prices.to_2026(B["other_property_tax_revenue"][1], B["other_property_tax_revenue"][0]),
    county_share=A["county_share"].mode,
    other_share=A["other_share"].mode,
    levy_multiple=A["prop_tax_rate"].mode / A["a4_extra_share"].mode,
)
named = [
    {"split": name, **cs.split_burdens(allocation, s, bases)} for name, s in cs.named_splits(bases).items()
]
write_csv(named + cs.grid(allocation, bases, 0.1), config.TABLES_DIR / "a4_cost_splits.csv")
for r in named:
    print(
        f"{r['split']}: state {r['state_share']:.0%} / counties {r['counties_share']:.0%} / "
        f"other {r['other_share']:.0%}; state {r['state_pct_of_deficit']:.2f}% of the deficit, "
        f"counties {r['counties_pct_of_revenue']:.2f}% and districts {r['other_pct_of_revenue']:.2f}% "
        "of their revenue"
    )

# %% [markdown]
# ## State share against everyone else's burden (counties and districts split the rest by their shares)

# %%
sweep = cs.sweep_state_share(allocation, bases)
x = np.array([100 * r["state_share"] for r in sweep])
pct = lambda v: f"{v:.1f}%"
fig = lines_chart(
    x,
    {
        "State (% of deficit)": (np.array([r["state_pct_of_deficit"] for r in sweep]), "#2a78d6"),
        "Counties, districts": (
            np.array([r["counties_pct_of_revenue"] for r in sweep]),
            BASELINE,
        ),
    },  # fmt: skip
    title="A4: who bears the cost depends on the split",
    subtitle=f"Year-10 allocation of {usd(allocation)} a year. Across: the state's share of the cost. "
    "Up: the state's burden as a share of the deficit; counties' and districts' as a share of their own "
    "revenue. The lines cross where the burdens are equal. "
    "Burdens only; this does not score political feasibility.",
    source="State: LAO (2026) deficit. Counties and districts: BOE Publication 306 (FY 2024-25) property tax "
    "revenue, in 2026 dollars.",
    fmt=pct,
    x_label=lambda v: f"{int(v)}%",
)
export_figures([("a4_cost_splits", fig)], config.CHARTS_DIR, suffix="", pdf_name="a4_cost_splits.pdf")
