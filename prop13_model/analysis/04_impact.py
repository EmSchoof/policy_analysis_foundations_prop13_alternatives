# %% [markdown]
# # 04 - Alternatives: break-even targets, what-if scenarios and the impact simulation (Parts 2-4)
#
# Question: what does each alternative ADD to the status quo, against the memo's four criteria?
#
#   Part 2  Break-even targets  official rates, the design, the memo's benchmarks   reported
#   Part 3  What-if (A3)        A3's data is not public: documented estimates        reported
#   Part 4  Impact simulation   A2, A4: forecast from public data, Monte Carlo       only once every input
#                                                                                     behind it is sourced
#   Feasibility                 approval path per alternative (APPROVAL_PATHS)        reported, not modeled
#   Government equity (A4)      each city's share of completed homes (HCD)            once HCD data exists
#
#   python analysis/04_impact.py      (needs no warehouse)

# %%
import sys
from collections import defaultdict
from dataclasses import replace

import matplotlib
import numpy as np

matplotlib.use("Agg")

from prop13_forecast import config
from prop13_forecast.ingest import impact_inputs as ii
from prop13_forecast.ingest.sources import read_reference
from prop13_forecast.modeling import exhibits, housing_what_if, impact, status_quo_units, worlds
from prop13_forecast.reporting.charts import pathway_chart
from prop13_forecast.reporting.export import chart_key, export_figures, write_csv
from prop13_forecast.reporting.formatting import dollars_chart

A = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
# A2 revenue per measure is resampled from the 15 sourced amounts (see impact.Assumption.sample)
A["a2_revenue_per_measure"] = replace(A["a2_revenue_per_measure"], sample=ii.a2_sample_amounts())
years = np.arange(1, config.IMPACT_YEARS + 1)  # years since implementation
H = len(years)
PROP98, BENCH = config.PROP98_SCENARIOS, config.BENCHMARKS
SIM = dict(allocation_years=config.ALLOCATION_YEARS)
pages = []

# %% [markdown]
# ## 1. What is known, and what blocks an estimate

# %%
write_csv(
    [{"key": a.key, "alternative": a.alternative, "label": a.label, "low": a.low, "mode": a.mode,
      "high": a.high, "unit": a.unit, "status": a.status, "source": a.source} for a in A.values()],
    config.TABLES_DIR / "impact_inputs_used.csv",
)  # fmt: skip
gaps = impact.evidence_gaps(A)
gaps_file = config.TABLES_DIR / "impact_evidence_gaps.csv"
if gaps:
    write_csv(gaps, gaps_file)
else:
    gaps_file.unlink(missing_ok=True)  # no gaps: do not leave an old file behind
print(f"{len(gaps)} of {len(A)} inputs lack a source (impact_evidence_gaps.csv)")

# %% [markdown]
# ## 2. Political feasibility: the approval path (reported, not modeled)

# %%
write_csv(
    [{"alternative": f"{alt} {impact.ALTERNATIVES[alt]}", "approval_path": path, "requires": req}
     for alt, (path, req) in config.APPROVAL_PATHS.items()],
    config.TABLES_DIR / "feasibility_approval_paths.csv",
)  # fmt: skip

# %% [markdown]
# ## 2b. Cost: self-funded = no rise in state General Fund spending, per Prop 98 case

# %%
write_csv(impact.self_funding(PROP98), config.TABLES_DIR / "self_funding.csv")


def fmt_value(v: float, unit: str) -> str:
    if not np.isfinite(v):
        return "never (no state cost under this test)"
    if unit.startswith("share"):
        return f"{v:.2%} a year"
    return f"{v:,.1f} {unit}" if unit.startswith("measures") else dollars_chart(v)


def waiting(b: dict) -> str:
    """The inputs a blocked row waits on, by their readable labels."""
    return ", ".join(A[k].label.lower() for k in b["waiting_on"].split(", "))


def blocked_rows(blocked: list[dict]) -> list[dict]:
    return [
        {"rec": b["alternative"][:2], "name": b["alternative"], "chain": b["item"],
         "kpi": "Not shown yet", "short": f"Waiting on: {waiting(b)}", "long": ""}
        for b in blocked
    ]  # fmt: skip


