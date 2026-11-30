"""Exploratory: who bears what if A4's allocation is split differently between the state, counties and
special districts. Pure functions; `analysis/06_cost_splits.py` reads the inputs and writes the files.

This describes burdens against documented yardsticks. It does not score political feasibility: how much
opposition a given burden draws is not something the data can measure.

Yardsticks (each payer's own base):
  state             the LAO projected deficit (a share of it)
  counties          their statewide general county property tax revenue (BOE)
  special districts the same, for "other" local agencies (BOE)
Counties and districts are also shown against what they would receive of the new homes' own property tax.
"""

from __future__ import annotations

from dataclasses import dataclass

PAYERS = ("state", "counties", "other")


@dataclass(frozen=True)
class Bases:
    deficit: float  # state yardstick, $/yr
    county_revenue: float  # counties' statewide property tax revenue, $/yr
    other_revenue: float  # special districts' and others' statewide property tax revenue, $/yr
    county_share: float  # counties' share of the 1% levy
    other_share: float  # other agencies' share of the 1% levy
    levy_multiple: float  # new homes' levy / allocation = property tax rate / extra share (10 for 1% / 0.1%)


def split_burdens(allocation: float, split: tuple[float, float, float], b: Bases) -> dict:
    """Dollars each payer bears and its share of its own yardstick, for one split"""
    if min(split) < 0 or abs(sum(split) - 1.0) > 1e-9:
        raise ValueError(f"a split needs three non-negative shares that sum to 1, got {split}")
    state, counties, other = (s * allocation for s in split)
    levy = allocation * b.levy_multiple  # property tax on the new homes in the allocation window
    pct = {
        "state_pct_of_deficit": 100 * state / b.deficit,
        "counties_pct_of_revenue": 100 * counties / b.county_revenue,
        "other_pct_of_revenue": 100 * other / b.other_revenue,
    }
    spread = max(pct.values()) - min(pct.values())
    return {
        "state_share": split[0],
        "counties_share": split[1],
        "other_share": split[2],
        "state_usd": state,
        "counties_usd": counties,
        "other_usd": other,
        **pct,
        "counties_pct_of_new_home_tax": 100 * counties / (b.county_share * levy),
        "other_pct_of_new_home_tax": 100 * other / (b.other_share * levy),
        "spread_pts": spread,  # 0 = every payer bears the same % of its base
        "heaviest_burden": "none (equal)" if spread < 1e-9 else max(pct, key=pct.get).split("_")[0],
    }


def equal_burden(b: Bases) -> tuple[float, float, float]:
    """The split in which every payer bears the same share of its own yardstick: proportional to the bases."""
    total = b.deficit + b.county_revenue + b.other_revenue
    return (b.deficit / total, b.county_revenue / total, b.other_revenue / total)


def local_proportional(b: Bases, state_share: float = 0.0) -> tuple[float, float, float]:
    """A given state share; counties and districts split the rest in proportion to their shares of the 1%."""
    rest = 1.0 - state_share
    non_city = b.county_share + b.other_share
    return (state_share, rest * b.county_share / non_city, rest * b.other_share / non_city)


def named_splits(b: Bases) -> dict[str, tuple[float, float, float]]:
    return {
        "All local, in proportion to shares (the repo's A4)": local_proportional(b),
        "State pays all": (1.0, 0.0, 0.0),
        "Equal thirds": (1 / 3, 1 / 3, 1 / 3),
        "Equal burden against each payer's own base": equal_burden(b),
    }


def grid(allocation: float, b: Bases, step: float = 0.1) -> list[dict]:
    """Every split on a grid of `step` (shares in whole steps that sum to 1)."""
    n = round(1 / step)
    rows = []
    for i in range(n + 1):
        for j in range(n + 1 - i):
            rows.append({"split": "grid", **split_burdens(allocation, (i / n, j / n, (n - i - j) / n), b)})
    return rows


def sweep_state_share(allocation: float, b: Bases, points: int = 101) -> list[dict]:
    """State share from 0 to 100%, counties and districts splitting the rest in proportion to their shares."""
    return [
        {"split": "sweep", **split_burdens(allocation, local_proportional(b, i / (points - 1)), b)}
        for i in range(points)
    ]
