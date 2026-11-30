"""The SQL builds on an empty warehouse (the skeleton's state) and on hand-entered rows."""

import duckdb
import pytest

from prop13_forecast.ingest.sources import read_reference
from prop13_forecast.transform import run
from prop13_forecast.transform.checks import run_checks


@pytest.fixture
def con():
    c = duckdb.connect(":memory:")
    yield c
    c.close()


def test_empty_warehouse_builds_and_only_warns(con):
    run.build(con)
    assert con.execute("select count(*) from marts.ca_fy_panel").fetchone()[0] == 0
    fails = run_checks(con)
    assert fails and all(chk.severity == "warn" for chk, _ in fails)


def test_panel_joins_sources_and_computes_real_growth(con):
    con.execute("create schema raw")
    con.execute(
        "create table raw.manual_sco_city_revenue_statewide as select * from (values "
        "(2023, 100.0, 50.0, 20.0, 'SCO'), (2024, 110.0, 52.0, 21.0, 'SCO')) "
        "t(fy, property_tax, sales_tax, other_taxes, source)"
    )
    con.execute(
        "create table raw.bls_observations as "
        "select 'CUUR0000SA0' as series_id, y as year, 'M' || lpad(cast(m as varchar), 2, '0') as period, "
        "100.0 as value "
        "from range(2022, 2027) a(y), range(1, 13) b(m)"
    )
    run.build(con)
    rows = con.execute(
        "select fy, city_property_tax_real, round(dlog_city_property_tax_real, 6) "
        "from marts.ca_fy_panel order by fy"
    ).fetchall()
    assert rows[0][0] == 2023 and rows[1][2] == pytest.approx(0.09531, abs=1e-5)  # ln(110/100)
    assert not [chk for chk, _ in run_checks(con) if chk.severity == "error"]


def test_duplicate_fiscal_year_is_an_error(con):
    con.execute("create schema raw")
    con.execute(
        "create table raw.manual_boe_assessed_value as select * from (values "
        "(2023, 1.0, 0.01, 'a'), (2023, 1.0, 0.01, 'b')) t(fy, net_taxable_av, general_levy_1pct, source)"
    )
    run.build(con)
    assert any(chk.severity == "error" for chk, _ in run_checks(con))


def test_hcd_completions_rank_cities_and_dof_gives_the_statewide_series(con):
    con.execute("create schema raw")
    con.execute(
        "create table raw.manual_hcd_housing_completions as select * from (values "
        "(2023, 'Los Angeles', 9000.0, 'HCD'), (2023, 'San Diego', 4000.0, 'HCD')) "
        "t(year, jurisdiction, completed_units, source)"
    )
    con.execute(
        "create table raw.manual_dof_net_new_housing_units as select * from (values "
        "(2023, 116644.0, 14707109.0, 14823753.0, 'DOF')) "
        "t(year, net_new_units, total_units_jan1_start, total_units_jan1_end, source)"
    )
    run.build(con)
    # the statewide series is DOF's net change (labeled fiscal year 2024), not the sum of HCD completions
    assert con.execute("select fy, completed_units from marts.ca_fy_panel").fetchall() == [(2024, 116644.0)]
    top = con.execute("select jurisdiction from marts.hcd_completions_by_city limit 1").fetchone()
    assert top == ("Los Angeles",)


def test_read_reference_parses_numbers_and_keeps_source(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text('FY,Net Taxable AV,source\n2024,"$1,234",BOE Table 1\n')
    assert read_reference(p) == [{"fy": 2024.0, "net_taxable_av": 1234.0, "source": "BOE Table 1"}]
    q = tmp_path / "y.csv"
    q.write_text("year,jurisdiction,completed_units,source\n2023,Fresno,1200,HCD APR\n")
    assert read_reference(q)[0]["jurisdiction"] == "Fresno"
