# Sources

[← Conclusions](03_conclusions.md) · [README](../README.md)

**All data is restricted to California.** Every dataset is a California state agency source or a federal dataset
filtered to California (state FIPS `06`). No national or out-of-state data feeds the model.

This page is the register of every source. A test (`tests/test_sources_doc.py`) fails when a resource, endpoint,
data file or model input is added to the code without being listed here.

## Abbreviations

| Abbreviation | Meaning |
|---|---|
| APR | Housing Element Annual Progress Report (HCD) |
| BOE | California State Board of Equalization |
| CPI | Consumer Price Index (BLS) |
| ERAF | Educational Revenue Augmentation Fund (county funds that shift property tax to schools) |
| HCD | California Department of Housing and Community Development |
| LAO | California Legislative Analyst's Office |
| LEOP | BOE Legal Entity Ownership Program |
| Prop 98 | Proposition 98 (1988), California's minimum funding guarantee for K-14 schools |
| SCO | California State Controller's Office |
| VLF | Vehicle license fee; the 2004 "VLF swap" replaced cities' VLF revenue with property tax shifted from ERAF |

## 1. Which of the memo's references lead to data

Figures marked ✓ were read from the source itself (November 2026) and are now model inputs or benchmarks.

**SB 259 means the 2015–16 bill (Bates), which failed in 2016.** A later SB 259 on an entirely different topic did
pass; it is not the bill cited anywhere in this repo.

