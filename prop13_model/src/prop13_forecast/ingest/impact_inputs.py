"""Model inputs derived from data files, in 2026 dollars: rewrites those rows of data/impact_assumptions.csv.

    python -m prop13_forecast.ingest.impact_inputs

Each input's low / likely / high is computed from a data file, and every dollar amount is converted to 2026
dollars with the CPI-U (modeling/prices.py), using the year the amount refers to. The A2 file is compiled by
hand from the documents it cites (its rows are checked against city_tax_measures.csv); the A4 file is pulled.

  a2_measures_per_year    data/a2/ballot_stated_revenue.csv: measures with a city-reported revenue, over the
                          8.41 years from the first to the last election (mode); lowest and highest two-year
                          cycle, divided by two (low and high)
  a2_revenue_per_measure  the same file: the city-reported annual amounts (lowest / median / highest)
  a4_new_unit_av          data/a4/acs_new_home_value.csv: median value of homes built 2020 or later
                          (lowest / latest / highest survey year)
"""

from __future__ import annotations

import csv
import statistics
from datetime import date

from prop13_forecast import config
from prop13_forecast.modeling import prices

A2_FILE = config.A2_DIR / "ballot_stated_revenue.csv"
ACS_FILE = config.A4_DIR / "acs_new_home_value.csv"
FIRST_ELECTION = (2018, 6, 5)  # first and last election in the A2 reports (ballot_stated_revenue.csv)
LAST_ELECTION = (2026, 11, 3)
FIRST_CYCLE_YEAR = 2018  # cycles: 2018-19, 2020-21, ... (the first year the ballot had to state revenue)


def _rows(path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# Rows with a city-reported figure that are NOT new revenue under A2, keyed (election, city, measure).
# A renewal keeps a tax that is already collected; it adds revenue only if the tax would otherwise lapse,
# and the file gives no basis for that, so it is excluded (the source row is kept, unchanged).
NOT_NEW_REVENUE = {
    ("2024-03-05", "Orange Cove", "O"): "renewal of an existing parcel tax (ballot fact sheet)",
}


def a2_reported(path=A2_FILE) -> list[tuple[int, float, str]]:
    """(election year, city-reported annual revenue in that year's dollars, tax type), where reported
    and new under A2 (see NOT_NEW_REVENUE)."""
    return [
        (int(r["election"][:4]), float(r["stated_annual_revenue_usd"]), r["tax_type"])
        for r in _rows(path)
        if r["stated_annual_revenue_usd"]
        and (r["election"], r["city"], r["measure"]) not in NOT_NEW_REVENUE
    ]


def a2_sample_amounts(a2_path=A2_FILE) -> tuple[float, ...]:
    """The city-reported annual amounts in 2026 dollars, sorted: the observations A2 draws revenue from."""
    cpi = prices.calendar_year_cpi()
    return tuple(sorted(prices.to_2026(v, y, cpi) for y, v, _ in a2_reported(a2_path)))


def derive(a2_path=A2_FILE, acs_path=ACS_FILE) -> dict[str, dict]:
    """input key -> {low, mode, high, unit, source}."""
    cpi = prices.calendar_year_cpi()
    reported = a2_reported(a2_path)
    amounts = sorted(prices.to_2026(v, y, cpi) for y, v, _ in reported)
    cycles = [0] * ((max(y for y, *_ in reported) - FIRST_CYCLE_YEAR) // 2 + 1)
    for y, *_ in reported:
        cycles[(y - FIRST_CYCLE_YEAR) // 2] += 1
    per_year = [c / 2 for c in cycles]
    # Mode: every measure over the whole window (first to last election), not over whole cycles: the cycles
    # would count 10 years for the 8.4 years the reports cover, understating the rate.
    window_years = (date(*LAST_ELECTION) - date(*FIRST_ELECTION)).days / 365.25
    acs = sorted(_rows(acs_path), key=lambda r: int(r["survey_year"]))
    values = [
        prices.to_2026(float(r["median_value_built_2020_or_later"]), int(r["survey_year"]), cpi) for r in acs
    ]
    return {
        "a2_measures_per_year": {
            "low": min(per_year), "mode": len(reported) / window_years, "high": max(per_year),
            "unit": "measures/yr",
            "source": f"data/a2/ballot_stated_revenue.csv: {len(reported)} measures with a city-reported "
            f"annual revenue, June 2018 to Nov 2026 ({len(reported)} / {window_years:.2f} years = "
            f"{len(reported) / window_years:.2f} a year). Low and high = the fewest and most measures in one "
            f"two-year election cycle ({min(cycles)} and {max(cycles)}), divided by two. Nov 2026 results "
            "are "
            "preliminary; the other 15 measures have no figure",
        },
        "a2_revenue_per_measure": {
            "low": amounts[0], "mode": statistics.median(amounts), "high": amounts[-1],
            "unit": "USD/yr (2026 dollars)",
            "source": f"data/a2/ballot_stated_revenue.csv: the {len(amounts)} city-reported annual amounts "
            "from county voter information guides and city documents, each converted to 2026 dollars "
            "from its election year with the CPI-U (lowest, median, highest)",
        },
        "a4_new_unit_av": {
            "low": min(values), "mode": values[-1], "high": max(values),
            "unit": "USD (2026 dollars)",
            "source": "Census ACS 1-year, table B25107, California, owner-occupied homes built 2020 or "
            f"later, survey years {acs[0]['survey_year']}-{acs[-1]['survey_year']} "
            "(data/a4/acs_new_home_value.csv), each converted to 2026 dollars with the CPI-U "
            "(lowest, latest survey year, highest). "
            "Owner-reported market value, not assessor value; rentals excluded",
        },
    }  # fmt: skip


def apply(path=config.IMPACT_ASSUMPTIONS) -> list[str]:
    """Write the derived values into the matching rows of the assumptions file; returns the keys changed."""
    rows = _rows(path)
    fields = list(rows[0])
    derived = derive()
    for r in rows:
        d = derived.get(r["key"])
        if d:
            r.update({k: (f"{d[k]:.6g}" if k in ("low", "mode", "high") else d[k]) for k in d})
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return list(derived)


def main() -> None:
    print(f"Updated {', '.join(apply())} in {config.IMPACT_ASSUMPTIONS.name}")


if __name__ == "__main__":
    main()
