# Conclusions

[← Methods](02_methods.md) · [README](../README.md) · Next: [Sources →](04_sources.md)

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment ·
> **A4** Housing growth allocation.

> Sections 1–4 are generated from sourced inputs; section 5 lists what is still missing. Cells marked TODO are the
> group's to write. Each section opens with a one-page overview chart for non-technical readers; the alternatives'
> charts compare each alternative with doing nothing, both run on the same simulated futures (the line is the likely range). A3 stays a what-if: the documented estimates are fixed amounts, so its range is the status quo's. The charts reflect the last model run and refresh at the next
> single run. Regenerate with `pnpm nx run prop13-forecast:report`
> (from `prop13_model/`).

## At a glance (in plain words)

Cities are short of money and Prop 13 limits how they can raise it. This page compares three ways to raise more local revenue with doing nothing. Each alternative has a one-page chart: what it is, what it could add, who gains, who pays and who must approve it. The numbers below are the model's results from the last run, in 2026 dollars; the written recommendation is the group's.

| | What it is | What it could add (middle estimate, year 10) | Cost to the state | Who must approve it |
|---|---|---|---|---|
| **Doing nothing** | Cities keep closing gaps with cuts | Nothing: city taxes stay flat after inflation (about $47B a year) | n/a | n/a |
| **A2** | 55% instead of two-thirds for a city special tax | About $110M a year (a floor; about 0.2% of city taxes) | $0 | Two-thirds of each house, then voters |
| **A3** (what-if) | Reassess company-owned property when it changes hands | From tens of millions to about $12B a year, depending on the estimate | Savings under Prop 98 Tests 2 and 3 | Two-thirds of each house, plus the Governor |
| **A4** | Cities get an extra share of the property tax from each new home | About $0.9B a year more for cities (about +5% of city property tax); more if it adds homes | $0 (counties and special districts give up part of the new tax) | A majority of each house, plus the Governor |

