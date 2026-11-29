# Methods

[← Decisions](01_decisions.md) · [README](../README.md) · Next: [Conclusions →](03_conclusions.md)

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment ·
> **A4** Housing growth allocation.

Part A is the **data engineering**. Part B is the **data science**: the status-quo forecast and stability (B2–B3),
break-even targets and what-if scenarios (B4), and the impact simulation (B5), which is built but not reported
until its inputs are sourced.

---

## Part A: Data engineering

Code paths are relative to `prop13_model/`.

### A1. Pipeline

```mermaid
flowchart LR
  subgraph sources [California sources]
    sco[State Controller] & boe[BOE] & hcd[HCD APR] & bls[BLS CPI] & manual[data/ reference CSVs]
  end
  sources -->|dlt| raw[(DuckDB raw)]
  raw -->|SQL| staging[(staging)] -->|SQL| marts[(marts)]
  marts --> checks{data checks}
  checks -->|pass| analysis[01 EDA · 02 selection · 03 scenarios + stability]
  assumptions[(data/impact_*.csv)] --> impact[04 impact]
  analysis & impact --> final[outputs: charts · tables · models]
```

### A2. Ingestion (`src/prop13_forecast/ingest/`)

| Resource | Source | Status |
|---|---|---|
| `manual_sco_city_revenue_statewide` | `data/sco_city_revenue_statewide.csv` | Loader works; file empty |
| `manual_boe_assessed_value` | `data/boe_assessed_value.csv` | Loader works; file empty |
| `manual_hcd_housing_completions` | `data/hcd_housing_completions.csv` | Loader works; file empty |
| `manual_city_budget_gaps` | `data/city_budget_gaps.csv` | Loader works; one row |
| `sco_city_revenue_lines` | State Controller Socrata API | TODO |
| `hcd_apr_completions` | HCD APR data on data.ca.gov | TODO |
| `bls_observations` | BLS API v2 | TODO |

### A3. Transformation (`transform/sql/`)

`01_staging.sql` creates placeholder `raw` tables so the SQL runs before any source is loaded, then types each
source. `02_marts.sql` builds `marts.ca_fy_panel` (one row per fiscal year: city property tax incl. VLF in-lieu,
sales tax, other taxes, assessed value, statewide completions, real values and real log-growth) and
`marts.hcd_completions_by_city`.

### A4. Data quality (`transform/checks.py`)

Errors stop the build: duplicate years or city-years, a row with no source, negative values, gaps in the years.
Warnings: no data yet, no deflator, the 1% levy far from 1% of assessed value, outlier growth.

### A5. Input data (`data/`)

| File | Holds | Loaded by |
|---|---|---|
| `sco_city_revenue_statewide.csv` | All cities' tax revenue by source and fiscal year | dlt → `raw` |
| `boe_assessed_value.csv` | Statewide net taxable assessed value and 1% levy | dlt → `raw` |
| `hcd_housing_completions.csv` | Units completed by jurisdiction and year | dlt → `raw`; also read by `04_impact.py` |
| `city_budget_gaps.csv` | City budget gaps (comparison only) | dlt → `raw` |
| `impact_assumptions.csv` | Every alternatives-model input: low / likely / high, unit, status, source | read by the model |
| `impact_phases.csv` | When each alternative starts and reaches full scale | read by the model |

**Statuses:** `official` · `published` · `design` · `assumption`. Only the first three count as sourced.

---

## Part B: Data science

### B1. Exploratory analysis (`analysis/01_eda.py`)

Levels and real growth of each target, shock years marked, unit-root tests on growth.

### B2. Status-quo model selection (`analysis/02_variable_selection.py`)

Naive, drift and AR(1) on real log-growth, scored on the same out-of-sample years. A candidate replaces naive only
if it cuts the error by 10% with and without shock years.

### B3. Status-quo scenarios and stability (`analysis/03_scenarios.py`)

P10 / P50 / P90 for 10 years from a bootstrap of the selected model's out-of-sample errors. **Stability**
(`modeling/stability.py`) for each city revenue source: the standard deviation of real log-growth, the worst year,
and average growth in recession years (`config.RECESSION_FYS`).

### B4. Break-even targets and what-if scenarios (`modeling/impact.py`)

Both use **only sourced inputs**; anything else is listed as blocked with what it is waiting on.

| Alternative | Break-even target | What-if (one unknown) |
|---|---|---|
| **A2** | Measures that must newly pass each year to add $100M a year (**blocked:** revenue per measure) | Newly passing measures raise $L a year → local revenue in year 1 and after 10 years (measures keep collecting); no state cost |
| **A3** | $10B of added taxable value per $100M a year; **check:** at the BOE's 1% turnover the model gives $26.5M a year vs the BOE's $26M; **ceiling:** reassessing all $646B of entity property at its 41% gap gives $2.6B a year (vs Prop 15's $6.5B–$11.5B); turnover needed for $100M a year by year 10 (0.38% a year); value that gives cities $100M a year (**blocked:** city share) | Share of entity property changing hands each year (levels pending your approval) → local tax in year 1 and year 10, and state savings under Tests 2/3 |
| **A4** | Home value completed per year that gives cities $100M a year at full scale; value whose state cost reaches 1% of the deficit, per Prop 98 test | Home value completed per year → city revenue and state cost at full scale, per Prop 98 test, as a share of the deficit |

**Government equity (A4):** the 0.1% is the same everywhere, so each city's share of the allocation equals its
share of completed homes. `04_impact.py` reports the top 10 cities and their combined share from HCD data.

### B5. Impact simulation (not reported yet)

FY 2027-28 to FY 2036-37, real FY 2026-27 dollars, 20,000 draws, run once per Prop 98 scenario.

```
A2  new revenue_t   = sum over past years of (measures a year x share winning 55%-66.7% x revenue per measure)
    state cost_t    = 0
A3  added value_t   = entity value x untaxed turnover x (1 - turnover)^t x market-to-assessed gap
    local revenue_t = 1% x sum of past cohorts of added value;  city revenue_t = local revenue_t x city share
    state cost_t    = - local revenue_t x school share x Prop 98 offset          (negative = savings)
A4  city revenue_t  = 0.1% x sum over the last 10 years of (new homes x assessed value per home)
    state cost_t    = city revenue_t x Prop 98 offset          (the General Fund backfills ERAF's loss)
```

### B6. Known limitations

- **A2** counts only measures that reached the ballot; a lower threshold may also bring more measures forward.
  Special taxes may be parcel taxes (stable) or sales taxes (volatile); TODO classify CEDA measures by base.
- **A3** ignores deals restructured to avoid reassessment (lowers revenue). `a3_entity_av` ($646B) is a 2014-15
  figure in nominal dollars, not yet restated in FY 2026-27 dollars, so A3 results are understated for now.
- **A4** counts only homes assumed completed; any extra homes the incentive causes are not modeled.
- `school_share` and `city_share` are statewide averages; ERAF shares vary widely by county.
