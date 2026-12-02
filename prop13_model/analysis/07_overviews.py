# %% [markdown]
# # 07 - Overview and comparison charts for a general audience
#
# Overview pages: the status quo (doing nothing, with the feasibility scorecard) and one per alternative
# (A2, A3, A4): each has the revenue chart (doing nothing and that alternative only) and a scorecard.
# Comparison charts (used in the conclusions): who gains and who pays, and the same revenue chart.
# Built from the tables the other steps write, so run those first.
#
#   python analysis/07_overviews.py      (after 03, 04 and 05)

# %%
import csv
import sys
from collections import defaultdict

import matplotlib
import numpy as np

matplotlib.use("Agg")

from prop13_forecast import config
from prop13_forecast.ingest import impact_inputs as ii
from prop13_forecast.modeling import exhibits as ex
from prop13_forecast.modeling import impact, prices
from prop13_forecast.reporting import overviews as ov
from prop13_forecast.reporting.export import chart_key, export_figures, write_csv
from prop13_forecast.reporting.formatting import dollars_words
from prop13_forecast.reporting.overviews import ALT_COLORS, AMBER, BLUE, GRAY

T = config.TABLES_DIR


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


needed = [
    T / "scenarios_summary.csv",
    T / "exhibit_2_revenue_stability.csv",
    T / "impact_by_year.csv",
    T / "impact_what_if_scenarios.csv",
    T / "a4_allocation_by_city.csv",
    T / "a4_housing_what_if.csv",
    T / "impact_paired_by_year.csv",
]
missing = [p.name for p in needed if not p.exists()]
if missing:
    print(f"Missing {', '.join(missing)}: run analysis/03, 04 and 05 first.")
    sys.exit(1)

scen = defaultdict(dict)  # metric -> quantile -> {period: value}
for r in read(T / "scenarios_summary.csv"):
    scen[r["metric"]].setdefault(float(r["quantile"]), {})[int(r["period"])] = float(r["value"])


def fan(metric):
    years = sorted(scen[metric][0.5])
    return np.array(years), tuple(np.array([scen[metric][q][y] for y in years]) for q in (0.1, 0.5, 0.9))


by_year = defaultdict(dict)  # series -> quantile -> array over years
for r in read(T / "impact_by_year.csv"):
    for q, k in ((0.1, "p10"), (0.5, "p50"), (0.9, "p90")):
        by_year[r["series"]].setdefault(q, []).append(float(r[k]))
YEARS = np.array(sorted({int(r["year"]) for r in read(T / "impact_by_year.csv")}))


def band(series):
    return tuple(np.array(by_year[series][q]) for q in (0.1, 0.5, 0.9))


def money(v):
    return dollars_words(v)


# %% [markdown]
# ## Shared data: the status quo, and each alternative against it

# %%
fy, series = ex.load_status_quo(config.STATUS_QUO_DIR / "city_tax_revenue_fy.csv")
# Latest actual city taxes (FY2025, 2026 dollars): the figure every "doing nothing" statement starts from
ACTUAL_TOTAL = sum(float(series[k][-1]) for k in ex.SOURCES)
fc_years, prop_fc = fan("city_property_tax")
_, sales_fc = fan("city_sales_tax")
h_years, h_fc = fan("completed_units")
FYEARS = np.asarray(fc_years)[1 : len(YEARS) + 1]  # implementation year 1 is FY2027 (taxes are stored from FY2026)
paired = {(r["series"], int(r["year"])): r for r in read(T / "impact_paired_by_year.csv")}


def curve(series_name, which):
    """(p10, p50, p90) by year for one paired series; which is 'base', 'with' or 'diff'."""
    return tuple(
        np.array([float(paired[(series_name, int(y))][f"{which}_{q}"]) for y in YEARS])
        for q in ("p10", "p50", "p90")
    )


