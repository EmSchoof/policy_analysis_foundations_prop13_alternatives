"""Price index: put every dollar amount in 2026 dollars with the BLS CPI-U (U.S. city average, all items).

    from prop13_forecast.modeling import prices
    prices.to_2026(98_000, 2020)      # 98,000 dollars of 2020 expressed in 2026 dollars

2026 dollars = the price level of October 2026 (the latest month in
data/status_quo/bls_cpi_u_us_city_average_all_items.csv). A year's price level is the average of its
published months (October 2025 was not collected, so 2025 has 11).
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from prop13_forecast import config

CPI_FILE = config.DATA_DIR / "status_quo" / "bls_cpi_u_us_city_average_all_items.csv"
BASE_YEAR, BASE_MONTH = 2026, 10  # "2026 dollars" are October 2026 dollars


def calendar_year_cpi(path: Path = CPI_FILE) -> dict[int, float]:
    """Average CPI-U of each calendar year's published months (months with no value are skipped)."""
    months = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if not r["period"].startswith("M") or r["period"] == "M13":
                continue
            try:
                months[int(r["year"])].append(float(r["value"]))
            except ValueError:
                continue
    return {y: sum(v) / len(v) for y, v in months.items()}


def base_cpi(path: Path = CPI_FILE) -> float:
    """The CPI-U of October 2026, the price level every amount is converted to."""
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if int(r["year"]) == BASE_YEAR and r["period"] == f"M{BASE_MONTH:02d}":
                return float(r["value"])
    raise ValueError(f"no CPI-U for {BASE_YEAR}-{BASE_MONTH:02d} in {path.name}")


def factor_to_2026(year: int, cpi: dict[int, float] | None = None, base: float | None = None) -> float:
    """What to multiply a `year` dollar amount by to get 2026 dollars."""
    cpi = cpi or calendar_year_cpi()
    return (base or base_cpi()) / cpi[year]


def to_2026(value: float, year: int, cpi: dict[int, float] | None = None, base: float | None = None) -> float:
    return value * factor_to_2026(year, cpi, base)
