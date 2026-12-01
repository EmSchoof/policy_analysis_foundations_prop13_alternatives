# Decisions

[← Background](00_background.md) · [README](../README.md) · Next: [Methods →](02_methods.md)

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment ·
> **A4** Housing growth allocation.

This document records *why* the model is built the way it is.

## 1. How the memo's findings became model pieces

| Memo finding | Evidence | What it became in the model |
|---|---|---|
| City revenue isn't keeping up with costs | City budgets; Brennan (2026) | **Part 1** forecasts statewide city revenue by source if nothing changes |
| Property tax is the steadier source | Dye & Reschovsky (2007); LAO (2026) | **Stability** is measured, not asserted: volatility of each revenue source (`revenue_stability.csv`) |
| Two-thirds thresholds block local measures | LAO (2014b) | **A2** is forecast from the city special taxes that won 55% to two-thirds and failed, with each city's own revenue estimate |
| Entity ownership changes escape reassessment | AB 2372, SB 259 (2016, failed) analyses | **A3** is a what-if at the revenue estimates documented for similar policies, because entity-held value and turnover are not public |
| Long-held commercial property pays far less | LAO (2016): $2.69 vs $0.87 per sq ft | Taxpayer equity (not modeled as an A3 input) |
| Cities gain little from new housing | LAO (2012b, 2016) | **A4** pays cities 0.1% of new homes' value for 10 years; by-city shares from HCD |
| The state can't absorb new costs | LAO (2026): $15B+ deficits | **Cost** is reported per alternative and against the deficit |

## 2. Approach: what is forecast, and what is a what-if

| Part | What it gives | Is it a forecast? | Reported? |
|---|---|---|---|
| **1. Status-quo forecast** | Cities' property and sales tax revenue and statewide net new housing units *if nothing changes*; stability of each revenue source | **Yes.** Built from history and tested on years the model hadn't seen. The middle forecast is "same as last year" in real terms | Yes |
| **2. Break-even targets** | What each alternative must achieve | **No.** Arithmetic from the 1% rate, the design and the memo's benchmarks | Yes |
| **3. A3 what-if** | A3 at the revenue estimates documented for similar policies | **No.** Scenarios, not predictions | Yes |
| **4. Impact simulation (A2, A4)** | Projected city revenue and state cost, from values read from public data | **Yes**, from observed history | Yes |

**Which method for which alternative:** the data decides. A2 and A4 have public data (observed measures and their
city-reported revenue; the Part 1 housing forecast and Census new-home values), so they are forecast. A3's decisive inputs
(company-owned property value, how often partial transfers happen) are not public, so A3 is a what-if.

**The dividing line:** a series goes in Part 1 only if California has 20+ years of it and it would continue
without any reform. Anything that depends on how an alternative is designed or how voters, companies or builders
respond to it goes in Parts 2–4. None of the alternatives exists in California yet, so their effects can't be
fitted to history.

**Political feasibility stays qualitative,** as in the Ontario model: the model reports each alternative's approval
path (`config.APPROVAL_PATHS`) but does not score opposition.

## 3. Data decisions

| Need | Chosen source | Why |
|---|---|---|
| City revenue by source | **State Controller** city revenues, all cities | Audited, comparable, 20+ years; includes VLF in-lieu, the precedent for A4 |
| Assessed value and the 1% levy | **BOE** Annual Report | The official statewide record |
| Statewide net new housing units | **DOF E-8 (2000–2010), E-8 (2010–2020) and E-5 (2020–2026)** | 22 years (2004–2025, from the approved FY2005 start), net of demolitions, covering the boom, the bust and the recovery. E-8 is the official revised history that replaces the pre-census E-5 reports; the editions agree on the census counts where they join. HCD starts in 2018, too short to backtest |
| Housing completions by city | **HCD** Annual Progress Reports (Gov. Code § 65400) | By-city distribution of A4's allocation |
| City tax measures and their results | **CaliforniaCityFinance.com** election reports (2009–2026) | One report per election; city rows checked against each report's own summary |
| A2 revenue per measure | **County voter information guides and city documents** | The city's own pre-election estimate, used as stated; official documents only |
| City and school share of the 1% | **BOE Publication 306** (FY 2024-25) | Official statewide split |
| Value of a new home | **Census ACS B25107**, California | Median value of homes built 2020 or later; the only California-specific series found |
| Inflation (**2026 dollars**) | **BLS CPI-U**, U.S. city average | Every dollar amount is converted to 2026 dollars (October 2026 prices) using the year it refers to: revenue series by fiscal year, city-reported amounts by election year, Census home values by survey year, documented estimates by their own year (`modeling/prices.py`) |

