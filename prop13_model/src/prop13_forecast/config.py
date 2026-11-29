"""Single source of truth for paths, sources, the alternatives' design and report settings.

SKELETON: the structure matches the final model; values marked TODO are waiting on data.
"""

from __future__ import annotations

from pathlib import Path

# ---- Paths ---------------------------------------------------------------
# The reader-facing folders (README, docs/, data/, outputs/) sit at the repository root;
# the model's code and tooling live in prop13_model/.
PROJECT_DIR = Path(__file__).resolve().parents[2]  # prop13_model/ (pyproject, analysis/)
ROOT = PROJECT_DIR.parent  # repository root

# Inputs
DATA_DIR = ROOT / "data"  # every input CSV lives here (see "Input data" in docs/02_methods.md)
# Hand-entered official figures: loaded by dlt as raw.manual_<file stem>.
REFERENCE_FILES = (
    DATA_DIR / "sco_city_revenue_statewide.csv",
    DATA_DIR / "boe_assessed_value.csv",
    DATA_DIR / "hcd_housing_completions.csv",
    DATA_DIR / "city_budget_gaps.csv",
    DATA_DIR / "acs_new_home_value.csv",
)
WAREHOUSE = DATA_DIR / "warehouse" / "prop13.duckdb"  # dlt loads raw.*; SQL builds staging.*, marts.*
PIPELINES_DIR = ROOT / ".dlt_pipelines"  # dlt state (git-ignored)

# Outputs: everything the pipeline writes
OUTPUTS_DIR = ROOT / "outputs"
CHARTS_DIR = OUTPUTS_DIR / "charts"  # deliverable PNG / SVG / PDF
TABLES_DIR = OUTPUTS_DIR / "tables"  # charted numbers + analysis-ready marts as CSV
MODELS_DIR = OUTPUTS_DIR / "models"  # fitted model JSON
EDA_DIR = OUTPUTS_DIR / "eda"  # exploratory figures (git-ignored)

# ---- Geography -----------------------------------------------------------
# California only: every dataset is a California source or a federal one filtered to California.
STATE_FIPS = "06"

# ---- Sources -------------------------------------------------------------
# API sources still to be wired into ingest/sources.py (see docs/04_sources.md, Open items).
SCO_BASE_URL = "https://bythenumbers.sco.ca.gov/resource/"
SCO_CITY_REVENUES = "rrtv-rsj9.json"  # Socrata dataset: City - Revenues (all California cities)
HCD_APR_URL = "https://data.ca.gov/"  # HCD Housing Element Annual Progress Report data (TODO: dataset id)
BLS_API_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# BLS series_id -> (panel column name, description). The ONLY place series IDs live.
BLS_SERIES = {
    "CUURS49ASA0": ("cpi_la", "CPI-U, Los Angeles area, all items (NSA) - deflator"),
}

# ---- Part 1: status-quo forecast -------------------------------------------
# Every historical series starts here: FY 2004-05 is the first year after the 2004 VLF swap and the
# start of the sales-tax "triple flip", so earlier years are not comparable (approved 2026-11-28).
FIRST_DATA_FY = 2005
# Series with 20+ years of California history that continue without any reform (analysis/02-03).
# Each must beat "same as last year" out of sample to replace it (SELECTION_MIN_GAIN).
FORECAST_TARGETS = {
    "city_property_tax": {
        "growth": "dlog_city_property_tax_real",
        "level_real": "city_property_tax_real",
        "level": "city_property_tax",
        "label": "California cities' property tax revenue (incl. VLF in-lieu)",
        "source": "CA State Controller city revenues, all cities (data/sco_city_revenue_statewide.csv)",
    },
    "city_sales_tax": {
        "growth": "dlog_city_sales_tax_real",
        "level_real": "city_sales_tax_real",
        "level": "city_sales_tax",
        "label": "California cities' sales tax revenue",
        "source": "CA State Controller city revenues, all cities (data/sco_city_revenue_statewide.csv)",
    },
    "completed_units": {
        "growth": "dlog_completed_units",
        "level_real": "completed_units",
        "level": "completed_units",
        "label": "housing units completed in California",
        "source": "HCD Annual Progress Reports, Cal. Gov. Code § 65400 (data/hcd_housing_completions.csv)",
    },
}
# Effectiveness criterion, stability: how much each city revenue source swings from year to year.
STABILITY_SOURCES = {
    "property tax (incl. VLF in-lieu)": "city_property_tax_real",
    "sales tax": "city_sales_tax_real",
    "other taxes": "city_other_taxes_real",
}
SELECTION_MIN_GAIN = 0.10  # a model replaces "same as last year" only if it cuts error by >= 10%
MIN_TRAIN_YEARS = 8  # expanding-window backtest starts after this many years
# Fiscal years ending June 2009-2010 (Great Recession) and 2020-2022 (COVID).
SHOCK_FYS = (2009, 2010, 2020, 2021, 2022)
RECESSION_FYS = (2009, 2010, 2020)  # stability: growth in downturn years

SCENARIO_HORIZON = 10  # fiscal years ahead
SCENARIO_SIMS = 20_000
SCENARIO_SEED = 554
SCENARIO_QUANTILES = (0.10, 0.50, 0.90)

# ---- Parts 2-4: the alternatives ---------------------------------------------
IMPACT_ASSUMPTIONS = DATA_DIR / "impact_assumptions.csv"
IMPACT_PHASES = DATA_DIR / "impact_phases.csv"
IMPACT_INPUT_FILES = (IMPACT_ASSUMPTIONS, IMPACT_PHASES)

# Fiscal years projected (bills introduced in 2027 take effect in FY 2027-28 at the earliest).
FIRST_FY = 2028
LAST_FY = 2037
IMPACT_SIMS = 20_000
IMPACT_SEED = 554

