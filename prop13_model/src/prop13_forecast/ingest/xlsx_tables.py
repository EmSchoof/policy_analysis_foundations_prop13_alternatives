"""Reusable Excel -> rows: read a sheet of an .xlsx file as plain tuples, without loading the whole workbook.
Companion to `pdf_tables`, `api_tables` and `csv_tables`; each source then needs only a small spec module.

    from prop13_forecast.ingest import xlsx_tables as xt

    for row in xt.sheet_rows(path, "Sheet1"):      # tuples of cell values
        ...
    xt.sheet_names(path)
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import openpyxl


def sheet_names(path: Path) -> list[str]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        return list(wb.sheetnames)
    finally:
        wb.close()


def sheet_rows(path: Path, sheet: str) -> Iterator[tuple]:
    """Every row of one sheet as a tuple of values (formulas give their saved result)."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        yield from wb[sheet].iter_rows(values_only=True)
    finally:
        wb.close()
