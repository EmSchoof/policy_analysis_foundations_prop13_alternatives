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

> **Status:** the model runs end to end on sourced data. The written findings are the group's; the model's results are in `outputs/`.

<br />

<details>
  <summary>Table of Contents</summary>
  <ol>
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

<br />

> **What this model does, and doesn't.**
>
> It compares three ways to raise local revenue with *doing nothing*.
>
> It **forecasts** what California can measure today if nothing changes.
>
> For the alternatives it uses the method the public data allows:
>
> - **A2 and A4 are forecast** from observed data.
> - **A3 is a what-if**, because its data is not public.
>
> Every number comes from a document or data file. None is a team assumption.

| Part | What it gives | Is it a forecast? | Reported? |
|---|---|---|---|
| **1. Status-quo forecast** | City property and sales tax and new homes if nothing changes, with the range 8 in 10 simulated futures fall in; how steady each source is | **Yes.** Built from 20+ years of city data and tested on years it hadn't seen. The middle forecast is "same as last year" in real terms, with a range from past misses | Yes |
| **2. What-ifs (A3, part of A4)** | Scenarios built on estimates documented for similar policies | **No.** Scenarios sourced by economists, not predictions | Yes |
| **3. Impact simulation (A2, part of A4)** | Projected city revenue and state cost, from public data | **Yes**, from observed history | Yes |

<br />

## The alternatives

The status quo is the baseline. Every result is what an alternative **adds** to it.

| Code | Alternative | In one sentence | Approval path |
|---|---|---|---|
| **A1** | Status quo | Cities keep closing gaps with layoffs and cuts. | None |
| **A2** | 55% threshold | Lower the vote a city special tax needs, from two-thirds to 55%. | Two-thirds of the Legislature + voter majority |
| **A3** | Proportional reassessment | Reassess company-owned property in proportion to the share that changes hands. | Two-thirds of the Legislature + Governor's signature |
| **A4** | Housing growth allocation | Cities get an extra 0.1% of each new home's assessed value for 10 years, paid out of counties' and special districts' shares of the new home's tax. | Simple majority of the Legislature + Governor's signature |

**Client:** Senator Jerry McNerney, Chair of the California Senate Revenue and Taxation Committee.

**Recommendation (memo):** A4 as a near-term step. Build support for A3 as the longer-term reform.

<br />

[![If nothing changes](outputs/charts/a1_status_quo/overview.png)](docs/03_conclusions.md)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<br />

## 1. The problem

California's largest cities are projecting budget deficits. Revenue isn't keeping up with the cost of services.

- Prop 13 and the measures after it limit how cities can raise revenue.
- The state faces deficits of more than $15 billion a year from 2028-29 and has shown little ability to step in.
- Reform keeps failing. Voters rejected Proposition 15 (2020, 48% to 52%) and Proposition 5 (2024, 45% to 55%). Bills on company-owned property died in the Legislature.

**The question:** which alternatives could still **increase local revenue**, how much, and at what cost, for a client who can move legislation but cannot rewrite the constitution alone?

**Learn more:** [Background](docs/00_background.md) covers the assignment, the client and each alternative.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<br />

## 2. How we approached it

- **Two separate questions.** What happens if nothing changes? Then, what does each alternative add?
- **California data only.** Every dataset is a California source, or a federal one filtered to California.
- **Only what's known.** A result is reported only when every number behind it has a source.
- **Prop 98 is a scenario, not a range.** It decides A3's state savings, so A3 is shown under each test.
- **Feasibility stays qualitative.** The model reports each approval path. Opposition is assessed in the memo.

**Learn more:** [Decisions](docs/01_decisions.md) explains each choice. [Sources](docs/04_sources.md) lists every data source.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<br />

## 3. How the model works

> **What is a "simulation" (Monte Carlo)?**
> Nobody can predict next year's revenue exactly, so the model does not give one answer.
> It replays the next ten years **20,000 times**. Each replay adds realistic good and bad years, based on how far the model's own past forecasts missed.
> The **median** (middle result) is the middle of those 20,000 replays: half land above it, half below. The **shaded area** on the charts is where 8 in 10 of them land in each year (1 in 10 above, 1 in 10 below).
> "Doing nothing" and each alternative are run on the **same** replays, so the gap between them is what the alternative adds, in the same future.

<br />

1. **Gather and check the data.** Figures load from `data/` and are checked before use.
2. **Forecast "if nothing changes".** Each series is tested on years the model hadn't seen. A model is kept only if it beats "same as last year" by 10%.
3. **Set a break-even target** for each alternative, from the 1% rate, the design and the memo's benchmarks. These are targets, not forecasts.
4. **Show the A3 what-if** at the revenue estimates documented for similar policies.
5. **Forecast A2 and A4 on the same simulated futures as the status quo**, so each comparison shows what the alternative adds and the range 8 in 10 simulated futures fall in.
6. **Build one overview page per part** in plain words.

**Learn more:** [Methods](docs/02_methods.md) has the formulas and the data-engineering detail.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<br />

