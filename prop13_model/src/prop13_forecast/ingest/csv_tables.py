"""Reusable big-CSV -> summary CSV: stream a remote CSV row by row (nothing is saved to disk), add up chosen
columns by group, and write one small file. Companion to `pdf_tables` (PDFs), `api_tables` (APIs) and
`table_io` (writers).

    from prop13_forecast.ingest import csv_tables as ct

    rows = ct.sum_by(ct.stream_csv(URL), keys=("YEAR", "JURIS_NAME"), value_cols=("CO_A", "CO_B"))
    ct.save(rows, Path("data/x/summary.csv"), source={"url": URL})

Every pull also writes `<file stem>_source.json` (via `api_tables.save`), so the file records where it came from.
"""

from __future__ import annotations

import csv
import io
import urllib.request
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

from prop13_forecast.ingest import api_tables

USER_AGENT = "data-client"


def stream_csv(url: str, timeout: int = 600) -> Iterator[dict]:
    """Rows of a remote CSV as dicts, read as a stream (redirects are followed)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (https data portal)
        yield from csv.DictReader(io.TextIOWrapper(r, encoding="utf-8-sig", newline=""))


def sum_by(
    rows: Iterable[dict],
    keys: tuple[str, ...],
    value_cols: tuple[str, ...],
    total_name: str = "total",
    keep: Callable[[dict], bool] | None = None,
) -> list[dict]:
    """Add up `value_cols` (blank counts as 0) within each combination of `keys`, as one `total_name` column.

    Groups are returned sorted by key. `keep` drops rows before adding.
    """
    totals: dict[tuple, float] = {}
    for r in rows:
        if keep and not keep(r):
            continue
        k = tuple(r[c] for c in keys)
        totals[k] = totals.get(k, 0.0) + sum(float(r[c] or 0) for c in value_cols)
    return [{**dict(zip(keys, k, strict=True)), total_name: v} for k, v in sorted(totals.items())]


def save(rows: list[dict], path: Path, source: dict | None = None) -> None:
    api_tables.save(rows, path, source)
