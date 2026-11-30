from prop13_forecast import config
from prop13_forecast.modeling import status_quo_units as sq


def test_the_last_observed_year_is_the_dof_2025_figure():
    u = sq.observed_units(config.STATUS_QUO_DIR / "dof_net_new_housing_units.csv")
    assert u[-1] == 115_165  # DOF net new housing units, 2025
    assert len(u) == 22  # 2004-2025
