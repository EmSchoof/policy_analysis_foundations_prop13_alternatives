"""Reusable API -> CSV/JSON conversion: fetch JSON rows from a data API, follow its pages, optionally
reshape them, and write one file. Companion to `pdf_tables` (PDFs) and `table_io` (writers).

Supported page styles
- OData (e.g. CDTFA Open Data Portal): follows "@odata.nextLink", or pages with $top/$skip.
- Socrata SODA (e.g. State Controller, bythenumbers.sco.ca.gov): pages with $limit/$offset.
- Plain JSON: one request; `rows_key` names the list inside the response if it isn't the top level.

    from prop13_forecast.ingest import api_tables as at

    rows = at.odata_rows("https://example.org/api/odata/Dataset", {"$filter": "Year ge 2009"})
    at.save(rows, Path("data/x/dataset.csv"))

Every pull also writes `<file stem>_source.json` (URL, parameters, row count, pull time) next to the
data, so the file records exactly how it was produced.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from prop13_forecast.ingest.table_io import write_json, write_rows

USER_AGENT = "data-client"


def get_json(url: str, params: dict | None = None, timeout: int = 120, retries: int = 3) -> object:
    """GET a URL (with query parameters) and parse the JSON response; retries transient failures."""
    full = f"{url}?{urllib.parse.urlencode(params)}" if params else url
    req = urllib.request.Request(full, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except (TimeoutError, urllib.error.URLError):
            if attempt == retries - 1:
                raise
            time.sleep(2**attempt)
    raise RuntimeError("unreachable")


def odata_rows(url: str, params: dict | None = None, page_size: int = 5000) -> list[dict]:
    """All rows of an OData feed, following nextLink when the server sends one, else $top/$skip."""
    params = {"$format": "json", **(params or {})}
    rows, skip = [], 0
    while True:
        page = get_json(url, {**params, "$top": page_size, "$skip": skip})
        batch = page.get("value", [])
        if not batch:  # an empty page ends the feed, even if the server still sends a nextLink
            return rows
        rows += batch
        if page.get("@odata.nextLink"):
            skip += len(batch)
        elif len(batch) < page_size:
            return rows
        else:
            skip += page_size


def socrata_rows(url: str, params: dict | None = None, page_size: int = 50000) -> list[dict]:
    """All rows of a Socrata (SODA) query, paging with $limit/$offset."""
    rows, offset = [], 0
    while True:
        batch = get_json(url, {**(params or {}), "$limit": page_size, "$offset": offset})
        rows += batch
        if len(batch) < page_size:
            return rows
        offset += page_size


def json_rows(url: str, params: dict | None = None, rows_key: str | None = None) -> list[dict]:
    """Rows from a single JSON response (the top-level list, or the list under `rows_key`)."""
    data = get_json(url, params)
    return data[rows_key] if rows_key else data


def save(rows: list[dict], path: Path, source: dict | None = None) -> None:
    """Write rows to .csv or .json, plus `<stem>_source.json` describing where they came from."""
    write_rows(rows, path)
    meta = {"rows": len(rows), "pulled_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    write_json([{**(source or {}), **meta}], path.with_name(f"{path.stem}_source.json"))
    print(f"Wrote {path} ({len(rows)} rows)")