- **Hand-entered figures carry a source on every row;** a data check fails without one.
- **Fiscal year ends June 30.** HCD reports by calendar year; units completed in year *t* are assigned to the
  fiscal year ending June of *t* + 1 (a labeling rule).
- **Shock years** (`config.SHOCK_FYS`: Great Recession and COVID) are left out of fitting but still scored, and
  the recession years are what the stability measure's `recession_mean` reports.

## 4. Modeling decisions

| Decision | Why | Rejected alternative |
|---|---|---|
| Growth rates, not levels | Levels of trending series correlate by accident | Regressing levels |
| "Same as last year" must be beaten by 10% | ~20 yearly points can't tell a small edge from luck | Lowest in-sample error |
| **Prop 98 test as a named scenario** | It decides A3's state savings and it is close to all-or-nothing | A 0–1 range centered on 0.5 |
| **A3 changes no proportions** | The new property tax from reassessment is split in today's proportions (BOE FY 2024-25: schools 53.5%, counties 14.1%, cities 12.2%, other 20.2%); only the state's savings under Prop 98 Tests 2/3 depend on the schools' part (group decision, 2026-11-29) | Re-weighting the split toward cities or counties |
| **A4 is funded entirely by counties and special districts** | The extra 0.1% of each new home's assessed value comes out of the new home's 1% in proportion to the counties' (14.1%) and special districts' (20.2%) shares: on a $777K home, $319 from counties and $458 from districts (about 29% of each of their shares). Schools and ERAF are untouched and the state pays nothing. A4 is new revenue: it rewards new housing, and the new homes' 1% is new property tax above the base, so every local government still gains and A4 only tilts the split toward cities (group decision, 2026-11-29; an earlier outline draft's ERAF-shift wording is dropped as inequitable). Chosen because it is the form most within the client's power: a statutory change to the property tax allocation needs a majority vote and no appropriation, so it is not exposed to the budget or to the deficits | A split with the state paying 66% (about $0.6B a year by year 10), the state paying all of it, taking it from ERAF, or counties or districts alone (71% or 49% of their share). To confirm: Prop 1A's text on shifts among local agencies (LAO's 2004 analysis suggests the state may shift among non-educational agencies) and which Senate committee hears the bill |
| A2 counts only measures that reached the ballot | No data exists on measures never placed on the ballot | Guessing a "discouraged measures" effect |
| Results gated on sourced inputs | A result built on a placeholder reads as a finding | Reporting with a footnote |
| **Part 1 feeds A4** | A4's homes per year are the same "if nothing changes" housing forecast as Part 1, so the parts agree; a separate range would make the two parts unrelated | A4 units as the lowest, latest and highest year of history (it put the 2005 boom, an outlier, at the high end) |
| **A3 charts show BOE's two estimates only** | The LAO's Prop 15 estimates ($6.5B–$11.5B) stay in the tables and the what-if, but are not charted. Prop 15 (2020) failed and covered full commercial reassessment, a broader policy than A3, so charting it weakens credibility (group decision, 2026-11-29) | Charting Prop 15 as a ceiling for A3 |
| **A4 housing what-if: low and high only** | No California study measures how much housing the allocation would induce. Low = no effect (LAO, as reported by CalMatters, 2020: scant evidence); high = the gap between Bay Area cities that keep the most and least property tax (SPUR and California Forward, 2020), as an upper bound. No middle level because none has a source (group decision, 2026-11-29) | England's New Homes Bonus levels (0 / 6 / 11%), and the NMHC (2025) take-up shares: neither is a California effect |
| **One set of draws for the status quo and the alternatives** | Step 03 saves its simulated paths and step 04 runs A2, A3 and A4 on them, so each comparison is made within the same simulated futures and the added amount has its own range (group request, 2026-11-29). The status-quo series are still independent of each other because the saved errors carry no years. A3 stays a what-if: a fixed documented amount added to every world, not simulated | Separate simulations compared only at their middle estimates |
| **Overviews for non-technical readers** | One plain-words page per part, each alternative compared with doing nothing; the technical charts they replace were removed | Separate fan, tornado and table charts |
| **Documented values only** | Every input and what-if level comes from a document or data file | Chosen "small / middle / large" steps and team assumptions |
| A2 is a floor | 15 of 30 measures since 2018 have no city-reported figure; none is filled in | Applying the average to the unreported measures |
| A4 values held at completion | The 2% cap raises assessed value at most 2% a year; growth is not modeled | A real-growth assumption |
| A2 amounts used as the city stated them | It is not the model's job to second-guess city projections | Adjusting or re-estimating them |

## 5. Engineering decisions

Same stack as the final Ontario model: **uv** (environment), **dlt** (loading), **DuckDB + SQL** (`raw` → `staging`
→ `marts`, plus checks), **Nx + pnpm** (pipeline graph), **pytest + ruff + pre-commit**.

## 6. What we removed to keep the repo lean

Removed as unused or replaced (the code, tests and docs were updated together):

| Removed | Why |
|---|---|
| `sco_city_revenue_lines` and `hcd_apr_completions` resources, and the `SCO_*` and `HCD_APR_URL` constants | Empty TODO placeholders; the State Controller and HCD data are pulled by `ingest/status_quo.py` and `ingest/hcd_completions.py` |
| The `ingest-pums` target in `project.json` | Its module (`ingest/pums.py`) does not exist |
| `impact.override` | Unused; derived inputs are written by `ingest/impact_inputs.py` |
| `a4_net_new_units` (an input row) | A4's units now come from the Part 1 forecast |
| `scenarios.share_paths`, `evaluation.rmse`, `stats.spearman`, `charts.pct` | Unused (left over from the template model) |
| The unincorporated-county rows in A4's by-city table | A4's allocation goes to cities; counties' unincorporated areas were about 11% of 2025 completions |
| `marts.hcd_completions_by_city` and `outputs/tables/hcd_completions_by_city.csv` | Nothing read them: A4's by-city table reads the HCD file directly, and the statewide series is DOF's |
| The old `outputs/tables/impact_evidence_gaps.csv` | A stale file from when inputs were assumptions; the script now writes it only when an input lacks a source and deletes it otherwise |
| SVG and PDF copies of every chart (16 files) and the code that wrote them | Only the PNGs are used; `export_figures` now writes PNGs only |
| The fan charts, the exhibit 1–2 charts, the tornado charts, the A3 what-if table chart and `charts.fan_chart` / `charts.tornado_chart` / `impact.tornado` | Replaced by the one-page overviews (`analysis/07_overviews.py`); the tables behind them are kept |
| 31 unused `noqa` markers, the "skeleton" comments, and the CEDA abbreviation | Left over from earlier designs; ruff's `RUF100` rule now flags any unused `noqa` |
| Earlier: the chosen what-if levels, `impact_phases.csv`, the assumed A2 and A3 inputs, `av_annual_increase_cap` | Replaced by documented values (see the changes above) |

Overlaps kept on purpose: the exhibits read `data/status_quo/city_tax_revenue_fy.csv` (a derived file) while the warehouse reads
`sco_city_revenue_statewide.csv`; both come from the same State Controller pull, written together by `ingest/status_quo.py`.
HCD completions are kept only for A4's by-city shares; the statewide housing series is DOF's.
