"""Statewide net new housing units by year, from the Department of Finance (DOF) housing estimates.

    python -m prop13_forecast.ingest.dof_housing

Writes data/status_quo/dof_net_new_housing_units.csv: for each calendar year t, the net change in California's
housing stock between January 1 of t and January 1 of t + 1 (new units less demolitions and losses; includes
accessory dwelling units), from t = FIRST_DATA_FY - 1 so the series starts in the same fiscal year as every
other status-quo series (calendar year t is labeled fiscal year t + 1). Built on the reusable `xlsx_tables`
process.

Sources (downloaded from dof.ca.gov, which blocks automated access; saved in data/status_quo/). DOF retires
the pre-census E-5 reports once a census is complete and replaces them with E-8, the official revised history:
  E-8 (2000-2010): January 2001-January 2010 and the 4/1/2000 and 4/1/2010 census counts (error-of-closure
      revised). https://dof.ca.gov/forecasting/demographics/estimates/estimates-e8-2000-2010/
  E-8 (2010-2020): January 2011-January 2020 and the 4/1/2010 and 4/1/2020 census counts.
      https://dof.ca.gov/forecasting/demographics/estimates/estimates-e8-2010-2020/
  E-5 (2020-2026): the 4/1/2020 census count and January 1 of 2021-2026, benchmarked to the 2020 Census.
      https://dof.ca.gov/forecasting/demographics/estimates/e-5-population-and-housing-estimates-for-cities-counties-and-the-state-2020-2026/
Neighboring editions give the same census count (4/1/2010 and 4/1/2020), which is what lets them join into
one series (checked).
"""

from __future__ import annotations

import datetime
import re

from prop13_forecast import config
from prop13_forecast.ingest import api_tables
from prop13_forecast.ingest import xlsx_tables as xt

E8_2000_FILE = config.STATUS_QUO_DIR / "Closed_E8_Full_Decade_Final_v2.xlsx"
E8_FILE = config.STATUS_QUO_DIR / "E-8_2010_2020_by_Geo_Internet.xlsx"
E5_FILE = config.STATUS_QUO_DIR / "E-5_2026_InternetVersion.xlsx"
OUT_CSV = config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv"
CENSUS_2010 = datetime.date(2010, 4, 1)
CENSUS_2020 = datetime.date(2020, 4, 1)
SOURCE_NAME = (
    "California Department of Finance, E-8 (2000-2010), E-8 (2010-2020) and E-5 (2020-2026), "
    "statewide housing units"
)


def e8_2000_totals(path=E8_2000_FILE) -> dict[datetime.date, int]:
    """Statewide total housing units by date from E-8 2000-2010. The state block follows the 'State Total'
    label (one row per date, label on its second row) and ends at the first row with no date."""
    out, in_block = {}, False
    for row in xt.sheet_rows(path, "EOC State County City by Year"):
        if row[0] == "State Total":
            in_block = True
        if in_block:
            if not isinstance(row[1], datetime.datetime):
                break
            out[row[1].date()] = int(row[5])
    return out


def e8_totals(path=E8_FILE) -> dict[datetime.date, int]:
    """Statewide total housing units by date from E-8 (columns: county, city, date, ..., housing total)."""
    out = {}
    for row in xt.sheet_rows(path, "E-8 by geography"):
        if row[1] == "State Total" and isinstance(row[2], datetime.datetime):
            out[row[2].date()] = int(row[6])
    return out


def e5_totals(path=E5_FILE) -> dict[datetime.date, int]:
    """Statewide total housing units by date from E-5's county/state sheets (title carries the date)."""
    out = {}
    for sheet in xt.sheet_names(path):
        if not sheet.startswith("E5CountyState"):
            continue
        rows = list(xt.sheet_rows(path, sheet))
        month, day, year = map(int, re.search(r"(\d+)/(\d+)/(\d{4})", rows[0][0]).groups())
        out[datetime.date(year, month, day)] = next(int(r[4]) for r in rows if r[0] == "State Total")
    return out


def joined_totals(e8_2000: dict, e8: dict, e5: dict) -> dict[datetime.date, int]:
    """January 1 totals 2001-2026, joining the three editions at the 4/1/2010 and 4/1/2020 census counts."""
    for date, a, b in ((CENSUS_2010, e8_2000, e8), (CENSUS_2020, e8, e5)):
        if a[date] != b[date]:
            raise ValueError(f"neighboring DOF editions disagree on {date}: {a[date]} vs {b[date]}")
    jan: dict[datetime.date, int] = {}
    for totals, first in ((e8_2000, 2001), (e8, 2011), (e5, 2021)):
        jan.update({d: v for d, v in totals.items() if d.month == 1 and d.day == 1 and d.year >= first})
    return jan


def net_new_units(jan: dict[datetime.date, int], first_year: int = config.FIRST_DATA_FY - 1) -> list[dict]:
    """Calendar year t: housing units on January 1 of t + 1 less January 1 of t, from `first_year`."""
    rows = []
    for year in sorted(d.year for d in jan if d.year >= first_year and d.year + 1 in {x.year for x in jan}):
        start, end = jan[datetime.date(year, 1, 1)], jan[datetime.date(year + 1, 1, 1)]
        rows.append(
            {
                "year": year,
                "net_new_units": end - start,
                "total_units_jan1_start": start,
                "total_units_jan1_end": end,
                "source": SOURCE_NAME,
            }
        )
    return rows


def main() -> None:
    rows = net_new_units(joined_totals(e8_2000_totals(), e8_totals(), e5_totals()))
    api_tables.save(rows, OUT_CSV, {"files": [E8_2000_FILE.name, E8_FILE.name, E5_FILE.name]})


if __name__ == "__main__":
    main()
