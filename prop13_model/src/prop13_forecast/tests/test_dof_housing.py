import csv
import datetime

import pytest

from prop13_forecast import config
from prop13_forecast.ingest import dof_housing as dof


@pytest.fixture(scope="module")
def totals():
    return dof.e8_2000_totals(), dof.e8_totals(), dof.e5_totals()


def test_neighboring_editions_agree_on_the_census_counts(totals):
    e8_2000, e8, e5 = totals
    assert (
        e8_2000[dof.CENSUS_2010] == e8[dof.CENSUS_2010] == 13_670_304
    )  # join of the 2000s and 2010s editions
    assert e8[dof.CENSUS_2020] == e5[dof.CENSUS_2020] == 14_392_521  # join of the 2010s and 2020s editions


def test_each_edition_covers_its_years(totals):
    e8_2000, e8, e5 = totals
    jan = lambda t: {d.year for d in t if d.month == 1}  # noqa: E731
    assert jan(e8_2000) == set(range(2001, 2011))
    assert jan(e8) == set(range(2011, 2021))
    assert jan(e5) == set(range(2021, 2027))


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
    first = config.FIRST_DATA_FY - 1  # calendar year 2004 is labeled fiscal year 2005, the approved start
    assert [r["year"] for r in rows] == list(range(first, 2026))  # 22 years: enough for the backtest
    assert all(r["net_new_units"] > 0 for r in rows)
    total = jan[datetime.date(2026, 1, 1)] - jan[datetime.date(first, 1, 1)]
    assert sum(r["net_new_units"] for r in rows) == total
    for a, b in zip(rows, rows[1:], strict=False):
        assert (
            a["total_units_jan1_end"] == b["total_units_jan1_start"]
        )  # each year starts where the last ended


def test_the_boom_and_bust_are_in_the_data(totals):
    by = {r["year"]: r["net_new_units"] for r in dof.net_new_units(dof.joined_totals(*totals))}
    assert by[2005] > 190_000  # the mid-2000s boom
    assert min(by, key=by.get) in (2010, 2011) and by[2011] < 45_000  # the post-recession low
    assert max(by.values()) == by[2005] and by[2025] < by[2005]


def test_the_saved_file_matches_the_workbooks(totals):
    with open(dof.OUT_CSV, newline="") as f:
        saved = [{k: (int(v) if k != "source" else v) for k, v in r.items()} for r in csv.DictReader(f)]
    assert saved == dof.net_new_units(dof.joined_totals(*totals))


def test_join_refuses_editions_that_disagree():
    d10, d20 = dof.CENSUS_2010, dof.CENSUS_2020
    ok_2000 = {d10: 100, datetime.date(2010, 1, 1): 90}
    ok_e8 = {d10: 100, d20: 200, datetime.date(2011, 1, 1): 110, datetime.date(2020, 1, 1): 190}
    ok_e5 = {d20: 200, datetime.date(2021, 1, 1): 210}
    assert dof.joined_totals(ok_2000, ok_e8, ok_e5)
    with pytest.raises(ValueError, match="disagree"):
        dof.joined_totals({**ok_2000, d10: 101}, ok_e8, ok_e5)
    with pytest.raises(ValueError, match="disagree"):
        dof.joined_totals(ok_2000, ok_e8, {**ok_e5, d20: 201})


def test_net_new_units_is_the_change_between_january_firsts():
    jan = {datetime.date(2020, 1, 1): 1000, datetime.date(2021, 1, 1): 1100, datetime.date(2022, 1, 1): 1150}
    assert [(r["year"], r["net_new_units"]) for r in dof.net_new_units(jan, 2020)] == [
        (2020, 100),
        (2021, 50),
    ]
    assert [r["year"] for r in dof.net_new_units(jan, 2021)] == [2021]
