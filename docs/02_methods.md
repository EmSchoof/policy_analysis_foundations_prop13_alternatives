# Methods

[← Decisions](01_decisions.md) · [README](../README.md) · Next: [Conclusions →](03_conclusions.md)

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment ·
> **A4** Housing growth allocation.

Part A is the **data engineering**. Part B is the **data science**: the status-quo forecast and stability (B2–B3),
break-even targets and the A3 what-if (B4), and the A2 and A4 impact simulation (B5). **Method by data:** where the data is public (A2, A4) the model forecasts it;
where it is not (A3) the model shows a what-if at documented estimates. Every value comes from a document or data
file with its source; nothing is a team assumption.

---

## Part A: Data engineering

Code paths are relative to `prop13_model/`.

### A1. Pipeline

```mermaid
flowchart LR
  subgraph sources [California sources]
    sco[State Controller] & boe[BOE] & hcd[HCD APR] & dof[DOF E-8/E-5] & bls[BLS CPI] & manual[data/ reference CSVs]
  end
  sources -->|dlt| raw[(DuckDB raw)]
  raw -->|SQL| staging[(staging)] -->|SQL| marts[(marts)]
  marts --> checks{data checks}
  checks -->|pass| analysis[01 EDA · 02 selection · 03 scenarios + stability]
  assumptions[(data/impact_*.csv)] --> impact[04 impact]
  analysis & impact --> overviews[07 overviews]
  analysis & impact --> final[outputs: tables · models]
  overviews --> charts[outputs: charts]
```

### A2. Ingestion (`src/prop13_forecast/ingest/`)

| Resource | Source | Status |
|---|---|---|
| `manual_sco_city_revenue_statewide` | `data/status_quo/sco_city_revenue_statewide.csv` | Written by `ingest/status_quo.py` from the State Controller pull in `data/status_quo/` |
| `manual_boe_assessed_value` | `data/status_quo/boe_assessed_value.csv` | Loader works; file empty |
| `manual_hcd_housing_completions` | `data/a4/hcd_housing_completions.csv` | Filled by `ingest/hcd_completions.py` (HCD APR Table A2, 2018–2025); by-city shares for A4 |
| `manual_dof_net_new_housing_units` | `data/status_quo/dof_net_new_housing_units.csv` | Filled by `ingest/dof_housing.py` from the DOF E-8 (2000–2010), E-8 (2010–2020) and E-5 workbooks (2004–2025); the statewide housing series |
| `manual_acs_new_home_value` | `data/a4/acs_new_home_value.csv` | Filled by `ingest/acs_new_home_value.py` (Census ACS B25107) |
| `manual_city_budget_gaps` | `data/status_quo/city_budget_gaps.csv` | Loader works; one row |
| `bls_observations` | BLS CPI-U, U.S. city average, from `data/status_quo/` | Loaded from the saved BLS pull |

**Reusable converters** (one process per kind of source; each source then needs only a small spec module):
`pdf_tables.py` (PDF to CSV; downloads to a temporary folder and deletes them), `api_tables.py` (OData, Socrata and
JSON APIs to CSV or JSON), `csv_tables.py` (stream a large remote CSV and sum columns by group), `table_io.py`
(shared writers). Each pull writes a `_source.json` or `_checks.csv` beside the data.

### A3. Transformation (`transform/sql/`)

`01_staging.sql` creates placeholder `raw` tables so the SQL runs before any source is loaded, then types each
source. `02_marts.sql` builds `marts.ca_fy_panel` (one row per fiscal year: city property tax incl. VLF in-lieu,
sales tax, other taxes, assessed value, statewide completions, real values and real log-growth). Real dollars use the fiscal-year average CPI-U, expressed in October 2026 prices.

### A4. Data quality (`transform/checks.py`)

Errors stop the build: duplicate years or city-years, a row with no source, negative values, gaps in the years.
Warnings: no data yet, no deflator, the 1% levy far from 1% of assessed value, outlier growth.

### A5. Input data (`data/`)

Shared files sit directly in `data/`; each part of the analysis has its own folder (paths are in `config.py`).