BASE_TOTAL = float(paired[("A2_city_taxes", int(YEARS[-1]))]["base_p50"])  # all city taxes, year 10
ratio = float(read(T / "a4_housing_what_if.csv")[-1]["ratio_high"])
a2_lo, a2_mid, a2_hi = a2 = band("A2_local_revenue")
a4_low = band("A4_local_revenue")
a4_high = tuple(v * ratio for v in a4_low)  # the allocation is proportional to the homes built
# The city share of the 1% (BOE, FY 2024-25), from the shared inputs (used in the A3 text)
CITY_SHARE = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)["city_share"].mode
# The assumption values behind each chart, read from the assumptions file (sources in data/ and docs/04_sources.md)
A_IN = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
_a2_amounts = ii.a2_sample_amounts()
INPUTS = {
    "A2": (
        f"Inputs: {A_IN['a2_measures_per_year'].mode:.1f} measures a year pass at 55% (city special taxes, "
        f"2018 to 2026); median ${A_IN['a2_revenue_per_measure'].mode / 1e6:.1f}M a year each, average "
        f"${np.mean(_a2_amounts) / 1e6:.1f}M (city estimates, 2026 dollars)."
    ),
    "A3": (
        "Inputs: BOE estimates for two similar bills, $26M (SB 259, 2016) and $73M (AB 2372, 2014), in 2026 "
        f"dollars; 1% rate; cities get {CITY_SHARE:.1%} of the tax (BOE Publication 306)."
    ),
    "A4": (
        f"Inputs: {A_IN['a4_extra_share'].mode:.1%} of each new home's value a year for 10 years; "
        f"${A_IN['a4_new_unit_av'].mode / 1e3:,.0f}K per home (Census ACS, 2026 dollars); new homes from the "
        f"status-quo forecast. Shares of the 1%: cities {CITY_SHARE:.1%}, counties "
        f"{A_IN['county_share'].mode:.1%}, districts {A_IN['other_share'].mode:.1%} (BOE Publication 306)."
    ),
    "HOUSING": (
        f"Inputs: net new homes (DOF E-5 and E-8); high case {ratio:.2f} times the homes (SPUR and "
        "California Forward, 2020)."
    ),
}

names = {
    "BOE, SB 259 (2016, failed)": "Board of Equalization estimate for SB 259 (2016)",
    "BOE, AB 2372 (2014)": "Board of Equalization estimate for AB 2372 (2014)",
}
# The what-if table keeps all four documented estimates (BOE's two and the LAO's two on Prop 15). The charts
# show BOE's two only: Prop 15 (2020) failed and covered full commercial reassessment, a broader policy.
wi = [r for r in read(T / "impact_what_if_scenarios.csv") if r["scenario"].startswith("BOE")]
scenarios_a3 = [
    {
        "label": names.get(r["scenario"], r["scenario"]),
        "total": float(r["local_revenue"]),
        "schools": float(r["school_revenue"]),
        "counties": float(r["county_revenue"]),
        "cities": float(r["city_revenue"]),
        "other": float(r["other_revenue"]),
        "state_savings": float(r["state_savings_tests_2_3"]),
    }
    for r in wi
]
by_scenario = {r["scenario"]: sc for r, sc in zip(wi, scenarios_a3, strict=True)}
LOW, HIGH = "BOE, SB 259 (2016, failed)", "BOE, AB 2372 (2014)"  # BOE's two estimates (the lower, the higher)
a3_lo, a3_hi = by_scenario[LOW]["cities"], by_scenario[HIGH]["cities"]  # cities' share of BOE's estimates
save = [sc["state_savings"] for sc in scenarios_a3]
revenue = {
    "fyears": FYEARS,
    "a2": a2,
    "a3": (a3_lo, a3_hi),
    "a4_low": a4_low,
    "a4_high": a4_high,
}


def pct(v):
    return v / BASE_TOTAL * 100


def pct_s(v):
    """A share of city taxes as text; two decimals under 1%, so a small share is not rounded away."""
    x = pct(v)
    return f"{x:.2f}%" if x < 1 else f"{x:.1f}%"


