<a id="readme-top"></a>

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/env-uv-DE5FE9)
![dlt](https://img.shields.io/badge/ingest-dlt-1F6FEB)
![DuckDB](https://img.shields.io/badge/warehouse-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Nx](https://img.shields.io/badge/orchestration-Nx-143055?logo=nx&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)

<br />
<div align="center">
  <h2 align="center">Raising Local Revenue After Prop 13: Alternatives, Forecasts &amp; What-If Model</h2>
  <p align="center">
    How could California increase local revenue after repeated Prop 13 reform failures? Break-even targets, forecasts and what-if models for four alternatives, for Senator McNerney, Chair of the Senate Revenue and Taxation Committee.
    <br />
    <em>PPD 554: Foundations of Policy Analysis · Group Policy Analysis Project · USC Price, Fall 2026</em>
    <br /><br />
    <a href="docs/03_conclusions.md"><strong>Read the conclusions »</strong></a>
    ·
    <a href="outputs/charts/">Browse the charts</a>
    ·
    <a href="https://canva.link/sfztdnf0obzkedc">Issue Brief slides</a>
    ·
    <a href="#quick-start">Run it yourself</a>
  </p>
</div>

> **Status:** the model runs end to end on sourced data (`outputs/tables/impact_evidence_gaps.csv` appears only when an input
> lacks a source: none today). The written findings are the group's; the model's results are in `outputs/`.

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#in-plain-words">In plain words</a></li>
    <li><a href="#what-this-model-does-and-doesnt">What this model does, and doesn't</a></li>
    <li><a href="#the-alternatives">The alternatives</a></li>
    <li><a href="#1-the-problem">The problem</a></li>
    <li><a href="#2-how-we-approached-it">How we approached it</a></li>
    <li><a href="#3-how-the-model-works">How the model works</a></li>
    <li><a href="#4-what-we-found">What we found</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#quick-start">Quick start</a> (technical)</li>
    <li><a href="#repository-layout">Repository layout</a> (technical)</li>
    <li><a href="#roadmap">Roadmap</a></li>
  </ol>
</details>

## In plain words

California cities are running short of money, and Prop 13 limits how they can raise it. We compared three ways to raise more local revenue with doing nothing, for Senator McNerney's committee. Each has a one-page chart that shows what it is, what it could add, who gains, who pays and who must approve it.

| | What it is | What the model shows |
|---|---|---|
| **Doing nothing** | Cities keep closing gaps with layoffs and cuts | City taxes stay flat after inflation (about $47B a year); property tax is the steadiest source |
| **A2** | Lower the vote for a city special tax from two-thirds to 55% | A small addition (about $110M a year by year 10, a floor) and no state cost |
| **A3** | Reassess company-owned property when it changes hands | A what-if: from tens of millions to about $12B a year, depending on the estimate used |
| **A4** | Give cities an extra share of the property tax from each new home | About $0.9B a year more for cities by year 10 (about +5%), no state cost; whether it adds homes is unknown |

[![If nothing changes](outputs/charts/a1_status_quo/status_quo_overview.png)](outputs/charts/a1_status_quo/status_quo_overview.png)

The overview for each alternative: [A2](outputs/charts/a2_special_tax_threshold/overview.png) · [A3](outputs/charts/a3_reassessment/overview.png) · [A4](outputs/charts/a4_housing_allocation/overview.png). Figures are from the last model run and are in 2026 dollars.

**Words used on the charts**

| Term | In plain words |
|---|---|
| **Prop 13** | The 1978 measure that caps property tax at 1% of the price a property was bought for, and limits yearly increases to 2% |
| **Assessed value** | The value the county taxes. Under Prop 13 it can be far below today's market value for a property held a long time |
| **Reassessment** | Resetting assessed value to today's market value, which raises the tax |
| **Special tax** | A tax a city puts on the ballot for a stated purpose (a sales, parcel or hotel tax). Today it needs two-thirds of voters |
| **Prop 98** | The rule that sets a minimum for school funding. It decides whether new school tax revenue lets the state spend less on schools |
| **Middle estimate and likely range** | The model runs thousands of possible futures. The *middle estimate* is the middle result; the *likely range* covers 8 in 10 of them |
| **What-if** | A result shown at figures published for similar policies, because the data needed to forecast it is not public. It is not a prediction |

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## What this model does, and doesn't

Each alternative is a way to increase local revenue, assessed on how much it raises and how stable that revenue is, how feasible it is to pass, how equitable it is, and what it costs the state. The model **forecasts** what California can measure today *if nothing changes*. For the alternatives it uses the method
the public data allows: **A2 and A4 are forecast** from observed data (city special-tax measures and their
city-reported revenue; DOF net new housing units and Census new-home values), and **A3 is a what-if**, because the data it
needs (company-owned property value, how often partial transfers happen) is not public. Every value comes from a
document or data file; none is a team assumption.

| Part | What it gives | Is it a forecast? | Reported? |
|---|---|---|---|
| **1. Status-quo forecast** | California cities' property and sales tax revenue and statewide net new housing units *if nothing changes*, with a likely range; plus how stable each revenue source is | **Yes.** Fitted to 20+ years of State Controller and DOF data, tested on years the model hadn't seen | Yes |
| **2. Break-even targets** | What each alternative must achieve, e.g. "$10B of added taxable value raises $100M a year" | **No.** Arithmetic from the 1% rate, the design and the memo's benchmarks | Yes |
| **3. A3 what-if** | A3 at the revenue estimates documented for similar policies ($26M, $73M, $6.5B, $11.5B a year), as added taxable value, city revenue and state savings | **No.** Scenarios, not predictions: A3's data is not public | Yes |
| **4. Impact simulation (A2, A4)** | Projected city revenue and the state General Fund cost, from values read from public data and the Part 1 housing forecast (Prop 98 shown as a named scenario) | **Yes**, from observed history | Yes |

## The alternatives

The status quo is the baseline: every result is what an alternative **adds** to it.

| Code | Alternative | Approval path |
|---|---|---|
| **A1** | Status quo: cities keep closing gaps through layoffs and service cuts | None |
| **A2** | Constitutional amendment: 55% voter threshold for local special taxes (from two-thirds) | Constitutional amendment: two-thirds of each house + voters |
| **A3** | Change state law to increase taxes: proportional reassessment of company-owned property (Rev. & Tax. Code § 64) | Statutory tax increase: two-thirds of each house + Governor |
| **A4** | Housing growth allocation: an incentive for new housing, which adds property tax above the base. Cities get an extra 0.1% of each new home's assessed value for 10 years, funded out of the new home's 1% by counties and special districts in proportion to their shares; schools are untouched and the state pays nothing | Statutory change to state spending or revenue allocation: majority of each house + Governor |

**Client:** Senator Jerry McNerney, Chair of the California Senate Revenue and Taxation Committee.
**Recommendation (memo):** A4 as a near-term step; build support for A3 as the longer-term reform.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## 1. The problem

California's largest cities are projecting budget deficits: revenue isn't keeping up with the cost of services.
Proposition 13 and the measures that followed it limit how cities can raise revenue, and the state, facing deficits
of more than $15 billion a year from 2028-29, has shown little ability to step in.

Reform has repeatedly failed. Voters expanded Prop 13's protections (Propositions 58, 193 and 60) and rejected
measures that would have widened local revenue capacity: Proposition 15 (2020) lost 48% to 52% and Proposition 5
(2024) lost 45% to 55%. Bills to tighten reassessment of company-owned property (SB 17, AB 2372, SB 259 of 2016) died
in the Legislature. This project asks which alternatives could still **increase local revenue**, how much, and at
what cost, for a client who can move legislation but not rewrite the constitution alone.

**Learn more:** [Background](docs/00_background.md) covers the assignment, the client and each alternative.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## 2. How we approached it

- **Two separate questions.** First, what happens to city revenue and housing *if nothing changes*, and how stable
  is each revenue source? Then, what would each alternative have to achieve, and what follows if it does?
- **California data only.** Every dataset is a California source or a federal one filtered to California.
- **Only what's known.** A result is reported only when every number behind it has a source.
- **The Prop 98 test is a scenario, not a range.** It decides A3's state savings only, and it is close to
  all-or-nothing, so A3's savings are shown under each test.
- **Political feasibility stays qualitative.** The model reports each alternative's approval path; opposition is
  assessed in the memo.

**Learn more:** [Decisions](docs/01_decisions.md) explains each choice. [Sources](docs/04_sources.md) lists every
data source and where it lives in the repo.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## 3. How the model works

1. **Gather and check the data.** Reference figures load from `data/` and are checked for errors before use.
2. **Forecast "if nothing changes," and measure stability.** Each status-quo series is backtested on years the model hadn't seen. A
   model is kept only if it beats "same as last year" by 10%. The forecast gives a low, likely and high outcome.
3. **Set a break-even target for each alternative.** These come from the 1% rate, the proposal's design and the
   memo's benchmarks (e.g. the $15B deficit). They are targets, not forecasts.
4. **Show the A3 what-if.** A3's data is not public, so it is shown at the revenue estimates documented for similar
   policies. These are scenarios, not predictions.
5. **Forecast A2 and A4**, run on the same draws as the status quo. Step 3 saves its simulated futures and the alternatives are run on them, so each comparison with doing nothing is made within the same futures and shows a likely range. A3 stays a what-if.
6. **Build one overview page per part** in plain words (`analysis/07_overviews.py`).

   *Step 5 detail:* Their inputs are read from public data: A2 from the 15 failed city special taxes (2018 on)
   with a city-reported revenue; A4 from the Part 1 housing forecast (DOF net new units) and the Census median value of new homes. A result is
   reported only when every input has a source.

**Learn more:** [Methods](docs/02_methods.md) has the formulas and the data-engineering detail.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## 4. What we found

> The model's results are in `outputs/` and laid out in [Conclusions](docs/03_conclusions.md); the written findings
> are the group's.

[![If nothing changes](outputs/charts/a1_status_quo/status_quo_overview.png)](docs/03_conclusions.md)

Each alternative has a one-page overview against doing nothing: [A2](outputs/charts/a2_special_tax_threshold/overview.png) · [A3](outputs/charts/a3_reassessment/overview.png) · [A4](outputs/charts/a4_housing_allocation/overview.png).

[![What each alternative must achieve](outputs/charts/all_alternatives/impact_break_even.png)](docs/03_conclusions.md)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contact

**[University of Southern California, Sol Price School of Public Policy](https://priceschool.usc.edu/)**\
**Course:** PPD 554 Foundations of Policy Analysis, Group 3: Economic Opportunity, Taxes, and Social Welfare\
**Group Members:** Ivy Camunas, Mirna Ezquivel, Benjamin O'Connor, Emily Schoof\
**Client:** Chair, California Senate Revenue and Taxation Committee\
**License:** [MIT](LICENSE), copyright Emily Schoof

---

*The sections below are for people running or changing the code.*

## Quick start

Everything that runs lives in `prop13_model/`; run commands from there.

**Prerequisites:** `brew install uv node pnpm`.

```bash
cd prop13_model && uv sync --all-extras && pnpm install && uv run pre-commit install
```

| Goal | Command (from `prop13_model/`) |
|---|---|
| Lint + tests | `pnpm nx run-many -t lint test` |
| Rebuild every chart from data already loaded | `pnpm nx run prop13-forecast:report` |
| End to end: checks → fresh data → every chart | `pnpm nx run prop13-forecast:e2e` |
| Add a new analysis step | `pnpm nx g @prop13/pipeline-plugin:stage <name> --dependsOn=select` |
| Without Node | `uv run python analysis/04_impact.py` (each step runs on its own) |

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Repository layout

The top level is for readers; everything that runs is in one folder.

```
policy_analysis_foundations_prop13_alternatives/
├── README.md · LICENSE           start here · MIT
├── docs/                         00 background · 01 decisions · 02 methods · 03 conclusions · 04 sources
├── outputs/                      what the model produces
│   ├── charts/                   deliverable PNGs, one folder per alternative (a1 … a4, all_alternatives)
│   ├── tables/                   charted numbers + analysis-ready marts as CSV
│   └── models/                   fitted status-quo models (JSON)
├── data/                         what goes in (see data/README.md)
│   ├── impact_assumptions.csv    the alternatives model's inputs, each with its source (shared)
│   ├── reference/                State Controller city list (shared)
│   ├── status_quo/               Part 1: city revenue, CPI, DOF housing estimates, assessed value, budget gaps
│   ├── a2/                       A2: city special-tax measures and their city-reported revenue
│   ├── a4/                       A4: HCD completions by city, Census new-home value, SPUR permits (housing what-if)
│   └── warehouse/                DuckDB built by the pipeline (not tracked)
└── prop13_model/                 the model: code, pipeline steps and tooling
    ├── src/prop13_forecast/
    │   ├── config.py · db.py     settings (single source of truth) + DuckDB → numpy
    │   ├── ingest/               dlt sources, the reusable converters (pdf · api · csv · xlsx tables), data pulls
    │   ├── transform/            SQL staging → marts, data-quality checks
    │   ├── modeling/             features · evaluation · selection · model · scenarios · stability · stats ·
    │   │                         prices · status_quo_units · impact · housing_what_if · cost_splits · exhibits
    │   ├── reporting/            charts · overviews · export
    │   └── tests/                pytest
    ├── analysis/                 pipeline steps: 01 EDA → 02 selection → 03 scenarios · 04 impact · 05 exhibits ·
    │                             07 overviews; 06 cost splits (side analysis, run on its own)
    ├── tools/pipeline-plugin/    Nx generator for new analysis steps
    └── pyproject.toml · uv.lock · package.json · pnpm-workspace.yaml · nx.json · project.json
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Roadmap

- [x] Four-part architecture: status-quo forecast, break-even targets, A3 what-if, gated A2/A4 impact simulation
- [x] Alternatives matched to the final memo (A2 55% threshold, A3 proportional reassessment, A4 housing allocation)
- [x] Prop 98 test as a named scenario; approval paths as a feasibility table
- [x] Filled `hcd_housing_completions.csv` (HCD APR Table A2, 2018–2025), `acs_new_home_value.csv` (Census ACS) and `dof_net_new_housing_units.csv` (DOF E-8 and E-5, 2004–2025)
- [x] City and school property tax shares from BOE Publication 306 (FY 2024-25)
- [x] A2 data: failed city special taxes since 2009 and city-reported revenue for the 30 measures since 2018
- [x] A3 reworked to a what-if at documented estimates; A2 and A4 reworked to forecasts; no team assumptions remain
- [ ] Enter `sco_city_revenue_statewide.csv` and `boe_assessed_value.csv`, or wire the API sources in `ingest/sources.py`
- [ ] Find city-reported revenue for the 15 measures since 2018 with no figure (raises the A2 floor)
- [ ] One model run to regenerate the outputs
- [ ] Write the conclusions (the model results are ready)
