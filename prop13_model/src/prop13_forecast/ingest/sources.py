"""dlt resources: one per source. Raw data lands in the `raw` schema unchanged except for type
coercion (strings -> numbers) and snake_case keys.

SKELETON. Working today: the hand-entered reference files in data/ (loaded as raw.manual_<stem>;
empty until the team enters figures). TODO resources are registered so the pipeline graph, the SQL
and docs/04_sources.md already have their shape; each yields nothing until it is written.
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


TEXT_COLUMNS = ("source", "city", "jurisdiction")


def manual_resource(path: Path):
    @dlt.resource(name=f"manual_{path.stem}", write_disposition="replace")
    def _load() -> Iterator[dict]:
        rows = read_reference(path)
        if not rows:
            log.warning("%s has no rows yet: enter the official figures first", path.name)
        yield from rows

    return _load


# ---------------------------------------------------------------------------
# TODO: API sources (see docs/04_sources.md, Open items)
# ---------------------------------------------------------------------------
@dlt.resource(name="sco_city_revenue_lines", write_disposition="replace")
def sco_city_revenue_lines() -> Iterator[dict]:
    """TODO: CA State Controller city revenues (Socrata `config.SCO_CITY_REVENUES`), every California
    city's property tax, VLF in-lieu, sales tax and other tax lines. Until then, enter statewide
    totals in data/status_quo/sco_city_revenue_statewide.csv."""
    yield from ()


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


@dlt.resource(name="hcd_apr_completions", write_disposition="replace")
def hcd_apr_completions() -> Iterator[dict]:
    """TODO: HCD Housing Element Annual Progress Report data (`config.HCD_APR_URL`), units completed by
    jurisdiction and year (Cal. Gov. Code § 65400). Until then, use data/a4/hcd_housing_completions.csv."""
    yield from ()


@dlt.source(name="prop13")
def prop13_source():
    return [
        *(manual_resource(p) for p in config.REFERENCE_FILES),
        sco_city_revenue_lines,
        hcd_apr_completions,
        bls_observations,
    ]
