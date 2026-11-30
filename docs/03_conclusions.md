# Conclusions

[← Methods](02_methods.md) · [README](../README.md) · Next: [Sources →](04_sources.md)

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment ·
> **A4** Housing growth allocation.

> Sections 1–4 are generated from sourced inputs; section 5 lists what is still missing. Cells marked TODO are the
> group's to write. The charts reflect the last model run and refresh at the next
> single run. Regenerate with `pnpm nx run prop13-forecast:report`
> (from `prop13_model/`).

## 1. If nothing changes (status quo, A1)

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

![What each alternative must achieve](../outputs/charts/impact_break_even.png)

## 3. A3 what-if (not a prediction)

![A3 what-if](../outputs/charts/impact_what_if.png)

**A3 what-if (documented estimates).** A3's data (company-owned property value, how often partial transfers happen)
is not public, so A3 is not forecast. It is shown at the revenue estimates documented for similar policies: BOE's
$26M a year (SB 259 (2016, failed)), BOE's $73M (AB 2372), and LAO's $6.5B–$11.5B (Prop 15, full commercial
reassessment). Each is converted to added taxable value at the 1% rate; cities receive 12.2% and schools 53.5%
(BOE, FY 2024-25). TODO: weigh this against the memo's "new, stable revenue" claim.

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
