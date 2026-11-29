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
| CEDA | California Elections Data Archive (local measure results) |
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
| ✓ Senate Appropriations (2016), [SB 259 (2016, failed) analysis](https://www.leginfo.ca.gov/pub/15-16/bill/sen/sb_0251-0300/sb_259_cfa_20160119_121215_sen_comm.html) | Legal entities owned property assessed at **$646 billion** (2014-15); BOE's effective assessment level for it **about 71%**; BOE assumed **1%** of entity properties reassessed a year; estimate **$26M a year**; Prop 98 savings "up to roughly 50 percent" | `a3_entity_av`, `a3_value_gap`, the low end of `a3_untaxed_transfer_rate`; the $26M is reproduced by the model as a check |
| ✓ Senate Governance and Finance (2014), AB 2372 analysis | BOE estimate **$73M a year** (method not stated); case examples only | Benchmark |
| ✓ LAO (2020), Proposition 15 ballot analysis | Full commercial reassessment: **$6.5B–$11.5B a year**, 60% local / 40% schools; property taxes overall: **about 60%** to cities, counties and special districts | A3 ceiling (benchmark) |
| ✓ LAO (2024), Proposition 5 ballot analysis | **20%–50%** more local *bond* measures would have passed at 55%; "a couple billion dollars over many years" | Brackets `a2_newly_passing_share` (bonds, not special taxes) |
| ✓ LAO (2017), Proposition 98 outlook | Test 2 or 3 operative in most years, with property tax increases "usually reducing General Fund costs dollar-for-dollar"; Test 1 in its recession scenario | The Prop 98 scenarios (`config.PROP98_SCENARIOS`) |
| ✓ HCD (2007), Jobs-Housing Balance program report | **$25M** to **104** jurisdictions for **60,806** units, **$500–$1,300 per unit**; LA received the largest award (**$3.35M**); $110M (2000) cut to $60M (2001), then eliminated | A4 precedent (`config.PRECEDENTS`): per-unit size, who benefits, durability |
| LAO (2012b), *Understanding California's property taxes* | 1% levy: $43.2B (2010-11); sample tax rate areas (cities 7–9%); the statewide split is in Figure 9, an image | `city_share` (TODO: read Figure 9) |
| Cal. Rev. & Tax. Code § 97.70; SCO city revenues | Each city's VLF in-lieu property tax | Part 1 city revenue; A4 mechanism |
| Cal. Gov. Code § 65400 | HCD APR completions by city and year | `a4_net_new_units`; Part 1; A4 government equity |
| LAO (2016), *Common claims about Prop 13* | $2.69 vs $0.87 per sq ft (new vs 20+ year owners, LA County) | Taxpayer equity; not the average gap |
| LAO (2026), fiscal outlook | Deficits of more than $15B a year from 2028-29 | Cost yardstick |
| City of Los Angeles CAO (2026) revenue outlook | LA's property and sales tax projections and gap | `city_budget_gaps.csv`; a check on Part 1. **The link no longer works:** the City Clerk moved council files to lms.lacity.gov on Oct 26, 2026 |
| ABC10 (2026); Insurance Journal (2025); City of Long Beach (2026); CalMatters (2026) | City budget gaps (Sacramento $66.2M; LA nearly $1B) | `city_budget_gaps.csv` (ABC10 blocks automated reading; fiscal year to confirm) |
| California Secretary of State (2024) | Statement of vote (Prop 5: 45%) | Feasibility evidence in the memo |
| SB 1179 (2020) bill text | A design precedent for A4 (LA County infill allocation) | Memo only |

Context only (no data the model loads): Brown (2003), whose figures date from 1999–2002 and are too old to use; Danforth (2021), LAO (1996) on Prop 218, LAO (2012a) on redevelopment, LAO
(2014) on tax increment financing, Lincoln Institute, Haveman & Sexton, League of California Cities,
CalChamber, EdSource, CSAC, Washington Examiner.

**Still needed:** CEDA measure-level results for A2 (special taxes, not bonds); the BOE Annual Report; county
assessor new-construction values for A4; BOE LEOP counts for A3's turnover under a proportional rule.

## 2. Downloaded public data

| Resource | Source | Endpoint / ID | Status |
|---|---|---|---|
| `sco_city_revenue_lines` | SCO city revenues, every California city: property tax, VLF in-lieu, sales tax, other taxes | `https://bythenumbers.sco.ca.gov/resource/` dataset `rrtv-rsj9.json` | TODO |
| `hcd_apr_completions` | HCD APR, units completed by jurisdiction and year | `https://data.ca.gov/` (TODO: dataset id) | TODO |
| `bls_observations` | BLS CPI-U, Los Angeles area, all items `CUURS49ASA0` (deflator) | `https://api.bls.gov/publicAPI/v2/timeseries/data/` | TODO |

## 3. Hand-entered official data (reference files in `data/`)

Each row carries its own `source`; the data checks fail on a row without one.

| File | What to enter | Where |
|---|---|---|
| `sco_city_revenue_statewide.csv` | All California cities' property tax, VLF in-lieu, sales tax and other taxes, by fiscal year (until the SCO API is wired) | SCO bythenumbers.sco.ca.gov |
| `boe_assessed_value.csv` | Statewide net taxable assessed value and 1% general levy, by fiscal year | BOE Annual Report statistical tables |
| `hcd_housing_completions.csv` | Units completed by jurisdiction and calendar year (until the HCD API is wired) | HCD APR data, data.ca.gov |
| `city_budget_gaps.csv` | City budget gaps, for comparison with what-if results | City budgets; the memo's news sources. One row entered (Los Angeles, approximate) |
| `acs_new_home_value.csv` | California median value of owner-occupied homes built 2020 or later, by ACS survey year (2021–2024); the source of A4's value per new home | Census ACS 1-year, table B25107 (data.census.gov). Pulled by `ingest/acs_new_home_value.py` |
| `a2/ballot_stated_revenue.csv` | The city's own estimate of annual revenue for each failed city special tax from 2018 on, with the document and link for each | County election offices' voter information guides and sample ballots; city clerks and councils. Official documents only |

## 4. Model inputs (`impact_assumptions.csv`, `impact_phases.csv`)

Replace each team assumption with data, then change its row's `status` and `source`.

| Input key | Status today | Data to replace it with | Where |
|---|---|---|---|
| `prop_tax_rate` | official | Cal. Const. art. XIII A, § 1 | — |
| `av_annual_increase_cap` | official | 2% a year maximum: Cal. Const. art. XIII A, § 2(b); Rev. & Tax. Code § 51 (lower of 2% or California CPI) | — |
| `a4_extra_share` | design | Proposed design (0.1% of assessed value) | — |
| `school_share` | **official** | 53.5% of general county property tax revenue, FY 2024-25 (BOE Publication 306, p. 17) | — |
| `city_share` | **official** | 12.2% of general county property tax revenue, FY 2024-25 (BOE Publication 306, p. 17) | — |
| `value_growth` | assumption | 2% nominal cap less inflation | Cal. Const. art. XIII A, § 2(b); BLS CPI |
| `a2_measures_per_year`, `a2_newly_passing_share` | assumption (share bracketed 20%–50% by LAO 2024, for bonds) | Local special-tax measures and their vote shares | CEDA |
| `a2_revenue_per_measure` | assumption | Revenue stated in each measure's ballot question | CEDA measure text; agency budgets |
| `a3_entity_av` | **published** | $646B (2014-15), SB 259 (2016, failed) analysis. TODO: restate in FY 2026-27 dollars | — |
| `a3_untaxed_transfer_rate` | **needs source** (only BOE's 1% assumption for SB 259 (2016, failed)) | BOE LEOP counts under a proportional rule | boe.ca.gov |
| `a3_value_gap` | **published** | 0.41 (BOE's 71% assessment level, 2014-15, SB 259 (2016, failed) analysis) | — |
| `a4_net_new_units` | assumption | HCD APR completions | data.ca.gov |
| `a4_new_unit_av` | **official** | $647,000 to $725,000 (latest $722,200): Census ACS B25107, California, homes built 2020 or later, survey years 2021–2024. Owner-reported market value of owner-occupied homes, not assessor value | — |

**Not an input, a scenario:** the Prop 98 offset (`config.PROP98_SCENARIOS`: Test 1 = 0, Tests 2/3 = 1), per LAO
(2017). TODO: check which test LAO (2026) projects for each year.

**Benchmarks (comparison only, `config.BENCHMARKS`):** LAO (2026) deficit, more than $15B a year; BOE estimates of
$26M (SB 259 (2016, failed), verified) and $73M (AB 2372); Prop 15's $6.5B–$11.5B a year. **Precedent (`config.PRECEDENTS`):** the
Jobs-Housing Balance program (HCD, 2007).

## 5. Outputs

| What | Where | Built by |
|---|---|---|
| Status-quo fan charts, revenue stability | `outputs/charts/`, `outputs/tables/revenue_stability.csv` | `analysis/03_scenarios.py` |
| Break-even, what-if, feasibility, evidence gaps | `outputs/charts/impact_*`, `outputs/tables/impact_*`, `feasibility_approval_paths.csv` | `analysis/04_impact.py` |
| A4 allocation by city | `outputs/tables/a4_allocation_by_city.csv` | `analysis/04_impact.py` (once HCD data is entered) |
| Warehouse | `data/warehouse/` (not tracked) | `ingest/run.py`, `transform/run.py` |

## Open items

1. Enter `sco_city_revenue_statewide.csv` and `boe_assessed_value.csv`, or wire `sco_city_revenue_lines`.
2. Enter `hcd_housing_completions.csv`, or wire `hcd_apr_completions`.
3. Wire `bls_observations` (needed for real dollars).
4. Pull CEDA results for A2; `a2_revenue_per_measure` unblocks A2's break-even.
5. Restate `a3_entity_av` in FY 2026-27 dollars; find the LA CAO revenue outlook on lms.lacity.gov.
