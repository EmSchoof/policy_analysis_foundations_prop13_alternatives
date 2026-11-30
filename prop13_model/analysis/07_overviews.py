# %% [markdown]
# # 07 - One-page overview charts for a general audience
#
# One page for the status quo and one for each alternative (A2, A3, A4), in plain words. Every page opens with
# the same revenue chart (what each alternative adds for cities, compared with doing nothing) and the same
# summary, so all of them can be compared with the problem: raising local revenue. The page-specific
# context comes second. Built from the tables the other steps write, so run those first.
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
from prop13_forecast.reporting.overviews import ALT_COLORS, GRAY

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
# ## Shared data: the status quo, and each alternative against it

# %%
fy, series = ex.load_status_quo(config.STATUS_QUO_DIR / "city_tax_revenue_fy.csv")
fc_years, prop_fc = fan("city_property_tax")
_, sales_fc = fan("city_sales_tax")
h_years, h_fc = fan("completed_units")
FYEARS = np.asarray(fc_years)[: len(YEARS)]  # forecast year 1 is the first forecast fiscal year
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
by_scenario = {r["scenario"]: sc for r, sc in zip(wi, scenarios_a3, strict=True)}
LOW, HIGH = "LAO, Prop 15 (2020), low", "LAO, Prop 15 (2020), high"
a3_lo, a3_hi = by_scenario[LOW]["cities"], by_scenario[HIGH]["cities"]  # cities' share of the LAO estimates
save = [sc["state_savings"] for sc in scenarios_a3]
gap_row = next(r for r in read(config.STATUS_QUO_DIR / "city_budget_gaps.csv") if r["city"] == "Los Angeles")
gap = float(gap_row["budget_gap"])
revenue = {
    "fyears": FYEARS,
    "a2": a2,
    "a3": (a3_lo, a3_hi),
    "a4_low": a4_low,
    "a4_high": a4_high,
    "gap": (gap, f"For scale: Los Angeles's gap  {money(gap)}"),
}


def pct(v):
    return v / BASE_TOTAL * 100


