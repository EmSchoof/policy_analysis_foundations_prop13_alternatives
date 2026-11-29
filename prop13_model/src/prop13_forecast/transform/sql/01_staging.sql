-- STAGING: typed, renamed, one row per natural key. Runs on an empty warehouse too:
-- placeholder raw tables keep every query valid until each source is loaded
-- (ingest/run.py drops an empty placeholder before dlt loads the real table).

create schema if not exists raw;
create schema if not exists staging;
create schema if not exists marts;

create table if not exists raw.manual_sco_city_revenue_statewide
    (fy bigint, property_tax double, property_tax_in_lieu_vlf double, sales_tax double,
     other_taxes double, source varchar);
create table if not exists raw.manual_boe_assessed_value
    (fy bigint, net_taxable_av double, general_levy_1pct double, source varchar);
create table if not exists raw.manual_hcd_housing_completions
    (year bigint, jurisdiction varchar, completed_units double, source varchar);
create table if not exists raw.manual_city_budget_gaps
    (city varchar, fy bigint, budget_gap double, source varchar);
create table if not exists raw.bls_observations
    (series_id varchar, year bigint, period varchar, value double);

-- California fiscal year ends June 30: July-December belong to the next fiscal year.
create or replace macro fiscal_year(d) as year(d) + case when month(d) >= 7 then 1 else 0 end;

-- Statewide totals for all California cities (State Controller). Property tax includes the VLF
-- in-lieu payments from the 2004 swap, the precedent for A4's ERAF shift.
create or replace table staging.sco_city_revenue as
select cast(fy as integer) as fy,
       property_tax + coalesce(property_tax_in_lieu_vlf, 0) as city_property_tax,
       property_tax, property_tax_in_lieu_vlf,
       sales_tax as city_sales_tax,
       other_taxes as city_other_taxes,
       source
from raw.manual_sco_city_revenue_statewide where fy is not null;

create or replace table staging.boe_assessed_value as
select cast(fy as integer) as fy, net_taxable_av, general_levy_1pct, source
from raw.manual_boe_assessed_value where fy is not null;

-- HCD Annual Progress Reports are by calendar year. A calendar year ends in the fiscal year that ends the
-- following June, so units completed in calendar year t are labeled fiscal year t + 1.
create or replace table staging.hcd_completions as
select cast(year as integer) + 1 as fy, cast(year as integer) as calendar_year, jurisdiction,
       completed_units, source
from raw.manual_hcd_housing_completions where year is not null;

create or replace table staging.city_budget_gaps as
select city, cast(fy as integer) as fy, budget_gap, source
from raw.manual_city_budget_gaps where fy is not null;

create or replace table staging.bls_month as
select o.series_id, make_date(cast(o.year as integer), cast(substr(o.period, 2) as integer), 1) as month_start,
       o.value
from raw.bls_observations o
where o.period between 'M01' and 'M12';