# %% [markdown]
# ## 3. Part 2: break-even targets (reported)

# %%
targets, blocked_t = impact.break_even_targets(A, config.ALLOCATION_YEARS, config.IMPACT_YEARS)
write_csv(targets, config.TABLES_DIR / "impact_break_even_targets.csv")
rows = [{"rec": t["alternative"][:2], "name": t["alternative"], "chain": t["item"],
         "kpi": fmt_value(t["value"], t["unit"]), "short": t["compared_with"], "long": t["inputs"]}
        for t in targets] + blocked_rows(blocked_t)  # fmt: skip


rows.sort(key=lambda r: r["rec"])
pages.append((chart_key("all", "impact_break_even"), pathway_chart(
    rows, ("Alternative", "Target", "Value", "Compared with", "Inputs"),
    title="What each alternative must achieve",
    subtitle="Built only from the 1% rate, the proposal's design and the memo's benchmarks. "
    "Targets, not forecasts.",
    source="1% rate: Cal. Const. art. XIII A, § 1. Deficit: LAO (2026). "
    "SB 259 (2016, failed): Senate Appropriations (2016). "
    "Targets waiting on an unsourced input are listed, never computed.",
    height=1.8 + 0.75 * len(rows), xs=(0.0, 0.19, 0.55, 0.68, 0.82),
    widths=(24, 46, 14, 16, 26))))  # fmt: skip

# %% [markdown]
# ## 4. Part 3: what-if (A3 only; not a prediction)
# A3's data (company-owned property value, how often partial transfers occur) is not public, so A3 is shown
# at the revenue estimates documented for similar policies, never forecast.

# %%
scen, blocked_s = impact.what_if_scenarios(A, BENCH)
write_csv(scen, config.TABLES_DIR / "impact_what_if_scenarios.csv")


# %% [markdown]
# ## 5. Government equity (A4): which cities the allocation reaches
# Each city's share of the allocation equals its share of completed homes, so this needs only HCD data.
# Unincorporated county areas are left out: the allocation goes to cities.

# %%
hcd = read_reference(config.A4_DIR / "hcd_housing_completions.csv")
if hcd:
    latest = max(r["year"] for r in hcd)
    units = defaultdict(float)
    for r in hcd:
        if r["year"] == latest and r["completed_units"]:
            units[r["jurisdiction"]] += r["completed_units"]
    top, top_share = impact.allocation_shares(impact.cities_only(units))
    write_csv(top, config.TABLES_DIR / "a4_allocation_by_city.csv")
    print(
        f"A4: the top {len(top)} cities would receive {top_share:.0%} of the allocation "
        f"({int(latest)} completions)"
    )

# %% [markdown]
# ## 6. Part 4: the gate
# A projected result is reported only for forecast alternatives (A2, A4) with no unsourced input.

# %%
ready = impact.reportable(A)
for alt in impact.SIMULATED:
    if alt not in ready:
        n = sum(g["alternative"].startswith(alt) for g in gaps)
        print(f"{impact.label(alt)}: no projected result reported; {n} unsourced input(s)")
if not ready:
    export_figures(pages, config.CHARTS_DIR)
    sys.exit(0)

# %% [markdown]
# ## 7. Impact simulation, one run per Prop 98 scenario (reportable alternatives only)

# %%
# The status quo and the alternatives run on the SAME draws: step 03 saved the "if nothing changes" paths
# (property tax, sales tax, net new housing units); A4's units are those paths, so draw i is one world.
if not config.STATUS_QUO_PATHS.exists():
    print("No status-quo draws; run analysis/03_scenarios.py first")
    sys.exit(1)
