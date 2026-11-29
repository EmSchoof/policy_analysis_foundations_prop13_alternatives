# %% [markdown]
# # 04 - Alternatives: break-even targets, what-if scenarios and the impact simulation (Parts 2-4)
#
# Question: what does each alternative ADD to the status quo, against the memo's four criteria?
#
#   Part 2  Break-even targets  official rates, the design, the memo's benchmarks   reported
#   Part 3  What-if scenarios   one unknown per alternative, all else sourced         reported
#   Part 4  Impact simulation   full chain, Monte Carlo over input ranges             only once every input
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
from prop13_forecast.modeling import impact  # noqa: E402
from prop13_forecast.reporting.charts import pathway_chart, tornado_chart, usd  # noqa: E402
from prop13_forecast.reporting.export import export_figures, write_csv  # noqa: E402

A = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
phases = impact.load_phases(config.IMPACT_PHASES)
years = np.arange(config.FIRST_FY, config.LAST_FY + 1)
H = len(years)
PROP98, BENCH = config.PROP98_SCENARIOS, config.BENCHMARKS
SIM = dict(phases=phases, allocation_years=config.ALLOCATION_YEARS)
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
n_assume = sum(not a.sourced for a in A.values())
print(f"{n_assume} of {len(A)} inputs are TEAM ASSUMPTIONS awaiting sources (impact_evidence_gaps.csv)")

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
targets, blocked_t = impact.break_even_targets(A, BENCH, PROP98, config.ALLOCATION_YEARS, H)
write_csv(targets, config.TABLES_DIR / "impact_break_even_targets.csv")
rows = [{"rec": t["alternative"][:2], "name": t["alternative"], "chain": t["item"],
         "kpi": fmt_value(t["value"], t["unit"]), "short": t["compared_with"], "long": t["inputs"]}
        for t in targets] + blocked_rows(blocked_t)  # fmt: skip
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
# ## 4. Part 3: what-if scenarios (reported; not predictions)

# %%
scen, blocked_s = impact.what_if_scenarios(
    A, config.WHAT_IF_LEVELS, config.WHAT_IF_NAMES, BENCH, PROP98, config.ALLOCATION_YEARS, H
)
write_csv(scen, config.TABLES_DIR / "impact_what_if_scenarios.csv")
by = defaultdict(list)
for r in scen:
    by[(r["alternative"][:2], r["scenario"])].append(r)


def cell(alt: str, name: str) -> str:
    rs = by[(alt, name)]
    if not rs:
        return ""
    r = rs[0]
    if alt == "A2":
        return f"{usd(r['level'])}/yr newly approved: {usd(r['local_revenue_year1'])} in year 1, " \
               f"{usd(r['local_revenue_final_year'])} by year {H}; no state cost"  # fmt: skip
    if alt == "A3":
        return (
            f"{r['level']:.1%} a year: {usd(r['local_revenue_year1'])} in year 1, "
            f"{usd(r['local_revenue_final_year'])} by year {H}; state saves "
            f"{usd(r['state_savings_final_year_tests_2_3'])} (Tests 2/3)"
        )
    cost = {x["item"].rsplit("Prop 98 ", 1)[1]: x for x in rs}
    t23 = cost["Test 2 or 3"]
    return (f"{usd(r['level'])} of homes/yr: cities {usd(r['city_revenue_full_scale'])} a year; state "
            f"{usd(cost['Test 1']['state_cost_full_scale'])} (Test 1) or {usd(t23['state_cost_full_scale'])} "
            f"(Tests 2/3, {t23['share_of_state_deficit']:.1%} of the deficit)")  # fmt: skip


QUESTION = {
    "A2": "Measures that newly pass at 55% raise this much a year → local revenue as they accumulate",
    "A3": "This share of $646B of entity-held property changes hands a year → new local property tax",
    "A4": "This much home value is completed each year → city revenue and state cost at full scale",
}
rows = []
for alt in impact.ALTS:
    block = [b for b in blocked_s if b["alternative"].startswith(alt)]
    cells = [f"Waiting on: {waiting(block[0])}", "", ""] if block else \
        [cell(alt, n) for n in config.WHAT_IF_NAMES]  # fmt: skip
    rows.append({"rec": alt, "name": impact.label(alt), "chain": QUESTION[alt],
                 "kpi": cells[0], "short": cells[1], "long": cells[2]})  # fmt: skip
pages.append(("impact_what_if", pathway_chart(
    rows, ("Alternative", "What if…", *config.WHAT_IF_NAMES),
    title="What-if scenarios (not predictions)",
    subtitle="Each row varies one unknown at chosen levels; everything else is official data, the design "
    "or the memo's benchmarks.",
    source=f"Levels: config.WHAT_IF_LEVELS (chosen, not sourced). Deficit: LAO (2026), "
    f"{usd(DEFICIT)} a year. These scenarios are not forecasts.",
    height=6.0, xs=(0.0, 0.17, 0.38, 0.59, 0.80), widths=(20, 26, 26, 26, 26),
    muted=("chain",))))  # fmt: skip

# %% [markdown]
# ## 5. Government equity (A4): which cities the allocation reaches
# Each city's share of the allocation equals its share of completed homes, so this needs only HCD data.

# %%
hcd = read_reference(config.DATA_DIR / "hcd_housing_completions.csv")
if hcd:
    latest = max(r["year"] for r in hcd)
    units = defaultdict(float)
    for r in hcd:
        if r["year"] == latest and r["completed_units"]:
            units[r["jurisdiction"]] += r["completed_units"]
    top, top_share = impact.allocation_shares(units)
    write_csv(top, config.TABLES_DIR / "a4_allocation_by_city.csv")
    print(
        f"A4: the top {len(top)} cities would receive {top_share:.0%} of the allocation "
        f"({int(latest)} completions)"
    )

# %% [markdown]
# ## 6. Part 4: the gate
# A projected result is reported only for alternatives with no unsourced input. Today none qualify.

# %%
ready = impact.reportable(A)
for alt in impact.ALTS:
    if alt not in ready:
        n = sum(g["alternative"].startswith(alt) for g in gaps)
        print(f"{impact.label(alt)}: no projected result reported; {n} unsourced input(s)")
if not ready:
    export_figures(pages, config.CHARTS_DIR, suffix="", pdf_name="impact.pdf")
    sys.exit(0)

# %% [markdown]
# ## 7. Impact simulation, one run per Prop 98 scenario (reportable alternatives only)

# %%
summary = []
for name, offset in PROP98.items():
    res = impact.simulate(A, years, config.IMPACT_SIMS, np.random.default_rng(config.IMPACT_SEED),
                          prop98_offset=offset, **SIM)  # fmt: skip
    summary += [{"prop98": name, **r} for r in impact.summarize(res, ready)]
write_csv(summary, config.TABLES_DIR / "impact_summary.csv")

labels = {k: a.label for k, a in A.items()}
for alt in ready:
    rows = impact.tornado(A, years, f"{alt}_local_revenue", prop98_offset=1.0, **SIM)
    pages.append((f"impact_tornado_{alt}", tornado_chart(
        rows, labels, title=f"{impact.label(alt)}: what moves new local revenue",
        subtitle="Each input swung from its low to its high value, all others at their likely value.",
        source="data/impact_assumptions.csv", fmt=usd)))  # fmt: skip
export_figures(pages, config.CHARTS_DIR, suffix="", pdf_name="impact.pdf")