## 4. What we found

> The model's results are in `outputs/` and laid out in [Conclusions](docs/03_conclusions.md). The written findings are the group's.

**Bottom line (the model's results, year 10, 2026 dollars):** A4 is the only alternative with a sized, state-cost-free result that needs only a majority vote. A3 is a what-if with small city estimates and the hardest approval path. A2 adds little.

| Alternative | What it adds | Cost to the state | Who must approve |
|---|---|---|---|
| **A2** | About $74M a year (a floor; range $30M to $130M), +0.16% of city taxes | $0 | Two-thirds of the Legislature + voter majority |
| **A3** (what-if) | $4.5M to $12.7M a year for cities, from BOE's two estimates | Saves the state $20M to $56M a year under Prop 98 Tests 2 and 3 (from the all-local estimates) | Two-thirds of the Legislature + Governor's signature |
| **A4** | About $915M a year more for cities (+1.9% of all city taxes; about 5% of city property tax) | $0 | Simple majority of the Legislature + Governor's signature |

**Also worth knowing**

- **A2 is a floor.** 15 of the 30 measures since 2018 have no city-reported amount, and a 2024 renewal is excluded because it adds no new revenue.
- **A3 is not forecast.** Company-owned property value and partial-transfer counts are not public.
- **A4 and housing.** Whether it adds homes is unknown. It is shown as none (low) or up to 2.2 times the homes (high, an upper bound).
- **Equity.** The 10 biggest builders would get 36% of A4's extra. A2 and A3 equity is not measured yet.

**One-page charts.** Each alternative has an overview page with two panels: the revenue chart (doing nothing and that alternative only) and who gains and who pays in year 10. The status-quo page shows doing nothing and the scorecard of who must approve each alternative. Overviews: [Status quo](outputs/charts/a1_status_quo/overview.png) · [A2](outputs/charts/a2_special_tax_threshold/overview.png) · [A3](outputs/charts/a3_reassessment/overview.png) · [A4](outputs/charts/a4_housing_allocation/overview.png)

**Housing.** The status-quo housing forecast, and the A4 high case on top of it: [Housing if nothing changes](outputs/charts/a4_housing_allocation/housing_status_quo.png) · [Housing with A4](outputs/charts/a4_housing_allocation/housing_status_quo_vs_a4.png)

**Learn more:** [Conclusions](docs/03_conclusions.md) has every chart, number and a plain-language glossary.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<br />

## Contact

**[University of Southern California, Sol Price School of Public Policy](https://priceschool.usc.edu/)**

**Course:** PPD 554 Foundations of Policy Analysis, Group 3: Economic Opportunity, Taxes, and Social Welfare

**Group Members:** Ivy Camunas, Mirna Ezquivel, Benjamin O'Connor, Emily Schoof

**Client:** Chair, California Senate Revenue and Taxation Committee

**License:** [MIT](LICENSE), copyright Emily Schoof

---

*The sections below are for people running or changing the code.*

<br />

## Quick start

Everything that runs lives in `prop13_model/`. Run commands from there.

**Prerequisites:** `brew install uv node pnpm`

**Set up once:**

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

<br />

## Repository layout

The top level is for readers. Everything that runs is in one folder.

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
    │   ├── reporting/            charts · overviews · export · formatting (dollar text)
    │   └── tests/                pytest
    ├── analysis/                 pipeline steps: 01 EDA → 02 selection → 03 scenarios · 04 impact · 05 exhibits ·
    │                             07 overviews · 08 doc numbers; 06 cost splits (side analysis, run on its own)
    ├── tools/pipeline-plugin/    Nx generator for new analysis steps
    └── pyproject.toml · uv.lock · package.json · pnpm-workspace.yaml · nx.json · project.json
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<br />

## Roadmap

**Done**

- [x] Four-part model: status-quo forecast, break-even targets, A3 what-if, A2 and A4 impact simulation
- [x] Alternatives matched to the final memo (A2 55% threshold, A3 proportional reassessment, A4 housing allocation)
- [x] Prop 98 as a named scenario; approval paths as a feasibility table
- [x] Data filled in: HCD completions, Census new-home values, DOF net new housing units
- [x] City and school property tax shares from BOE Publication 306 (FY 2024-25)
- [x] A2 data: failed city special taxes since 2009, and city-reported revenue for the 30 measures since 2018
- [x] A3 reworked to a what-if at documented estimates; A2 and A4 reworked to forecasts; no team assumptions remain
- [x] One-page overview charts for the status quo and each alternative, on shared simulated futures
- [x] A4 housing what-if (low and high cases)

**To do**

- [ ] Enter `boe_assessed_value.csv`, or wire the API sources in `ingest/sources.py`
- [ ] Find city-reported revenue for the 15 measures since 2018 with no figure (raises the A2 floor)
- [ ] Finish the conclusions' open TODOs: A2 and A3 government equity, and the memo's recommendation summary (the written findings are the group's)
