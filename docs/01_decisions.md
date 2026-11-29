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
| Two-thirds thresholds block local measures | LAO (2014b) | **A2** counts measures that won 55% to two-thirds and failed |
| Entity ownership changes escape reassessment | AB 2372, SB 259 (2016, failed) analyses | **A3** is modeled from entity-held value and its untaxed turnover |
| Long-held commercial property pays far less | LAO (2016): $2.69 vs $0.87 per sq ft | **A3** value gap; taxpayer equity |
| Cities gain little from new housing | LAO (2012b, 2016) | **A4** pays cities 0.1% of new homes' value for 10 years; by-city shares from HCD |
| The state can't absorb new costs | LAO (2026): $15B+ deficits | **Cost** is reported per alternative and against the deficit |

## 2. Approach: what is forecast, and what is a what-if

| Part | What it gives | Is it a forecast? | Reported? |
|---|---|---|---|
| **1. Status-quo forecast** | Cities' property and sales tax revenue and housing completions *if nothing changes*; stability of each revenue source | **Yes.** Fitted to history, tested on years the model hadn't seen | Not yet (no data) |
| **2. Break-even targets** | What each alternative must achieve | **No.** Arithmetic from the 1% rate, the design and the memo's benchmarks | Yes |
| **3. What-if scenarios** | The result if ONE unknown takes a smaller, middle or larger value | **No.** Scenarios, not predictions | Yes |
| **4. Impact simulation** | Projected revenue and state cost | It would be | **Not yet.** Switched off until every input has a source |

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
| Housing completions by city | **HCD** Annual Progress Reports (Gov. Code § 65400) | What A4 would use to track eligible units; also gives the by-city distribution |
| Local measure results | **CEDA**, via LAO (2014b) | The record of every local measure's vote share |
| Inflation (real dollars) | **BLS CPI-U**, Los Angeles area | The deflator for every real series |

- **Hand-entered figures carry a source on every row;** a data check fails without one.
- **Fiscal year ends June 30.** HCD reports by calendar year; units completed in year *t* are assigned to the
  fiscal year ending June of *t* + 1 (TODO: confirm).
- **Shock years** (`config.SHOCK_FYS`: Great Recession and COVID) are left out of fitting but still scored, and
  the recession years are what the stability measure's `recession_mean` reports.

## 4. Modeling decisions

| Decision | Why | Rejected alternative |
|---|---|---|
| Growth rates, not levels | Levels of trending series correlate by accident | Regressing levels |
| "Same as last year" must be beaten by 10% | ~20 yearly points can't tell a small edge from luck | Lowest in-sample error |
| **Prop 98 test as a named scenario** | It decides both A3's state savings and A4's state cost, and it is close to all-or-nothing | A 0–1 range centered on 0.5 |
| A2 counts only measures that reached the ballot | No data exists on measures never placed on the ballot | Guessing a "discouraged measures" effect |
| Results gated on sourced inputs | A result built on a placeholder reads as a finding | Reporting with a footnote |

## 5. Engineering decisions

Same stack as the final Ontario model: **uv** (environment), **dlt** (loading), **DuckDB + SQL** (`raw` → `staging`
→ `marts`, plus checks), **Nx + pnpm** (pipeline graph), **pytest + ruff + pre-commit**.
