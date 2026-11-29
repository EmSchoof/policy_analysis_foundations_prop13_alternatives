"""Write rows (a list of dicts) to CSV or JSON. Shared by every converter (pdf_tables, api_tables)."""

from __future__ import annotations

import csv
import json
from pathlib import Path


def write_csv(rows: list[dict], path: Path) -> None:
    """Columns are the union of every row's keys, in first-seen order; missing values are blank."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def write_json(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=1, default=str) + "\n")


def write_rows(rows: list[dict], path: Path) -> None:
    """CSV or JSON, chosen by the file extension."""
    if path.suffix == ".json":
        write_json(rows, path)
    elif path.suffix == ".csv":
        write_csv(rows, path)
    else:
        raise ValueError(f"{path.name}: use .csv or .json")
