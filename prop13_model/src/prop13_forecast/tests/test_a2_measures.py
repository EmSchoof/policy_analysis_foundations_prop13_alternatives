"""A2 reading rules for CaliforniaCityFinance election reports, on made-up lines in each report layout."""

import pytest

from prop13_forecast.ingest import a2_measures as a2
from prop13_forecast.ingest import pdf_tables as pt

SRC = pt.Source("Votes2411final", "https://example.invalid/Votes2411final.pdf")


@pytest.mark.parametrize(
    "line, expected",
    [
        # 2024 layout: yes % only, then PASS/FAIL
        ("Gilroy Santa Clara Measure C 1/4cent police fire 60.5% FAIL", (60.5, "FAIL", None)),
        # 2010 layout: date, needed %, yes %, no %, PASS, then a note
        (
            "City of Winters Measure W to9.5%from4.75% a/b 50.0% 51.9% 48.1% PASS increase",
            (51.9, "PASS", 50.0),
        ),
        # no PASS/FAIL printed: not a result row
        (
            "City of Berkeley Alameda County Measure K Youth Services Special Tax 66.7% 53.5% 46.5%",
            (None, "", None),
        ),
        # narrative line with a percentage but no result
        ("increased their 4.75% UUT on telecommunications to 9.5%.", (None, "", None)),
    ],
)
def test_read_vote(line, expected):
    assert a2.read_vote(line) == expected


def test_city_rows_only():
    assert a2.city_of("City of Corte Madera Marin Measure C $60/parcel") == "Corte Madera"
    assert a2.city_of("Pasadena Los Angeles Measure PFD 19¢/sf /yr") == "Pasadena"
    assert a2.city_of("Pasadena Unified Los Angeles Measure X") is None  # school district
    assert a2.city_of("Santa Barbara County Santa Barbara Measure S") is None  # county
    assert a2.city_of("Alameda County Fire District Alameda Measure D") is None  # special district


def test_failing_above_50_is_two_thirds_and_55_band_is_flagged():
    lines = [
        "Transactions and Use Tax (Add-on Sales Tax). Specific Use. 2/3 Vote.",
        "Gilroy Santa Clara Measure C 1/4cent police fire 60.5% FAIL",
        "Albany Alameda Measure L 1/2 cent extend none 81.0% PASS",
        "City, County and Special District General Obligation Bond Measures (2/3 vote)",
        "Fairfax Marin Measure J 18,000,000$ streets/roads $30/$100k 62.0% FAIL",
    ]
    rows = {r["city"]: r for r in a2.parse(SRC, lines)}
    assert rows["Gilroy"]["vote_needed"] == "two_thirds" and rows["Gilroy"]["would_pass_at_55"]
    assert rows["Gilroy"]["kind"] == "tax"
    assert rows["Albany"]["vote_needed"] == ""  # passed: the threshold can't be read from the result
    assert rows["Fairfax"]["kind"] == "bond"


def test_check_compares_with_the_report_summary():
    lines = ["City SpecialTax or G.O.bond (2/3 Vote) 2 1 50%", "Gilroy Santa Clara Measure C 60.5% FAIL"]
    assert a2.check(SRC, lines, a2.parse(SRC, lines)) == []
    too_many = lines + ["Red Bluff Tehama Measure R 3/4cent roads 65.8% FAIL"]
    assert a2.check(SRC, too_many, a2.parse(SRC, too_many))
    assert a2.check(SRC, lines[1:], a2.parse(SRC, lines[1:])) == [
        "no city two-thirds summary line in the report"
    ]
