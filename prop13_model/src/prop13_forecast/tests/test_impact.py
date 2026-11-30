from dataclasses import replace

import numpy as np
import pytest

from prop13_forecast import config
from prop13_forecast.modeling import impact, prices

YEARS = np.arange(1, config.IMPACT_YEARS + 1)
PROP98 = config.PROP98_SCENARIOS
BENCH = config.BENCHMARKS


@pytest.fixture(scope="module")
def A():
    return impact.load_assumptions(config.IMPACT_ASSUMPTIONS)


@pytest.fixture(scope="module")
def sim():
    return dict(allocation_years=config.ALLOCATION_YEARS)


def units(n, level=115_000.0):
    """A flat Part 1 housing forecast for n simulations (net new units per year)."""
    return np.full((n, len(YEARS)), level)


@pytest.fixture(scope="module")
def res(A, sim):
    return impact.simulate(A, YEARS, 2_000, np.random.default_rng(1), **sim, a4_units=units(2_000))


def test_alternatives_match_the_final_memo():
    assert impact.ALTS == ("A2", "A3", "A4")
    assert set(config.APPROVAL_PATHS) == set(impact.ALTERNATIVES)


def test_cohort_sum_life_drops_old_cohorts():
    inflow = np.ones((1, 5))
    np.testing.assert_allclose(impact.cohort_sum(inflow, np.zeros(1), life=2)[0], [1, 2, 2, 2, 2])
    np.testing.assert_allclose(impact.cohort_sum(inflow, np.zeros(1))[0], [1, 2, 3, 4, 5])


def test_inputs_are_valid_and_gated_inputs_exist(A, sim):
    assert all(a.source and a.status in impact.STATUSES for a in A.values())
    assert all(k in A for keys in impact.INPUTS_BY_ALT.values() for k in keys)
    assert "prop98_offset" not in A  # a named scenario, not a range


# ---- The gate -------------------------------------------------------------------


def test_every_model_input_is_sourced_and_the_forecasts_are_reportable(A):
    assert impact.evidence_gaps(A) == []
    assert impact.reportable(A) == impact.SIMULATED == ("A2", "A4")
    assert not {a.status for a in A.values()} & {"assumption"}


def test_an_unsourced_input_blocks_its_alternative(A):
    B = {**A, "a4_new_unit_av": replace(A["a4_new_unit_av"], status="assumption")}
    assert impact.reportable(B) == ("A2",)
    assert [g["input"] for g in impact.evidence_gaps(B)] == ["a4_new_unit_av"]


# ---- Part 2: break-even ------------------------------------------------------------


def test_break_even_uses_sourced_inputs(A):
    rows, blocked = impact.break_even_targets(A, 10)
    by = {r["item"]: r["value"] for r in rows}
    assert not blocked
    assert by["added taxable value per $100M a year of new local property tax"] == pytest.approx(10e9)
    assert by["added taxable value that gives cities $100M a year"] == pytest.approx(100e6 / (0.01 * 0.122))
    assert by["home value completed per year that gives cities $100M a year at full scale"] == pytest.approx(
        10e9
    )
    assert not [k for k in by if "state cost" in k]  # A4 costs the state nothing: no state-cost target
    assert by[
        "measures that must newly pass each year to add $100M a year of local revenue"
    ] == pytest.approx(100e6 / A["a2_revenue_per_measure"].mode)


# ---- Part 3: what-if --------------------------------------------------------------


def test_a3_what_if_uses_the_documented_estimates(A):
    rows, blocked = impact.what_if_scenarios(A, BENCH)
    assert not blocked
    documented = [(2016, 26e6), (2014, 73e6), (2025, 6.5e9), (2025, 11.5e9)]
    assert [(r["dollar_year"], r["documented_value"]) for r in rows] == documented
    assert [r["local_revenue"] for r in rows] == [prices.to_2026(v, y) for y, v in documented]
    assert rows[0]["local_revenue"] > 26e6  # 2016 dollars are worth less than 2026 dollars
    for r in rows:
        assert r["added_taxable_value"] == pytest.approx(r["local_revenue"] / 0.01)
        assert r["city_revenue"] == pytest.approx(0.122 * r["local_revenue"])
        assert r["state_savings_tests_2_3"] == pytest.approx(0.535 * r["local_revenue"])
        # no proportion changes under A3: the new tax is split in today's BOE shares and adds up
        parts = ("school_revenue", "county_revenue", "city_revenue", "other_revenue")
        assert sum(r[k] for k in parts) == pytest.approx(r["local_revenue"])
        assert [r[k] / r["local_revenue"] for k in parts] == pytest.approx([0.535, 0.141, 0.122, 0.202])


def test_allocation_shares_follow_completions():
    top, share = impact.allocation_shares({"A": 600, "B": 300, "C": 100}, top=2)
    assert [r["jurisdiction"] for r in top] == ["A", "B"]
    assert share == pytest.approx(0.9)
    assert impact.allocation_shares({}) == ([], pytest.approx(float("nan"), nan_ok=True))


# ---- Part 4: simulation ------------------------------------------------------------


