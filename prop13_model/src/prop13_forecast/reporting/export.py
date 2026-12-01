"""Shared export helpers for the final deliverables (03 scenarios, 04 impact).
Charts go to config.CHARTS_DIR, tables to config.TABLES_DIR."""

from __future__ import annotations

from pathlib import Path

from prop13_forecast import config
from prop13_forecast.ingest import table_io


def chart_key(alt: str, name: str) -> str:
    """Page key that files a chart in the folder of the alternative it is for ("A1".."A4", or "all")."""
    return f"{config.CHART_FOLDERS[alt]}/{name}"


def export_figures(pages: list[tuple[str, object]], out_dir: Path, *, suffix: str = "") -> None:
    """Each figure -> <key><suffix>.png (200 dpi); a key like "a4_housing_allocation/name" makes the folder.
    PNG only: no SVG or PDF copies are written."""
    for key, fig in pages:
        path = out_dir / f"{key}{suffix}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=200)
    print(f"Exported {len(pages)} chart(s) to {out_dir.relative_to(config.ROOT)}/")


def write_csv(rows: list[dict], path: Path) -> None:
    """Write dict rows (the charts' table view). Skips silently-empty files: warns instead."""
    if not rows:
        print(f"  ! nothing to write for {path.name}")
        return
    table_io.write_csv(rows, path)
    print(f"  -> {path.relative_to(config.ROOT)} ({len(rows)} rows)")