| Folder | Holds |
|---|---|
| `data/` (shared) | `impact_assumptions.csv` (every alternatives-model input) and `reference/` (the State Controller city list) |
| `data/status_quo/` | Part 1: city revenue and the warehouse revenue file, BLS CPI-U, assessed value, city budget gaps, DOF housing estimates (E-8, E-5 and the net new units file) |
| `data/a2/` | A2: city tax measures from the election reports, and the city-reported revenue of each failed special tax |
| `data/a4/` | A4: HCD housing completions by city and year, Census new-home value, SPUR permits by property-tax share (housing what-if) |
| `data/warehouse/` | The DuckDB warehouse (not tracked) |

| File | Holds | Loaded by |
|---|---|---|
| `sco_city_revenue_statewide.csv` | All cities' tax revenue by source and fiscal year | dlt → `raw` |
| `boe_assessed_value.csv` | Statewide net taxable assessed value and 1% levy | dlt → `raw` |
| `hcd_housing_completions.csv` | Units completed by jurisdiction and year (gross, 2018 on) | dlt → `raw`; also read by `04_impact.py` |
| `dof_net_new_housing_units.csv` | Statewide net new housing units by year, 2004–2025 (DOF) | dlt → `raw`; Part 1 housing series (which A4 then uses) |
| `city_budget_gaps.csv` | City budget gaps (comparison only) | dlt → `raw` |
| `acs_new_home_value.csv` | California median value of homes built 2020 or later, ACS 2021–2024 | read by `ingest/` and documented in the input row |
| `spur_permits_by_property_tax_share.csv` | Bay Area homes permitted a year (2015–2018) by thirds of cities ranked by property-tax share (SPUR and California Forward, 2020) | `modeling/housing_what_if.py`, read by `04_impact.py` |
| `status_quo/` | Statewide city revenue by source, BLS CPI-U and the real-dollar series that feed Part 1 | `ingest/status_quo.py` |
| `a2/` | City measures from 25 election reports (`city_tax_measures.csv`), checks, and each failed special tax's city-reported revenue (`ballot_stated_revenue.csv`) | `ingest/a2_measures.py`; read for A2's inputs |
| `impact_assumptions.csv` | Every alternatives-model input: low / likely / high, unit, status, source | read by the model |

**Statuses:** `official` · `published` · `design` · `assumption`. Only the first three count as sourced. No row
is an `assumption` today, and new rows must come from a document or data file.

---

## Part B: Data science

### B1. Exploratory analysis (`analysis/01_eda.py`)

Levels and real growth of each target, shock years marked, unit-root tests on growth.

### B2. Status-quo model selection (`analysis/02_variable_selection.py`)

Naive, drift and AR(1) on real log-growth, scored on the same out-of-sample years. A candidate replaces naive only
if it cuts the error by 10% with and without shock years.

### B3. Status-quo scenarios and stability (`analysis/03_scenarios.py`)

P10 / P50 / P90 for 10 years from a bootstrap of the selected model's out-of-sample errors (tables only; the charts are built by `07_overviews.py`). **Stability**
(`modeling/stability.py`) for each city revenue source: the standard deviation of real log-growth, the worst year,
and average growth in recession years (`config.RECESSION_FYS`).

### B4. Break-even targets and the A3 what-if (`modeling/impact.py`)

Each alternative is assessed in the way its data allows. **A2 and A4 are forecast** from public data (observed
history sets each input's low / likely / high). **A3 is a what-if**, because the data it needs (company-owned
property value, how often partial transfers happen) is not public. Everything uses **only sourced inputs**.

