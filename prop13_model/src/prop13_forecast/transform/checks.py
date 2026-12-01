"""Data-quality checks (dbt-style): each query returns the rows that VIOLATE the rule.

severity "error" stops the build; "warn" is printed for review.
"""

from __future__ import annotations

from dataclasses import dataclass

import duckdb


@dataclass(frozen=True)
class Check:
    name: str
    sql: str
    severity: str = "error"


CHECKS: tuple[Check, ...] = (
    Check(
        "no data loaded yet: enter figures in data/*.csv and run ingest",
        "select 1 where not exists (select 1 from marts.ca_fy_panel)",
        severity="warn",
    ),
    Check(
        "each statewide reference file is unique on fiscal year",
        "select 'sco' src, fy from staging.sco_city_revenue group by fy having count(*) > 1 "
        "union all select 'boe', fy from staging.boe_assessed_value group by fy having count(*) > 1",
    ),
    Check(
        "HCD completions are unique on (jurisdiction, year)",
        "select jurisdiction, calendar_year from staging.hcd_completions group by all having count(*) > 1",
    ),
    Check(
        "every hand-entered row cites a source",
        "select 'sco' src, cast(fy as varchar) k from staging.sco_city_revenue "
        "where coalesce(trim(source), '') = '' "
        "union all select 'boe', cast(fy as varchar) from staging.boe_assessed_value "
        "where coalesce(trim(source), '') = '' "
        "union all select 'hcd', jurisdiction from staging.hcd_completions "
        "where coalesce(trim(source), '') = '' "
        "union all select 'gaps', city from staging.city_budget_gaps where coalesce(trim(source), '') = ''",
    ),
    Check(
        "values are non-negative",
        "select fy from marts.ca_fy_panel where city_property_tax < 0 or city_sales_tax < 0 "
        "or city_other_taxes < 0 or net_taxable_av < 0 or completed_units < 0",
    ),
    Check(
        "fiscal years are contiguous (growth rates assume consecutive years)",
        "select fy from (select fy, fy - lag(fy) over (order by fy) d from marts.ca_fy_panel) where d <> 1",
    ),
    Check(
        "the 1% general levy is close to 1% of net taxable value (within 10%)",
        "select fy, general_levy_1pct / net_taxable_av as ratio from marts.ca_fy_panel "
        "where abs(general_levy_1pct / nullif(net_taxable_av, 0) / 0.01 - 1) > 0.10",
        severity="warn",
    ),
    Check(
        "real values have a deflator for every year (load the BLS CPI)",
        "select fy from marts.ca_fy_panel where cpi is null",
        severity="warn",
    ),
    Check(
        "annual real city property tax change within +/-20% (review outliers)",
        "select fy, dlog_city_property_tax_real from marts.ca_fy_panel "
        "where abs(exp(dlog_city_property_tax_real) - 1) > 0.20",
        severity="warn",
    ),
)


def run_checks(con: duckdb.DuckDBPyConnection) -> list[tuple[Check, list[tuple]]]:
    """Return [(check, violating_rows)] for every check that found violations."""
    failures = []
    for chk in CHECKS:
        rows = con.execute(chk.sql).fetchall()
        if rows:
            failures.append((chk, rows))
    return failures
