"""dlt resources: one per source. Raw data lands in the `raw` schema unchanged except for type
coercion (strings -> numbers) and snake_case keys.

Every reference file in config.REFERENCE_FILES is loaded as raw.manual_<stem>; the BLS CPI-U comes from the
saved BLS pull in data/status_quo/ (raw.bls_observations).
"""

from __future__ import annotations

import csv
import logging
import re
from collections.abc import Iterator
from pathlib import Path

import dlt

from prop13_forecast import config

log = logging.getLogger(__name__)

TEXT_COLUMNS = ("source", "city", "jurisdiction", "group")  # kept as text; every other column is numeric


def _num(x: str | None) -> float | None:
    """Parse numbers; '.', '-' and '' mean missing."""
    if x is None:
        return None
    x = x.strip().replace(",", "").replace("$", "")
    if x in ("", ".", "-"):
        return None
    try:
        return float(x)
    except ValueError:
        return None


def _snake(key: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", key.lower()).strip("_")


def read_reference(path: Path) -> list[dict]:
    """A hand-entered reference CSV: numbers parsed; text columns (`source`, `city`, `jurisdiction`)
    kept as text."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return [
        {_snake(k): (v.strip() if _snake(k) in TEXT_COLUMNS else _num(v)) for k, v in r.items()} for r in rows
    ]


def manual_resource(path: Path):
    @dlt.resource(name=f"manual_{path.stem}", write_disposition="replace")
    def _load() -> Iterator[dict]:
        rows = read_reference(path)
        if not rows:
            log.warning("%s has no rows yet: enter the official figures first", path.name)
        yield from rows

    return _load


@dlt.resource(name="bls_observations", write_disposition="replace")
def bls_observations() -> Iterator[dict]:
    """BLS CPI-U monthly values for `config.BLS_SERIES` (the deflator), read from the BLS pull in
    data/status_quo/.
    Rows: series_id, year, period ('M01'..'M12'), value. Months without a value are skipped."""
    cpi_file = config.STATUS_QUO_DIR / "bls_cpi_u_us_city_average_all_items.csv"
    with open(cpi_file, newline="") as f:
        for r in csv.DictReader(f):
            value = _num(r["value"])
            if r["series_id"] in config.BLS_SERIES and value is not None:
                yield {
                    "series_id": r["series_id"],
                    "year": int(r["year"]),
                    "period": r["period"],
                    "value": value,
                }


@dlt.source(name="prop13")
def prop13_source():
    return [
        *(manual_resource(p) for p in config.REFERENCE_FILES),
        bls_observations,
    ]
