import numpy as np
import pytest

from prop13_forecast import config
from prop13_forecast.modeling import exhibits as ex
from prop13_forecast.modeling import impact
from prop13_forecast.modeling.stability import stability

PROP98 = config.PROP98_SCENARIOS


def test_money_formats():
    assert [ex.money(v) for v in (4.45e10, 1e8, 85_000, 2e12)] == ["$44.5B", "$100M", "$85K", "$2.0T"]


def test_stability_reports_the_worst_fiscal_year():
    fy = np.arange(2005, 2015)
    level = 100 * np.exp(np.cumsum([0, 0.02, 0.02, -0.10, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02]))
    s = stability(fy, level, (2008,))
    assert s["worst_fy"] == 2008 and s["worst_year"] == pytest.approx(-0.10)
    assert stability(fy[:2], level[:2], ())["worst_fy"] is None


def test_stability_rows_cover_every_source_in_percent():
    fy = np.arange(2005, 2015)
    series = {k: 100 * 1.03 ** np.arange(10) for k in ex.SOURCES}
    rows = ex.stability_rows(fy, series, (2009,))
    assert [r["revenue_source"] for r in rows] == list(ex.SOURCES.values())
    assert rows[0]["yearly_swing_pts"] == pytest.approx(0, abs=1e-9)
    assert rows[0]["worst_year_change_pct"] == pytest.approx(3.0)


def test_load_status_quo(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("fy,property_tax_real,sales_tax_real,other_taxes_real\n2024,10,5,7\n2025,11,6,8\n")
    fy, series = ex.load_status_quo(p)
    assert list(fy) == [2024, 2025] and list(series["sales_tax_real"]) == [5.0, 6.0]


def test_cost_effectiveness_follows_the_model_equations():
    rows = {(r["alternative"][:2], r["prop98_case"]): r for r in ex.cost_effectiveness(PROP98, 0.535)}
    assert (
        rows[("A2", "Test 1")]["state_cost_per_dollar"]
        == 0
        == rows[("A2", "Test 2 or 3")]["state_cost_per_dollar"]
    )
    assert rows[("A4", "Test 1")]["state_cost_per_dollar"] == 0
    assert rows[("A4", "Test 2 or 3")]["state_cost_per_dollar"] == PROP98["Test 2 or 3"]
    assert rows[("A3", "Test 1")]["state_cost_per_dollar"] == 0
    assert rows[("A3", "Test 2 or 3")]["state_cost_per_dollar"] == pytest.approx(-0.535)  # state saves
    assert ex.per_dollar_text(rows[("A3", "Test 2 or 3")]) == "-$0.54 per $1 (state saves)"
    assert ex.per_dollar_text(rows[("A4", "Test 2 or 3")]) == "$1.00 per $1 (state pays the allocation)"


def test_cam_table_has_every_alternative_and_marks_unmeasured_cells():
    stab = [
        {"revenue_source": label, "yearly_swing_pts": swing}
        for label, swing in zip(ex.SOURCES.values(), (3.0, 7.0, 5.0), strict=True)
    ]
    rows = ex.cam_rows(
        latest_fy=2025,
        baseline={"property_tax_real": 1.68e10, "sales_tax_real": 9.4e9, "other_taxes_real": 1.83e10},
        stab=stab,
        approval=config.APPROVAL_PATHS,
        cost_rows=ex.cost_effectiveness(PROP98, 0.535),
        rate=0.01,
        extra_share=0.001,
        allocation_years=10,
        a2_reported=[("sales tax", 30e6), ("sales tax", 20e6), ("parcel tax", 10e6)],
    )
    by = {r["alternative"][:2]: r for r in rows}
    assert list(by) == ["A1", "A2", "A3", "A4"]
    assert "property tax $16.8B, sales tax $9.4B, other taxes $18.3B" in by["A1"]["effectiveness"]
    a2 = by["A2"]["effectiveness"]
    assert "3 failed city special taxes" in a2 and "$60M a year" in a2
    assert "parcel tax $10M (1); sales tax $50M (2)" in a2
    for alt in ("A3", "A4"):
        assert (
            "Adds to property tax (baseline $16.8B a year, yearly swing 3.0 points)"
            in by[alt]["effectiveness"]
        )
    assert all(r["equity"].startswith(ex.NOT_MEASURED) for r in rows)
    assert "$10.0B of added taxable value = $100M a year (1% rate)" in by["A3"]["effectiveness"]
    assert "$10.0B of new homes a year = $100M a year to cities" in by["A4"]["effectiveness"]
    assert by["A2"]["cost"] == "No state cost in both Prop 98 cases"
    assert "Test 2 or 3: $1.00 per $1 (state pays the allocation)" in by["A4"]["cost"]
    assert by["A2"]["feasibility"].startswith(config.APPROVAL_PATHS["A2"][0])
    assert set(impact.ALTS) <= set(by)
