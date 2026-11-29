from dataclasses import replace

import numpy as np
import pytest

from prop13_forecast import config
from prop13_forecast.modeling import impact

YEARS = np.arange(config.FIRST_FY, config.LAST_FY + 1)
PROP98 = config.PROP98_SCENARIOS
BENCH = config.BENCHMARKS


@pytest.fixture(scope="module")
def A():
    return impact.load_assumptions(config.IMPACT_ASSUMPTIONS)


@pytest.fixture(scope="module")
def sim():
    return dict(phases=impact.load_phases(config.IMPACT_PHASES), allocation_years=config.ALLOCATION_YEARS)


@pytest.fixture(scope="module")
def res(A, sim):
    return impact.simulate(A, YEARS, 2_000, np.random.default_rng(1), prop98_offset=1.0, **sim)


def sourced(A):
    """Every input marked as sourced, to test the formulas behind the gate."""
    return {k: replace(a, status="official") for k, a in A.items()}


def test_alternatives_match_the_final_memo():
    assert impact.ALTS == ("A2", "A3", "A4")
    assert set(config.APPROVAL_PATHS) == set(impact.ALTERNATIVES)


def test_ramp():
    np.testing.assert_allclose(impact.ramp(np.array([2027, 2028, 2029, 2030]), 2028, 2029), [0, 0.5, 1, 1])
    np.testing.assert_allclose(impact.ramp(np.array([2027, 2028]), 2028, 2028), [0, 1])


def test_cohort_sum_life_drops_old_cohorts():
    inflow = np.ones((1, 5))
    np.testing.assert_allclose(impact.cohort_sum(inflow, np.zeros(1), life=2)[0], [1, 2, 2, 2, 2])
    np.testing.assert_allclose(impact.cohort_sum(inflow, np.zeros(1))[0], [1, 2, 3, 4, 5])


def test_inputs_are_valid_and_gated_inputs_exist(A, sim):
    assert all(a.source and a.status in impact.STATUSES for a in A.values())
    assert all(k in A for keys in impact.INPUTS_BY_ALT.values() for k in keys)
    assert set(sim["phases"]) == set(impact.ALTS)
    assert "prop98_offset" not in A  # a named scenario, not a range


# ---- The gate -------------------------------------------------------------------


def test_nothing_is_reportable_while_inputs_are_placeholders(A):
    assert impact.reportable(A) == ()
    gaps = impact.evidence_gaps(A)
    assert {g["alternative"][:2] for g in gaps} == set(impact.ALTS)
    assert all(g["status"] == "assumption" for g in gaps)


def test_an_alternative_unlocks_once_its_inputs_are_sourced(A):
    B = dict(A)
    for k in impact.INPUTS_BY_ALT["A4"]:
        B[k] = replace(B[k], status="official")
    assert impact.reportable(B) == ("A4",)


# ---- Part 2: break-even ------------------------------------------------------------


def test_break_even_uses_sourced_inputs_and_blocks_the_rest(A):
    rows, blocked = impact.break_even_targets(A, BENCH, PROP98, 10)
    by = {r["item"]: r["value"] for r in rows}
    assert by["added taxable value per $100M a year of new local property tax"] == pytest.approx(10e9)
    # Independent check: the published inputs reproduce the BOE's own SB 259 (2016, failed) estimate ($26M).
    sb259 = next(v for k, v in by.items() if k.startswith("check: year-1 revenue"))
    assert sb259 == pytest.approx(BENCH["sb259_boe_revenue_estimate"][1], rel=0.05)
    ceiling = next(v for k, v in by.items() if k.startswith("ceiling"))
    assert ceiling < BENCH["prop15_local_revenue_low"][1]  # proportional reassessment < full split roll
    share = next(v for k, v in by.items() if k.startswith("share of entity property"))
    assert 1 - (1 - share) ** 10 == pytest.approx(100e6 / ceiling)
    assert by["home value completed per year that gives cities $100M a year at full scale"] == pytest.approx(
        10e9
    )
    a4_cost = {k: v for k, v in by.items() if "1% of the deficit" in k}
    assert np.isinf(a4_cost[next(k for k in a4_cost if "Test 1" in k)])
    assert a4_cost[next(k for k in a4_cost if "Test 2 or 3" in k)] == pytest.approx(15e9)
    waiting = {b["waiting_on"] for b in blocked}
    assert waiting == {"a2_revenue_per_measure", "city_share"}