| Memo reference | What it holds | Used for |
|---|---|---|
| ✓ Senate Appropriations (2016), [SB 259 (2016, failed) analysis](https://www.leginfo.ca.gov/pub/15-16/bill/sen/sb_0251-0300/sb_259_cfa_20160119_121215_sen_comm.html) | Legal entities owned property assessed at **$646 billion** (2014-15); BOE's effective assessment level for it **about 71%**; BOE assumed **1%** of entity properties reassessed a year; estimate **$26M a year**; Prop 98 savings "up to roughly 50 percent" | `a3_entity_av`, `a3_value_gap`, the low end of `a3_untaxed_transfer_rate`; the $26M is reproduced by the model as a check | A3 what-if level ($26M a year) 
| ✓ Senate Governance and Finance (2014), AB 2372 analysis | BOE estimate **$73M a year** (method not stated); case examples only | A3 what-if level ($73M a year) |
| ✓ LAO (2020), Proposition 15 ballot analysis | Full commercial reassessment: **$6.5B–$11.5B a year**, 60% local / 40% schools; property taxes overall: **about 60%** to cities, counties and special districts | A3 what-if levels (low and high) in the tables; **not charted**, because Prop 15 (2020) failed and covered full commercial reassessment, a broader policy than A3 |
| ✓ LAO (2024), Proposition 5 ballot analysis | **20%–50%** more local *bond* measures would have passed at 55%; "a couple billion dollars over many years" | Context (bonds, not special taxes) |
| ✓ LAO (2017), Proposition 98 outlook | Test 2 or 3 operative in most years, with property tax increases "usually reducing General Fund costs dollar-for-dollar"; Test 1 in its recession scenario | The Prop 98 scenarios (`config.PROP98_SCENARIOS`) |
| ✓ HCD (2007), Jobs-Housing Balance program report | **$25M** to **104** jurisdictions for **60,806** units, **$500–$1,300 per unit**; LA received the largest award (**$3.35M**); $110M (2000) cut to $60M (2001), then eliminated | A4 precedent (`config.PRECEDENTS`): per-unit size, who benefits, durability |
| LAO (2012b), *Understanding California's property taxes* | 1% levy: $43.2B (2010-11); sample tax rate areas (cities 7–9%); the statewide split is in Figure 9, an image | Context only: the city share now comes from BOE Publication 306 |
| Cal. Rev. & Tax. Code § 97.70; SCO city revenues | Each city's VLF in-lieu property tax | Part 1 city revenue; A4 mechanism |
| Cal. Gov. Code § 65400 | HCD APR completions by city and year | A4 government equity (by-city shares) |
| California Department of Finance, [E-8 (2000-2010)](https://dof.ca.gov/forecasting/demographics/estimates/estimates-e8-2000-2010/), [E-8 (2010-2020)](https://dof.ca.gov/forecasting/demographics/estimates/estimates-e8-2010-2020/) and [E-5 (2020-2026)](https://dof.ca.gov/forecasting/demographics/estimates/e-5-population-and-housing-estimates-for-cities-counties-and-the-state-2020-2026/) | Housing units by county, city and state; E-8 is the official revised history that replaces the pre-census E-5 reports. Neighboring editions give the same census counts (4/1/2010: 13,670,304; 4/1/2020: 14,392,521) | Statewide net new housing units 2004-2025: the Part 1 housing forecast, which A4 uses for units per year |
| LAO (2016), *Common claims about Prop 13* | $2.69 vs $0.87 per sq ft (new vs 20+ year owners, LA County) | Taxpayer equity; not the average gap |
| LAO (2026), fiscal outlook | Deficits of more than $15B a year from 2028-29 | Cost yardstick |
| City of Los Angeles CAO (2026) revenue outlook | LA's property and sales tax projections and gap | `city_budget_gaps.csv`; a check on Part 1. **The link no longer works:** the City Clerk moved council files to lms.lacity.gov on Oct 26, 2026 |
| ABC10 (2026); Insurance Journal (2025); City of Long Beach (2026); CalMatters (2026) | City budget gaps (Sacramento $66.2M; LA nearly $1B) | `city_budget_gaps.csv` (ABC10 blocks automated reading; fiscal year to confirm) |
| California Secretary of State (2024) | Statement of vote (Prop 5: 45%) | Feasibility evidence in the memo |
| SB 1179 (2020) bill text | A design precedent for A4 (LA County infill allocation); it died in 2020 without being heard in committee | Memo only |

Context only (no data the model loads): Brown (2003), whose figures date from 1999–2002 and are too old to use; Danforth (2021), LAO (1996) on Prop 218, LAO (2012a) on redevelopment, LAO
(2014) on tax increment financing, Lincoln Institute, Haveman & Sexton, League of California Cities,
CalChamber, EdSource, CSAC, Washington Examiner.

**Still needed:** city-reported revenue for the 15 failed city special taxes since 2018 that have none (A2 is a floor);
the BOE Annual Report for assessed value. A3's company-owned property value and partial-transfer counts are not
public, so A3 stays a what-if.

## 2. Downloaded public data

| Resource | Source | Endpoint / ID | Status |
|---|---|---|---|
| `bls_observations` | BLS CPI-U, U.S. city average, all items `CUUR0000SA0` (deflator) | `https://api.bls.gov/publicAPI/v2/timeseries/data/`, saved as `data/status_quo/bls_cpi_u_us_city_average_all_items.csv` | Loaded from the saved file |

## 3. Hand-entered official data (reference files in `data/`)

Each row carries its own `source`; the data checks fail on a row without one.

| File | What to enter | Where |
|---|---|---|
| `sco_city_revenue_statewide.csv` | All California cities' property tax (including VLF in-lieu), sales tax and other taxes, by fiscal year; written by `ingest/status_quo.py` | SCO City - Revenues |
| `boe_assessed_value.csv` | Statewide net taxable assessed value and 1% general levy, by fiscal year | BOE Annual Report statistical tables |
| `hcd_housing_completions.csv` | Units completed by jurisdiction and calendar year (gross), for A4's by-city shares | HCD APR Table A2, data.ca.gov |
| `dof_net_new_housing_units.csv` | Statewide net new housing units by calendar year, 2004-2025 (change between January 1 totals) | DOF E-8 (2000-2010), E-8 (2010-2020) and E-5 workbooks in `data/status_quo/` (dof.ca.gov blocks automated access); `ingest/dof_housing.py` |
| `city_budget_gaps.csv` | City budget gaps, for comparison with what-if results | City budgets; the memo's news sources. One row entered (Los Angeles, approximate) |
| `acs_new_home_value.csv` | California median value of owner-occupied homes built 2020 or later, by ACS survey year (2021–2024); the source of A4's value per new home | Census ACS 1-year, table B25107 (data.census.gov). Pulled by `ingest/acs_new_home_value.py` |
| `spur_permits_by_property_tax_share.csv` | Bay Area homes permitted per year (2015–2018) by thirds of cities ranked by the share of property tax they keep; the source of A4's housing what-if (high case). A correlation across cities, not a causal effect | SPUR and California Forward (2020), *Does State Tax Policy Discourage Housing Production?*, Figure 4 (spur.org); the low case (no effect) rests on the LAO finding of scant evidence that fiscal incentives drive land use, as reported by CalMatters (Oct 2020) |
| `a2/ballot_stated_revenue.csv` | The city's own estimate of annual revenue for each failed city special tax from 2018 on, with the document and link for each | County election offices' voter information guides and sample ballots; city clerks and councils. Official documents only |

## 4. Model inputs (`impact_assumptions.csv`)

Every input has a source. A2 and A4 are forecast from public data; A3's data is not public, so A3 is a what-if at the documented estimates ($26M, $73M, $6.5B and $11.5B a year; the charts show only the first two), not an input range.

| Input key | Status today | Data to replace it with | Where |
|---|---|---|---|
| `prop_tax_rate` | official | Cal. Const. art. XIII A, § 1 | — |
| `a4_extra_share` | design | Proposed design (0.1% of assessed value) | — |
| `school_share` | **official** | 53.5% of general county property tax revenue, FY 2024-25 (BOE Publication 306, p. 17) | — |
| `city_share` | **official** | 12.2% of general county property tax revenue, FY 2024-25 (BOE Publication 306, p. 17) | — |
| `county_share` | **official** | 14.1% (same table); counties' proportion of A4's funding | — |
| `other_share` | **official** | 20.2% (same table): special districts and other local agencies | — |
| `a2_measures_per_year` | **published** | 0.5 / 1.66 / 2.0 city special taxes a year at 55% to under two-thirds yes with a city-reported revenue (14 measures over 8.4 years, June 2018 to Nov 2026; a 2024 renewal is excluded; low and high = fewest and most in one two-year cycle ÷ 2) | `a2/ballot_stated_revenue.csv` |
| `a2_revenue_per_measure` | **published** | $128K / $3.5M / $22.5M in 2026 dollars (lowest, median, highest of the 14 city-reported amounts; nominal $98K / $3.0M / $22.1M) | `a2/ballot_stated_revenue.csv` |
| `a4_new_unit_av` | **official** | $647,000 to $725,000 (latest $722,200): Census ACS B25107, California, homes built 2020 or later, survey years 2021–2024. Owner-reported market value of owner-occupied homes, not assessor value | — |

**Not an input, a scenario:** the Prop 98 offset (`config.PROP98_SCENARIOS`: Test 1 = 0, Tests 2/3 = 1), per LAO
(2017); LAO (2026) shows Test 1 operative from 2024-25 through 2026-27. Both cases are always shown. It sets A3's state savings; A4's state cost does not depend on it.

**Benchmarks (comparison only, `config.BENCHMARKS`):** LAO (2026) deficit, more than $15B a year; BOE estimates of
$26M (SB 259 (2016, failed), verified) and $73M (AB 2372); Prop 15's $6.5B–$11.5B a year (in the tables, not charted); counties' ($14.1B) and other local agencies' ($20.2B) property tax revenue (BOE Publication 306, FY 2024-25), the yardsticks for the A4 cost-split analysis. **Precedent:** the
Jobs-Housing Balance program (HCD, 2007).

## 5. Outputs

| What | Where | Built by |
|---|---|---|
| Status-quo forecasts and stability | `outputs/tables/scenarios_summary.csv`, `outputs/tables/revenue_stability.csv` | `analysis/03_scenarios.py` |
| Each alternative against the status quo, draw by draw | `outputs/tables/impact_paired_by_year.csv` | `analysis/04_impact.py` (reads the draws saved by `03_scenarios.py`) |
| One-page overview charts, per alternative | `outputs/charts/` (a1 … a4) | `analysis/07_overviews.py` |
| Break-even, what-if, feasibility, evidence gaps | `outputs/charts/all_alternatives/`, `outputs/tables/impact_*`, `feasibility_approval_paths.csv` | `analysis/04_impact.py` |
| A4 allocation by city; A4 housing what-if | `outputs/tables/a4_allocation_by_city.csv`, `outputs/tables/a4_housing_what_if.csv` | `analysis/04_impact.py` |
| Warehouse | `data/warehouse/` (not tracked) | `ingest/run.py`, `transform/run.py` |

## Open items

1. Enter `boe_assessed_value.csv` (optional for the forecast).
3. A2: 15 of the 30 measures from 2018 on have no city-reported figure (documents not found or not stated); finding them raises the A2 floor.
5. Find the LA CAO revenue outlook on lms.lacity.gov.
