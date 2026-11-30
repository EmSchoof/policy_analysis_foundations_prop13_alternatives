"""A4 housing what-if: extra homes if the allocation changes how many homes cities approve.

Two documented bounds, no middle estimate:
  low   no effect: the LAO found scant evidence that fiscal incentives drive California land-use decisions
        (CalMatters, 2020), so the base forecast is unchanged.
  high  the gap SPUR and California Forward (2020) found across Bay Area cities: cities that keep the
        highest share of property tax permitted `ratio` times the homes of those that keep the lowest.
        It compares cities that already differ, so it is an upper bound, not a prediction.

The base is the status-quo housing forecast (Part 1); extra homes = base x (ratio - 1) in the high case.
"""

from __future__ import annotations

import numpy as np


def high_ratio(rows: list[dict]) -> float:
    """Top-third / bottom-third permits per year (both groups have the same number of cities)."""
    by = {str(r["group"]).split(" ")[0].lower(): r for r in rows}
    top, bottom = by["top"], by["bottom"]
    if top["cities"] != bottom["cities"]:
        raise ValueError("groups must have the same number of cities")
    return top["total_permits_per_year"] / bottom["total_permits_per_year"]


def extra_units(base: np.ndarray, ratio: float) -> dict[str, np.ndarray]:
    """Extra homes per year in each case, same shape as `base` (draws x years)."""
    return {"low": np.zeros_like(base), "high": base * (ratio - 1.0)}
