# Conclusions

[← Methods](02_methods.md) · [README](../README.md) · Next: [Sources →](04_sources.md)

<br />

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment · **A4** Housing growth allocation.

> **About this page**
>
> - Sections 1–3 are generated from sourced inputs. Section 4 lists what is still missing.
> - Cells marked TODO are the group's to write.
> - The only charts here compare an alternative with the status quo, both run on the same simulated futures.
> - The full one-page overviews are in `outputs/charts/`.
> - The charts reflect the last model run. Regenerate them with `pnpm nx run prop13-forecast:report` (from `prop13_model/`).

<br />

## At a glance (in plain words)

Cities are short of money, and Prop 13 limits how they can raise it.

This page compares three ways to raise more local revenue with doing nothing.

The numbers are the model's results from the last run, in 2026 dollars. The written recommendation is the group's.

<br />

**Doing nothing**

- *What it is:* cities keep closing gaps with cuts.
- *What it adds:* nothing. City taxes stay flat after inflation, at about $47.30B a year (FY2025).

<br />

**A2: 55% threshold**

- *What it is:* 55% instead of two-thirds of voters for a city special tax.
- *What it could add:* about $79M a year by year 10 (a floor; 8 in 10 replays land between $33M and $141M), or about 0.17% of city taxes.
- *Cost to the state:* $0.
- *Who must approve it:* two-thirds of the Legislature + voter majority (no Governor's signature).

<br />

**A3: proportional reassessment (a what-if)**

- *What it is:* reassess company-owned property in proportion to the share that changes hands.
- *What it could add:* $37M to $104M a year for all local governments, at BOE's two estimates.
- *Cost to the state:* it saves $20M to $56M a year under Prop 98 Tests 2 and 3.
- *Who must approve it:* two-thirds of the Legislature + Governor's signature.

<br />

**A4: housing growth allocation**

- *What it is:* cities get an extra share of the property tax from each new home.
- *What it could add:* about $0.92B a year more for cities (1.9% of all city taxes; about 5% of city property tax), and more if it adds homes.
- *Cost to the state:* $0. Counties and special districts give up part of the new tax.
- *Who must approve it:* simple majority of the Legislature + Governor's signature.

<br />

### How to read the charts

Each alternative has one comparison chart with two panels, in the same order, so the three can be compared:

1. **Who gains and who pays (left).** The change in year 10 for cities, schools, counties, special districts and the state budget. The average per city is in the note.
2. **Extra revenue for cities (right).** Doing nothing and this alternative only: the extra revenue it gives cities each year (statewide, so it is on the same scale as the alternatives). This is how each is compared with the problem: raising local revenue.

The status quo page shows all three alternatives on one revenue chart.

Each line is the middle result: half of the simulated futures land above it and half below. The shaded area is where 8 in 10 of them land in each year (1 in 10 above, 1 in 10 below).

"Doing nothing" and each alternative come from the same simulated futures, so the difference is what the alternative adds.

A3 is a what-if at published estimates, not a prediction. A4's housing what-if has two cases, none, or up to 2.2 times the homes, because no California study measures it.

<br />

### Words used on the charts

| Word | Meaning |
|---|---|
| **Prop 13** | The 1978 measure that caps property tax at 1% of the price a property was bought for, and limits yearly increases to 2%. |
| **Assessed value** | The value the county taxes. Under Prop 13 it can be far below today's market value for a property held a long time. |
| **Reassessment** | Resetting assessed value to today's market value, which raises the tax. |
| **Special tax** | A tax a city puts on the ballot for a stated purpose (a sales, parcel or hotel tax). Today it needs two-thirds of voters. |
| **Prop 98** | The rule that sets a minimum for school funding. It decides whether new school tax revenue lets the state spend less on schools. |
| **Simulation (Monte Carlo)** | The model replays the next ten years 20,000 times, adding realistic good and bad years based on how far its own past forecasts missed. "Doing nothing" and each alternative run on the same replays. |
| **Middle result** | The middle of the replays: half land above it, half below. |
| **Shaded area** | Where 8 in 10 replays land in each year (1 in 10 above, 1 in 10 below). It shows only the variation the model puts in, not every way things could turn out. |
| **What-if** | A result shown at figures published for similar policies, because the data needed to forecast it is not public. It is not a prediction. |

<br />

The sections below give the detail behind each comparison.

<br />

## 1. If nothing changes (status quo, A1)

![If nothing changes: the status-quo page](../outputs/charts/a1_status_quo/overview.png)


The model forecasts three things. For each, "same as last year" (naive) was the best model:

| Target | Selected model | Out-of-sample result |
|---|---|---|
| Cities' property tax (incl. VLF in-lieu) | Naive | Typical yearly miss 3.2% (ex-shock years) |
| Cities' sales tax | Naive | Typical yearly miss 4.3% |
| Net new housing units (DOF) | Naive | Typical yearly miss 6.9% |

Drift and AR(1) beat it by 10% on the ex-shock test for property tax only, not on all years, so neither was chosen.

<br />

**Stability (effectiveness criterion)**, FY2005–2025 real log-growth (`outputs/tables/revenue_stability.csv`):

- **Typical yearly change:** about ±5.1% for property tax, ±5.8% for other taxes and ±7.5% for sales tax.
- **In the recession years**, the average change was −2.1% for property tax, −6.9% for other taxes and −11.5% for sales tax.

The memo's claim to test: property tax swings less than sales tax, especially in recessions.

<br />

**Feasibility, equity and cost (A1)**

- *Approval path:* none.
- *State cost:* none.

<br />

## 2. The alternatives against doing nothing

### A2: 55% threshold

**How A2 is forecast.** Since 2018, 15 city special taxes got between 55% and two-thirds of the vote and had a city-reported yearly amount (from $0.13M to $22.5M a year, in 2026 dollars). The model assumes cities keep placing about 1.8 such measures a year (between 0.5 and 2.5). Each measure's revenue is drawn from those 15 amounts, and each year's new revenue stacks on the earlier years'. It is a floor: measures with no city figure add nothing.

![A2 compared with doing nothing](../outputs/charts/a2_special_tax_threshold/comparison.png)

<br />

**Feasibility, equity and cost (A2)**

- *Approval path:* constitutional amendment proposed by the Legislature (art. XVIII, § 1). Two-thirds of the Legislature + voter majority, with no Governor's signature.
- *State cost:* none.
- *Government equity:* TODO: which cities place special-tax measures (`data/a2/city_tax_measures.csv`).

<br />

### A3: proportional reassessment (what-if, not a prediction)

**A3 what-if (documented estimates).**

A3's data (company-owned property value, how often partial transfers happen) is not public, so A3 is not forecast.

It is shown at revenue estimates documented for similar policies:

- BOE's $26M a year (SB 259 (2016, failed)), $37M in 2026 dollars.
- BOE's $73M a year (AB 2372), $104M in 2026 dollars.
- The LAO's $6.50B–$11.50B a year for Prop 15 (full commercial reassessment). These are in the tables (`outputs/tables/impact_what_if_scenarios.csv`) but **not in the charts**: Prop 15 (2020) failed, and it covered a broader policy than A3.

Each estimate is converted to added taxable value at the 1% rate. Cities receive 12.2% and schools 53.5% (BOE, FY 2024-25).

TODO: weigh this against the memo's "new, stable revenue" claim.

![A3 compared with doing nothing](../outputs/charts/a3_reassessment/comparison.png)

<br />

**Feasibility, equity and cost (A3)**

- *Approval path:* ordinary tax law. Article XIII A, § 3 requires two-thirds of the Legislature for tax increases, plus the Governor's signature.
- *State cost:* savings under Prop 98 Tests 2 and 3.
- *Government equity:* TODO: where entity-held property sits.

<br />

### A4: housing growth allocation

**A4 housing what-if (low and high).**

Whether the allocation makes cities approve more homes is unknown, so it is shown as two bounds on top of the status-quo housing forecast.

- **Low:** no extra homes. The LAO found scant evidence that fiscal incentives drive California land use (as CalMatters reported in 2020).
- **High:** Bay Area cities that keep the most property tax permitted 2.2 times the homes of those that keep the least (SPUR and California Forward, 2020, Figure 4), so extra homes = forecast homes × 1.25.

The high case compares cities that already differ and covers only the Bay Area. It is an upper bound, not a prediction.

The allocation and the new homes' property tax scale with the homes built, so the high case raises them in the same proportion. The numbers are in `outputs/tables/a4_housing_what_if.csv`.

<!-- a4-model:begin (generated by analysis/08_doc_numbers.py; do not edit by hand) -->
**How A4 is put together (final model).** The numbers are the model run's year-10 middle results (`outputs/tables/impact_by_year.csv`, `impact_summary.csv`, `a4_allocation_by_city.csv`, `a4_housing_what_if.csv`).

1. **New homes.** The status-quo housing forecast gives 115,165 new homes in fiscal 2026 (observed), then about 114,690 a year on average over 2027 to 2035 (forecast).
2. **Value.** Each new home is valued at $777,045: the Census median for homes built 2020 or later, in 2026 dollars.
3. **Extra share to cities.** Each home's city receives an extra 0.1% of its value a year for 10 years. Each year's homes add to the total, so the total grows for a decade.
4. **Who pays.** Counties and special districts give up that 0.1% in proportion to their shares of the 1% (14.1% and 20.2%). Schools and the state pay nothing.
5. **Result in year 10.** $916.9M a year to cities, funded by $376.9M from counties (41.1%) and $540.0M from special districts (58.9%).
6. **Housing case.** The high case assumes the allocation adds homes, up to 2.25 times the forecast, which gives $2.06B a year. It is an upper bound, not a prediction.
7. **Who receives it.** Because the 0.1% is the same everywhere, each city's share equals its share of completed homes. The 10 biggest builders receive 36.3% of the total, and Los Angeles alone 17.7%.

The new homes' 1% tax is paid whether or not A4 passes, so it is not an A4 gain. Only the split changes (see the known limitations in the methods page, section B6).
<!-- a4-model:end -->

![A4 compared with doing nothing](../outputs/charts/a4_housing_allocation/comparison.png)

<br />

**A4 precedent.**

The Jobs-Housing Balance program paid $500–$1,300 per unit to 104 jurisdictions (LA received the largest award). Its budget was cut from $110M to $60M in 2001 and then eliminated, before $25M from Proposition 46 funded the awards (HCD, 2007).

A4 pays about $780 a year per $777K home (the Census median for homes built 2020 or later, in 2026 dollars) for 10 years, and the memo's fix is to set it in statute.

<br />

**Feasibility, equity and cost (A4)**

- *Approval path:* statutory change to state spending or revenue allocation. Simple majority of the Legislature + Governor's signature.
- *State cost:* none. Counties and special districts give up what cities gain.
- *Government equity:* the allocation follows each city's share of completed homes. The 10 biggest builders would receive 36% of it, and Los Angeles alone 17.7% (HCD completions, 2025; `outputs/tables/a4_allocation_by_city.csv`). The cost falls on counties and special districts in proportion to their shares of the 1%, so special districts pay most of it: about $540M a year (59%), against about $377M (41%) for counties. Relative to each one's own property tax, the burden is about the same (about 2.5%). It is not an even split in dollars, and the choice of split is a policy decision (see the cost-split analysis in the methods).

<br />

## 3. What the model can't estimate yet

`outputs/tables/impact_evidence_gaps.csv` is written only when an input lacks a source, and lists each one by alternative (none today).

Still missing:

- **A2:** city-reported revenue for the 15 measures since 2018 with no figure (A2 is a floor), and no source for measures before 2018.
- **A3:** not forecastable. Company-owned property value and partial-transfer frequency are not public.
- **A4:** Census values are owner-reported for owner-occupied homes, not assessor values. HCD completions are gross.

<br />

## 4. Summary

TODO, matching the memo's recommendation: A4 near term, A3 longer term.
