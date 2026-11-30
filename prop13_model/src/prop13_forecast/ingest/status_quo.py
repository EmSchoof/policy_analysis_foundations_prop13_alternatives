"""Status-quo (A1) series: California cities' tax revenue by type, FY 2005 onward, nominal and real.

Reads the raw pulls in data/status_quo/ and writes data/status_quo/city_tax_revenue_fy.csv.

    python -m prop13_forecast.ingest.status_quo

Mapping (approved 2026-11-28). State Controller line names changed in FY 2017 and FY 2018, so each
group matches every name variant. Lines in the "Taxes" category only.
  property tax  secured/unsecured, supplemental roll, prior-year, other property taxes, and property
                tax in-lieu of VLF
  sales tax     sales and use taxes, and in-lieu local sales and use taxes (the 2005-2016 "triple flip")
  other taxes   every other line in "Taxes" except the exclusions below
Excluded: voter-approved debt levies, redevelopment wind-down payments (residual and pass-through
property taxes, tax increment), and the pre-swap "Motor Vehicle In-Lieu Tax" (state aid, not a tax line).
Real dollars: 2026 dollars (October 2026 prices), using the BLS CPI-U U.S. city average (fiscal-year
July-June average for each year; base from modeling/prices.py).
"""

from __future__ import annotations

import csv
import re
from collections import defaultdict

from prop13_forecast import config
from prop13_forecast.modeling import prices

SQ_DIR = config.DATA_DIR / "status_quo"
RAW_SCO = SQ_DIR / "sco_city_revenues_statewide_by_line.csv"
RAW_CPI = SQ_DIR / "bls_cpi_u_us_city_average_all_items.csv"
OUT = SQ_DIR / "city_tax_revenue_fy.csv"

GROUPS = {
    "property_tax": (
        r"^secured and unsecured property tax",
        r"^supplemental roll secured and unsecured property tax",
        r"^property taxes - prior",
        r"^supplemental roll property taxes - prior",
        r"^other property taxes",
        r"^property tax in-lieu of vehicle license fees",
    ),
    "sales_tax": (r"^sales and use taxes", r"^in-lieu local sales and use taxes"),
}
EXCLUDED = (
    r"voter.approved indebtedness",
    r"^residual property taxes",
    r"^pass-through property taxes",
    r"^tax increment",
)


def normalize(line: str) -> str:
    """Lower case, one kind of dash, no '_General Revenues' / '_Functional Revenues' suffix."""
    s = line.replace("–", "-").replace("—", "-").lower()
    return re.sub(r"_(general|functional) revenues?\s*$", "", s).strip()


def classify(category: str, line: str) -> str | None:
    """'property_tax', 'sales_tax', 'other_taxes', 'excluded', or None (not a tax line)."""
    if category.strip() != "Taxes":
        return None
    s = normalize(line)
    if any(re.search(p, s) for p in EXCLUDED):
        return "excluded"
    for group, patterns in GROUPS.items():
        if any(re.search(p, s) for p in patterns):
            return group
    return "other_taxes"


def fy_cpi(path=RAW_CPI) -> dict[int, tuple[float, int]]:
    """Fiscal-year (July-June) average CPI and the number of months behind it."""
    months = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if not r["period"].startswith("M") or r["period"] == "M13":
                continue
            try:
                v = float(r["value"])
            except ValueError:
                continue  # e.g. October 2025, not collected
            y, m = int(r["year"]), int(r["period"][1:])
            months[y + (m >= 7)].append(v)
    return {fy: (sum(v) / len(v), len(v)) for fy, v in months.items()}


def build(first_fy: int = config.FIRST_DATA_FY) -> list[dict]:
    totals = defaultdict(lambda: defaultdict(float))
    with open(RAW_SCO, newline="") as f:
        for r in csv.DictReader(f):
            fy = int(r["fiscal_year"])
            group = classify(r["category"], r["line_description"])
            if fy >= first_fy and group:
                totals[fy][group] += float(r["total"] or 0)
    cpi = fy_cpi()
    years = sorted(totals)
    base = prices.base_cpi()
    rows = []
    for fy in years:
        level, n_months = cpi[fy]
        t = totals[fy]
        row = {"fy": fy, "cpi_fy_avg": round(level, 3), "cpi_months": n_months}
        for g in ("property_tax", "sales_tax", "other_taxes", "excluded"):
            row[g] = round(t[g])
        for g in ("property_tax", "sales_tax", "other_taxes"):
            row[f"{g}_real"] = round(t[g] * base / level)
        rows.append(row)
    return rows


WAREHOUSE_FILE = config.DATA_DIR / "sco_city_revenue_statewide.csv"
WAREHOUSE_SOURCE = (
    "California State Controller's Office, City - Revenues (data/status_quo/README.md): Taxes lines, "
    "property tax includes VLF in-lieu"
)


def warehouse_rows(rows: list[dict]) -> list[dict]:
    """The nominal series in the layout the warehouse loads (data/sco_city_revenue_statewide.csv)."""
    return [
        {
            "fy": r["fy"],
            "property_tax": r["property_tax"],
            "sales_tax": r["sales_tax"],
            "other_taxes": r["other_taxes"],
            "source": WAREHOUSE_SOURCE,
        }
        for r in rows
    ]


def write_csv(rows: list[dict], path) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    rows = build()
    write_csv(rows, OUT)
    write_csv(warehouse_rows(rows), WAREHOUSE_FILE)
    print(f"Wrote {OUT.relative_to(config.ROOT)} and {WAREHOUSE_FILE.relative_to(config.ROOT)}")


if __name__ == "__main__":
    main()