| Alternative | Break-even target | Method |
|---|---|---|
| **A2** | Measures that must newly pass each year, for 10 years, to add $100M a year by year 10 (revenue accumulates, so this is about 2.8 a year) | Forecast (B5) from the 14 city special taxes since 2018 that got 55% to under two-thirds yes and have a city-reported revenue |
| **A3** | $10B of added taxable value per $100M a year; value that gives cities $100M a year | What-if at the documented revenue estimates: $26M (BOE, SB 259 (2016, failed)), $73M (BOE, AB 2372), and the LAO's $6.5B and $11.5B for Prop 15 (kept in the tables, not charted: Prop 15 failed and covered full commercial reassessment, a broader policy) → added taxable value at the 1% rate, then split in today's proportions (schools 53.5%, counties 14.1%, cities 12.2%, other 20.2%; A3 changes no one's share), with the state's savings under Tests 2/3 equal to the schools' part |
| **A4** | Home value completed per year that gives cities $100M a year at full scale | Forecast (B5): units per year are the Part 1 housing forecast; value is the Census median value of homes built 2020 or later; no state cost |

**Government equity (A4):** the 0.1% is the same everywhere, so each city's share of the allocation equals its
share of completed homes. `04_impact.py` reports the top 10 cities and their combined share from HCD data (unincorporated
county areas left out). The cost side of government equity is what counties and special districts give up (B5).

### B5. Impact simulation (A2 and A4)

Years 1 to 10 after implementation (no start date is assumed), 20,000 draws. All dollar amounts are in 2026 dollars:
each city's own estimate is converted from its election year, Census home values from their survey year, and the
A3 estimates from their own year, with the CPI-U (`modeling/prices.py`). A4 values are held at their value at completion (the 2% cap would raise them at most 2% a year).

```
A2  new revenue_t   = sum over past years of (measures a year x city-reported revenue per measure)
    state cost_t    = 0
A4  city revenue_t  = 0.1% x sum over the last 10 years of (net new units x median new-home value)
                       net new units = the Part 1 status-quo housing forecast (analysis/02-03), year 1 is FY2026
                       (observed: 115,165 homes, DOF calendar 2025), years 2 to 10 are the simulated FY2027 to FY2035
    counties give up_t  = city revenue_t x county share / (county share + other share)
    districts give up_t = city revenue_t x other share  / (county share + other share)
                       (carved from the new home's 1% in proportion; schools and ERAF are untouched)
    state cost_t    = 0
    new property tax from the new homes = 1% x all new homes' value (above the base)
                       cities get 12.2% of it plus the allocation; counties and districts keep their shares
                       less what they give up (so they still gain); schools keep their 53.5%
```

A3 is not simulated; see B4.

**Inputs with a range** (`impact_assumptions.csv`, low / mode / high). A2's measures per year are a triangular draw (0.5 / 1.66 / 2.0: 14 measures over the 8.41 years from June 2018 to November 2026; low and high from the two-year cycles). Each year, each draw gets a Poisson number of new measures at that rate, and every measure has its own revenue, resampled from the 14 sourced amounts ($0.13M to $22.5M, 2026 dollars). Resampling gives the sample mean of $5.6M per measure. A triangular distribution with the same low, mode and high has a mean of $8.7M, so it was not used. The tax shares, the 1% rate and A4's 0.1% are fixed, so they add no spread. A4's new-home value is triangular ($777K / $777K / $836K). The ranges are the sourced minimum, middle and maximum, not a fitted distribution.

**A4 housing what-if** (`modeling/housing_what_if.py`, table `a4_housing_what_if.csv`). Two bounds on the extra homes the allocation might cause, on top of the Part 1 forecast: low = none; high = forecast × (r − 1), where r = homes permitted a year in the top third of Bay Area cities by property-tax share ÷ the bottom third (SPUR and California Forward, 2020: 7,636.5 ÷ 3,398.5 = 2.25). No middle level has a source, so none is shown. The allocation is proportional to homes built, so the high case scales it by r. The high case is an upper bound from a comparison across cities, not an effect.

### B5b. Exploratory: who could bear A4's cost (`analysis/06_cost_splits.py`, not part of `report`)

A4 is funded entirely by counties and special districts (B5). This side analysis asks what changes if the cost is
split differently between the state, counties and special districts. For every split on a 10% grid, and for a few
named splits, it reports what each payer bears in dollars and against its own yardstick: the state against the LAO
deficit, counties and districts against their statewide property tax revenue (BOE, FY 2024-25, in 2026 dollars) and
against their take of the new homes' own tax. It also sweeps the state's share from 0 to 100%, and it **solves for the most even
split**: the one in which every payer bears the same share of its own base (about 29% state, 29% counties, 42%
districts). Schools play no part in any split. It describes burdens only: political feasibility cannot be scored
from data. Run with `pnpm nx run prop13-forecast:cost_splits`; it writes
`outputs/tables/a4_cost_splits.csv` and `outputs/charts/a4_housing_allocation/cost_splits.png`.

### B5c. Shared draws and the overview charts

**Shared draws** (`modeling/worlds.py`). `03_scenarios.py` saves the 20,000 simulated status-quo paths to `data/warehouse/status_quo_paths.npz` (not tracked); `04_impact.py` reads them, so draw *i* is one world. A4's housing paths are those paths. For each alternative `04_impact.py` writes `outputs/tables/impact_paired_by_year.csv`: the status quo, the status quo with the alternative, and the difference, each as P10 / P50 / P90, computed draw by draw (A2: all city taxes, with other taxes held at the latest year; A4: city property tax at the low and high housing cases, and new homes; A3: see B4, a fixed what-if amount added in every world, so its range is the status quo's only). Run 03 before 04.

