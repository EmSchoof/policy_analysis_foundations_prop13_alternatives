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

import matplotlib
import numpy as np

matplotlib.use("Agg")

from prop13_forecast import config  # noqa: E402
from prop13_forecast.ingest.sources import read_reference  # noqa: E402
from prop13_forecast.modeling import impact, status_quo_units  # noqa: E402
from prop13_forecast.reporting.charts import pathway_chart, tornado_chart, usd  # noqa: E402
from prop13_forecast.reporting.export import export_figures, write_csv  # noqa: E402

A = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
years = np.arange(1, config.IMPACT_YEARS + 1)  # years since implementation
H = len(years)
PROP98, BENCH = config.PROP98_SCENARIOS, config.BENCHMARKS
SIM = dict(allocation_years=config.ALLOCATION_YEARS)
DEFICIT = BENCH["state_deficit_per_year"][1]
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
write_csv(gaps, config.TABLES_DIR / "impact_evidence_gaps.csv")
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
    return f"{v:,.0f} {unit}" if unit.startswith("measures") else usd(v)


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
targets, blocked_t = impact.break_even_targets(A, BENCH, config.ALLOCATION_YEARS)
write_csv(targets, config.TABLES_DIR / "impact_break_even_targets.csv")
rows = [{"rec": t["alternative"][:2], "name": t["alternative"], "chain": t["item"],
         "kpi": fmt_value(t["value"], t["unit"]), "short": t["compared_with"], "long": t["inputs"]}
        for t in targets] + blocked_rows(blocked_t)  # fmt: skip


def one_a4_row(rows: list[dict]) -> list[dict]:
    """A4 has two targets (cities' $100M; state cost at 1% of the deficit): show them as one row."""
    a4 = [r for r in rows if r["rec"] == "A4"]
    if len(a4) != 2:
        return rows
    cities = next(r for r in a4 if "gives cities" in r["chain"])
    cost = next(r for r in a4 if "state cost" in r["chain"])
    merged = {**cities,
              "chain": "Home value completed per year that gives cities $100M a year at full scale, and "
                       "that makes the state cost 1% of the deficit",
              "kpi": f"{cities['kpi']} for cities; {cost['kpi']} for 1% of the deficit",
              "short": f"{cities['short']}; LAO deficit $15B a year; paid in every Prop 98 case"}  # fmt: skip
    return [merged if r is cities else r for r in rows if r["rec"] != "A4" or r is cities]


rows = one_a4_row(rows)
rows.sort(key=lambda r: r["rec"])
pages.append(("impact_break_even", pathway_chart(
    rows, ("Alternative", "Target", "Value", "Compared with", "Inputs"),
    title="What each alternative must achieve",
    subtitle="Built only from the 1% rate, the proposal's design and the memo's benchmarks. "
    "Targets, not forecasts.",
    source="1% rate: Cal. Const. art. XIII A, § 1. Deficit: LAO (2026). "
    "SB 259 (2016, failed): Senate Appropriations (2016). "
    "Targets waiting on an unsourced input are listed, never computed.",
    height=1.8 + 0.75 * len(rows))))  # fmt: skip

# %% [markdown]
# ## 4. Part 3: what-if (A3 only; not a prediction)
# A3's data (company-owned property value, how often partial transfers occur) is not public, so A3 is shown
# at the revenue estimates documented for similar policies, never forecast.

# %%
scen, blocked_s = impact.what_if_scenarios(A, BENCH)
write_csv(scen, config.TABLES_DIR / "impact_what_if_scenarios.csv")


if blocked_s:
    rows = blocked_rows(blocked_s)
else:
    rows = [{"rec": "A3", "name": impact.label("A3"), "chain": r["scenario"],
             "kpi": f"{usd(r['local_revenue'])} a year on {usd(r['added_taxable_value'])} of added value",
             "short": f"Cities: {usd(r['city_revenue'])} a year",
             "long": f"State saves {usd(r['state_savings_tests_2_3'])} (Tests 2/3)"}
            for r in scen]  # fmt: skip
pages.append(("impact_what_if", pathway_chart(
    rows, ("Alternative", "Documented estimate", "Local revenue", "Cities", "State"),
    title="A3 what-if (not a prediction)",
    subtitle="A3's data is not public, so it is shown at revenue estimates documented for similar policies, "
    "converted at the 1% rate.",
    source="BOE on SB 259 (2016, failed) and AB 2372 (2014); LAO (2020) on Prop 15. "
    "Shares of the 1%: BOE Publication 306 (FY 2024-25).",
    height=1.8 + 0.75 * len(rows), xs=(0.0, 0.17, 0.38, 0.59, 0.80), widths=(20, 26, 26, 26, 26),
    muted=("chain",))))  # fmt: skip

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
    export_figures(pages, config.CHARTS_DIR, suffix="", pdf_name="impact.pdf")
    sys.exit(0)

# %% [markdown]
# ## 7. Impact simulation, one run per Prop 98 scenario (reportable alternatives only)

# %%
# A4's net new housing units are the Part 1 status-quo forecast (analysis/02-03), so the parts agree.
units_model = config.MODELS_DIR / "completed_units_model.json"
if not units_model.exists():
    print("A4: no housing model; run analysis/02_variable_selection.py first")
    sys.exit(1)
units_file = config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv"
a4_units = status_quo_units.paths(units_file, units_model, len(years), config.IMPACT_SIMS,
                                  np.random.default_rng(config.IMPACT_SEED))  # fmt: skip
SIM = dict(SIM, a4_units=a4_units)
summary = []
for name, offset in PROP98.items():
    res = impact.simulate(A, years, config.IMPACT_SIMS, np.random.default_rng(config.IMPACT_SEED),
                          prop98_offset=offset, **SIM)  # fmt: skip
    summary += [{"prop98": name, **r} for r in impact.summarize(res, ready)]
write_csv(summary, config.TABLES_DIR / "impact_summary.csv")

labels = {k: a.label for k, a in A.items()}
for alt in ready:
    rows = impact.tornado(A, years, f"{alt}_local_revenue", prop98_offset=1.0,
                          **dict(SIM, a4_units=np.median(a4_units, axis=0)[None, :]))  # fmt: skip
    pages.append((f"impact_tornado_{alt}", tornado_chart(
        rows, labels, title=f"{impact.label(alt)}: what moves new local revenue",
        subtitle="Each input swung from its low to its high value, all others at their likely value.",
        source="data/impact_assumptions.csv", fmt=usd)))  # fmt: skip
export_figures(pages, config.CHARTS_DIR, suffix="", pdf_name="impact.pdf")