def test_break_even_unblocks_with_sources(A):
    rows, blocked = impact.break_even_targets(sourced(A), BENCH, PROP98, 10)
    by = {r["item"]: r["value"] for r in rows}
    assert not blocked
    assert by[
        "measures that must newly pass each year to add $100M a year of local revenue"
    ] == pytest.approx(100e6 / A["a2_revenue_per_measure"].mode)


# ---- Part 3: what-if --------------------------------------------------------------


def test_what_if_one_unknown_each(A):
    rows, blocked = impact.what_if_scenarios(
        A, config.WHAT_IF_LEVELS, config.WHAT_IF_NAMES, BENCH, PROP98, 10, 10
    )
    assert not blocked
    a2 = [r for r in rows if r["alternative"].startswith("A2")]
    assert all(
        r["local_revenue_final_year"] == pytest.approx(10 * r["level"]) and r["state_cost"] == 0 for r in a2
    )
    a3 = [r for r in rows if r["alternative"].startswith("A3")]
    ceiling = 646e9 * 0.41 * 0.01
    for r in a3:
        assert r["local_revenue_year1"] == pytest.approx(r["level"] * ceiling)
        assert r["local_revenue_year1"] < r["local_revenue_final_year"] < ceiling
        assert r["state_savings_final_year_tests_2_3"] == pytest.approx(0.40 * r["local_revenue_final_year"])
    a4 = [r for r in rows if r["alternative"].startswith("A4")]
    assert len(a4) == 3 * len(PROP98)
    for r in a4:
        assert r["city_revenue_full_scale"] == pytest.approx(r["level"] * 0.001 * 10)
        test1 = "Test 1" in r["item"]
        assert r["state_cost_full_scale"] == pytest.approx(0 if test1 else r["city_revenue_full_scale"])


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


def test_a3_saves_and_a4_costs_the_state_only_under_tests_2_3(A, sim):
    for offset in (0.0, 1.0):
        r = impact.simulate(A, YEARS, 200, np.random.default_rng(0), prop98_offset=offset, **sim).series
        assert (r["A2_state_cost"] == 0).all()
        assert (r["A3_state_cost"] <= 0).all()
        np.testing.assert_allclose(r["A4_state_cost"], offset * r["A4_local_revenue"])
        assert ((r["A3_state_cost"] == 0).all()) == (offset == 0.0)


def test_a2_accumulates_from_its_start_year(A, sim):
    fixed = {k: a.fixed() for k, a in A.items()}
    r = impact.simulate(fixed, YEARS, 1, np.random.default_rng(0), prop98_offset=1.0, **sim)
    per_year = (
        A["a2_measures_per_year"].mode * A["a2_newly_passing_share"].mode * A["a2_revenue_per_measure"].mode
    )
    start = sim["phases"]["A2"][0]
    expected = per_year * np.clip(YEARS - start + 1, 0, None)
    np.testing.assert_allclose(r.series["A2_local_revenue"][0], expected)


def test_a4_hand_calc(A, sim):
    fixed = {k: a.fixed() for k, a in A.items()}
    r = impact.simulate(fixed, YEARS, 1, np.random.default_rng(0), prop98_offset=1.0, **sim)
    per_year = A["a4_net_new_units"].mode * A["a4_new_unit_av"].mode * A["a4_extra_share"].mode
    # zero real growth at the mode: year t holds t+1 cohorts (all within the 10-year life)
    np.testing.assert_allclose(r.series["A4_local_revenue"][0], per_year * np.arange(1, len(YEARS) + 1))


def test_summary_and_tornado_run(A, res, sim):
    rows = impact.summarize(res)
    assert all(r["p10"] <= r["p50"] <= r["p90"] for r in rows)
    assert {r["series"][:2] for r in impact.summarize(res, ("A4",))} == {"A4"}
    tor = impact.tornado(A, YEARS, "A3_local_revenue", prop98_offset=1.0, **sim)
    assert tor and abs(tor[0][2] - tor[0][1]) >= abs(tor[-1][2] - tor[-1][1])


def test_self_funding_matches_the_simulated_state_cost(A, sim):
    rows = {(r["alternative"][:2], r["prop98_case"]): r["self_funded"] for r in impact.self_funding(PROP98)}
    for case, offset in PROP98.items():
        s = impact.simulate(A, YEARS, 200, np.random.default_rng(0), prop98_offset=offset, **sim).series
        for alt in impact.ALTS:
            assert rows[(alt, case)] == bool((s[f"{alt}_state_cost"] <= 1e-9).all()), (alt, case)
    assert rows[("A4", "Test 1")] and not rows[("A4", "Test 2 or 3")]