summary = [
    {
        "key": "SQ",
        "heading": "Doing nothing",
        "big": "$0 extra",
        "small": f"City taxes stay flat after inflation, about {money(BASE_TOTAL)} a year.",
        "color": GRAY,
    },
    {
        "key": "A2",
        "heading": "A2: 55% threshold",
        "big": f"+{money(a2_mid[-1])} a year",
        "small": f"{pct(a2_mid[-1]):.1f}% of city taxes (a floor). State cost $0. "
        "Two-thirds of each house, then voters.",
        "color": ALT_COLORS["A2"],
    },
    {
        "key": "A3",
        "heading": "A3: proportional reassessment (what-if)",
        "big": f"+{money(a3_lo)} to {money(a3_hi)} a year",
        "small": f"{pct(a3_lo):.1f}% to {pct(a3_hi):.1f}% of city taxes, at the LAO's estimates "
        f"(BOE's are far smaller). State saves up to {money(max(save))}. "
        "Two-thirds of each house, plus the Governor.",
        "color": ALT_COLORS["A3"],
    },
    {
        "key": "A4",
        "heading": "A4: housing growth allocation",
        "big": f"+{money(a4_low[1][-1])} a year, up to {money(a4_high[1][-1])}",
        "small": f"{pct(a4_low[1][-1]):.1f}% of city taxes with no extra homes, up to "
        f"{pct(a4_high[1][-1]):.1f}% if it adds homes (an upper bound). State cost $0. "
        "A majority of each house, plus the Governor.",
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
                f"{money(series['sales_tax_real'][-1])} sales tax, {money(series['other_taxes_real'][-1])} "
                "other. The model forecasts no growth beyond inflation.",
            ),
            (
                "The steadiest source",
                "Property tax",
                f"It moves {sq['property']['swing']:.1f}% in a typical year, against "
                f"{sq['sales']['swing']:.1f}% "
                f"for sales tax. In the 2010 recession it fell {sq['property']['worst_pct_abs']:.1f}% and "
                f"sales "
                f"tax fell {sq['sales']['worst_pct_abs']:.1f}%.",
            ),
            (
                "The state cannot easily step in",
                "Deficits over $15 billion a year",
                "The Legislative Analyst projects state deficits of more than $15 billion a year from "
                "2028-29. "
                "In 2025 Los Angeles asked the state for help with a gap of nearly $1 billion and was "
                "refused.",
            ),
        ],
    }
)
export_figures([(chart_key("A1", "overview"), fig)], config.CHARTS_DIR)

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
        "source": (
            "Sources: county voter information guides and city documents (each city's own estimate, "
            "converted "
            "to 2026 dollars); CaliforniaCityFinance.com election reports (2009-2026). Only 15 of the 30 "
            "measures since 2018 have a city-reported amount, so the total is a floor. For scale: Insurance "
            "Journal (2025). Status quo: Part 1 forecast, middle estimate."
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
                "Two-thirds of the Legislature, then voters",
                "It changes the constitution (Article XVIII), so it needs both steps; the Governor has no "
                "formal role.",
            ),
            (
                "What it could add",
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
                f"taxes, {counts['hotel tax']} hotel taxes and {counts['cannabis business tax']} cannabis "
                f"tax. "
                f"Sales taxes swing more ({sq['sales']['swing']:.1f}% in a typical year).",
            ),
            (
                "Who gains and who pays",
                "Cities gain; their own taxpayers pay",
                "A city special tax is paid by that city's voters and businesses. Which cities would place "
                "measures is not measured yet.",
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
        "source": (
            "Sources: Board of Equalization on SB 259 (2016, failed) and AB 2372 (2014); Legislative Analyst "
            "(2020) on Prop 15; BOE Publication 306 (FY 2024-25) for each recipient's share of the 1%; LAO "
            "(2017) on Prop 98; Insurance Journal (2025). Estimates are converted to 2026 dollars. Status "
            "quo: "
            "Part 1 forecast, middle estimate."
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
                "Two-thirds of each house, plus the Governor",
                "It is a tax increase on a group of owners (Article XIII A, section 3). Similar bills "
                "(AB 2372, SB 259) died.",
            ),
            (
                "What it could add",
                f"A what-if: {money(min(sc['total'] for sc in scenarios_a3))} to "
                f"{money(max(sc['total'] for sc in scenarios_a3))} a year",
                f"For all local governments; cities get 12.2% of it "
                f"({money(min(sc['cities'] for sc in scenarios_a3))} "
                f"to {money(a3_hi)}). Shown at documented estimates, not forecast.",
            ),
            (
                "Cost to the state",
                f"Saves {money(min(save))} to {money(max(save))} a year",
                "In years when Prop 98 counts the schools' share toward the school minimum (Tests 2 and 3), "
                "the state spends less on schools. Under Test 1 it saves nothing.",
            ),
            (
                "How steady the money is",
                "Property tax, the steadiest source",
                f"It moves {sq['property']['swing']:.1f}% in a typical year, against "
                f"{sq['sales']['swing']:.1f}% for sales tax.",
            ),
            (
                "Who gains and who pays",
                "Every local government gains; owners of reassessed property pay",
                "Today, buying a company can avoid the reassessment that buying a building triggers. The "
                "model does not measure who owns the property that would be reassessed.",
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
fig = ov.a4_overview(
    {
        "source": (
            "Sources: California Department of Finance (E-5, E-8) and the Part 1 forecast for new homes; "
            "Census ACS (home values); BOE Publication 306 (FY 2024-25) for each recipient's share of the "
            "1%; "
            "HCD housing reports (cities, 2025); Insurance Journal (2025); high case: SPUR and California "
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
                "A majority of each house, plus the Governor",
                "It changes how property tax is shared; it does not raise any tax.",
            ),
            (
                "What it could add",
                f"About {money(a4_low[1][-1])} a year for cities",
                f"Likely {money(a4_low[0][-1])} to {money(a4_low[2][-1])} with no extra homes. Whether it "
                f"adds "
                f"homes is unknown: shown as none (low) or up to {ratio:.1f}x the homes (high, an upper "
                f"bound; "
                "SPUR, 2020).",
            ),
            (
                "Cost to the state",
                "$0",
                f"Counties pay {money(mid['A4_counties_forgo'])} and special districts "
                f"{money(mid['A4_other_districts_forgo'])} a year by year 10, in proportion to their shares. "
                "Schools are untouched.",
            ),
            (
                "How steady the money is",
                "Follows new construction",
                f"Net new homes fell from {peak_units / 1e3:,.0f}K ({peak_fy}) to {low_units / 1e3:,.0f}K "
                f"({low_fy}).",
            ),
            (
                "Who gains and who pays",
                "Cities gain; counties and districts give up part of the new tax",
                f"The 10 biggest builders get {top_share * 100:.0f}% ({top_cities[0][0].title()} alone "
                f"{top_cities[0][1] * 100:.1f}%). Counties and districts still end up with more than before "
                "the homes were built.",
            ),
        ],
    }
)
export_figures([(chart_key("A4", "overview"), fig)], config.CHARTS_DIR)

# %% [markdown]
# ## The conclusions' charts: one per alternative, only what compares it with the status quo

# %%
SRC_COMPARE = (
    "These charts come from the same simulated futures (20,000 replays of the next ten years). "
    "Dollars are in 2026 prices. Status quo: Part 1 forecast, middle estimate. "
    "For scale: Insurance Journal (2025)."
)


def billions(curve_):
    return tuple(np.asarray(v) / 1e9 for v in curve_)


def thousands(curve_):
    return tuple(np.asarray(v) / 1e3 for v in curve_)


common = {"revenue": revenue, "source": SRC_COMPARE}
charts = {
    "A2": {
        "title": "A2 (55% threshold) compared with doing nothing",
        "subtitle": "What it adds for cities (left), and all city taxes with and without it (right).",
        "key": "A2",
        "panels": [
            {
                "title": "All city taxes: doing nothing and with A2",
                "note": "Same simulated futures. Line = middle estimate; band = likely range.",
                "years": FYEARS,
                "base": billions(curve("A2_city_taxes", "base")),
                "base_label": "Doing nothing",
                "base_color": ov.INK,
                "alts": [("With A2", billions(curve("A2_city_taxes", "with")), ALT_COLORS["A2"], True)],
                "unit": "B",
            }
        ],
    },
    "A3": {
        "title": "A3 (proportional reassessment, a what-if) compared with doing nothing",
        "subtitle": "What it could add for cities (left), and city property tax with and without it (right).",
        "key": "A3",
        "panels": [
            {
                "title": "City property tax: doing nothing and with A3",
                "note": "A what-if: cities' share of the LAO's low and high estimates (BOE's are too small).",
                "years": FYEARS,
                "base": billions(curve(f"A3_city_property_tax:{LOW}", "base")),
                "base_label": "Doing nothing",
                "base_color": ov.BLUE,
                "alts": [
                    (
                        "High estimate",
                        billions(curve(f"A3_city_property_tax:{HIGH}", "with")),
                        ALT_COLORS["A3"],
                        True,
                    ),
                    (
                        "Low estimate",
                        billions(curve(f"A3_city_property_tax:{LOW}", "with")),
                        ALT_COLORS["A3"],
                        False,
                    ),
                ],
                "unit": "B",
            }
        ],
    },
    "A4": {
        "title": "A4 (housing growth allocation) compared with doing nothing",
        "subtitle": "What it adds for cities (left); city property tax and new homes, with and without it.",
        "key": "A4",
        "panels": [
            {
                "title": "City property tax: doing nothing and with A4",
                "note": "Low case: no extra homes. High case: extra homes too.",
                "years": FYEARS,
                "base": billions(curve("A4_city_property_tax_low", "base")),
                "base_label": "Doing nothing",
                "base_color": ov.BLUE,
                "alts": [
                    (
                        "High case",
                        billions(curve("A4_city_property_tax_high", "with")),
                        ALT_COLORS["A4"],
                        False,
                    ),
                    ("Low case", billions(curve("A4_city_property_tax_low", "with")), ALT_COLORS["A4"], True),
                ],
                "unit": "B",
            },
            {
                "title": "New homes a year: doing nothing and with A4",
                "note": "Low case = no extra homes, same as doing nothing. High case = an upper bound.",
                "years": FYEARS,
                "base": thousands(curve("A4_new_homes_high", "base")),
                "base_label": "Doing nothing",
                "base_color": ov.GREEN,
                "alts": [
                    ("High case", thousands(curve("A4_new_homes_high", "with")), ALT_COLORS["A4"], True)
                ],
                "unit": "K",
            },
        ],
    },
}
for key, spec in charts.items():
    fig = ov.comparison_chart({**common, **spec})
    export_figures([(chart_key(key, "comparison"), fig)], config.CHARTS_DIR)
