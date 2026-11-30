import pytest

from prop13_forecast.modeling import prices


def test_factor_uses_the_ratio_of_price_levels():
    cpi = {2020: 250.0}
    assert prices.factor_to_2026(2020, cpi, base=330.0) == pytest.approx(1.32)
    assert prices.to_2026(100.0, 2020, cpi, base=330.0) == pytest.approx(132.0)


def test_calendar_year_cpi_skips_months_with_no_value(tmp_path):
    p = tmp_path / "cpi.csv"
    p.write_text(
        "series_id,year,period,period_name,value\n"
        "X,2025,M01,January,100\nX,2025,M02,February,-\nX,2025,M03,March,110\nX,2025,M13,Annual,999\n"
    )
    assert prices.calendar_year_cpi(p) == {2025: 105.0}


def test_base_is_october_2026():
    assert prices.base_cpi() == pytest.approx(337.511)  # BLS CPI-U, October 2026


def test_real_cpi_file_shows_prices_rising():
    cpi = prices.calendar_year_cpi()
    assert 2002 in cpi and 2025 in cpi
    assert 1.5 < prices.factor_to_2026(2002, cpi) < 2.2  # CPI-U roughly doubled since 2002
    assert prices.factor_to_2026(2025, cpi) == pytest.approx(337.511 / cpi[2025])
    assert 1.0 < prices.factor_to_2026(2024, cpi) < 1.1