base = worlds.load_paths(config.STATUS_QUO_PATHS)
n_draws = base["completed_units"].shape[0]
# Year 1 is FY2026, and FY2026 is already observed (DOF, calendar 2025), so it is the same in every draw. The
# simulated housing paths start one year later (FY2027), so years 2 to 10 take paths for FY2027 to FY2035.
observed_fy2026 = status_quo_units.observed_units(config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv")[-1]
a4_units = np.column_stack([np.full(n_draws, observed_fy2026), base["completed_units"][:, : len(years) - 1]])
SIM = dict(SIM, a4_units=a4_units)
res = impact.simulate(A, years, n_draws, np.random.default_rng(config.IMPACT_SEED), **SIM)
write_csv(impact.summarize(res, ready), config.TABLES_DIR / "impact_summary.csv")

# A2 and A4 results year by year (middle estimate and likely range), for the overview charts
BY_YEAR = ("A2_local_revenue", "A4_local_revenue", "A4_counties_forgo", "A4_other_districts_forgo",
           "A4_new_home_property_tax", "A4_cities_new_tax", "A4_counties_new_tax", "A4_districts_new_tax",
           "A4_schools_new_tax")  # fmt: skip
by_year = []
for name in BY_YEAR:
    q = np.quantile(res.series[name], (0.10, 0.50, 0.90), axis=0)
    by_year += [{"series": name, "year": int(y), "p10": q[0, k], "p50": q[1, k], "p90": q[2, k]}
                for k, y in enumerate(years)]  # fmt: skip
write_csv(by_year, config.TABLES_DIR / "impact_by_year.csv")

# %% [markdown]
# ## 8. A4 housing what-if: extra homes on top of the status-quo forecast (low = none, high = SPUR's gap)

# %%
ratio = housing_what_if.high_ratio(read_reference(config.SPUR_PERMITS))
extra = housing_what_if.extra_units(a4_units, ratio)
# One row per implementation year, same columns in every row. Year 1 is FY2026 (observed, no spread);
# years 2 to 10 are the simulated housing forecast (FY2027 to FY2035). extra_high: high-case extra homes.
FIRST_FY = 2026  # fiscal year of implementation year 1 (the taxes' first forecast year)
what_if_rows = []
for k, y in enumerate(years):
    b = np.quantile(a4_units[:, k], (0.10, 0.50, 0.90))
    e = np.quantile(extra["high"][:, k], (0.10, 0.50, 0.90))
    what_if_rows.append({
        "year": int(y), "fiscal_year": FIRST_FY + int(y) - 1,
        "case": "observed (DOF)" if k == 0 else "forecast",
        "base_p10": b[0], "base_p50": b[1], "base_p90": b[2],
        "extra_low": 0.0,
        "extra_high_p10": e[0], "extra_high_p50": e[1], "extra_high_p90": e[2],
        "ratio_high": ratio,
    })  # fmt: skip
write_csv(what_if_rows, config.TABLES_DIR / "a4_housing_what_if.csv")

# %% [markdown]
# ## 8b. Paired comparison: each alternative against the status quo, draw by draw

# %%
prop = base["city_property_tax"][:, : len(years)]
sales = base["city_sales_tax"][:, : len(years)]
other_now = exhibits.load_status_quo(config.STATUS_QUO_DIR / "city_tax_revenue_fy.csv")[1][
    "other_taxes_real"
][-1]
total = prop + sales + other_now  # other taxes are not forecast: held at the latest year
paired = worlds.paired_rows("A2_city_taxes", total, total + res.series["A2_local_revenue"], years)
# A4's gain is the allocation only: the cities' regular share of the new homes' tax is what they would get
# anyway from new housing, so it is not caused by A4. The high case scales the allocation by the extra-homes ratio.
paired += worlds.paired_rows("A4_city_property_tax_low", prop, prop + res.series["A4_local_revenue"], years)
paired += worlds.paired_rows(
    "A4_city_property_tax_high", prop, prop + res.series["A4_local_revenue"] * ratio, years
)
paired += worlds.paired_rows("A4_new_homes_high", a4_units, a4_units * ratio, years)
for r in scen:  # A3 is a fixed what-if: the same amount added in every world (cities' share of each estimate)
    added = np.full_like(prop, float(r["city_revenue"]))
    paired += worlds.paired_rows(f"A3_city_property_tax:{r['scenario']}", prop, prop + added, years)
write_csv(paired, config.TABLES_DIR / "impact_paired_by_year.csv")
export_figures(pages, config.CHARTS_DIR)
