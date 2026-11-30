"""Exhibit logic for the presentation and appendix: tables built from the status-quo series and the
alternatives' structure. Pure functions; `analysis/05_exhibits.py` reads the data and writes the files.

Exhibits carry measured values and source lines only: no interpretation or recommendation text.
A cell with no sourced data says NOT_MEASURED rather than showing a guess.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from prop13_forecast.modeling import impact
from prop13_forecast.modeling.stability import stability

# City revenue sources in the status-quo file (real dollars) and their display names.
SOURCES = {
    "property_tax_real": "Property tax (incl. VLF in-lieu)",
    "sales_tax_real": "Sales tax",
    "other_taxes_real": "Other taxes",
}
NOT_MEASURED = "Not yet measured"
# Why the state cost behaves as it does (from the model's equations, docs/02_methods.md).
COST_BASIS = {
    "A2": "Revenue goes to the city that places the measure; no state money is involved",
    "A3": "State saves the school share of the new property tax under Tests 2/3 (BOE, FY 2024-25)",
    "A4": "Counties and special districts fund it out of the new home's 1% in proportion to their shares",
}
# Equity cells that are blank today, and what would fill them.
EQUITY_NEEDS = {"A4": " (needs HCD completions by city)"}


def load_status_quo(path: Path) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """(fiscal years, {source key: real-dollar series}) from data/status_quo/city_tax_revenue_fy.csv."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    fy = np.array([int(r["fy"]) for r in rows])
    return fy, {k: np.array([float(r[k]) for r in rows]) for k in SOURCES}


def money(v: float) -> str:
    """'$44.5B', '$100M', '$850K' as plain text (charts escape the $ themselves)."""
    a = abs(v)
    if a >= 1e12:
        return f"${v / 1e12:,.1f}T"
    if a >= 1e9:
        return f"${v / 1e9:,.1f}B"
    if a >= 1e6:
        return f"${v / 1e6:,.0f}M"
    return f"${v / 1e3:,.0f}K"


def stability_rows(fy: np.ndarray, series: dict[str, np.ndarray], recession_fys) -> list[dict]:
    """Yearly swing, worst year and recession-year average for each city revenue source."""
    rows = []
    for key, label in SOURCES.items():
        s = stability(fy, series[key], recession_fys)
        rows.append(
            {
                "revenue_source": label,
                "latest_fy": int(fy[-1]),
                "latest_revenue_real": float(series[key][-1]),
                "growth_years": s["n_years"],
                "yearly_swing_pts": 100 * s["volatility"],
                "worst_year_change_pct": 100 * float(np.expm1(s["worst_year"])),
                "worst_fy": s["worst_fy"],
                "recession_years_avg_change_pct": 100 * float(np.expm1(s["recession_mean"])),
            }
        )
    return rows


def cost_effectiveness(prop98: dict[str, float], school_share: float) -> list[dict]:
    """State General Fund cost per $1 of new annual local revenue, per alternative and Prop 98 case.

    The values follow from each alternative's state-cost equation (impact.STATE_COST_SIGN): A2 has no
    state cost; A4 is funded by counties and special districts, so it costs the state nothing; A3 only saves
    money, at `school_share` x `offset` dollars per dollar of new property tax.
    """
    rows = []
    for alt in impact.ALTS:
        sign = impact.STATE_COST_SIGN[alt]
        for case, offset in prop98.items():
            per, effect = 0.0, "no state cost"
            if sign == "savings" and offset:
                per, effect = -school_share * offset, "state saves"
            rows.append(
                {
                    "alternative": impact.label(alt),
                    "prop98_case": case,
                    "state_cost_per_dollar": per,
                    "effect": effect,
                }
            )
    return rows


def per_dollar_text(row: dict) -> str:
    v = row["state_cost_per_dollar"]
    return f"{'-' if v < 0 else ''}${abs(v):.2f} per $1" + (f" ({row['effect']})" if v else "")


def _cost_cell(rows: list[dict]) -> str:
    if len({(r["effect"], r["state_cost_per_dollar"]) for r in rows}) == 1:
        first = rows[0]
        text = per_dollar_text(first) if first["state_cost_per_dollar"] else first["effect"].capitalize()
        return text  # the same under both Prop 98 cases, so the cell does not mention them
    return "; ".join(f"{r['prop98_case']}: {per_dollar_text(r)}" for r in rows)


def cam_rows(
    *,
    latest_fy: int,
    baseline: dict[str, float],
    stab: list[dict],
    approval: dict[str, tuple[str, str]],
    cost_rows: list[dict],
    rate: float,
    extra_share: float,
    allocation_years: int,
    a2_reported: list[tuple[str, float]],
) -> list[dict]:
    """The criteria-alternatives matrix: one row per alternative (A1 to A4), one cell per criterion.

    Effectiveness cells keep each revenue source apart. A1 shows the baseline and the measured yearly swing
    of every source (`baseline`: source key -> latest real revenue); A3 and A4 add to property tax, so they
    show that source's baseline and swing; A2 adds special taxes, shown by tax type from the city-reported
    revenues (`a2_reported`: (tax type, annual amount in 2026 dollars)). Anything else says NOT_MEASURED.
    """
    swing = {r["revenue_source"]: r["yearly_swing_pts"] for r in stab}
    p, s, o = (swing[SOURCES[k]] for k in ("property_tax_real", "sales_tax_real", "other_taxes_real"))
    prop_base = money(baseline["property_tax_real"])
    prop = f"Adds to property tax (baseline {prop_base} a year, yearly swing {p:.1f} points)"
    by_type: dict[str, list[float]] = {}
    for kind, amount in a2_reported:
        by_type.setdefault(kind, []).append(amount)
    types = "; ".join(f"{k} {money(sum(v))} ({len(v)})" for k, v in sorted(by_type.items()))
    effectiveness = {
        "A1": f"Baseline (FY{latest_fy}, 2026 dollars): property tax {prop_base}, "
        f"sales tax {money(baseline['sales_tax_real'])}, other taxes {money(baseline['other_taxes_real'])}. "
        f"Yearly swing, in points: property {p:.1f}, sales {s:.1f}, other {o:.1f}",
        "A2": f"Adds special taxes, by type. {len(a2_reported)} failed city special taxes since 2018 (55% to "
        f"under two-thirds yes) have a city-reported revenue: {money(sum(a for _, a in a2_reported))} a year "
        f"in 2026 dollars, a floor ({types})",
        "A3": f"{prop}. {money(100e6 / rate)} of added taxable value = $100M a year ({rate:.0%} rate)",
        "A4": f"{prop}. {money(100e6 / (extra_share * allocation_years))} of new homes a year = $100M a year "
        f"to cities at full scale ({extra_share:.1%} for {allocation_years} years)",
    }
    by_alt: dict[str, list[dict]] = {}
    for r in cost_rows:
        by_alt.setdefault(r["alternative"][:2], []).append(r)
    rows = []
    for alt in ("A1", *impact.ALTS):
        path, req = approval[alt]
        rows.append(
            {
                "alternative": impact.label(alt),
                "effectiveness": effectiveness[alt],
                "feasibility": f"{path}: {req}",
                "equity": NOT_MEASURED + EQUITY_NEEDS.get(alt, ""),
                "cost": "No change (baseline)" if alt == "A1" else _cost_cell(by_alt[alt]),
            }
        )
    return rows
