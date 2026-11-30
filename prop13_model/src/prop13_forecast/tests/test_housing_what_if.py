import numpy as np

from prop13_forecast import config
from prop13_forecast.ingest.sources import read_reference
from prop13_forecast.modeling import housing_what_if as hw


def test_ratio_from_spur_table():
    rows = read_reference(config.SPUR_PERMITS)
    assert abs(hw.high_ratio(rows) - 7636.5 / 3398.5) < 1e-12


def test_group_totals_add_up():
    for r in read_reference(config.SPUR_PERMITS):
        assert (
            r["single_family_permits_per_year"] + r["multi_family_permits_per_year"]
            == r["total_permits_per_year"]
        )


def test_extra_units_low_zero_high_scales_base():
    base = np.array([[100.0, 200.0]])
    e = hw.extra_units(base, 2.0)
    assert (e["low"] == 0).all()
    assert (e["high"] == base).all()
