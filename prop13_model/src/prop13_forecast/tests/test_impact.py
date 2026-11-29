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
    rows, blocked = impact.break_even_targets(A, BENCH, PROP98, 10)
    by = {r["item"]: r["value"] for r in rows}
    assert not blocked
    assert by["added taxable value per $100M a year of new local property tax"] == pytest.approx(10e9)
    assert by["added taxable value that gives cities $100M a year"] == pytest.approx(100e6 / (0.01 * 0.122))
    assert by["home value completed per year that gives cities $100M a year at full scale"] == pytest.approx(
        10e9
    )
    a4_cost = {k: v for k, v in by.items() if "1% of the deficit" in k}
    assert np.isinf(a4_cost[next(k for k in a4_cost if "Test 1" in k)])
    assert a4_cost[next(k for k in a4_cost if "Test 2 or 3" in k)] == pytest.approx(15e9)
    assert by[
        "measures that must newly pass each year to add $100M a year of local revenue"
    ] == pytest.approx(100e6 / A["a2_revenue_per_measure"].mode)


# ---- Part 3: what-if --------------------------------------------------------------


def test_a3_what_if_uses_the_documented_estimates(A):
    rows, blocked = impact.what_if_scenarios(A, BENCH)
    assert not blocked
    assert [r["local_revenue"] for r in rows] == [26e6, 73e6, 6.5e9, 11.5e9]
    for r in rows:
        assert r["added_taxable_value"] == pytest.approx(r["local_revenue"] / 0.01)
        assert r["city_revenue"] == pytest.approx(0.122 * r["local_revenue"])
        assert r["state_savings_tests_2_3"] == pytest.approx(0.535 * r["local_revenue"])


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


def test_a4_costs_the_state_only_under_tests_2_3(A, sim):
    for offset in (0.0, 1.0):
        r = impact.simulate(A, YEARS, 200, np.random.default_rng(0), prop98_offset=offset, **sim).series
        assert (r["A2_state_cost"] == 0).all()
        np.testing.assert_allclose(r["A4_state_cost"], offset * r["A4_local_revenue"])
    assert not any(k.startswith("A3") for k in r)  # A3 is a what-if, never simulated


def test_a2_accumulates_from_its_start_year(A, sim):
    fixed = {k: a.fixed() for k, a in A.items()}
    r = impact.simulate(fixed, YEARS, 1, np.random.default_rng(0), prop98_offset=1.0, **sim)
    per_year = A["a2_measures_per_year"].mode * A["a2_revenue_per_measure"].mode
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
    tor = impact.tornado(A, YEARS, "A2_local_revenue", prop98_offset=1.0, **sim)
    assert tor and abs(tor[0][2] - tor[0][1]) >= abs(tor[-1][2] - tor[-1][1])


def test_self_funding_matches_the_simulated_state_cost(A, sim):
    rows = {(r["alternative"][:2], r["prop98_case"]): r["self_funded"] for r in impact.self_funding(PROP98)}
    for case, offset in PROP98.items():
        s = impact.simulate(A, YEARS, 200, np.random.default_rng(0), prop98_offset=offset, **sim).series
        for alt in impact.SIMULATED:
            assert rows[(alt, case)] == bool((s[f"{alt}_state_cost"] <= 1e-9).all()), (alt, case)
    assert rows[("A4", "Test 1")] and not rows[("A4", "Test 2 or 3")]
