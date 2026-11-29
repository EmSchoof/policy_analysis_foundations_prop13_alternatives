"""Read marts straight into numpy arrays (no pandas)."""

from __future__ import annotations

import duckdb
import numpy as np

from prop13_forecast import config


def connect(read_only: bool = True) -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(config.WAREHOUSE), read_only=read_only)


def fetch(
    sql: str, params: list | None = None, con: duckdb.DuckDBPyConnection | None = None
) -> dict[str, np.ndarray]:
    """Run SQL and return {column: ndarray}.

    Integer columns stay integer unless they contain NULLs (then float with NaN).
    """
    own = con is None
    con = con or connect()
    try:
        cols = con.execute(sql, params or []).fetchnumpy()
    finally:
        if own:
            con.close()
    out = {}
    for k, v in cols.items():
        if np.ma.isMaskedArray(v):
            v = v.astype(float).filled(np.nan) if v.dtype.kind in "iuf" else v.filled(None)
        out[k] = np.asarray(v)
    return out


def load_panel(con: duckdb.DuckDBPyConnection | None = None) -> dict[str, np.ndarray]:
    """The California fiscal-year modeling panel, chronologically ordered ({} before any data)."""
    if con is None and not config.WAREHOUSE.exists():
        return {}
    return fetch("select * from marts.ca_fy_panel order by fy", con=con)


def series(panel: dict[str, np.ndarray], target: dict) -> tuple[np.ndarray, np.ndarray]:
    """(fy, real level) for one forecast target, dropping years the series is missing."""
    if not panel:
        return np.array([], int), np.array([])
    y = np.asarray(panel[target["level_real"]], float)
    ok = np.isfinite(y) & (y > 0)
    return np.asarray(panel["fy"])[ok], y[ok]
