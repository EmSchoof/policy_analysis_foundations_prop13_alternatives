"""A4 data: housing units completed, by city/county and year, from HCD's Annual Progress Report (APR) Table A2.

    python -m prop13_forecast.ingest.hcd_completions

Writes data/hcd_housing_completions.csv (year, jurisdiction, completed_units, source). Built on the reusable
`csv_tables` process: the 300 MB source file is streamed, never saved.

What is counted: units with a certificate of occupancy (every CO_* income column of Table A2, which are
separate bands, so nothing is counted twice). These are gross completions: the table's demolition fields are
not subtracted. Jurisdictions that did not file an APR are absent.
Source: https://data.ca.gov/dataset/housing-element-annual-progress-report-apr-data-by-jurisdiction-and-year
"""

from __future__ import annotations

from prop13_forecast import config
from prop13_forecast.ingest import csv_tables as ct

URL = (
    "https://publish.data.ca.gov/dataset/81b0841f-2802-403e-b48e-2ef4b751f77c/resource/"
    "fe505d9b-8c36-42ba-ba30-08bc4f34e022/download/tablea2.csv"
)
CO_COLUMNS = (
    "CO_ACUTELY_LOW_INCOME_DR",
    "CO_ACUTELY_LOW_INCOME_NDR",
    "CO_EXTREMELY_LOW_INCOME_DR",
    "CO_EXTREMELY_LOW_INCOME_NDR",
    "CO_VLOW_INCOME_DR",
    "CO_VLOW_INCOME_NDR",
    "CO_LOW_INCOME_DR",
    "CO_LOW_INCOME_NDR",
    "CO_MOD_INCOME_DR",
    "CO_MOD_INCOME_NDR",
    "CO_ABOVE_MOD_INCOME",
)
OUT_CSV = config.DATA_DIR / "hcd_housing_completions.csv"
SOURCE_NAME = "HCD APR Table A2 (data.ca.gov), certificate-of-occupancy units"


def completions(rows) -> list[dict]:
    """One row per jurisdiction and year, in the repo's completions-file layout."""
    summed = ct.sum_by(rows, ("YEAR", "JURIS_NAME"), CO_COLUMNS, "completed_units")
    return [
        {
            "year": int(r["YEAR"]),
            "jurisdiction": r["JURIS_NAME"],
            "completed_units": int(r["completed_units"]),
            "source": SOURCE_NAME,
        }
        for r in summed
        if r["completed_units"]
    ]


def main() -> None:
    ct.save(completions(ct.stream_csv(URL)), OUT_CSV, {"url": URL})


if __name__ == "__main__":
    main()
