-- MARTS: analysis-ready tables, aligned to the California fiscal year (ends June 30).

create or replace table marts.bls_fy as
select series_id, fiscal_year(month_start) as fy, avg(value) as value, count(*) as n_months
from staging.bls_month group by all;

-- Government equity (A4): completions by city, latest year first.
create or replace table marts.hcd_completions_by_city as
select fy, calendar_year, jurisdiction, completed_units
from staging.hcd_completions
order by fy desc, completed_units desc, jurisdiction;

-- California modeling panel: one row per fiscal year ------------------------------
-- Real dollars use the U.S. city average CPI-U (config.BLS_SERIES 'cpi_us'), expressed in 2026 dollars (October 2026 prices).
create or replace table marts.ca_fy_panel as
with cpi as (
    select fy, value as cpi from marts.bls_fy join staging.bls_series using (series_id)
    where column_name = 'cpi_us' and n_months = 12
),
units as (select fy, sum(completed_units) as completed_units from staging.hcd_completions group by fy),
years as (
    select fy from staging.sco_city_revenue
    union select fy from staging.boe_assessed_value
    union select fy from units
),
base as (select value as cpi_base from staging.bls_month where month_start = date '2026-10-01'),
p as (
    select y.fy,
           s.city_property_tax, s.city_sales_tax, s.city_other_taxes,
           s.city_property_tax + s.city_sales_tax + s.city_other_taxes as city_total_taxes,
           b.net_taxable_av, b.general_levy_1pct, u.completed_units, c.cpi,
           s.city_property_tax * base.cpi_base / c.cpi as city_property_tax_real,
           s.city_sales_tax * base.cpi_base / c.cpi    as city_sales_tax_real,
           s.city_other_taxes * base.cpi_base / c.cpi  as city_other_taxes_real,
           b.net_taxable_av * base.cpi_base / c.cpi    as net_taxable_av_real
    from years y
    left join staging.sco_city_revenue s using (fy)
    left join staging.boe_assessed_value b using (fy)
    left join units u using (fy)
    left join cpi c using (fy)
    left join base on true    -- not a cross join: an empty base must not drop every row
)
select *,
       ln(city_property_tax_real) - ln(lag(city_property_tax_real) over (order by fy))
           as dlog_city_property_tax_real,
       ln(city_sales_tax_real) - ln(lag(city_sales_tax_real) over (order by fy)) as dlog_city_sales_tax_real,
       ln(completed_units) - ln(lag(completed_units) over (order by fy)) as dlog_completed_units,
       fy in (select fy from staging.shock_fys) as is_shock
from p
order by fy;
