"""Model inputs derived from data files, in 2026 dollars: rewrites those rows of data/impact_assumptions.csv.

    python -m prop13_forecast.ingest.impact_inputs

Nothing here is typed in by hand: each input's low / likely / high is read from a data file and every dollar
amount is converted to 2026 dollars with the CPI-U (modeling/prices.py), using the year the amount refers to.

  a2_measures_per_year    data/a2/ballot_stated_revenue.csv: measures with a city-reported revenue per
                          two-year election cycle, divided by two (lowest / average / highest cycle)
  a2_revenue_per_measure  the same file: the city-reported annual amounts (lowest / median / highest)
  a4_net_new_units        data/status_quo/dof_net_new_housing_units.csv: DOF statewide net new housing units,
                          2004-2025 (lowest / latest / highest year)
  a4_new_unit_av          data/a4/acs_new_home_value.csv: median value of homes built 2020 or later
                          (lowest / latest / highest survey year)
"""

from __future__ import annotations

import csv
import statistics

from prop13_forecast import config
from prop13_forecast.modeling import prices

A2_FILE = config.A2_DIR / "ballot_stated_revenue.csv"
ACS_FILE = config.A4_DIR / "acs_new_home_value.csv"
DOF_FILE = config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv"
FIRST_CYCLE_YEAR = 2018  # cycles: 2018-19, 2020-21, ... (the first year the ballot had to state revenue)


def _rows(path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def a2_reported(path=A2_FILE) -> list[tuple[int, float, str]]:
    """(election year, city-reported annual revenue in that year's dollars, tax type), where reported."""
    return [
        (int(r["election"][:4]), float(r["stated_annual_revenue_usd"]), r["tax_type"])
        for r in _rows(path)
        if r["stated_annual_revenue_usd"]
    ]


def derive(a2_path=A2_FILE, acs_path=ACS_FILE, dof_path=DOF_FILE) -> dict[str, dict]:
    """input key -> {low, mode, high, unit, source}."""
    cpi = prices.calendar_year_cpi()
    reported = a2_reported(a2_path)
    amounts = sorted(prices.to_2026(v, y, cpi) for y, v, _ in reported)
    cycles = [0] * ((max(y for y, *_ in reported) - FIRST_CYCLE_YEAR) // 2 + 1)
    for y, *_ in reported:
        cycles[(y - FIRST_CYCLE_YEAR) // 2] += 1
    per_year = [c / 2 for c in cycles]
    dof = sorted(_rows(dof_path), key=lambda r: int(r["year"]))
    units = [float(r["net_new_units"]) for r in dof]
    acs = sorted(_rows(acs_path), key=lambda r: int(r["survey_year"]))
    values = [
        prices.to_2026(float(r["median_value_built_2020_or_later"]), int(r["survey_year"]), cpi) for r in acs
    ]
    return {
        "a2_measures_per_year": {
            "low": min(per_year), "mode": sum(per_year) / len(per_year), "high": max(per_year),
            "unit": "measures/yr",
            "source": f"data/a2/ballot_stated_revenue.csv: {len(reported)} measures with a city-reported "
            "annual revenue, June 2018 to Nov 2026, counted per two-year election cycle "
            f"({', '.join(map(str, cycles))}) and divided by two (lowest, average, highest). Nov 2026 "
            "results are preliminary; the other 15 measures have no figure",
        },
        "a2_revenue_per_measure": {
            "low": amounts[0], "mode": statistics.median(amounts), "high": amounts[-1],
            "unit": "USD/yr (2026 dollars)",
            "source": f"data/a2/ballot_stated_revenue.csv: the {len(amounts)} city-reported annual amounts "
            "from county voter information guides and city documents, each converted to 2026 dollars "
            "from its election year with the CPI-U (lowest, median, highest)",
        },
        "a4_net_new_units": {
            "low": min(units), "mode": units[-1], "high": max(units),
            "unit": "units/yr",
            "source": "California Department of Finance, E-8 (2000-2010 and 2010-2020) and E-5 (2020-2026): "
            "statewide net new housing units (change in housing stock, less demolitions), "
            f"{dof[0]['year']}-{dof[-1]['year']} "
            "(data/status_quo/dof_net_new_housing_units.csv): lowest, latest and highest year",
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
