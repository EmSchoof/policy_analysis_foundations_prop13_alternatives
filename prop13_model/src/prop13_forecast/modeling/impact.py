"""Alternatives model: what each alternative ADDS on top of the status quo (A1).

Two methods, chosen by what the public data allows:
  FORECAST  (A2, A4)  the data is public, so the model projects it: observed history gives each
                      input's low / likely / high, and the chain below is simulated (Part 4).
  WHAT-IF   (A3)      the data is not public (company-owned property value, how often partial
                      transfers occur), so A3 is never forecast: it is shown at the documented
                      revenue estimates of similar policies (Part 3).

  Part 2  Break-even targets   arithmetic from official rates, the design and the memo's benchmarks
  Part 3  What-if (A3)         the documented estimates, converted to added taxable value at the 1% rate
  Part 4  Impact simulation    A2 and A4 only; Monte Carlo over input ranges, reported only when every
                               input behind an alternative has a source

Status quo (A1) is the baseline: every outcome is an increment over it, so A1 is zero by
construction (Part 1, the status-quo forecast, lives in analysis/02-03). Each arrow below is a row in
data/impact_assumptions.csv. Criteria: effectiveness = new local revenue (and its source, for
stability); cost = change in state General Fund spending (positive = cost to the state).

  A2 55% threshold for local     city special taxes a year that got 55% to two-thirds yes (with a
     special taxes               city-reported revenue) x that revenue per measure -> new city
                                 revenue; each year's measures keep collecting, so revenue accumulates.
                                 A floor: measures with no reported figure add nothing. No state cost.
  A3 Proportional reassessment   (what-if) documented revenue estimate -> added taxable value at the 1%
                                 rate; cities get `city_share`. State savings = new tax x school share
                                 x Prop 98 offset.
  A4 Housing growth allocation   net new units (the Part 1 housing forecast) x value of a new home x 0.1%,
                                 for 10 years per cohort -> city revenue, paid by the state through the
                                 VLF-swap channel (county auditor-controllers); nothing is taken from schools,
                                 cities, counties or special districts. State cost = the allocation, whatever
                                 the Prop 98 test.

The Prop 98 offset is a named scenario (config.PROP98_SCENARIOS), not a range. Outputs are in dollars as
reported by their sources (A2 amounts are each city's own nominal estimate; A4 values are held at their
value at completion: the 2% cap would raise them at most 2% a year, which is not modeled). Not modeled
(stated, not hidden): deals restructured to avoid A3; measures that would not be placed on the ballot at
all under today's threshold; homes built because of A4 beyond those completed.
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

from prop13_forecast.modeling import prices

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


# ---------------------------------------------------------------------------
# What is known: the gate
# ---------------------------------------------------------------------------
# Inputs each alternative's simulated result depends on. A result is reported only when every one
# of these has a source (see `evidence_gaps`); otherwise it would be a guess.
INPUTS_BY_ALT = {
    "A2": ("a2_measures_per_year", "a2_revenue_per_measure"),
    "A3": ("prop_tax_rate", "school_share", "city_share"),  # what-if only; never simulated
    "A4": ("a4_new_unit_av", "a4_extra_share"),  # units per year come from the Part 1 housing forecast
}
SIMULATED = ("A2", "A4")  # forecast alternatives; A3 is a what-if because its data is not public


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


def reportable(A: dict[str, Assumption], alts: tuple[str, ...] = SIMULATED) -> tuple[str, ...]:
    """Forecast alternatives whose impact simulation may be reported (no unsourced input)."""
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


# ---------------------------------------------------------------------------
# Part 2: break-even targets (sourced inputs only)
# ---------------------------------------------------------------------------
def break_even_targets(
    A: dict[str, Assumption],
    benchmarks: dict,
    allocation_years: int,
) -> tuple[list[dict], list[dict]]:
    """What each alternative must achieve, from official rates, the design and the memo's benchmarks.

    Returns (rows, blocked). Steady state, real dollars. Each row: value, unit, compared_with.
    """
    c = _Collector(A)
    m = lambda k: A[k].mode  # noqa: E731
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
    c.add(
        "A4",
        "home value completed per year whose state cost reaches 1% of the deficit",
        ("a4_extra_share",),
        lambda: {
            "value": 0.01 * deficit / full(),
            "unit": "USD/yr",
            "compared_with": f"LAO deficit ${deficit / 1e9:,.0f}B a year; paid in every Prop 98 case",
        },
    )
    return c.rows, c.blocked


# ---------------------------------------------------------------------------
# Part 3: what-if (A3 only)
# ---------------------------------------------------------------------------
# A3's data is not public, so it is never forecast. Its levels are revenue estimates documented for
# similar policies (config.BENCHMARKS keys below); each is converted to added taxable value at the 1% rate.
A3_WHAT_IF_LEVELS = {
    "sb259_boe_revenue_estimate": "BOE, SB 259 (2016, failed)",
    "ab2372_boe_revenue_estimate": "BOE, AB 2372 (2014)",
    "prop15_local_revenue_low": "LAO, Prop 15 (2020), low",
    "prop15_local_revenue_high": "LAO, Prop 15 (2020), high",
}


def what_if_scenarios(A: dict[str, Assumption], benchmarks: dict) -> tuple[list[dict], list[dict]]:
    """A3 at each documented revenue estimate. Scenarios, not predictions.

    local revenue = the documented estimate in 2026 dollars (CPI-U, from the estimate's year = the
    benchmark's `period`); added taxable value = estimate / 1% rate;
    city revenue = estimate x city share; state savings under Prop 98 Tests 2/3 = estimate x school share.
    Returns (rows, blocked).
    """
    c = _Collector(A)
    for key, name in A3_WHAT_IF_LEVELS.items():
        year, documented = benchmarks[key][0], benchmarks[key][1]
        rev = prices.to_2026(documented, year)
        c.add(
            "A3",
            f"{name}: ${rev / 1e6:,.0f}M a year (2026 dollars)",
            INPUTS_BY_ALT["A3"],
            lambda rev=rev, name=name, documented=documented, year=year: {
                "scenario": name,
                "documented_value": documented,
                "dollar_year": year,
                "local_revenue": rev,
                "added_taxable_value": rev / A["prop_tax_rate"].mode,
                "city_revenue": rev * A["city_share"].mode,
                "state_savings_tests_2_3": rev * A["school_share"].mode,
            },
        )
    return c.rows, c.blocked


def cities_only(units_by_jurisdiction: dict[str, float]) -> dict[str, float]:
    """Drop HCD's unincorporated-county rows ("LOS ANGELES COUNTY"): A4's allocation goes to cities."""
    return {j: u for j, u in units_by_jurisdiction.items() if not j.strip().upper().endswith(" COUNTY")}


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
#   A4  state cost = allocation                          -> never self-funded: the state pays the allocation
#                                                           in every case
STATE_COST_SIGN = {"A2": "zero", "A3": "savings", "A4": "cost"}


def self_funding(prop98: dict[str, float]) -> list[dict]:
    """One row per alternative and Prop 98 case: is the state's General Fund cost zero or less?"""
    rows = []
    for alt in ALTS:
        for case, offset in prop98.items():
            sign = STATE_COST_SIGN[alt]
            funded = sign in ("zero", "savings")
            if sign == "savings" and offset:
                effect = "state saves"
            elif sign == "cost":
                effect = "state pays the allocation"
            else:
                effect = "no state cost"
            rows.append({"alternative": label(alt), "prop98_case": case, "self_funded": funded,
                         "state_general_fund_effect": effect})  # fmt: skip
    return rows


# ---------------------------------------------------------------------------
# Part 4: impact simulation
# ---------------------------------------------------------------------------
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
    prop98_offset: float,
    allocation_years: int,
    a4_units: np.ndarray,
) -> Result:
    """One Prop 98 scenario (`prop98_offset`): run once per entry in config.PROP98_SCENARIOS.

    a4_units: (n, len(years)) net new housing units per year, the Part 1 status-quo forecast
    (`modeling/status_quo_units.paths`)."""
    d = {k: a.draw(n, rng) for k, a in A.items()}
    res = Result(years=years)
    zero = np.zeros(n)

    # A2: each year's newly passing measures keep collecting for the rest of the window.
    new_revenue = d["a2_measures_per_year"] * d["a2_revenue_per_measure"]
    a2 = cohort_sum(new_revenue[:, None] * np.ones(len(years)), zero)
    res.series["A2_local_revenue"] = a2
    res.series["A2_state_cost"] = np.zeros_like(a2)

    # A4: each year's homes earn the extra share for `allocation_years` years. The state pays it (nothing is
    # taken from schools or any local agency), whatever the Prop 98 test.
    new_value = a4_units * d["a4_new_unit_av"][:, None]
    a4 = cohort_sum(new_value, zero, allocation_years) * d["a4_extra_share"][:, None]
    res.series["A4_local_revenue"] = a4
    res.series["A4_state_cost"] = a4
    # Context, not an A4 effect: the school property tax on all new homes already lowers the state's cost
    # under Tests 2/3 (offset 1), with or without A4. The proposal says A4 is paid for from these savings.
    school_tax = cohort_sum(new_value, zero) * (d["school_share"] * d["prop_tax_rate"])[:, None]
    res.series["A4_existing_state_savings"] = school_tax * prop98_offset
    return res


# (alternative, series, how to summarize, label). "sum" = window total; "last" = final-year value.
HEADLINES = [
    ("A2", "A2_local_revenue", "last", "A2 new local revenue, final year ($/yr)"),
    ("A4", "A4_local_revenue", "last", "A4 city revenue, final year ($/yr)"),
    ("A4", "A4_state_cost", "last", "A4 state cost, final year ($/yr)"),
    (
        "A4",
        "A4_existing_state_savings",
        "last",
        "State savings already coming from new homes' school tax, final year ($/yr)",
    ),
]


def summarize(res: Result, alts: tuple[str, ...] = SIMULATED, q=(0.10, 0.50, 0.90)) -> list[dict]:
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
