"""Alternatives model: what each alternative ADDS on top of the status quo (A1), in three layers.

  Part 2  Break-even targets   arithmetic from official rates, the design and the memo's benchmarks
  Part 3  What-if scenarios    ONE unknown per alternative at chosen levels, everything else sourced
  Part 4  Impact simulation    the full cause-and-effect chain below, Monte Carlo over input ranges;
                               reported only once every input behind an alternative has a source

Status quo (A1) is the baseline: every outcome is an increment over it, so A1 is zero by
construction (Part 1, the status-quo forecast, lives in analysis/02-03). Each arrow below is a row in
data/impact_assumptions.csv. Criteria: effectiveness = new local revenue (and its source, for
stability); cost = change in state General Fund spending (positive = cost to the state).

  A2 55% threshold for local     special-tax measures a year x share winning 55% to two-thirds
     special taxes               x revenue per measure -> new local revenue; each year's measures
                                 keep collecting, so revenue accumulates. No state cost.
  A3 Proportional reassessment   entity-held value not yet reassessed x untaxed turnover
                                 -> newly reassessed value x market-to-assessed gap x 1%
                                 -> new local property tax (accumulates); cities get `city_share`.
                                 State savings = new tax x school share x Prop 98 offset.
  A4 Housing growth allocation   net new homes x assessed value x 0.1%, for 10 years per cohort
                                 -> city revenue, shifted from ERAF; state cost = that shift x
                                 Prop 98 offset (the General Fund backfills schools under Tests 2/3).

The Prop 98 offset is a named scenario (config.PROP98_SCENARIOS), not a range. Outputs are in real
(FY 2026-27) dollars. Not modeled (stated, not hidden): deals restructured to avoid A3; measures
that would not be placed on the ballot at all under today's threshold (A2 counts only measures that
reached the ballot); homes built because of A4 beyond those assumed completed.
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

ALTERNATIVES = {
    "A1": "Status quo",
    "A2": "55% threshold for local special taxes",
    "A3": "Proportional reassessment",
    "A4": "Housing growth allocation",
}
ALTS = ("A2", "A3", "A4")

# official: a statute or government figure · published: agency or peer-reviewed analysis ·
# design: a choice in the proposal · assumption: a team placeholder to be replaced with data
STATUSES = ("official", "published", "design", "assumption")
KNOWN = ("official", "published", "design")  # statuses with a source behind them


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Assumption:
    key: str
    label: str
    alternative: str
    description: str
    low: float
    mode: float
    high: float
    unit: str
    status: str
    source: str

    @property
    def sourced(self) -> bool:
        return self.status in KNOWN

    def draw(self, n: int, rng: np.random.Generator) -> np.ndarray:
        if self.low == self.high:
            return np.full(n, self.mode)
        return rng.triangular(self.low, self.mode, self.high, n)

    def fixed(self, value: float | None = None) -> Assumption:
        """Collapse to a single value (mode by default), for deterministic runs."""
        v = self.mode if value is None else value
        return replace(self, low=v, mode=v, high=v)


def _rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_assumptions(path: Path) -> dict[str, Assumption]:
    out = {}
    for r in _rows(path):
        a = Assumption(
            r["key"],
            r["label"],
            r["alternative"],
            r["description"],
            float(r["low"]),
            float(r["mode"]),
            float(r["high"]),
            r["unit"],
            r["status"],
            r["source"],
        )
        if not a.low <= a.mode <= a.high:
            raise ValueError(f"{a.key}: need low <= mode <= high")
        if a.status not in STATUSES:
            raise ValueError(f"{a.key}: status must be one of {STATUSES}")
        if not a.source.strip():
            raise ValueError(f"{a.key}: every input needs a source")
        out[a.key] = a
    return out


def load_phases(path: Path) -> dict[str, tuple[int, int, str]]:
    """alternative -> (first FY with any effect, first FY at full scale, source)."""
    return {r["alternative"]: (int(r["start_fy"]), int(r["full_fy"]), r["source"]) for r in _rows(path)}


def override(a: Assumption, low: float, mode: float, high: float, status: str, source: str) -> Assumption:
    """Replace a placeholder with a data-derived value (data takes precedence)."""
    return replace(a, low=low, mode=mode, high=high, status=status, source=source)


# ---------------------------------------------------------------------------
# What is known: the gate
# ---------------------------------------------------------------------------
# Inputs each alternative's simulated result depends on. A result is reported only when every one
# of these has a source (see `evidence_gaps`); otherwise it would be a guess.
INPUTS_BY_ALT = {
    "A2": ("a2_measures_per_year", "a2_newly_passing_share", "a2_revenue_per_measure"),
    "A3": ("prop_tax_rate", "school_share", "city_share", "value_growth", "a3_entity_av",
           "a3_untaxed_transfer_rate", "a3_value_gap"),
    "A4": ("value_growth", "a4_net_new_units", "a4_new_unit_av", "a4_extra_share"),
}  # fmt: skip


def label(alt: str) -> str:
    return f"{alt} {ALTERNATIVES[alt]}"


def unsourced(A: dict[str, Assumption], keys) -> list[str]:
    return [k for k in keys if not A[k].sourced]


def evidence_gaps(A: dict[str, Assumption], alts: tuple[str, ...] = ALTS) -> list[dict]:
    """Every unsourced input standing between an alternative and a reportable estimate."""
    return [
        {
            "alternative": label(alt),
            "input": k,
            "label": A[k].label,
            "status": A[k].status,
            "where_to_source": A[k].source,
        }
        for alt in alts
        for k in unsourced(A, INPUTS_BY_ALT[alt])
    ]


def reportable(A: dict[str, Assumption], alts: tuple[str, ...] = ALTS) -> tuple[str, ...]:
    """Alternatives whose impact simulation may be reported (no unsourced input)."""
    return tuple(alt for alt in alts if not unsourced(A, INPUTS_BY_ALT[alt]))


class _Collector:
    """Rows built only from sourced inputs; anything else goes to `blocked` with what it waits on."""

    def __init__(self, A: dict[str, Assumption]):
        self.A, self.rows, self.blocked = A, [], []

    def add(self, alt: str, what: str, inputs: tuple[str, ...], fn: Callable[[], dict]) -> None:
        missing = unsourced(self.A, inputs)
        head = {"alternative": label(alt), "item": what}
        if missing:
            self.blocked.append({**head, "waiting_on": ", ".join(missing)})
        else:
            self.rows.append({**head, **fn(), "inputs": ", ".join(inputs)})


def _per(value: float, offset: float) -> float:
    return float("inf") if offset == 0 else value / offset


# ---------------------------------------------------------------------------
# Part 2: break-even targets (sourced inputs only)
# ---------------------------------------------------------------------------
def break_even_targets(
    A: dict[str, Assumption],
    benchmarks: dict,
    prop98: dict[str, float],
    allocation_years: int,
    horizon: int = 10,
) -> tuple[list[dict], list[dict]]:
    """What each alternative must achieve, from official rates, the design and the memo's benchmarks.

    Returns (rows, blocked). Steady state, real dollars. Each row: value, unit, compared_with.
    """
    c = _Collector(A)
    m = lambda k: A[k].mode  # noqa: E731
    sb259 = benchmarks["sb259_boe_revenue_estimate"][1]
    p15 = (benchmarks["prop15_local_revenue_low"][1], benchmarks["prop15_local_revenue_high"][1])
    deficit = benchmarks["state_deficit_per_year"][1]

    c.add(
        "A2",
        "measures that must newly pass each year to add $100M a year of local revenue",
        ("a2_revenue_per_measure",),
        lambda: {"value": 100e6 / m("a2_revenue_per_measure"), "unit": "measures/yr", "compared_with": ""},
    )
    c.add(
        "A3",
        "added taxable value per $100M a year of new local property tax",
        ("prop_tax_rate",),
        lambda: {"value": 100e6 / m("prop_tax_rate"), "unit": "USD", "compared_with": ""},
    )
    pool = ("a3_entity_av", "a3_value_gap", "prop_tax_rate")
    ceiling = lambda: m("a3_entity_av") * m("a3_value_gap") * m("prop_tax_rate")  # noqa: E731
    c.add(
        "A3",
        "check: year-1 revenue at the BOE's SB 259 (2016, failed) assumption (1% of entity property a year)",
        pool,
        lambda: {
            "value": 0.01 * ceiling(),
            "unit": "USD/yr",
            "compared_with": f"SB 259 (2016, failed) BOE estimate, ${sb259 / 1e6:,.0f}M a year",
        },
    )
    c.add(
        "A3",
        "ceiling: revenue if every entity-held property were reassessed",
        pool,
        lambda: {
            "value": ceiling(),
            "unit": "USD/yr",
            "compared_with": f"Prop 15 (full commercial), ${p15[0] / 1e9:,.1f}B-${p15[1] / 1e9:,.1f}B",
        },
    )
    c.add(
        "A3",
        f"share of entity property that must change hands each year to add $100M a year by year {horizon}",
        pool,
        lambda: {
            "value": 1 - (1 - min(100e6 / ceiling(), 1.0)) ** (1 / horizon),
            "unit": "share/yr",
            "compared_with": "BOE assumed 1% a year for SB 259 (2016, failed) (90% rule)",
        },
    )
    c.add(
        "A3",
        "added taxable value that gives cities $100M a year",
        ("prop_tax_rate", "city_share"),
        lambda: {"value": 100e6 / (m("prop_tax_rate") * m("city_share")), "unit": "USD", "compared_with": ""},
    )
    full = lambda: m("a4_extra_share") * allocation_years  # noqa: E731
    c.add(
        "A4",
        "home value completed per year that gives cities $100M a year at full scale",
        ("a4_extra_share",),
        lambda: {
            "value": 100e6 / full(),
            "unit": "USD/yr",
            "compared_with": f"{allocation_years}-year allocation",
        },
    )
    for name, offset in prop98.items():
        c.add(
            "A4",
            f"home value completed per year whose state cost reaches 1% of the deficit ({name})",
            ("a4_extra_share",),
            lambda o=offset, name=name: {
                "value": _per(0.01 * deficit / full(), o),
                "unit": "USD/yr",
                "compared_with": f"LAO deficit ${deficit / 1e9:,.0f}B a year; Prop 98 {name}",
            },
        )
    return c.rows, c.blocked


# ---------------------------------------------------------------------------
# Part 3: what-if scenarios (one unknown per alternative)
# ---------------------------------------------------------------------------
def what_if_scenarios(
    A: dict[str, Assumption],
    levels: dict[str, tuple[float, ...]],
    names: tuple[str, ...],
    benchmarks: dict,
    prop98: dict[str, float],
    allocation_years: int,
    horizon: int,
) -> tuple[list[dict], list[dict]]:
    """Scenarios, not predictions: each row varies ONE unknown at stated levels; everything else is
    official data, the design or a benchmark. Rows needing an unsourced input go to `blocked`.

    A2: if newly passing measures raise $L a year -> local revenue in year 1 and after `horizon` years
        (each year's measures keep collecting). No state cost.
    A3: if r of entity-held property changes hands each year -> local property tax in year 1 and after
        `horizon` years (the unreassessed pool shrinks), and state savings under Tests 2/3.
    A4: if $V of homes is completed each year -> city revenue and state cost at full scale, per
        Prop 98 test, and that cost as a share of the LAO deficit.
    """
    c = _Collector(A)
    deficit = benchmarks["state_deficit_per_year"][1]
    for name, lv in zip(names, levels["A2"], strict=True):
        c.add(
            "A2",
            f"{name}: ${lv / 1e6:,.0f}M a year of newly passing measures",
            (),
            lambda lv=lv, name=name: {
                "scenario": name,
                "level": lv,
                "local_revenue_year1": lv,
                "local_revenue_final_year": lv * horizon,
                "state_cost": 0.0,
            },
        )
    ceiling = A["a3_entity_av"].mode * A["a3_value_gap"].mode * A["prop_tax_rate"].mode
    for name, lv in zip(names, levels["A3"], strict=True):
        c.add(
            "A3",
            f"{name}: {lv:.1%} of entity-held property changes hands each year",
            ("a3_entity_av", "a3_value_gap", "prop_tax_rate", "school_share"),
            lambda lv=lv, name=name: (
                lambda final: {
                    "scenario": name,
                    "level": lv,
                    "local_revenue_year1": lv * ceiling,
                    "local_revenue_final_year": final,
                    "state_savings_final_year_tests_2_3": final * A["school_share"].mode,
                }
            )(ceiling * (1 - (1 - lv) ** horizon)),
        )
    for name, lv in zip(names, levels["A4"], strict=True):
        for test, off in prop98.items():
            c.add(
                "A4",
                f"{name}: ${lv / 1e9:,.0f}B of homes a year, Prop 98 {test}",
                ("a4_extra_share",),
                lambda lv=lv, off=off, name=name: (
                    lambda city: {
                        "scenario": name,
                        "level": lv,
                        "city_revenue_full_scale": city,
                        "state_cost_full_scale": city * off,
                        "share_of_state_deficit": city * off / deficit,
                    }
                )(lv * A["a4_extra_share"].mode * allocation_years),
            )
    return c.rows, c.blocked


def allocation_shares(units_by_city: dict[str, float], top: int = 10) -> tuple[list[dict], float]:
    """Government equity for A4: each city's share of the allocation equals its share of completed
    homes (the 0.1% is the same everywhere). Returns (top cities, share going to the top `top`)."""
    total = sum(units_by_city.values())
    if total <= 0:
        return [], float("nan")
    ranked = sorted(units_by_city.items(), key=lambda kv: -kv[1])
    rows = [{"jurisdiction": j, "completed_units": u, "share_of_allocation": u / total} for j, u in ranked]
    return rows[:top], sum(r["share_of_allocation"] for r in rows[:top])


# ---------------------------------------------------------------------------
# Self-funding (definition approved 2026-11-28)
# ---------------------------------------------------------------------------
# Self-funded = the alternative does not raise state General Fund spending (state cost <= 0), checked
# under each Prop 98 case. The answer follows from the sign of each alternative's state-cost equation
# in `simulate`, so it needs no input values, only that revenues and shares are positive:
#   A2  state cost = 0                                   -> self-funded in every case
#   A3  state cost = -(new property tax x school share x offset) <= 0  -> self-funded in every case
#   A4  state cost = allocation x offset                 -> self-funded only when the offset is 0 (Test 1)
STATE_COST_SIGN = {"A2": "zero", "A3": "savings", "A4": "cost_when_offset"}


def self_funding(prop98: dict[str, float]) -> list[dict]:
    """One row per alternative and Prop 98 case: is the state's General Fund cost zero or less?"""
    rows = []
    for alt in ALTS:
        for case, offset in prop98.items():
            sign = STATE_COST_SIGN[alt]
            funded = sign in ("zero", "savings") or offset == 0
            if sign == "savings" and offset:
                effect = "state saves"
            elif sign == "cost_when_offset" and offset:
                effect = "state pays the allocation"
            else:
                effect = "no state cost"
            rows.append({"alternative": label(alt), "prop98_case": case, "self_funded": funded,
                         "state_general_fund_effect": effect})  # fmt: skip
    return rows


# ---------------------------------------------------------------------------
# Part 4: impact simulation
# ---------------------------------------------------------------------------
def ramp(years: np.ndarray, start: int, full: int) -> np.ndarray:
    """Program scale by year: 0 before start, rising linearly to 1 at `full`."""
    y = np.asarray(years, float)
    if full <= start:
        return (y >= start).astype(float)
    return np.clip((y - start + 1) / (full - start + 1), 0.0, 1.0)


def cohort_sum(inflow: np.ndarray, growth: np.ndarray, life: int | None = None) -> np.ndarray:
    """Sum of past cohorts, each growing at `growth` per year and lasting `life` years.

    inflow: (n, T) amount added each year; growth: (n,) real growth rate per year.
    """
    n, t_len = inflow.shape
    out = np.zeros_like(inflow)
    for t in range(t_len):
        first = 0 if life is None else max(0, t - life + 1)
        ages = t - np.arange(first, t + 1)
        out[:, t] = (inflow[:, first : t + 1] * (1 + growth[:, None]) ** ages).sum(axis=1)
    return out


@dataclass
class Result:
    years: np.ndarray
    series: dict[str, np.ndarray] = field(default_factory=dict)  # each (n, T)


def simulate(
    A: dict[str, Assumption],
    years: np.ndarray,
    n: int,
    rng: np.random.Generator,
    phases: dict[str, tuple[int, int, str]],
    prop98_offset: float,
    allocation_years: int,
) -> Result:
    """One Prop 98 scenario (`prop98_offset`): run once per entry in config.PROP98_SCENARIOS."""
    d = {k: a.draw(n, rng) for k, a in A.items()}
    t = np.arange(len(years))
    res = Result(years=years)
    on = {alt: ramp(years, *phases[alt][:2]) for alt in ALTS}
    zero = np.zeros(n)

    # A2: each year's newly passing measures keep collecting for the rest of the window.
    new_measures = d["a2_measures_per_year"] * d["a2_newly_passing_share"] * d["a2_revenue_per_measure"]
    a2 = cohort_sum(new_measures[:, None] * on["A2"], zero)
    res.series["A2_local_revenue"] = a2
    res.series["A2_state_cost"] = np.zeros_like(a2)

    # A3: the pool of entity value not yet reassessed shrinks as it turns over.
    rate = d["a3_untaxed_transfer_rate"][:, None]
    added_value = d["a3_entity_av"][:, None] * rate * (1 - rate) ** t * on["A3"] * d["a3_value_gap"][:, None]
    a3 = cohort_sum(added_value, d["value_growth"]) * d["prop_tax_rate"][:, None]
    res.series["A3_local_revenue"] = a3
    res.series["A3_city_revenue"] = a3 * d["city_share"][:, None]
    res.series["A3_state_cost"] = -a3 * (d["school_share"] * prop98_offset)[:, None]  # savings

    # A4: each year's homes earn the extra share for `allocation_years` years, shifted from ERAF.
    new_value = (d["a4_net_new_units"] * d["a4_new_unit_av"])[:, None] * on["A4"]
    a4 = cohort_sum(new_value, d["value_growth"], allocation_years) * d["a4_extra_share"][:, None]
    res.series["A4_local_revenue"] = a4
    res.series["A4_state_cost"] = a4 * prop98_offset
    return res


# (alternative, series, how to summarize, label). "sum" = window total; "last" = final-year value.
HEADLINES = [
    ("A2", "A2_local_revenue", "last", "A2 new local revenue, final year ($/yr)"),
    ("A3", "A3_local_revenue", "last", "A3 new local property tax, final year ($/yr)"),
    ("A3", "A3_city_revenue", "last", "A3 new city property tax, final year ($/yr)"),
    ("A3", "A3_state_cost", "last", "A3 change in state cost, final year ($/yr; negative = savings)"),
    ("A4", "A4_local_revenue", "last", "A4 city revenue, final year ($/yr)"),
    ("A4", "A4_state_cost", "last", "A4 state cost, final year ($/yr)"),
]


def summarize(res: Result, alts: tuple[str, ...] = ALTS, q=(0.10, 0.50, 0.90)) -> list[dict]:
    out = []
    for alt, key, how, text in HEADLINES:
        if alt not in alts:
            continue
        x = res.series[key]
        v = x.sum(axis=1) if how == "sum" else x[:, -1]
        p = np.quantile(v, q)
        out.append({"metric": text, "series": key, "summary": how, "p10": p[0], "p50": p[1], "p90": p[2]})
    return out


def tornado(A: dict[str, Assumption], years: np.ndarray, series: str, **sim) -> list[tuple]:
    """One-at-a-time sensitivity of a series' window total (all inputs at mode, swing one).

    Returns (key, value_at_low, value_at_high, value_at_mode), largest swing first.
    """
    rng = np.random.default_rng(0)
    fixed = {k: a.fixed() for k, a in A.items()}

    def run(assump):
        return float(simulate(assump, years, 1, rng, **sim).series[series].sum())

    base = run(fixed)
    out = []
    for k, a in A.items():
        if a.low == a.high:
            continue
        lo, hi = run({**fixed, k: a.fixed(a.low)}), run({**fixed, k: a.fixed(a.high)})
        if lo != hi:
            out.append((k, lo, hi, base))
    return sorted(out, key=lambda r: -abs(r[2] - r[1]))
