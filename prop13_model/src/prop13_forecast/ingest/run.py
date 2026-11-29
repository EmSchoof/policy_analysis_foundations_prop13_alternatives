"""Load all sources into data/warehouse/prop13.duckdb (schema `raw`).

python -m prop13_forecast.ingest.run
python -m prop13_forecast.ingest.run --only manual_boe_assessed_value
"""

from __future__ import annotations

import argparse
import logging

import dlt
import duckdb

from prop13_forecast import config
from prop13_forecast.ingest.sources import prop13_source


def drop_empty_placeholders(con: duckdb.DuckDBPyConnection | None = None) -> list[str]:
    """Drop empty raw.* tables that dlt did not create.

    The transform SQL creates empty placeholder tables for sources not loaded yet (so the SQL
    stays valid). dlt cannot load into them, so an empty placeholder is removed first and dlt
    creates the table properly. Tables holding rows are never touched.
    """
    own = con is None
    if own:
        if not config.WAREHOUSE.exists():
            return []
        con = duckdb.connect(str(config.WAREHOUSE))
    try:
        placeholders = con.execute(
            "select table_name from information_schema.tables t where table_schema = 'raw' "
            "and table_name not like '\\_dlt%' escape '\\' and not exists ("
            "  select 1 from information_schema.columns c where c.table_schema = 'raw' "
            "  and c.table_name = t.table_name and c.column_name = '_dlt_load_id') order by 1"
        ).fetchall()
        dropped = []
        for (name,) in placeholders:
            if con.execute(f'select count(*) from raw."{name}"').fetchone()[0] == 0:
                con.execute(f'drop table raw."{name}"')
                dropped.append(name)
        return dropped
    finally:
        if own:
            con.close()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--only", nargs="+", metavar="RESOURCE", help="load only these resources")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    config.WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    source = prop13_source()
    if args.only:
        source = source.with_resources(*args.only)

    dropped = drop_empty_placeholders()
    if dropped:
        print(f"Removed empty placeholder table(s) so dlt can create them: {', '.join(dropped)}")

    pipeline = dlt.pipeline(
        pipeline_name="prop13_ingest",
        destination=dlt.destinations.duckdb(str(config.WAREHOUSE)),
        dataset_name="raw",
        pipelines_dir=str(config.PIPELINES_DIR),
    )
    print(pipeline.run(source))


if __name__ == "__main__":
    main()
