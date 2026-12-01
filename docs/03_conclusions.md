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

### How the numbers are built

Each number comes from a short calculation on published data. Every input has a source (see the sources page).

**Doing nothing.** The model assumes next year looks like last year, then replays the next ten years 20,000 times with good and bad years like those the model has missed before.

**A2: 55% threshold.** Since 2018, 15 city special taxes got between 55% and two-thirds of the vote and had a city-reported yearly amount. The model assumes cities keep placing about that many measures a year (0.5 to 2.5, most likely 1.78) at amounts like those 15 (from $0.13M to $22.5M a year). Each year's new revenue stacks on the earlier years'.

**A3: proportional reassessment (what-if).** There is no public data to forecast it. The model takes the Board of Equalization's two estimates for similar bills ($37M and $104M a year in 2026 dollars) and gives cities their 12.2% share. It is the same amount every year.

**A4: housing growth allocation.** For each new home built, a city gets 0.1% of the home's assessed value a year for 10 years. The model uses the forecast number of new homes (about 114,000 a year) and a median new-home value of $777K. The high case assumes the incentive adds homes, up to 2.2 times as many, based on a study of Bay Area cities.

**Per city.** The statewide extra divided by 483 cities.

<br />

### What could make these numbers wrong

- **The shaded areas show only the uncertainty the model includes.** They do not cover whether cities would really approve more homes, or how a law would work in practice.
- **Doing nothing may be understated.** The status-quo forecast is flat in real terms and does not add growth from new homes. If housing keeps growing, cities' regular share of the new homes' tax (about $0.11B a year, about $1.1B by year 10 in the middle case) would be extra baseline revenue. That would raise the baseline, not the A4 gain. The model does not separate it from the historical trend, so it is not added.
- **A3 is not directly comparable with A2 and A4.** A2 and A4 are built from public data. A3 is a fixed what-if from earlier bills, so its small size reflects the estimate used, not proof that it is a weaker policy.
- **A2 is a floor and rests on 15 measures.** One large measure changes the answer a lot.
- **A4 depends on how many homes get built and what they are worth.** Net new homes fell from 205,000 a year (fiscal 2006) to about 40,000 (fiscal 2012), and A4 would fall with it. The home value is a Census median, which is probably high for apartments.
- **Per-city numbers are averages.** A few cities (Los Angeles alone receives 17.7% of A4) get most of the money, and A2 helps only cities that pass a tax.
- **Everything starts in FY2026 and takes full effect at once.** Real approval and phase-in would take longer.
- **How each alternative gets approved is reported, not modeled.** One check on A4's path is still open.

<br />

### Words used on the charts

**Prop 13**

The 1978 measure that caps property tax at 1% of the price a property was bought for, and limits yearly increases to 2%.

**Assessed value**

The value the county taxes. Under Prop 13 it can be far below today's market value for a property held a long time.

**Reassessment**

Resetting assessed value to today's market value, which raises the tax.

**Special tax**

A tax a city puts on the ballot for a stated purpose (a sales, parcel or hotel tax). Today it needs two-thirds of voters.

**Prop 98**

The rule that sets a minimum for school funding. It decides whether new school tax revenue lets the state spend less on schools.

**Simulation (Monte Carlo)**

Nobody can predict next year's revenue exactly. The model replays the next ten years 20,000 times, adding realistic good and bad years based on how far its own past forecasts missed. "Doing nothing" and each alternative are run on the same replays.

**Middle result and shaded area**

The *middle result* is the middle of the replays: half land above it, half below. The *shaded area* is where 8 in 10 of them land in each year, 1 in 10 above and 1 in 10 below. It shows only the variation the model puts in, not every way things could turn out.

**What-if**

A result shown at figures published for similar policies, because the data needed to forecast it is not public. It is not a prediction.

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

## 2. The alternatives against doing nothing

### A2: 55% threshold

![A2 one-page overview](../outputs/charts/a2_special_tax_threshold/overview.png)

![A2 compared with doing nothing](../outputs/charts/a2_special_tax_threshold/comparison.png)

<br />

