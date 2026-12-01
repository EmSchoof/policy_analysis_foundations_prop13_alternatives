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
from prop13_forecast.reporting.export import chart_key, export_figures, write_csv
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
# Latest actual city taxes (FY2025, 2026 dollars): the figure every "doing nothing" statement starts from
ACTUAL_TOTAL = sum(float(series[k][-1]) for k in ex.SOURCES)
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
        "big": f"+{money(a4_low[1][-1])} a year, up to {money(a4_high[1][-1])}",
        "small": f"{pct_s(a4_low[1][-1])} of city taxes with no extra homes, up to "
        f"{pct_s(a4_high[1][-1])} if it adds homes (an upper bound). State cost $0. "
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
            "measures since 2018 have a city-reported amount, so the total is a floor. "
            "Status quo: Part 1 forecast, middle result."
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
                "The Legislature proposes the amendment (Article XVIII, section 1), so it goes straight to "
                "voters. No Governor's signature.",
            ),
            (
                "What it could add",
                f"About {money(a2_mid[-1])} a year by year 10",
                f"8 in 10 replays land at {money(a2_lo[-1])} to {money(a2_hi[-1])}. "
                f"A floor: it counts only measures "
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
            "Sources: Board of Equalization on SB 259 (2016, failed) and AB 2372 (2014); BOE Publication 306 "
            "(FY 2024-25) for each recipient's share of the 1%; LAO (2017) on Prop 98. "
            "Estimates are converted to 2026 dollars. Status quo: Part 1 forecast, middle result."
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
                "It is an ordinary tax law. Article XIII A, section 3 requires two-thirds of the Legislature "
                "for tax increases, plus the Governor's signature. Similar bills (AB 2372, SB 259) died.",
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
                "It changes how property tax is shared; it does not raise any tax.",
            ),
            (
                "What it could add",
                f"About {money(a4_low[1][-1])} a year for cities",
                f"8 in 10 replays land at {money(a4_low[0][-1])} to {money(a4_low[2][-1])} "
                f"with no extra homes. Whether it "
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
                f"Net new homes fell from {peak_units / 1e3:,.0f} K ({peak_fy}) to {low_units / 1e3:,.0f} K "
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
    "Dollars are in 2026 prices. Status quo: Part 1 forecast, middle result."
)


common = {"revenue": revenue, "source": SRC_COMPARE}
# Extra revenue per city: the statewide extra for cities divided by the number of cities in the State
# Controller's list (an average: A2 only reaches cities that pass a tax, A4 follows each city's new homes)
with open(config.DATA_DIR / "reference" / "california_cities_sco.csv", newline="") as f:
    city_rows = list(csv.DictReader(f))
last_year = max(r["last_fy"] for r in city_rows)
n_cities = sum(r["last_fy"] == last_year for r in city_rows)
ZERO = tuple(np.zeros(len(FYEARS)) for _ in range(3))


def per_city(curve_):
    """A (p10, p50, p90) statewide curve in dollars -> thousands of dollars per city."""
    return tuple(np.asarray(v) / n_cities / 1e3 for v in curve_)


def per_city_flat(value):
    """A fixed yearly amount (dollars) -> the same, per city, as a flat (p10, p50, p90) curve."""
    return tuple(np.full(len(FYEARS), value / n_cities / 1e3) for _ in range(3))


def percity_panel(alts, unit="$K", ymax=None):
    return {
        "title": "Extra revenue per city, compared with doing nothing",
        "note": f"The average of {n_cities} cities. Doing nothing adds $0 for every city.",
        "years": FYEARS,
        "base": ZERO,
        "base_label": "Doing nothing",
        "base_color": ov.INK_2,
        "alts": alts,
        "unit": unit,
        "ymax": ymax,
    }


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
GAIN_NOTE = "Change from doing nothing in year 10. Doing nothing changes nothing for anyone."


def percity_alt(label, curve_, key, strong=True, whatif=False):
    return (label, curve_, ALT_COLORS[key], strong, whatif)


def per_city_text(statewide: float) -> str:
    """The statewide extra for cities, as the average per city (for the notes)."""
    return f"Per city, on average: {ov.dollars(statewide / n_cities)} a year."


charts = {
    "A2": {
        "title": "A2 (55% threshold) compared with doing nothing",
        "subtitle": "Who gains and who pays in year 10, and the extra revenue it gives cities each year. "
        "A floor: it counts only the 15 measures with a city-reported amount.",
        "key": "A2",
        "panels": [
            {
                "kind": "gain_pay",
                "title": "Who gains and who pays? (year 10)",
                "note": GAIN_NOTE + " " + per_city_text(a2_year10) + " Schools are untouched.",
                "rows": who_gains(a2_year10),
                "color": ALT_COLORS["A2"],
                "scale": GAIN_SCALE,
            }
        ],
    },
    "A3": {
        "title": "A3 (proportional reassessment, a what-if) compared with doing nothing",
        "subtitle": "Who would gain and who would pay in year 10 at the higher BOE estimate, and the extra "
        "revenue it could give cities. A what-if at BOE's estimates, not a forecast.",
        "key": "A3",
        "panels": [
            {
                "kind": "gain_pay",
                "title": "Who gains and who pays? (higher estimate, year 10)",
                "note": GAIN_NOTE
                + " The state spends less under Prop 98 Tests 2 and 3. "
                + per_city_text(hi_sc["cities"]),
                "rows": who_gains(
                    *(hi_sc[k] for k in ("cities", "schools", "counties", "other", "state_savings"))
                ),
                "color": ALT_COLORS["A3"],
                "whatif": True,
                "scale": GAIN_SCALE,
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
                "rows": who_gains(
                    float(mid["A4_local_revenue"]),
                    counties=-float(mid["A4_counties_forgo"]),
                    districts=-float(mid["A4_other_districts_forgo"]),
                ),
                "color": ALT_COLORS["A4"],
                "scale": GAIN_SCALE,
            }
        ],
    },
}
for key, spec in charts.items():
    fig = ov.comparison_chart({**common, **spec})
    export_figures([(chart_key(key, "comparison"), fig)], config.CHARTS_DIR)
