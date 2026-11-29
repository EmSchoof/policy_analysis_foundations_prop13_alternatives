"""Build staging/marts from raw, run data checks, export marts.

python -m prop13_forecast.transform.run
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import duckdb

from prop13_forecast import config
from prop13_forecast.transform.checks import run_checks

SQL_DIR = Path(__file__).parent / "sql"
EXPORT_TABLES = ("ca_fy_panel", "hcd_completions_by_city")


def param_table(con: duckdb.DuckDBPyConnection, name: str, columns: str, rows: list[list]) -> None:
    """Create staging.<name> from config values so SQL never hard-codes parameters."""
    con.execute(f"create or replace table staging.{name} ({columns})")
    if rows:
        placeholders = ", ".join("?" * len(rows[0]))
        con.executemany(f"insert into staging.{name} values ({placeholders})", rows)


# name -> (column DDL, rows from config). Add a parameter here, reference it in SQL.
PARAMS = {
    "shock_fys": ("fy integer", [[fy] for fy in config.SHOCK_FYS]),
    "bls_series": (
        "series_id varchar, column_name varchar, description varchar",
        [[sid, col, desc] for sid, (col, desc) in config.BLS_SERIES.items()],
    ),
}


def build(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("create schema if not exists staging")
    for name, (columns, rows) in PARAMS.items():
        param_table(con, name, columns, rows)
    for path in sorted(SQL_DIR.glob("*.sql")):
        con.execute(path.read_text())


def source_snapshot(con: duckdb.DuckDBPyConnection) -> list[dict]:
    """One row per raw table and how many rows it holds: the tracked record of which data the
    outputs were built from (the warehouse itself is not committed)."""
    tables = con.execute(
        "select table_name from information_schema.tables where table_schema = 'raw' "
        "and table_name not like '\\_dlt%' escape '\\' order by 1"
    ).fetchall()
    count = lambda t: con.execute(f'select count(*) from raw."{t}"').fetchone()[0]  # noqa: E731
    return [{"raw_table": t, "rows": count(t)} for (t,) in tables]


def export(con: duckdb.DuckDBPyConnection, out_dir: Path = config.TABLES_DIR) -> None:
    """Analysis-ready marts as CSV next to the other tables (for teammates and Excel)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for t in EXPORT_TABLES:
        con.execute(f"copy marts.{t} to '{out_dir / f'{t}.csv'}' (format csv)")
    with open(out_dir / "source_snapshot.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["raw_table", "rows"])
        w.writeheader()
        w.writerows(source_snapshot(con))
    print(f"  exported {len(EXPORT_TABLES)} mart(s) to {out_dir.relative_to(config.ROOT)}/")


def main() -> int:
    config.WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(config.WAREHOUSE)) as con:
        build(con)
        errors = 0
        for chk, rows in run_checks(con):
            errors += chk.severity == "error"
            print(f"[{chk.severity.upper()}] {chk.name}: {len(rows)} row(s), e.g. {rows[:3]}")
        if errors:
            print(f"{errors} check(s) failed; marts not exported.")
            return 1
        export(con)
    print("Transform complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