**Overview and comparison charts** (`analysis/07_overviews.py`, `reporting/overviews.py`). Built only from the tables the other steps write, in plain words.

- **Overview page, one per alternative:** two panels. The revenue chart draws doing nothing and that alternative only. The scorecard holds who must approve it, what it could add, cost to the state, how steady the money is, and who gains and who pays. The status-quo page shows doing nothing (city taxes, history and forecast, with the history's trend as a dashed reference line) and the scorecard for each alternative.
- **Comparison chart, one per alternative (used in the conclusions):** two panels: (1) who gains and who pays in year 10, with each payer's share of its own property tax base where that applies, and (2) the revenue chart (doing nothing and that alternative only). The per-city average is in the note under panel 1.
- **Extra revenue per city** = the statewide extra for cities divided by 483, the cities in the State Controller's list (`data/reference/california_cities_sco.csv`, those whose last fiscal year is the latest). It is an average, not what a typical city would receive.
- **Scales:** each chart's y-axis is sized to its own data, so small effects are not squashed by a larger alternative's axis. Compare the size of each alternative by its labels, not by the height of the lines across pages. The revenue chart sizes its y-axis to the alternative it shows.
- **What the lines and shading mean:** the line is the median (50th percentile) of the 20,000 simulated futures, and the shaded area is the 10th to 90th percentile, so 8 in 10 simulated futures land inside it in each year. A3 has no shading: it is a fixed what-if, drawn dashed, with hatched bars.
- **No one-city benchmark:** every line is a statewide total, so a single city's budget gap is not drawn on them (a different scale).

### B6. Known limitations

- **Shared draws, but the three status-quo series are independent of each other.** Step 03 saves the simulated paths (property tax, sales tax, housing) and step 04 runs A2, A3 and A4 on those same draws, so what an alternative adds is measured within each simulated future. The saved model errors carry no year labels, so the model cannot say that a housing boom and a tax boom come together; property tax, sales tax and housing are drawn independently of each other.

- **A2 rests on 14 measures.** Its revenue spread comes from resampling those 14 amounts, so the 10th to 90th percentile range is only as good as that sample: one or two large measures (Fresno, Pasadena) make up much of the total. Adding measures as they are reported would narrow it. Dropping the two largest would roughly halve the average amount per measure (from $5.6M to about $2.8M).
- **A2** is a floor: 16 of the 30 measures since 2018 add nothing: 15 have no city-reported figure, and a 2024 renewal is excluded. It counts only
  measures that reached the ballot; a lower threshold may also bring more measures forward. City estimates are used
  as stated and converted to 2026 dollars. Each measure is tagged by tax type (sales, parcel, hotel, cannabis).
- **A3** is a what-if at estimates documented for similar policies (2014–2020); it is not a forecast of A3. The charts show BOE's two estimates in 2026 dollars: $36.6M and $104.1M for all local governments, with the cities' share of each ($4.5M and $12.7M a year). The Prop 15 estimates are in the tables only.
- **A4 and the new homes' tax.** The new homes' 1% (about $9.2B a year statewide by year 10) is paid whether or not A4 passes, so it is not an A4 gain. A4 only changes how that tax is split: cities gain the 0.1% allocation, and counties and special districts give it up. The city's regular 12.2% share of the new tax (about $1.1B a year by year 10) is therefore left out of the A4 comparison. But the status-quo city property tax forecast is flat in real terms and does not include growth from new homes. Doing nothing therefore understates city property tax if the housing forecast holds. Adding that growth would raise the status-quo baseline, not the A4 gain.
- **A4**'s headline figures count only the homes in the Part 1 forecast. Extra homes the incentive might induce appear only in the low/high what-if (B5), whose high case is an upper bound from a cross-city comparison in the Bay Area, not a California-wide effect (LAO, 2016 and 2020 find limited evidence that fiscal incentives change land use). HCD completions (used only for by-city shares) are gross
  (demolitions not subtracted) and omit jurisdictions that did not file. New-home value is owner-reported for
  owner-occupied homes (Census ACS), not an assessor value.
- **The shaded areas show only the spread the model puts in.** A4's is narrow because most of its inputs are fixed; the real unknowns (whether cities approve more homes, how the law works in practice) sit outside it, in the low/high cases.
- **A2** adds each year's new measures on top of earlier ones with no growth and no end date, and assumes a lower threshold does not change how many measures reach the ballot. Its spread comes mostly from one wide input, the revenue per measure (14 data points).
- **A3 is not comparable in size with A2 and A4.** It is a fixed amount in every year, taken from bills of a different design (SB 259, AB 2372), while A2 and A4 are simulated from public data. The state saving assumes Prop 98 passes the school share through dollar for dollar (Tests 2 and 3); under Test 1 it is $0, and which test applies is not known.
- **Per-city figures are averages** (statewide extra / 483 cities). A4 follows each city's new homes (the 10 biggest builders get 36%, Los Angeles alone 17.7%) and A2 reaches only cities that pass a tax, so the typical city gets much less than the average.
- **Timing:** every alternative starts in FY2026 and is fully in force; real approval and phase-in would delay it. Doing nothing is "same as last year", so it assumes no trend and no recession beyond what the replays contain.
- **Approval paths** are reported, not modeled. A2 follows art. XVIII, § 1 and A3 art. XIII A, § 3. For A4 (art. IV, § 8, simple majority + Governor) the effect of art. XIII, § 25.5 (Prop 1A, 2004), which limits changes to how property tax is divided among local agencies, has not been checked.
- `school_share` and `city_share` are statewide averages; the split of the 1% varies widely by county.

---

## Part C: Reading the results

### C1. How the numbers are built

Each number comes from a short calculation on published data. Every input has a source (see the sources page).

**Doing nothing.** The model assumes next year looks like last year, then replays the next ten years 20,000 times with good and bad years like those the model has missed before.

**A2: 55% threshold.** Since 2018, 14 city special taxes got between 55% and two-thirds of the vote and had a city-reported yearly amount (a 2024 renewal is excluded). The model assumes cities keep placing about that many measures a year (0.5 to 2.0, most likely 1.66) at amounts like those 14 (from $0.13M to $22.5M a year). Each year's new revenue stacks on the earlier years'.

**A3: proportional reassessment (what-if).** There is no public data to forecast it. The model takes the Board of Equalization's two estimates for similar bills ($36.6M and $104.1M a year for all local governments, in 2026 dollars) and gives cities their 12.2% share ($4.5M and $12.7M). It is the same amount every year.

**A4: housing growth allocation.** For each new home built, a city gets 0.1% of the home's assessed value a year for 10 years. The model uses the forecast number of new homes (about 114,000 a year) and a median new-home value of $777K. The high case assumes the incentive adds homes, up to 2.2 times as many, based on a study of Bay Area cities.

**Per city.** The statewide extra divided by 483 cities.

<br />

### C2. What could make these numbers wrong

- **The shaded areas show only the uncertainty the model includes.** They do not cover whether cities would really approve more homes, or how a law would work in practice.
- **Doing nothing may be understated.** The status-quo forecast is flat in real terms and does not add growth from new homes. If housing keeps growing, cities' regular share of the new homes' tax (about $0.11B a year, about $1.1B by year 10 in the middle case) would be extra baseline revenue. That would raise the baseline, not the A4 gain. The model does not separate it from the historical trend, so it is not added.
- **A3 is not directly comparable with A2 and A4.** A2 and A4 are built from public data. A3 is a fixed what-if from earlier bills, so its small size reflects the estimate used, not proof that it is a weaker policy.
- **A2 is a floor and rests on 14 measures.** One large measure changes the answer a lot.
- **A4 depends on how many homes get built and what they are worth.** Net new homes fell from 205,000 a year (fiscal 2006) to about 40,000 (fiscal 2012), and A4 would fall with it. The home value is a Census median, which is probably high for apartments.
- **Per-city numbers are averages.** A few cities (Los Angeles alone receives 17.7% of A4) get most of the money, and A2 helps only cities that pass a tax.
- **Everything starts in FY2026 and takes full effect at once.** Real approval and phase-in would take longer.
- **How each alternative gets approved is reported, not modeled.** One check on A4's path is still open.

