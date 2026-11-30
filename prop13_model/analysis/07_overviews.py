# %% [markdown]
# # 07 - One-page overview charts for a general audience
#
# One chart for the status quo and one for each alternative (A2, A3, A4), in plain words: what it is, what it
# would do, who pays and who gains. Built from the tables the other steps write, so run those first.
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
from prop13_forecast.modeling import exhibits as ex
from prop13_forecast.modeling import prices
from prop13_forecast.reporting import overviews as ov
from prop13_forecast.reporting.export import chart_key, export_figures
from prop13_forecast.reporting.overviews import BLUE, GRAY, GREEN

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
    return ov.dollars(v)


# %% [markdown]
# ## Status quo

# %%
fy, series = ex.load_status_quo(config.STATUS_QUO_DIR / "city_tax_revenue_fy.csv")
fc_years, prop_fc = fan("city_property_tax")
_, sales_fc = fan("city_sales_tax")
h_years, h_fc = fan("completed_units")
with open(config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv", newline="") as f:
    dof = [
        (int(r["year"]) + 1, float(r["net_new_units"])) for r in csv.DictReader(f)
    ]  # labeled by fiscal year
stab = read(T / "exhibit_2_revenue_stability.csv")
keys = {"Property": "property", "Sales": "sales", "Other": "other"}
stability = [
    {
        "label": r["revenue_source"].split(" (")[0],
        "key": next(v for k, v in keys.items() if r["revenue_source"].startswith(k)),
        "swing": float(r["yearly_swing_pts"]),
        "worst_pct": float(r["worst_year_change_pct"]),
        "worst_pct_abs": abs(float(r["worst_year_change_pct"])),
        "worst_fy": int(r["worst_fy"]),
    }
    for r in stab
]
sq = {s["key"]: s for s in stability}
total = sum(float(series[k][-1]) for k in ex.SOURCES)
fig = ov.status_quo_overview(
    {
        "source": (
            "Sources: California State Controller (2026), City - Revenues; U.S. Bureau of Labor Statistics "
            "(2026), "
            "CPI-U; California Department of Finance, E-5 and E-8 housing estimates; LAO (2026). Years are "
            "fiscal "
            "years (July to June), labeled by the year they end."
        ),
        "fy": fy,
        "property": series["property_tax_real"],
        "sales": series["sales_tax_real"],
        "other": series["other_taxes_real"],
        "forecast": {"years": fc_years, "property": prop_fc, "sales": sales_fc},
        "stability": stability,
        "housing": {
            "years": [y for y, _ in dof],
            "values": [v for _, v in dof],
            "forecast_years": h_years,
            "forecast": h_fc,
        },
        "facts": [
            (
                "What cities collect",
                f"{money(total)} a year in taxes",
                f"In {int(fy[-1])}: {money(series['property_tax_real'][-1])} property tax, "
                f"{money(series['sales_tax_real'][-1])} "
                f"sales tax, {money(series['other_taxes_real'][-1])} other. The model forecasts no growth "
                f"beyond inflation.",
            ),
            (
                "The steadiest source",
                "Property tax",
                f"It moves {sq['property']['swing']:.1f}% in a typical year, against "
                f"{sq['sales']['swing']:.1f}% for sales tax. "
                f"In the 2010 recession it fell {sq['property']['worst_pct_abs']:.1f}% and sales tax fell "
                f"{sq['sales']['worst_pct_abs']:.1f}%.",
            ),
            (
                "The state cannot easily step in",
                "Deficits over $15 billion a year",
                "The Legislative Analyst projects state deficits of more than $15 billion a year from "
                "2028-29. In 2025 Los "
                "Angeles asked the state for help with a gap of nearly $1 billion and was refused.",
            ),
        ],
    }
)
export_figures([(chart_key("A1", "status_quo_overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## Each alternative against doing nothing, from the same simulated worlds (step 04's paired table)

# %%
paired = {(r["series"], int(r["year"])): r for r in read(T / "impact_paired_by_year.csv")}
LAST = int(YEARS[-1])


def pair(series_name):
    return paired[(series_name, LAST)]


def base_item(row, label="Doing nothing"):
    return (label, float(row["base_p50"]), GRAY, "", (float(row["base_p10"]), float(row["base_p90"])))


def with_item(row, label, color, homes=False):
    """The status quo plus the alternative in the same worlds, and what it adds (share of the status quo)."""
    b50, d10, d50, d90 = (float(row[k]) for k in ("base_p50", "diff_p10", "diff_p50", "diff_p90"))
    if homes:
        tag = f"+{d50 / 1e3:,.0f}K (likely +{d10 / 1e3:,.0f}K to +{d90 / 1e3:,.0f}K)"
    elif d90 - d10 < 1e-6 * max(b50, 1):
        tag = f"+{d50 / b50 * 100:.1f}%"
    else:
        tag = f"+{d50 / b50 * 100:.1f}% (likely +{d10 / b50 * 100:.1f}% to +{d90 / b50 * 100:.1f}%)"
    return (label, float(row["with_p50"]), color, tag, (float(row["with_p10"]), float(row["with_p90"])))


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
a2_lo, a2_mid, a2_hi = band("A2_local_revenue")
fig = ov.a2_overview(
    {
        "source": (
            "Sources: county voter information guides and city documents (each city's own estimate, "
            "converted "
            "to 2026 dollars); CaliforniaCityFinance.com election reports (2009-2026). Only 15 of the 30 "
            "measures since 2018 have a city-reported amount, so the total is a floor. Status quo: Part 1 "
            "forecast, middle estimate."
        ),
        "measures": measures,
        "years": YEARS,
        "revenue": band("A2_local_revenue"),
        "compare_note": "All city taxes in year 10, in 2026 dollars. The line is the likely range.",
        "compare": [base_item(pair("A2_city_taxes")), with_item(pair("A2_city_taxes"), "With A2", BLUE)],
        "tiles": [
            (
                "Who must approve it",
                "Two-thirds of the Legislature, then voters",
                "It changes the constitution (Article XVIII), so it needs both steps; the Governor has no "
                "formal role.",
            ),
            (
                "What it could raise",
                f"About {money(a2_mid[-1])} a year by year 10",
                f"Likely range {money(a2_lo[-1])} to {money(a2_hi[-1])}. A floor: it counts only measures "
                f"with "
                "a city amount.",
            ),
            (
                "Cost to the state",
                "$0",
                "The money goes to the cities that pass the taxes. No state money is involved.",
            ),
            (
                "How steady the money is",
                "Depends on the tax",
                f"Of the 15 measures, {counts['sales tax']} are sales taxes, {counts['parcel tax']} parcel "
                f"taxes, "
                f"{counts['hotel tax']} hotel taxes and {counts['cannabis business tax']} cannabis tax. "
                f"Sales "
                f"taxes swing more ({sq['sales']['swing']:.1f}% in a typical year).",
            ),
        ],
    }
)
export_figures([(chart_key("A2", "overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## A3: proportional reassessment (what-if)

# %%
names = {
    "BOE, SB 259 (2016, failed)": "Board of Equalization estimate for SB 259 (2016)",
    "BOE, AB 2372 (2014)": "Board of Equalization estimate for AB 2372 (2014)",
    "LAO, Prop 15 (2020), low": "Legislative Analyst, Prop 15 (2020): low end",
    "LAO, Prop 15 (2020), high": "Legislative Analyst, Prop 15 (2020): high end",
}
wi = read(T / "impact_what_if_scenarios.csv")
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
save = [sc["state_savings"] for sc in scenarios_a3]
compare_a3 = [base_item(pair(f"A3_city_property_tax:{wi[0]['scenario']}"))] + [
    with_item(pair(f"A3_city_property_tax:{r['scenario']}"),
              names.get(r["scenario"], r["scenario"]).replace("Legislative Analyst", "LAO")
              .replace("Board of Equalization estimate for", "BOE"), BLUE)
    for r in wi
]  # fmt: skip
fig = ov.a3_overview(
    {
        "source": (
            "Sources: Board of Equalization on SB 259 (2016, failed) and AB 2372 (2014); Legislative Analyst "
            "(2020) on Prop 15; BOE Publication 306 (FY 2024-25) for each recipient's share of the 1%; LAO "
            "(2017) on Prop 98. Estimates are converted to 2026 dollars. Status quo: Part 1 forecast, middle "
            "estimate."
        ),
        "scenarios": scenarios_a3,
        "compare_note": (
            "City property tax in year 10. A what-if: cities' 12.2% share of each documented estimate is "
            "added; the line is the status quo's range only."
        ),
        "compare": compare_a3,
        "tiles": [
            (
                "Who must approve it",
                "Two-thirds of each house, plus the Governor",
                "It is a tax increase on a group of owners (Article XIII A, section 3). Similar bills "
                "(AB 2372, SB 259) died.",
            ),
            (
                "What the state could save",
                f"{money(min(save))} to {money(max(save))} a year",
                "In years when Prop 98 counts the schools' share toward the school minimum (Tests 2 and 3), "
                "the "
                "state spends less on schools. Under Test 1 it saves nothing.",
            ),
            (
                "Fairness",
                "Same rules for company and direct owners",
                "Today, buying a company can avoid the reassessment that buying a building triggers. The "
                "model "
                "does not measure this.",
            ),
            (
                "How steady the money is",
                "Property tax, the steadiest source",
                f"It moves {sq['property']['swing']:.1f}% in a typical year, against "
                f"{sq['sales']['swing']:.1f}% "
                "for sales tax.",
            ),
        ],
    }
)
export_figures([(chart_key("A3", "overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## A4: housing growth allocation, with the low/high housing what-if

# %%
mid = {k: float(np.array(by_year[k][0.5])[-1]) for k in by_year}
top_cities = [
    (r["jurisdiction"], float(r["share_of_allocation"])) for r in read(T / "a4_allocation_by_city.csv")
]
top_share = sum(sh for _, sh in top_cities)
ratio = float(read(T / "a4_housing_what_if.csv")[-1]["ratio_high"])
fig = ov.a4_overview(
    {
        "source": (
            "Sources: California Department of Finance (E-5, E-8) and the Part 1 forecast for new homes; "
            "Census ACS (home values); BOE Publication 306 (FY 2024-25) for each recipient's share of the "
            "1%; "
            "HCD housing reports (cities, 2025); high case: SPUR and California Forward (2020), Bay Area "
            "permits 2015-2018. The high case is an upper bound from a comparison across cities, not a "
            "prediction."
        ),
        "years": YEARS,
        "allocation": band("A4_local_revenue"),
        "compare_note": "City property tax in year 10. 'Low' adds no new homes; 'high' adds SPUR's gap.",
        "compare_tax_note": "City property tax in year 10. Low: no extra homes. High: extra homes too.",
        "compare_tax": [
            base_item(pair("A4_city_property_tax_low")),
            with_item(pair("A4_city_property_tax_low"), "With A4, low case (no extra homes)", BLUE),
            with_item(pair("A4_city_property_tax_high"), "With A4, high case (extra homes too)", GREEN),
        ],
        "compare_homes_note": "Net new homes in year 10. Low: the incentive adds none. High: SPUR's gap.",
        "compare_homes": [
            base_item(pair("A4_new_homes_high")),
            ("With A4, low case", float(pair("A4_new_homes_high")["base_p50"]), BLUE, "no extra homes"),
            with_item(pair("A4_new_homes_high"), "With A4, high case (upper bound)", GREEN, homes=True),
        ],
        "recipients": [
            {"name": "Schools", "ends": mid["A4_schools_new_tax"], "extra_or_lost": 0.0},
            {
                "name": "Counties",
                "ends": mid["A4_counties_new_tax"],
                "extra_or_lost": -mid["A4_counties_forgo"],
            },
            {
                "name": "Special districts",
                "ends": mid["A4_districts_new_tax"],
                "extra_or_lost": -mid["A4_other_districts_forgo"],
            },
            {"name": "Cities", "ends": mid["A4_cities_new_tax"], "extra_or_lost": mid["A4_local_revenue"]},
        ],
        "cities": top_cities,
        "tiles": [
            (
                "Who must approve it",
                "A majority of each house, plus the Governor",
                "It changes how property tax is shared; it does not raise any tax.",
            ),
            (
                "Cost to the state",
                "$0",
                f"Counties pay {money(mid['A4_counties_forgo'])} and special districts "
                f"{money(mid['A4_other_districts_forgo'])} a year by year 10, in proportion to their shares. "
                "Schools are untouched.",
            ),
            (
                "Which cities gain",
                f"The 10 biggest builders get {top_share * 100:.0f}%",
                f"{top_cities[0][0].title()} alone gets {top_cities[0][1] * 100:.1f}%. Cities that build "
                f"more "
                "homes get more.",
            ),
            (
                "Would it add homes?",
                "Unknown: shown as none or up to double",
                f"No California study measures it. Low: the LAO found scant evidence that fiscal incentives "
                f"drive land use. High: Bay Area cities keeping the most property tax permit {ratio:.1f}x "
                f"those "
                "keeping the least (SPUR, 2020).",
            ),
        ],
    }
)
export_figures([(chart_key("A4", "overview"), fig)], config.CHARTS_DIR)
