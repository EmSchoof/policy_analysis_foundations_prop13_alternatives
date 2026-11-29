"""A4 data: California's median value of owner-occupied homes built 2020 or later (Census ACS 1-year, table B25107).

    python -m prop13_forecast.ingest.acs_new_home_value

Writes data/acs_new_home_value.csv (survey year, median value, margin of error, source). Built on the reusable
`api_tables` process.

Survey years 2021-2024 only: the 2020 1-year file is not a standard release, and the 2019 file's newest
category is "built 2014 or later", which is not comparable. Values are owner-reported market values of
owner-occupied homes (not assessor values, and rentals are excluded).
Source: https://data.census.gov/table/ACSDT1Y2024.B25107?g=040XX00US06
"""

from __future__ import annotations

from prop13_forecast import config
from prop13_forecast.ingest import api_tables as at

URL = "https://data.census.gov/api/access/data/table"
SURVEY_YEARS = (2021, 2022, 2023, 2024)
OUT_CSV = config.DATA_DIR / "acs_new_home_value.csv"
VALUE, MOE = "B25107_002E", "B25107_002M"  # median value, built 2020 or later; its margin of error


def pull(survey_years=SURVEY_YEARS) -> list[dict]:
    rows = []
    for y in survey_years:
        data = at.get_json(URL, {"id": f"ACSDT1Y{y}.B25107", "g": "040XX00US06"})["response"]["data"]
        cells = dict(zip(data[0], data[1], strict=True))
        rows.append(
            {
                "survey_year": y,
                "median_value_built_2020_or_later": int(cells[VALUE]),
                "margin_of_error": int(cells[MOE]),
                "source": f"Census ACS 1-year {y}, table B25107, California (data.census.gov)",
            }
        )
    return rows


def main() -> None:
    at.save(pull(), OUT_CSV, {"url": URL, "table": "B25107", "geography": "California"})


if __name__ == "__main__":
    main()
