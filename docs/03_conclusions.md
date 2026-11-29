# Conclusions

[← Methods](02_methods.md) · [README](../README.md) · Next: [Sources →](04_sources.md)

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment ·
> **A4** Housing growth allocation.

> **SKELETON.** Sections 2–4 are generated from sourced inputs today. Section 1 waits on the reference files in
> `data/`; section 5 lists what blocks the impact simulation. Regenerate with `pnpm nx run prop13-forecast:report`
> (from `prop13_model/`).

## 1. If nothing changes (status quo, A1)

| Target | Selected model | Out-of-sample result |
|---|---|---|
| Cities' property tax (incl. VLF in-lieu) | TODO | TODO |
| Cities' sales tax | TODO | TODO |
| Housing units completed | TODO | TODO |

**Stability (effectiveness criterion):** TODO from `outputs/tables/revenue_stability.csv`. The memo's claim to
test: property tax swings less than sales tax, especially in recessions.

## 2. What each alternative must achieve

![What each alternative must achieve](../outputs/charts/impact_break_even.png)

## 3. What-if scenarios (not predictions)

![What-if scenarios](../outputs/charts/impact_what_if.png)

**A3 reality check (from published figures).** Entity-held property was assessed at $646B in 2014-15, about 71%
of market value (SB 259 (2016, failed) analysis). Reassessing all of it would raise about $2.6B a year, well under Prop 15's
$6.5B–$11.5B for full commercial reassessment. At the BOE's own 1% turnover assumption the model reproduces the
BOE's $26M a year. Revenue builds as more entity property changes hands: at 2.5% a year it reaches roughly $0.6B a
year by year 10. TODO: weigh this against the memo's "new, stable revenue" claim.

**A4 precedent.** The Jobs-Housing Balance program paid $500–$1,300 per unit to 104 jurisdictions (LA received the
largest award). Its budget was cut from $110M to $60M in 2001 and then eliminated, before $25M from Proposition 46
funded the awards (HCD, 2007). A4 pays about $650 a year per $650K home
for 10 years, and the memo's fix is to set it in statute.

## 4. Feasibility, equity and cost

| Alternative | Approval path | State cost | Government equity |
|---|---|---|---|
| A1 Status quo | None | None | — |
| A2 55% threshold | Constitutional amendment: two-thirds of each house + voters | None | TODO: which cities place special-tax measures (CEDA) |
| A3 Proportional reassessment | Statutory tax increase: two-thirds + Governor | Savings under Prop 98 Tests 2/3 | TODO: where entity-held property sits |
| A4 Housing growth allocation | Statutory spending change: majority + Governor | A cost under Tests 2/3 | TODO: `a4_allocation_by_city.csv` |

## 5. What the model can't estimate yet

`outputs/tables/impact_evidence_gaps.csv` lists every unsourced input by alternative.

| Alternative | Highest-impact first step |
|---|---|
| A2 | CEDA results: measure counts, vote shares and stated revenue |
| A3 | BOE LEOP data for turnover; LAO (2012b) for the city and school shares |
| A4 | HCD APR completions; county assessor new-construction values |

## 6. Summary

TODO, matching the memo's recommendation: A4 near term, A3 longer term.