summary = [
    {
        "key": "SQ",
        "heading": "Doing nothing",
        "big": "$0 extra",
        "small": f"No real growth: city taxes stay near {money(ACTUAL_TOTAL)} a year (FY2025, 2026 dollars).",
        "color": GRAY,
    },
    {
        "key": "A2",
        "heading": "A2: 55% threshold",
        "big": f"+{money(a2_mid[-1])} a year",
        "small": f"{pct_s(a2_mid[-1])} of city taxes (a floor). State cost $0. "
        "Two-thirds of the Legislature + voter majority.",
        "color": ALT_COLORS["A2"],
    },
    {
        "key": "A3",
        "heading": "A3: proportional reassessment (what-if)",
        "big": f"+{money(a3_lo)} to {money(a3_hi)} a year",
        "small": f"{pct_s(a3_lo)} to {pct_s(a3_hi)} of city taxes, at BOE's two estimates. "
        f"State saves up to {money(max(save))}. "
        "Two-thirds of the Legislature + Governor's signature.",
        "color": ALT_COLORS["A3"],
    },
    {
        "key": "A4",
        "heading": "A4: housing growth allocation",
        "big": f"+{money(a4_low[1][-1])} a year",
        "small": f"{pct_s(a4_low[1][-1])} of city taxes with no extra homes. Up to "
        f"{money(a4_high[1][-1])} a year, {pct_s(a4_high[1][-1])}, if it adds homes (an upper bound). "
        "State cost $0. "
        "Simple majority of the Legislature + Governor's signature.",
        "color": ALT_COLORS["A4"],
    },
]

# %% [markdown]
# ## Status quo

