# %% [markdown]
# # 05 - Exhibits for the presentation and appendix (data only)
#
# Four exhibits built from the status-quo series and the alternatives' structure, each with its source
# line and a CSV of the numbers behind it:
#   1  City tax revenue by source, FY 2005-2025, real dollars        (scope, trends, magnitude)
#   2  How much each revenue source swings                            (CAM: effectiveness, stability)
#   3  Criteria-alternatives matrix (CAM)                             (all four criteria, A1-A4)
#   4  State cost per $1 of new local revenue                         (cost-effectiveness)
# Cells without sourced data say "Not yet measured" (equity today). No interpretation or recommendation text.
#
#   python analysis/05_exhibits.py      (needs data/status_quo/city_tax_revenue_fy.csv)

# %%
import csv
import sys

import matplotlib

matplotlib.use("Agg")

from prop13_forecast import config  # noqa: E402
from prop13_forecast.modeling import exhibits as ex  # noqa: E402
from prop13_forecast.modeling import impact  # noqa: E402
from prop13_forecast.reporting.charts import BASELINE, lines_chart, pathway_chart, usd  # noqa: E402
from prop13_forecast.reporting.export import export_figures, write_csv  # noqa: E402

PATH = config.DATA_DIR / "status_quo" / "city_tax_revenue_fy.csv"
if not PATH.exists():
    print(
        f"{PATH.name} not found: pull the status-quo data first (python -m prop13_forecast.ingest.status_quo)"
    )
    sys.exit(0)

fy, series = ex.load_status_quo(PATH)
first, last = int(fy[0]), int(fy[-1])
fy_label = lambda v: f"FY{int(v) % 100:02d}"  # noqa: E731
esc = lambda s: s.replace("$", "\\$")  # noqa: E731  matplotlib reads text between two $ as math
SRC = (
    "Source: California State Controller's Office (2026), City - Revenues; U.S. Bureau of Labor Statistics "
    "(2026), CPI-U. Links for every exhibit: outputs/tables/exhibit_sources.csv"
)
pages = []

# %% [markdown]
# ## Exhibit 1: city tax revenue by source

# %%
colors = {"property_tax_real": "#2a78d6", "sales_tax_real": "#eda100", "other_taxes_real": BASELINE}
pages.append(
    (
        "exhibit_1_city_tax_trends",
        lines_chart(
            fy,
            {ex.SOURCES[k]: (series[k], colors[k]) for k in ex.SOURCES},
            title=f"City tax revenue by source, FY {first}-{last}",
            subtitle=f"All California cities combined, in real FY {last} dollars. Excludes voter-approved "
            "debt levies and redevelopment wind-down payments.",
            source=SRC,
            fmt=usd,
            x_label=fy_label,
        ),
    )
)
write_csv(
    [{"fy": int(y), **{k: float(series[k][i]) for k in ex.SOURCES}} for i, y in enumerate(fy)],
    config.TABLES_DIR / "exhibit_1_city_tax_trends.csv",
)

# %% [markdown]
# ## Exhibit 2: how much each revenue source swings

# %%
stab = ex.stability_rows(fy, series, config.RECESSION_FYS)
write_csv(stab, config.TABLES_DIR / "exhibit_2_revenue_stability.csv")
rec_years = ", ".join(f"FY {y}" for y in config.RECESSION_FYS)
rows = [
    {
        "rec": "",
        "name": r["revenue_source"],
        "chain": f"{ex.money(r['latest_revenue_real'])} a year (FY{r['latest_fy']})",
        "kpi": f"{r['yearly_swing_pts']:.1f} points",
        "short": f"{r['worst_year_change_pct']:+.1f}% (FY{r['worst_fy']})",
        "long": f"{r['recession_years_avg_change_pct']:+.1f}% a year",
    }
    for r in stab
]
pages.append(
    (
        "exhibit_2_revenue_stability",
        pathway_chart(
            [{k: esc(v) for k, v in r.items()} for r in rows],
            (
                "Revenue source",
                "Revenue, latest year (real)",
                "Yearly swing",
                "Worst year",
                "Recession years",
            ),
            title="How much each city revenue source swings",
            subtitle=f"Yearly swing = standard deviation of real yearly growth, FY {first + 1}-{last}. "
            f"Recession years: {rec_years}.",
            source=SRC,
            height=4.4,
            xs=(0.0, 0.25, 0.5, 0.67, 0.84),
            widths=(28, 24, 16, 20, 16),
            muted=(),
        ),
    )
)