**How to read the charts.** Every page opens with the same two things: one revenue chart showing the extra revenue each alternative gives cities each year compared with doing nothing (with Los Angeles's gap of nearly $1B for scale), and a card for each option in year 10. That is how all three alternatives are compared with the problem: raising local revenue. The charts after that are page-specific context. Lines show the middle estimate and shaded bands show the likely range. "Doing nothing" and each alternative come from the same simulated futures, so the difference is what the alternative adds. A3 is a what-if at published estimates, not a prediction. A4's housing what-if has two cases, none or up to double the homes, because no California study measures it.

**Words used on the charts**

| Term | In plain words |
|---|---|
| **Prop 13** | The 1978 measure that caps property tax at 1% of the price a property was bought for, and limits yearly increases to 2% |
| **Assessed value** | The value the county taxes. Under Prop 13 it can be far below today's market value for a property held a long time |
| **Reassessment** | Resetting assessed value to today's market value, which raises the tax |
| **Special tax** | A tax a city puts on the ballot for a stated purpose (a sales, parcel or hotel tax). Today it needs two-thirds of voters |
| **Prop 98** | The rule that sets a minimum for school funding. It decides whether new school tax revenue lets the state spend less on schools |
| **Simulation (Monte Carlo)** | Nobody can predict next year's revenue exactly. The model replays the next ten years 20,000 times, adding realistic good and bad years based on how far its own past forecasts missed. "Doing nothing" and each alternative are run on the same replays, so the gap between them is what the alternative adds in the same future |
| **Middle estimate and likely range** | The model runs thousands of possible futures. The *middle estimate* is the middle result; the *likely range* covers 8 in 10 of them |
| **What-if** | A result shown at figures published for similar policies, because the data needed to forecast it is not public. It is not a prediction |

The sections below give the detail behind each chart.

## 1. If nothing changes (status quo, A1)

![If nothing changes](../outputs/charts/a1_status_quo/overview.png)

| Target | Selected model | Out-of-sample result |
|---|---|---|
| Cities' property tax (incl. VLF in-lieu) | Naive ("same as last year") | Error 0.032 (ex-shock years); drift and AR(1) did not beat it by 10% |
| Cities' sales tax | Naive | Error 0.043; drift and AR(1) did not beat it by 10% |
| Net new housing units (DOF) | Naive | Error 0.069; drift and AR(1) did not beat it by 10% |

**Stability (effectiveness criterion), FY2005–2025 real log-growth** (`outputs/tables/revenue_stability.csv`):
yearly swing 5.1 points for property tax, 5.8 for other taxes and 7.5 for sales tax; in the recession years the
average change was -2.1% for property tax, -7.1% for other taxes and -12.3% for sales tax. The memo's claim to test:
property tax swings less than sales tax, especially in recessions.

## 2. What each alternative must achieve

![What each alternative must achieve](../outputs/charts/all_alternatives/impact_break_even.png)

## 3. The alternatives against doing nothing

### A2: 55% threshold

![A2 overview](../outputs/charts/a2_special_tax_threshold/overview.png)

### A3: proportional reassessment (what-if, not a prediction)

![A3 overview](../outputs/charts/a3_reassessment/overview.png)

**A3 what-if (documented estimates).** A3's data (company-owned property value, how often partial transfers happen)
is not public, so A3 is not forecast. It is shown at the revenue estimates documented for similar policies: BOE's
$26M a year (SB 259 (2016, failed)), BOE's $73M (AB 2372), and LAO's $6.5B–$11.5B (Prop 15, full commercial
reassessment). Each is converted to added taxable value at the 1% rate; cities receive 12.2% and schools 53.5%
(BOE, FY 2024-25). TODO: weigh this against the memo's "new, stable revenue" claim.

### A4: housing growth allocation

![A4 overview](../outputs/charts/a4_housing_allocation/overview.png)

**A4 housing what-if (low and high).** Whether the allocation makes cities approve more homes is unknown, so it is shown as two bounds on top of the status-quo housing forecast. **Low:** no extra homes (the LAO found scant evidence that fiscal incentives drive California land use, as CalMatters reported in 2020). **High:** Bay Area cities that keep the most property tax permitted 2.2 times the homes of those that keep the least (SPUR and California Forward, 2020, Figure 4), so extra homes = forecast homes × 1.25. The high case compares cities that already differ and covers only the Bay Area: it is an upper bound, not a prediction. The allocation and the new homes' property tax scale with the homes built, so the high case raises them in the same proportion. `outputs/tables/a4_housing_what_if.csv`.

**A4 precedent.** The Jobs-Housing Balance program paid $500–$1,300 per unit to 104 jurisdictions (LA received the
largest award). Its budget was cut from $110M to $60M in 2001 and then eliminated, before $25M from Proposition 46
funded the awards (HCD, 2007). A4 pays about $780 a year per $777K home
(the Census median for homes built 2020 or later, in 2026 dollars) for 10 years, and the memo's fix is to set it in statute.

## 4. Feasibility, equity and cost

| Alternative | Approval path | State cost | Government equity |
|---|---|---|---|
| A1 Status quo | None | None | — |
| A2 55% threshold | Constitutional amendment: two-thirds of each house + voters | None | TODO: which cities place special-tax measures (`data/a2/city_tax_measures.csv`) |
| A3 Proportional reassessment | Statutory tax increase: two-thirds + Governor | Savings under Prop 98 Tests 2/3 | TODO: where entity-held property sits |
| A4 Housing growth allocation | Statutory change to state spending or revenue allocation: majority + Governor | None: counties and special districts give up what cities gain | TODO: `a4_allocation_by_city.csv` |

## 5. What the model can't estimate yet

`outputs/tables/impact_evidence_gaps.csv` is written only when an input lacks a source, and lists each one by alternative (none today).

| Alternative | What is still missing |
|---|---|
| A2 | City-reported revenue for the 15 measures since 2018 with no figure (A2 is a floor); no source for measures before 2018 |
| A3 | Not forecastable: company-owned property value and partial-transfer frequency are not public |
| A4 | Census values are owner-reported for owner-occupied homes, not assessor values; HCD completions are gross |

## 6. Summary

TODO, matching the memo's recommendation: A4 near term, A3 longer term.
