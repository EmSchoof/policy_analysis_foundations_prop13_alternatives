"""Shared simulated worlds: the status quo and every alternative are run on the same draws.

Step 03 simulates the "if nothing changes" paths (cities' property tax, sales tax, net new housing units) and
saves them. Step 04 reads the same paths, so draw i is one world: the status-quo values and the alternative's
effect in that world. The range of what an alternative adds is then the spread of the per-draw difference, not
a difference of two separate ranges.

Paths are (draws, years), year 1 being the first forecast year, in 2026 dollars (units for housing).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

QUANTILES = (0.10, 0.50, 0.90)


def save_paths(path: Path, paths: dict[str, np.ndarray]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **paths)


def load_paths(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def paired_rows(name: str, base: np.ndarray, alt: np.ndarray, years: np.ndarray) -> list[dict]:
    """Per year: the status quo, the status quo with the alternative, and the difference, each as P10/P50/P90.
    `base` and `alt` are (draws, years) from the same worlds."""
    if base.shape != alt.shape:
        raise ValueError("base and alt must come from the same draws")
    qb = np.quantile(base, QUANTILES, axis=0)
    qa = np.quantile(alt, QUANTILES, axis=0)
    qd = np.quantile(alt - base, QUANTILES, axis=0)
    cols = ("p10", "p50", "p90")
    rows = []
    for k, y in enumerate(years):
        row = {"series": name, "year": int(y)}
        for label, q in (("base", qb), ("with", qa), ("diff", qd)):
            row |= {f"{label}_{c}": float(q[i, k]) for i, c in enumerate(cols)}
        rows.append(row)
    return rows