# %% [markdown]
# ## Exhibit 4 numbers first (they feed the CAM table): state cost per $1 of new local revenue

# %%
A = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
cost = ex.cost_effectiveness(config.PROP98_SCENARIOS, A["school_share"].mode)
write_csv(cost, config.TABLES_DIR / "exhibit_4_cost_effectiveness.csv")
cases = list(config.PROP98_SCENARIOS)
by = {}
for r in cost:
    by.setdefault(r["alternative"], {})[r["prop98_case"]] = r
rows = [
    {
        "rec": alt[:2],
        "name": alt,
        "chain": "State General Fund cost per $1 of new annual local revenue",
        "kpi": ex.per_dollar_text(c[cases[0]]),
        "short": ex.per_dollar_text(c[cases[1]]),
        "long": ex.COST_BASIS[alt[:2]],
    }
    for alt, c in by.items()
]
pages.append(
    (
        "exhibit_4_cost_effectiveness",
        pathway_chart(
            [{k: esc(v) for k, v in r.items()} for r in rows],
            ("Alternative", "Measure", f"Prop 98 {cases[0]}", f"Prop 98 {cases[1]}", "Why"),
            title="Cost-effectiveness: state cost per $1 of new local revenue",
            subtitle="LAO (2026) shows Test 1 operative from 2024-25 through 2026-27; "
            "Tests 2 and 3 are shown as the alternative case.",
            source="Source: Legislative Analyst's Office (2026), Proposition 98 key inputs and outcomes "
            "under the 2026-27 budget package. Links: outputs/tables/exhibit_sources.csv",
            height=4.8,
            xs=(0.0, 0.17, 0.4, 0.58, 0.76),
            widths=(20, 26, 20, 20, 30),
            muted=("chain",),
        ),
    )
)

# %% [markdown]
# ## Exhibit 3: criteria-alternatives matrix (CAM)

# %%
with open(config.DATA_DIR / "a2" / "ballot_stated_revenue.csv", newline="") as f:
    reported = [
        float(r["stated_annual_revenue_usd"]) for r in csv.DictReader(f) if r["stated_annual_revenue_usd"]
    ]
cam = ex.cam_rows(
    latest_fy=last,
    total=sum(float(series[k][-1]) for k in ex.SOURCES),
    stab=stab,
    approval=config.APPROVAL_PATHS,
    cost_rows=cost,
    rate=A["prop_tax_rate"].mode,
    extra_share=A["a4_extra_share"].mode,
    allocation_years=config.ALLOCATION_YEARS,
    a2_reported=(len(reported), sum(reported)),
)
write_csv(cam, config.TABLES_DIR / "exhibit_3_cam_table.csv")
rows = [
    {
        "rec": r["alternative"][:2],
        "name": r["alternative"],
        "chain": r["effectiveness"],
        "kpi": r["feasibility"],
        "short": r["equity"],
        "long": r["cost"],
    }
    for r in cam
]
pages.insert(
    2,
    (
        "exhibit_3_cam_table",
        pathway_chart(
            [{k: esc(v) for k, v in r.items()} for r in rows],
            ("Alternative", "Effectiveness", "Political feasibility", "Equity", "Cost"),
            title="Criteria-alternatives matrix (CAM)",
            subtitle=f'Measured values only. "{ex.NOT_MEASURED}" marks a cell with no sourced data.',
            source=SRC + "; Legislative Analyst's Office (2026), Prop 98; California Constitution",
            height=8.6,
            xs=(0.0, 0.15, 0.41, 0.63, 0.8),
            widths=(16, 32, 28, 22, 26),
            muted=(),
        ),
    ),
)

# %% [markdown]
# ## Write the figures and the source list (author, date, link) the slides need

# %%
write_csv(
    [
        {"exhibit": key, "citation": cite, "describes": what, "link": link}
        for key, sources in config.EXHIBIT_SOURCES.items()
        for cite, what, link in sources
    ],
    config.TABLES_DIR / "exhibit_sources.csv",
)
export_figures(pages, config.CHARTS_DIR, suffix="", pdf_name="exhibits.pdf")
