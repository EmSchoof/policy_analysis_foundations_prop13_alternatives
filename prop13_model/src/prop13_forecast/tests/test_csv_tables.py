from prop13_forecast.ingest import csv_tables as ct
from prop13_forecast.ingest import hcd_completions as hc


def test_sum_by_adds_columns_within_groups_and_treats_blank_as_zero():
    rows = [
        {"y": "2020", "j": "A", "x": "1", "z": ""},
        {"y": "2020", "j": "A", "x": "2", "z": "3"},
        {"y": "2021", "j": "A", "x": "5", "z": "0"},
    ]
    out = ct.sum_by(rows, ("y", "j"), ("x", "z"))
    assert out == [
        {"y": "2020", "j": "A", "total": 6.0},
        {"y": "2021", "j": "A", "total": 5.0},
    ]


def test_completions_counts_certificate_units_and_drops_empty_groups():
    base = {c: "0" for c in hc.CO_COLUMNS}
    rows = [
        {"YEAR": "2024", "JURIS_NAME": "X CITY", **base, "CO_ABOVE_MOD_INCOME": "4", "CO_LOW_INCOME_DR": "1"},
        {"YEAR": "2024", "JURIS_NAME": "Y CITY", **base},
    ]
    out = hc.completions(rows)
    assert [(r["year"], r["jurisdiction"], r["completed_units"]) for r in out] == [(2024, "X CITY", 5)]
