import csv
from dataclasses import replace
from datetime import date

import numpy as np
import pytest

from prop13_forecast import config
from prop13_forecast.ingest import impact_inputs as ii

TAX_TYPES = {"sales tax", "parcel tax", "hotel tax", "cannabis business tax"}


def test_a2_file_is_well_formed_and_every_figure_is_documented():
    with open(ii.A2_FILE, newline="") as f:
        raw = list(csv.reader(f))
    assert {len(r) for r in raw} == {len(raw[0])}  # no unquoted commas splitting a row
    rows = list(csv.DictReader(open(ii.A2_FILE, newline="")))
    with_amount = [r for r in rows if r["stated_annual_revenue_usd"]]
    assert len(rows) == 30 and len(with_amount) == 15
    for r in with_amount:
        assert float(r["stated_annual_revenue_usd"]) > 0
        assert r["source_url"].startswith("https://"), r["city"]
        assert r["tax_type"] in TAX_TYPES, r["city"]
        assert r["status"].startswith("city-reported estimate"), r["city"]
        assert r["election"][:4] in {"2018", "2020", "2022", "2024", "2026"}, r["city"]
    assert sum(float(r["stated_annual_revenue_usd"]) for r in with_amount) == pytest.approx(70_181_965)
    assert not [
        r for r in rows if not r["stated_annual_revenue_usd"] and r["status"].startswith("city-reported")
    ]


def test_derived_a2_inputs_match_the_data_by_hand():
    d = ii.derive()
    # measures per two-year cycle 2018-19 ... 2026-27 (counted by hand from the file, renewal excluded):
    # 3, 4, 1, 4, 2
    assert (d["a2_measures_per_year"]["low"], d["a2_measures_per_year"]["high"]) == (0.5, 2.0)
    # 14 new-revenue measures over the 8.41 years from the first (June 2018) to the last (November 2026)
    window = (date(2026, 11, 3) - date(2018, 6, 5)).days / 365.25
    assert d["a2_measures_per_year"]["mode"] == pytest.approx(14 / window)
    assert len(ii.a2_reported()) == 14  # 15 figures in the file, minus the Orange Cove 2024 renewal
    r = d["a2_revenue_per_measure"]
    assert r["low"] < r["mode"] < r["high"]
    assert r["low"] > 98_000  # Orange Cove 2020 ($98,000) is worth more in 2026 dollars
    assert r["high"] > 22_100_000  # Fresno 2022 ($19.5M) becomes the largest once converted


def test_derived_a4_value_is_in_2026_dollars():
    v = ii.derive()["a4_new_unit_av"]
    assert v["low"] <= v["mode"] <= v["high"]
    assert v["mode"] > 722_200  # the 2024 ACS value, expressed in 2026 dollars


def test_the_assumptions_file_matches_the_derivation():
    """data/impact_assumptions.csv must hold exactly what the data files give (rerun ingest.impact_inputs)."""
    with open(config.IMPACT_ASSUMPTIONS, newline="") as f:
        rows = {r["key"]: r for r in csv.DictReader(f)}
    for key, d in ii.derive().items():
        for k in ("low", "mode", "high"):
            assert float(rows[key][k]) == pytest.approx(d[k], rel=1e-5), (key, k)
        assert rows[key]["source"] == d["source"] and rows[key]["unit"] == d["unit"]


def test_a2_revenue_draws_match_the_sample_mean():
    from prop13_forecast.modeling import impact

    amounts = ii.a2_sample_amounts()
    a = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)["a2_revenue_per_measure"]
    a = replace(a, sample=amounts)
    draws = a.draw(200_000, np.random.default_rng(1))
    assert set(np.unique(draws)).issubset(set(amounts))
    assert draws.mean() == pytest.approx(np.mean(amounts), rel=0.02)
