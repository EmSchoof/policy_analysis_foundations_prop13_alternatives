import pytest

from prop13_forecast import config
from prop13_forecast.modeling import cost_splits as cs

B = cs.Bases(
    deficit=15e9,
    county_revenue=14.12e9,
    other_revenue=20.25e9,
    county_share=0.141,
    other_share=0.202,
    levy_multiple=10.0,
)


def test_a_split_must_be_valid():
    for bad in ((0.5, 0.5, 0.5), (-0.1, 0.6, 0.5), (1.0, 0.0, 0.1)):
        with pytest.raises(ValueError):
            cs.split_burdens(1e9, bad, B)


def test_dollars_add_up_to_the_allocation():
    r = cs.split_burdens(921e6, (0.2, 0.3, 0.5), B)
    assert r["state_usd"] + r["counties_usd"] + r["other_usd"] == pytest.approx(921e6)
    assert r["state_usd"] == pytest.approx(0.2 * 921e6)


def test_the_repos_all_local_split_costs_the_state_nothing_and_hits_counties_and_districts_equally():
    split = cs.local_proportional(B)
    assert split[0] == 0 and sum(split) == pytest.approx(1)
    r = cs.split_burdens(921e6, split, B)
    assert r["state_pct_of_deficit"] == 0
    # each gives up the same share of its take on the new homes (the allocation is 1/10 of their levy)
    assert r["counties_pct_of_new_home_tax"] == pytest.approx(r["other_pct_of_new_home_tax"])
    assert r["counties_pct_of_new_home_tax"] == pytest.approx(100 * 0.1 / (0.141 + 0.202))  # about 29%


def test_equal_burden_gives_every_payer_the_same_share_of_its_base():
    r = cs.split_burdens(921e6, cs.equal_burden(B), B)
    assert r["state_pct_of_deficit"] == pytest.approx(r["counties_pct_of_revenue"])
    assert r["counties_pct_of_revenue"] == pytest.approx(r["other_pct_of_revenue"])
    assert r["spread_pts"] == pytest.approx(0, abs=1e-9)
    assert r["heaviest_burden"] == "none (equal)"  # a tie is not blamed on anyone
    assert cs.split_burdens(921e6, (0.0, 1.0, 0.0), B)["heaviest_burden"] == "counties"
    assert cs.equal_burden(B)[0] == pytest.approx(15 / (15 + 14.12 + 20.25))


def test_grid_covers_the_whole_simplex():
    rows = cs.grid(1e9, B, step=0.1)
    assert len(rows) == 66  # all (state, counties, other) in tenths that sum to 1
    assert all(abs(r["state_share"] + r["counties_share"] + r["other_share"] - 1) < 1e-9 for r in rows)
    assert min(r["spread_pts"] for r in rows) < 2  # some splits are nearly even


def test_sweep_moves_the_burden_from_local_agencies_to_the_state():
    s = cs.sweep_state_share(1e9, B)
    assert s[0]["state_usd"] == 0 and s[-1]["counties_usd"] == 0 == s[-1]["other_usd"]
    assert (
        s[0]["counties_pct_of_revenue"] > s[50]["counties_pct_of_revenue"] > s[-1]["counties_pct_of_revenue"]
    )
    assert s[0]["state_pct_of_deficit"] < s[50]["state_pct_of_deficit"] < s[-1]["state_pct_of_deficit"]


def test_the_yardsticks_are_the_documented_boe_and_lao_figures():
    b = config.BENCHMARKS
    assert b["counties_property_tax_revenue"][1] == pytest.approx(0.141 * 100.03e9, rel=0.005)
    assert b["other_property_tax_revenue"][1] == pytest.approx(0.202 * 100.03e9, rel=0.005)
    assert b["state_deficit_per_year"][1] == 15e9


def test_the_solved_splits_minimize_the_spread_between_payers():
    split = cs.equal_burden(B)
    best = cs.split_burdens(912e6, split, B)["spread_pts"]
    for row in cs.grid(912e6, B, 0.05):
        assert row["spread_pts"] >= best - 1e-9  # nothing on the grid is more even than the solved split
    assert set(cs.equitable_splits(B)) <= set(cs.named_splits(B))
    assert list(cs.equitable_splits(B).values()) == [cs.equal_burden(B)]