# Housing growth allocation: each completed home earns the extra share for this many years.
ALLOCATION_YEARS = 10

# Prop 98: which test applies decides how school property tax changes reach the state budget.
# It is close to all-or-nothing, so it is a named SCENARIO, never a drawn range.
#   Test 1: the guarantee is a share of General Fund revenue plus local property tax, so a change
#           in school property tax changes school funding, not the state's cost.
#   Tests 2/3: the guarantee grows from last year's total, so school property tax offsets the
#           state's General Fund share about dollar for dollar.
# Applied to A3 (new school property tax -> state savings) and A4 (ERAF shifted to cities -> state
# backfill). TODO: confirm both values and the test LAO expects in each projected year.
PROP98_SCENARIOS = {"Test 1": 0.0, "Test 2 or 3": 1.0}
PROP98_SOURCE = (
    "LAO (2017), Proposition 98 outlook: 'In most years, Test 2 or Test 3 is operative', with property tax "
    "increases 'usually reducing General Fund costs dollar-for-dollar'; Test 1 is operative in its recession "
    "scenario. TODO: check the test LAO (2026) projects for each year"
)

# What-if scenarios (analysis/04_impact.py): ONE unknown per alternative at round steps. Chosen, not
# sourced; everything else in each row must be official data or the proposal's design.
WHAT_IF_NAMES = ("Smaller", "Middle", "Larger")
WHAT_IF_LEVELS = {
    "A2": (100e6, 300e6, 600e6),  # new special-tax revenue per year from measures that newly pass, USD
    "A3": (
        0.01,
        0.025,
        0.053,
    ),  # share of entity-held property changing hands each year (BOE's SB 259 (2016, failed)
    # assumption, a middle step, and LA County's 2002 commercial turnover)
    "A4": (50e9, 75e9, 100e9),  # assessed value of homes completed per year, USD
}

# Approval path per alternative (political feasibility; reported as a table, never modeled).
APPROVAL_PATHS = {
    "A1": ("None", "No action"),
    "A2": ("Constitutional amendment", "Two-thirds of each house, then a majority of voters (art. XVIII)"),
    "A3": ("Statutory tax increase", "Two-thirds of each house and the Governor (art. XIII A, § 3)"),
    "A4": ("Statutory spending change", "Majority of each house and the Governor (art. IV, § 8)"),
}

# Figures quoted in the memo's sources, used for comparison only (never as model inputs).
# metric -> (period, value, source)
BENCHMARKS = {
    "state_deficit_per_year": (
        2029,
        15e9,
        "LAO (2026), The 2027-28 budget: California's fiscal outlook: deficits of more than $15 billion "
        "a year from 2028-29",
    ),
    "sb259_boe_revenue_estimate": (
        2016,
        26e6,
        "Senate Appropriations (2016), SB 259 (2016, failed) analysis: 'BOE estimates that the measure "
        "would increase local property tax revenues by $26 million annually' "
        "(90% rule; 1% of legal-entity properties a year)",
    ),
    "ab2372_boe_revenue_estimate": (
        2014,
        73e6,
        "Senate Governance and Finance (2014), AB 2372 analysis: BOE, annual gain "
        "'could amount to $73 million' "
        "(method not stated)",
    ),
    "prop15_local_revenue_low": (
        2025,
        6.5e9,
        "LAO (2020), Proposition 15: '$6.5 billion to $11.5 billion in new funding to local governments and "
        "schools' a year from full commercial reassessment (a ceiling for A3)",
    ),
    "prop15_local_revenue_high": (2025, 11.5e9, "LAO (2020), Proposition 15 (see prop15_local_revenue_low)"),
}

# Precedents for A4: earlier state rewards to cities for housing (comparison only).
PRECEDENTS = {
    "jhb_program": (
        "HCD (2007), Jobs-Housing Balance program report: $25 million to 104 jurisdictions for 60,806 units "
        "permitted in 2001, at $500-$1,300 per unit; the City of Los Angeles received the largest award "
        "($3,350,730). The Budget Act of 2000 provided $110 million, cut to $60 million in 2001, then "
        "eliminated"
    ),
}

# ---- Exhibits (analysis/05_exhibits.py) ----------------------------------------
# (citation as the slides must give it: author, date; what it is; link). Links are blank where the memo
# cites the law itself and none has been verified.
SOURCE_SCO = (
    "California State Controller's Office (2026)",
    "City - Revenues, fiscal years 2003-2025",
    "https://data.ca.gov/@california-state-controllers-office/city-revenues",
)
SOURCE_BLS = (
    "U.S. Bureau of Labor Statistics (2026)",
    "CPI-U, U.S. city average, all items (series CUUR0000SA0)",
    "https://www.bls.gov/news.release/cpi.t03.htm",
)
SOURCE_LAO_PROP98 = (
    "Legislative Analyst's Office (2026)",
    "Proposition 98 key inputs and outcomes under the 2026-27 budget package (July 2026)",
    "https://lao.ca.gov/Education/EdBudget/Details/1131",
)
SOURCE_CONSTITUTION = (
    "California Constitution (art. XIII A, § 3; art. XVIII, §§ 1, 4; art. IV, § 8)",
    "Approval paths for each alternative",
    "",
)
EXHIBIT_SOURCES = {
    "exhibit_1_city_tax_trends": [SOURCE_SCO, SOURCE_BLS],
    "exhibit_2_revenue_stability": [SOURCE_SCO, SOURCE_BLS],
    "exhibit_3_cam_table": [SOURCE_SCO, SOURCE_BLS, SOURCE_CONSTITUTION, SOURCE_LAO_PROP98],
    "exhibit_4_cost_effectiveness": [SOURCE_LAO_PROP98],
}