### A3: proportional reassessment (what-if, not a prediction)

![A3 one-page overview](../outputs/charts/a3_reassessment/overview.png)

![A3 compared with doing nothing](../outputs/charts/a3_reassessment/comparison.png)

**A3 what-if (documented estimates).**

A3's data (company-owned property value, how often partial transfers happen) is not public, so A3 is not forecast.

It is shown at revenue estimates documented for similar policies:

- BOE's $26M a year (SB 259 (2016, failed)), $37M in 2026 dollars.
- BOE's $73M a year (AB 2372), $104M in 2026 dollars.
- The LAO's $6.50B–$11.50B a year for Prop 15 (full commercial reassessment). These are in the tables (`outputs/tables/impact_what_if_scenarios.csv`) but **not in the charts**: Prop 15 (2020) failed, and it covered a broader policy than A3.

Each estimate is converted to added taxable value at the 1% rate. Cities receive 12.2% and schools 53.5% (BOE, FY 2024-25).

TODO: weigh this against the memo's "new, stable revenue" claim.

<br />

### A4: housing growth allocation

![A4 one-page overview](../outputs/charts/a4_housing_allocation/overview.png)

![A4 compared with doing nothing](../outputs/charts/a4_housing_allocation/comparison.png)

**A4 housing what-if (low and high).**

Whether the allocation makes cities approve more homes is unknown, so it is shown as two bounds on top of the status-quo housing forecast.

- **Low:** no extra homes. The LAO found scant evidence that fiscal incentives drive California land use (as CalMatters reported in 2020).
- **High:** Bay Area cities that keep the most property tax permitted 2.2 times the homes of those that keep the least (SPUR and California Forward, 2020, Figure 4), so extra homes = forecast homes × 1.25.

The high case compares cities that already differ and covers only the Bay Area. It is an upper bound, not a prediction.

The allocation and the new homes' property tax scale with the homes built, so the high case raises them in the same proportion. The numbers are in `outputs/tables/a4_housing_what_if.csv`.

<br />

**A4 precedent.**

The Jobs-Housing Balance program paid $500–$1,300 per unit to 104 jurisdictions (LA received the largest award). Its budget was cut from $110M to $60M in 2001 and then eliminated, before $25M from Proposition 46 funded the awards (HCD, 2007).

A4 pays about $780 a year per $777K home (the Census median for homes built 2020 or later, in 2026 dollars) for 10 years, and the memo's fix is to set it in statute.

<br />

## 3. Feasibility, equity and cost

**A1 Status quo**

- *Approval path:* none.
- *State cost:* none.

<br />

**A2 55% threshold**

- *Approval path:* constitutional amendment proposed by the Legislature (art. XVIII, § 1). Two-thirds of the Legislature + voter majority, with no Governor's signature.
- *State cost:* none.
- *Government equity:* TODO: which cities place special-tax measures (`data/a2/city_tax_measures.csv`).

<br />

**A3 Proportional reassessment**

- *Approval path:* ordinary tax law. Article XIII A, § 3 requires two-thirds of the Legislature for tax increases, plus the Governor's signature.
- *State cost:* savings under Prop 98 Tests 2 and 3.
- *Government equity:* TODO: where entity-held property sits.

<br />

**A4 Housing growth allocation**

- *Approval path:* statutory change to state spending or revenue allocation. Simple majority of the Legislature + Governor's signature.
- *State cost:* none. Counties and special districts give up what cities gain.
- *Government equity:* TODO: `a4_allocation_by_city.csv`.

<br />

## 4. What the model can't estimate yet

`outputs/tables/impact_evidence_gaps.csv` is written only when an input lacks a source, and lists each one by alternative (none today).

Still missing:

- **A2:** city-reported revenue for the 15 measures since 2018 with no figure (A2 is a floor), and no source for measures before 2018.
- **A3:** not forecastable. Company-owned property value and partial-transfer frequency are not public.
- **A4:** Census values are owner-reported for owner-occupied homes, not assessor values. HCD completions are gross.

<br />

## 5. Summary

TODO, matching the memo's recommendation: A4 near term, A3 longer term.
