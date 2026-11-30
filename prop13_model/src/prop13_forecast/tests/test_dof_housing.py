import csv
import datetime

import pytest

from prop13_forecast.ingest import dof_housing as dof


@pytest.fixture(scope="module")
def totals():
    return dof.e8_totals(), dof.e5_totals()


def test_e8_and_e5_agree_on_the_2020_census_count(totals):
    e8, e5 = totals
    assert e8[dof.CENSUS_2020] == e5[dof.CENSUS_2020] == 14_392_521  # the join point of the two editions


def test_totals_match_the_published_press_releases(totals):
    jan = dof.joined_totals(*totals)
    # E-1 press release, January 2026: 115,165 net units, total 15,064,131
    assert jan[datetime.date(2026, 1, 1)] == 15_064_131
    rows = {r["year"]: r for r in dof.net_new_units(jan)}
    assert rows[2025]["net_new_units"] == 115_165
    # E-1 press release, January 2025: 125,228 net units, total 14,949,001 (E-5 2026 revised both slightly)
    assert rows[2024]["net_new_units"] == pytest.approx(125_228, rel=0.001)
    assert jan[datetime.date(2025, 1, 1)] == pytest.approx(14_949_001, rel=0.0001)


def test_series_is_complete_positive_and_adds_up(totals):
    jan = dof.joined_totals(*totals)
    rows = dof.net_new_units(jan)
    assert [r["year"] for r in rows] == list(range(2011, 2026))  # 15 years: enough for a 13+ year backtest
    assert all(r["net_new_units"] > 0 for r in rows)
    assert (
        sum(r["net_new_units"] for r in rows)
        == jan[datetime.date(2026, 1, 1)] - jan[datetime.date(2011, 1, 1)]
    )
    for a, b in zip(rows, rows[1:], strict=False):
        assert (
            a["total_units_jan1_end"] == b["total_units_jan1_start"]
        )  # each year starts where the last ended
    assert rows[0]["net_new_units"] < 60_000  # 2011: the post-recession low
    assert max(r["net_new_units"] for r in rows) < 130_000


def test_the_saved_file_matches_the_workbooks(totals):
    with open(dof.OUT_CSV, newline="") as f:
        saved = [{k: (int(v) if k != "source" else v) for k, v in r.items()} for r in csv.DictReader(f)]
    assert saved == dof.net_new_units(dof.joined_totals(*totals))


def test_join_refuses_editions_that_disagree():
    e8 = {datetime.date(2020, 4, 1): 100, datetime.date(2020, 1, 1): 90}
    e5 = {datetime.date(2020, 4, 1): 101, datetime.date(2021, 1, 1): 110}
    with pytest.raises(ValueError, match="disagree"):
        dof.joined_totals(e8, e5)


def test_net_new_units_is_the_change_between_january_firsts():
    jan = {datetime.date(2020, 1, 1): 1000, datetime.date(2021, 1, 1): 1100, datetime.date(2022, 1, 1): 1150}
    assert [(r["year"], r["net_new_units"]) for r in dof.net_new_units(jan)] == [(2020, 100), (2021, 50)]