# %%
with open(config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv", newline="") as f:
    dof = [
        (int(r["year"]) + 1, float(r["net_new_units"])) for r in csv.DictReader(f)
    ]  # labeled by fiscal year
h_hist_years = [y for y, _ in dof]
h_hist_values = [v for _, v in dof]
stab = read(T / "exhibit_2_revenue_stability.csv")
keys = {"Property": "property", "Sales": "sales", "Other": "other"}
stability = [
    {
        "label": r["revenue_source"].split(" (")[0],
        "key": next(v for k, v in keys.items() if r["revenue_source"].startswith(k)),
        "swing": float(r["yearly_swing_pct"]),
        "worst_pct": float(r["worst_year_change_pct"]),
        "worst_pct_abs": abs(float(r["worst_year_change_pct"])),
        "worst_fy": int(r["worst_fy"]),
    }
    for r in stab
]
sq = {s["key"]: s for s in stability}
total = sum(float(series[k][-1]) for k in ex.SOURCES)
peak_fy, peak_units = max(dof, key=lambda t: t[1])
low_fy, low_units = min(dof, key=lambda t: t[1])
fig = ov.status_quo_overview(
    {
        "source": (
            "Sources: California State Controller (2026), City - Revenues; U.S. Bureau of Labor Statistics "
            "(2026), CPI-U; California Department of Finance, E-5 and E-8 housing estimates; LAO (2026); "
            "Insurance Journal (2025). Years are fiscal years (July to June), labeled by the year they end."
        ),
        "revenue": revenue,
        "summary": summary,
        "total": {
            "fy": fy,
            "history": series["property_tax_real"] + series["sales_tax_real"] + series["other_taxes_real"],
            "years": FYEARS,
            "forecast": curve("A2_city_taxes", "base"),  # do nothing: property + sales + other held at latest
        },
    }
)
export_figures([(chart_key("A1", "overview"), fig)], config.CHARTS_DIR)

# The least-squares trend lines on the status-quo page, as numbers (slope per year, 95% range, R squared)
trend_rows = []
for name, x, y, unit in (
    ("Property tax (incl. VLF in-lieu)", fy, series["property_tax_real"], "2026 dollars"),
    ("Sales tax", fy, series["sales_tax_real"], "2026 dollars"),
    ("Other taxes", fy, series["other_taxes_real"], "2026 dollars"),
    ("Net new housing units", np.asarray(h_hist_years), np.asarray(h_hist_values), "units"),
):
    st = ov.regression_stats(x, y)
    trend_rows.append({
        "series": name, "unit": unit, "first_fy": int(np.min(x)), "last_fy": int(np.max(x)),
        "n_years": st["n"], "slope_per_year": st["slope"], "slope_95_low": st["slope_ci_low"],
        "slope_95_high": st["slope_ci_high"], "intercept": st["intercept"], "r_squared": st["r2"],
        "p_value_slope": st["p_value"],
    })  # fmt: skip
write_csv(trend_rows, config.TABLES_DIR / "status_quo_trend.csv")

mid = {k: float(np.array(by_year[k][0.5])[-1]) for k in by_year}

# %% [markdown]
# ## Each alternative's panels (the who-gains-and-who-pays chart, used on the overview pages and in the conclusions): one per alternative, only what compares it with the status quo

# %%
SRC_COMPARE = (
    "These charts come from the same simulated futures (20,000 replays of the next ten years). "
    "Dollars are in 2026 prices. Status quo: Part 1 forecast, median."
)


common = {"revenue": revenue, "source": SRC_COMPARE}
# Extra revenue per city: the statewide extra for cities divided by the number of cities in the State
# Controller's list (an average: A2 only reaches cities that pass a tax, A4 follows each city's new homes)
with open(config.DATA_DIR / "reference" / "california_cities_sco.csv", newline="") as f:
    city_rows = list(csv.DictReader(f))
last_year = max(r["last_fy"] for r in city_rows)
n_cities = sum(r["last_fy"] == last_year for r in city_rows)


def who_gains(cities, schools=0.0, counties=0.0, districts=0.0, state=0.0):
    """Change from doing nothing in year 10, $M a year, for each recipient: the same five rows for every
    alternative (a loss is negative; the state row is what it spends less)."""
    return [
        ("Cities", cities / 1e6),
        ("Schools", schools / 1e6),
        ("Counties", counties / 1e6),
        ("Special districts", districts / 1e6),
        ("State budget (spends less)", state / 1e6),
    ]


hi_sc = by_scenario[HIGH]
a2_year10 = float(a2_mid[-1])
# One scale for the three "who gains" charts too (the largest bar of any alternative)
GAIN_SCALE = max(
    abs(v)
    for _, v in who_gains(
        float(mid["A4_local_revenue"]),
        counties=-float(mid["A4_counties_forgo"]),
        districts=-float(mid["A4_other_districts_forgo"]),
    )
)
# Cities' regular share of the new homes' 1% tax: they get it anyway from new housing, so it is shown, not counted
REGULAR_CITY = float(mid["A4_cities_new_tax"]) - float(mid["A4_local_revenue"])
GAIN_SCALE = max(GAIN_SCALE, REGULAR_CITY)
GAIN_NOTE = "Change from doing nothing, year 10."


def per_city_text(statewide: float) -> str:
    """The statewide extra for cities, as the average per city (for the notes)."""
    return f"Per city, on average: {dollars_words(statewide / n_cities)} a year."


# Each payer's own property tax base (BOE Publication 306, FY 2024-25, in 2026 dollars), the same bases the
# cost-split analysis uses, so a bar can be read as a share of what that payer collects.
COUNTY_BASE = prices.to_2026(
    config.BENCHMARKS["counties_property_tax_revenue"][1],
    config.BENCHMARKS["counties_property_tax_revenue"][0],
)
DISTRICT_BASE = prices.to_2026(
    config.BENCHMARKS["other_property_tax_revenue"][1], config.BENCHMARKS["other_property_tax_revenue"][0]
)
COUNTY_PCT = float(mid["A4_counties_forgo"]) / COUNTY_BASE
DISTRICT_PCT = float(mid["A4_other_districts_forgo"]) / DISTRICT_BASE
a4_rows = who_gains(
    float(mid["A4_local_revenue"]),
    counties=-float(mid["A4_counties_forgo"]),
    districts=-float(mid["A4_other_districts_forgo"]),
)
a4_rows[0] = (f"Cities: +\\${REGULAR_CITY / 1e9:.3f}B a year (normal 12.2%) + "
              f"\\${float(mid['A4_local_revenue']) / 1e6:,.0f}M a year (extra 0.1%)", a4_rows[0][1])
a4_rows[2] = (f"Counties\n−{COUNTY_PCT:.1%}", a4_rows[2][1])
a4_rows[3] = (f"Special districts\n−{DISTRICT_PCT:.1%}", a4_rows[3][1])
a4_rows.append(("Cities' usual share (not from A4)", REGULAR_CITY / 1e6))

charts = {
    "A2": {
        "title": "A2 (55% threshold) compared with doing nothing",
        "subtitle": "Who gains and who pays in year 10. A floor: only the 14 measures with a city figure (a 2024 renewal is excluded).",
        "key": "A2",
        "panels": [
            {
                "kind": "gain_pay",
                "title": "Who gains and who pays? (year 10)",
                "note": GAIN_NOTE + " " + per_city_text(a2_year10),
                "rows": who_gains(a2_year10),
                "color": ALT_COLORS["A2"],
                "scale": GAIN_SCALE,
            }
        ],
    },
    "A3": {
        "title": "A3 (proportional reassessment, a what-if) compared with doing nothing",
        "subtitle": "Who gains and who pays in year 10 at BOE's higher estimate. A what-if, not a forecast.",
        "key": "A3",
        "panels": [
            {
                "kind": "gain_pay",
                "title": "Who gains and who pays? (higher estimate, year 10)",
                "note": GAIN_NOTE + " " + per_city_text(hi_sc["cities"]),
                "rows": who_gains(
                    *(hi_sc[k] for k in ("cities", "schools", "counties", "other", "state_savings"))
                ),
                "color": ALT_COLORS["A3"],
                "whatif": True,  # own bar scale: A3 is small next to A4, and its bars would be unreadable otherwise
            }
        ],
    },
    "A4": {
        "title": "A4 (housing growth allocation) compared with doing nothing",
        "subtitle": "Who gains and who pays in year 10 (low case, no extra homes), and the extra revenue "
        "it gives cities each year.",
        "key": "A4",
        "panels": [
            {
                "kind": "gain_pay",
                "title": "Who gains and who pays? (low case, year 10)",
                "note": GAIN_NOTE + " " + per_city_text(float(mid["A4_local_revenue"])),
                "rows": a4_rows,
                "color": ALT_COLORS["A4"],
                "scale": GAIN_SCALE,
            }
        ],
    },
}
# %% [markdown]
# ## A2: 55% threshold

# %%
measures = []
for r in read(config.A2_DIR / "ballot_stated_revenue.csv"):
    if r["stated_annual_revenue_usd"]:
        year = int(r["election"][:4])
        amount = prices.to_2026(float(r["stated_annual_revenue_usd"]), year)
        measures.append({"label": f"{r['city']}, {year}", "amount": amount, "tax_type": r["tax_type"]})
counts = defaultdict(int)
for m in measures:
    counts[m["tax_type"]] += 1
APPROVE = "Who must approve it"
fig = ov.a2_overview(
    {
        "panels": charts["A2"]["panels"],
        "inputs": INPUTS["A2"],
        "source": (
            "Sources: county voter information guides and city documents (each city's own estimate, "
            "converted "
            "to 2026 dollars); CaliforniaCityFinance.com election reports (2009-2026). Only 14 of the 30 "
            "measures since 2018 count (15 have a city-reported amount; a 2024 renewal is excluded), so the total is a floor. "
            "Status quo: Part 1 forecast, median."
        ),
        "revenue": revenue,
        "summary": summary,
        "fyears": FYEARS,
        "measures": measures,
        "adds": a2,
        "base": curve("A2_city_taxes", "base"),
        "with_a2": curve("A2_city_taxes", "with"),
        "tiles": [
            (
                APPROVE,
                "Two-thirds of the Legislature + voter majority",
                "The Legislature proposes it; voters decide. No Governor's signature.",
            ),
            (
                "What it could add",
                f"About {money(a2_mid[-1])} a year by year 10",
                f"8 in 10 replays: {money(a2_lo[-1])} to {money(a2_hi[-1])}. A floor.",
            ),
            (
                "Cost to the state",
                "$0",
                "The money stays with the cities that pass the taxes.",
            ),
            (
                "How steady the money is",
                "Depends on the tax",
                f"Sales taxes swing more ({sq['sales']['swing']:.1f}% in a typical year).",
            ),
            (
                "Who gains and who pays",
                "Cities gain; their own taxpayers pay",
                "Which cities would pass a tax is not measured yet.",
            ),
        ],
    }
)
export_figures([(chart_key("A2", "overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## A3: proportional reassessment (what-if)

# %%
first = scenarios_a3[0]
share_parts = [
    ("schools", "schools"),
    ("counties", "counties"),
    ("cities", "cities"),
    ("special districts", "other"),
]
shares_note = (
    "Split as today: "
    + ", ".join(f"{n} {first[k] / first['total'] * 100:.1f}%" for n, k in share_parts)
    + "."
)
fig = ov.a3_overview(
    {
        "panels": charts["A3"]["panels"],
        "inputs": INPUTS["A3"],
        "source": (
            "Sources: Board of Equalization on SB 259 (2016, failed) and AB 2372 (2014); BOE Publication 306 "
            "(FY 2024-25) for each recipient's share of the 1%; LAO (2017) on Prop 98. "
            "Estimates are converted to 2026 dollars. Status quo: Part 1 forecast, median."
        ),
        "revenue": revenue,
        "summary": summary,
        "fyears": FYEARS,
        "scenarios": scenarios_a3,
        "shares_note": shares_note,
        "base": curve(f"A3_city_property_tax:{LOW}", "base"),
        "low": curve(f"A3_city_property_tax:{LOW}", "with"),
        "high": curve(f"A3_city_property_tax:{HIGH}", "with"),
        "tiles": [
            (
                APPROVE,
                "Two-thirds of the Legislature + Governor's signature",
                "An ordinary tax law. Similar bills (AB 2372, SB 259) died.",
            ),
            (
                "What it could add",
                f"A what-if: {money(min(sc['total'] for sc in scenarios_a3))} to "
                f"{money(max(sc['total'] for sc in scenarios_a3))} a year",
                f"Cities get {CITY_SHARE:.1%}: {money(min(sc['cities'] for sc in scenarios_a3))} "
                f"to {money(a3_hi)}.",
            ),
            (
                "Cost to the state",
                f"Saves {money(min(save))} to {money(max(save))} a year",
                "Only where Prop 98 counts the schools' share (Tests 2 and 3).",
            ),
            (
                "How steady the money is",
                "Property tax, the steadiest source",
                f"Moves {sq['property']['swing']:.1f}% a year; sales tax {sq['sales']['swing']:.1f}%.",
            ),
            (
                "Who gains and who pays",
                "Every local government gains; owners of reassessed property pay",
                "The model does not measure who owns that property.",
            ),
        ],
    }
)
export_figures([(chart_key("A3", "overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## A4: housing growth allocation, with the low/high housing what-if

# %%
top_cities = [
    (r["jurisdiction"], float(r["share_of_allocation"])) for r in read(T / "a4_allocation_by_city.csv")
]
top_share = sum(sh for _, sh in top_cities)
fig = ov.a4_overview(
    {
        "panels": charts["A4"]["panels"],
        "inputs": INPUTS["A4"],
        "source": (
            "Sources: California Department of Finance (E-5, E-8) and the Part 1 forecast for new homes; "
            "Census ACS (home values); BOE Publication 306 (FY 2024-25) for each recipient's share of the "
            "1%; "
            "HCD housing reports (cities, 2025); high case: SPUR and California "
            "Forward (2020), Bay Area permits 2015-2018. The high case is an upper bound from a comparison "
            "across cities, not a prediction."
        ),
        "revenue": revenue,
        "summary": summary,
        "fyears": FYEARS,
        "adds": a4_low,
        "tax_base": curve("A4_city_property_tax_low", "base"),
        "tax_low": curve("A4_city_property_tax_low", "with"),
        "tax_high": curve("A4_city_property_tax_high", "with"),
        "homes_base": curve("A4_new_homes_high", "base"),
        "homes_high": curve("A4_new_homes_high", "with"),
        "recipients": [
            {"name": "Schools", "extra_or_lost": 0.0},
            {"name": "Counties", "extra_or_lost": -mid["A4_counties_forgo"]},
            {"name": "Special districts", "extra_or_lost": -mid["A4_other_districts_forgo"]},
            {"name": "Cities", "extra_or_lost": mid["A4_local_revenue"]},
        ],
        "cities": top_cities,
        "tiles": [
            (
                APPROVE,
                "Simple majority of the Legislature + Governor's signature",
                "It shares property tax differently; it raises no new tax.",
            ),
            (
                "What it could add",
                f"About {money(a4_low[1][-1])} a year for cities",
                f"8 in 10 replays: {money(a4_low[0][-1])} to {money(a4_low[2][-1])} with no extra homes. "
                f"Up to {ratio:.1f}x more if it adds homes.",
            ),
            (
                "Cost to the state",
                "$0",
                f"Counties pay {money(mid['A4_counties_forgo'])}; special districts "
                f"{money(mid['A4_other_districts_forgo'])}, by year 10.",
            ),
            (
                "How steady the money is",
                "Follows new construction",
                f"Net new homes fell from {peak_units / 1e3:,.0f} K ({peak_fy}) to {low_units / 1e3:,.0f} K "
                f"({low_fy}).",
            ),
            (
                "Who gains and who pays",
                "Cities gain; counties and districts give up part",
                f"The 10 biggest builders get {top_share * 100:.0f}% of it.",
            ),
        ],
    }
)
export_figures([(chart_key("A4", "overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## How steady each city revenue source is (the stability criterion)

# %%
STAB_COLORS = {"Property tax (incl. VLF in-lieu)": BLUE, "Sales tax": AMBER, "Other taxes": GRAY}
stab_rows = [
    {
        "label": r["revenue_source"].split(" (")[0] if r["revenue_source"].startswith("Property") else r["revenue_source"],
        "color": STAB_COLORS[r["revenue_source"]],
        "swing": float(r["yearly_swing_pct"]),
        "recession": float(r["recession_years_avg_change_pct"]),
        "worst": float(r["worst_year_change_pct"]),
    }
    for r in read(T / "exhibit_2_revenue_stability.csv")
]
fig = ov.stability_chart(
    stab_rows,
    "Property tax is the steadiest city tax",
    "How much each city tax source moved from year to year, 2005 to 2025, in real dollars.",
    "Sources: California State Controller (2026), City - Revenues; U.S. Bureau of Labor Statistics (2026), CPI-U. "
    "Recession years: fiscal years 2009, 2010 and 2020. Stability is measured on the history only; it is not a forecast.",
)
export_figures([(chart_key("all", "revenue_stability"), fig)], config.CHARTS_DIR)

for key, spec in charts.items():
    fig = ov.comparison_chart({**common, **spec, "stability": stab_rows, "source": common["source"] + " " + INPUTS[key]})
    export_figures([(chart_key(key, "comparison"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## Housing: the status-quo forecast, and the A4 high case on top of it

# %%
SRC_HOUSING = (
    "Sources: California Department of Finance, E-5 and E-8 housing estimates; the Part 1 status-quo forecast "
    "(same simulated futures as the other pages); A4 high case: SPUR and California Forward (2020), Bay Area "
    "permits 2015-2018, an upper bound from a comparison across cities. Fiscal years (July to June). "
    + INPUTS["HOUSING"]
)
fig = ov.housing_chart(
    "Housing if nothing changes",
    "Net new homes a year: history, and the status-quo forecast (the range 8 in 10 replays fall in).",
    SRC_HOUSING,
    (np.asarray(h_hist_years), np.asarray(h_hist_values)),
    (h_years, h_fc),
)
export_figures([(chart_key("A4", "housing_status_quo"), fig)], config.CHARTS_DIR)

hw = read(T / "a4_housing_what_if.csv")
a4_fy = np.array([int(r["fiscal_year"]) for r in hw])
a4_homes = np.array([float(r["base_p50"]) + float(r["extra_high_p50"]) for r in hw])
fig = ov.housing_chart(
    "Housing with A4, compared with doing nothing",
    "The same forecast, with the A4 high case (cities approve more homes). Median only.",
    SRC_HOUSING,
    (np.asarray(h_hist_years), np.asarray(h_hist_values)),
    (h_years, h_fc),
    a4=(a4_fy, a4_homes),
)
export_figures([(chart_key("A4", "housing_status_quo_vs_a4"), fig)], config.CHARTS_DIR)