def test_revenue_nonnegative_and_shapes(res):
    for key, x in res.series.items():
        assert x.shape == (2_000, len(YEARS)), key
        if key.endswith("revenue"):
            assert (x >= 0).all(), key


def test_a4_is_funded_by_counties_and_districts_in_proportion_to_their_shares(A, sim):
    r = impact.simulate(A, YEARS, 200, np.random.default_rng(0), **sim, a4_units=units(200)).series
    assert (r["A2_state_cost"] == 0).all() and (r["A4_state_cost"] == 0).all()
    # what cities gain from the allocation, counties and special districts give up
    np.testing.assert_allclose(r["A4_counties_forgo"] + r["A4_other_districts_forgo"], r["A4_local_revenue"])
    # in proportion to their shares of the 1% (BOE: counties 14.1%, other 20.2%); schools are untouched
    np.testing.assert_allclose(
        r["A4_counties_forgo"] / r["A4_other_districts_forgo"], A["county_share"].mode / A["other_share"].mode
    )
    assert not any(k.startswith("A3") for k in r)  # A3 is a what-if, never simulated


def test_a4_is_new_revenue_above_base_and_everyone_still_gains(A, sim):
    fixed = {k: a.fixed() for k, a in A.items()}  # inputs at their likely values, so the totals are exact
    r = impact.simulate(fixed, YEARS, 5, np.random.default_rng(0), **sim, a4_units=units(5)).series
    levy = r["A4_new_home_property_tax"]
    parts = ("A4_cities_new_tax", "A4_counties_new_tax", "A4_districts_new_tax", "A4_schools_new_tax")
    np.testing.assert_allclose(sum(r[k] for k in parts), levy)  # the new homes' tax is all accounted for
    for k in parts:  # nobody loses: each ends up with more than before the homes were built
        assert (r[k] > 0).all(), k
    # cities get their usual 12.2% of the new tax plus the allocation
    np.testing.assert_allclose(r["A4_cities_new_tax"], 0.122 * levy + r["A4_local_revenue"])
    # year 10 of a flat 115,000 homes a year: 10 cohorts x 115,000 x the home value, taxed at 1%
    expected = 10 * 115_000 * fixed["a4_new_unit_av"].mode * 0.01
    assert levy[0, -1] == pytest.approx(expected)


def test_a2_accumulates_from_year_one(A, sim):
    fixed = {k: a.fixed() for k, a in A.items()}
    r = impact.simulate(fixed, YEARS, 1, np.random.default_rng(0), **sim, a4_units=units(1))
    per_year = A["a2_measures_per_year"].mode * A["a2_revenue_per_measure"].mode
    expected = per_year * YEARS
    np.testing.assert_allclose(r.series["A2_local_revenue"][0], expected)


def test_a4_hand_calc(A, sim):
    fixed = {k: a.fixed() for k, a in A.items()}
    r = impact.simulate(fixed, YEARS, 1, np.random.default_rng(0), **sim, a4_units=units(1))
    per_year = (
        115_000.0 * A["a4_new_unit_av"].mode * A["a4_extra_share"].mode
    )  # units from the (flat) forecast
    # zero real growth at the mode: year t holds t+1 cohorts (all within the 10-year life)
    np.testing.assert_allclose(r.series["A4_local_revenue"][0], per_year * np.arange(1, len(YEARS) + 1))


def test_summary_and_tornado_run(A, res, sim):
    rows = impact.summarize(res)
    assert all(r["p10"] <= r["p50"] <= r["p90"] for r in rows)
    assert {r["series"][:2] for r in impact.summarize(res, ("A4",))} == {"A4"}
    tor = impact.tornado(A, YEARS, "A2_local_revenue", **sim, a4_units=units(1))
    assert tor and abs(tor[0][2] - tor[0][1]) >= abs(tor[-1][2] - tor[-1][1])


def test_self_funding_matches_the_simulated_state_cost(A, sim):
    rows = {(r["alternative"][:2], r["prop98_case"]): r["self_funded"] for r in impact.self_funding(PROP98)}
    s = impact.simulate(A, YEARS, 200, np.random.default_rng(0), **sim, a4_units=units(200)).series
    for alt in impact.SIMULATED:  # the simulated alternatives never touch the state's budget
        assert bool((s[f"{alt}_state_cost"] <= 1e-9).all())
        assert all(rows[(alt, case)] for case in PROP98)
    assert all(rows.values())  # no alternative raises state General Fund spending, in either Prop 98 case


def test_cities_only_drops_unincorporated_county_rows():
    raw = {
        "LOS ANGELES": 18_701.0,
        "LOS ANGELES COUNTY": 2_234.0,
        "SANTA CLARA": 2_685.0,
        "SANTA CLARA COUNTY": 1.0,
    }
    assert impact.cities_only(raw) == {"LOS ANGELES": 18_701.0, "SANTA CLARA": 2_685.0}
    top, share = impact.allocation_shares(impact.cities_only(raw), top=1)
    assert top[0]["jurisdiction"] == "LOS ANGELES" and share == pytest.approx(18_701 / (18_701 + 2_685))
