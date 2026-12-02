# Conclusions

[← Methods](02_methods.md) · [README](../README.md) · Next: [Sources →](04_sources.md)

**Client:** Senator Jerry McNerney, Chair of the California Senate Revenue and Taxation Committee.

**Recommendation (memo):** A4 as a near-term step. Build support for A3 as the longer-term reform.

> **Key:** **A1** Status quo · **A2** 55% threshold for local special taxes · **A3** Proportional reassessment · **A4** Housing growth allocation.
>
> Figures are the model's year-10 medians, in 2026 dollars. The A4 figures are filled in from the model run. The A4 wording (including how the 0.1% burden is shared) is fixed text, written from the model's design. The other figures were checked against the run's output tables. The written recommendation is the group's. Method and caveats are in the [methods page](02_methods.md) (sections B and C).

## At a glance

Cities are short of money, and Prop 13 limits how they can raise it. Three options are compared with doing nothing.

| Option | Adds per year | State cost | Who must approve |
|---|---|---|---|
| **Doing nothing (A1)** | Cities already collect about $47.3B a year in city taxes (FY2025). Each option below adds to this | N/A | N/A |
| **A2: 55% threshold** | About $74M (a floor) | $0 | Two-thirds of the Legislature + voter majority |
| **A3: proportional reassessment** (what-if) | $4.5M to $12.7M a year for cities | Saves the state $20M to $56M (Prop 98 Tests 2 and 3, all-local estimates) | Two-thirds of the Legislature + Governor |
| **A4: housing growth allocation** | About $915M a year for cities | $0 | Simple majority of the Legislature + Governor |

## What was done, and the result

*Monte Carlo: the model replays the next ten years 20,000 times and reports the median and the range that 8 in 10 replays fall in.*

| Option | Data used | Forecast or what-if | Year-10 revenue for cities |
|---|---|---|---|
| A1: Status quo | State Controller city tax revenue (FY 2005 to 2025), BLS CPI, DOF housing counts | Forecast: Monte Carlo | Base city revenue of $47.4B (range $44.8B to $50.5B) |
| A2: 55% threshold | 14 city special taxes with a city-reported amount (2018 to 2026; a renewal is excluded) | Forecast: Monte Carlo | $47.4B + $74M a year extra (range $30M to $130M) |
| A3: proportional reassessment | BOE estimates for two similar bills (2014, 2016) and BOE Publication 306 shares | What-if: sourced, fixed estimates (no range) | $47.4B + $4.5M to $12.7M a year extra |
| A4: housing growth allocation | DOF housing forecast, Census home values, BOE shares, HCD completions, SPUR permits | Forecast: Monte Carlo (low case); what-if: sourced, fixed estimates if development increases (high case) | Low case: $47.4B + $915M a year extra (range $774M to $1,104M). High case: $47.4B + $2.05B a year extra (range $1.74B to $2.48B) |

## How to read the charts

For the comparison charts:

- **Left:** who gains and who pays in year 10.
- **Right:** the extra revenue for cities each year, against doing nothing.
- **Line:** the median simulated future (half of the simulated futures above it, half below).
- **Shaded area:** where 8 in 10 simulated futures land.

## Terms

| Term | Meaning |
|---|---|
| **Prop 13** | The 1978 measure that caps property tax at 1% of the purchase price and limits yearly increases to 2%. |
| **Special tax** | A tax a city puts on the ballot for a stated purpose. Today it needs two-thirds of voters. |
| **Prop 98** | The school funding minimum. It decides whether new school tax lets the state spend less on schools. |
| **Median** | Half of the simulated futures land above it, half below. |
| **Shaded area** | Where 8 in 10 simulated futures land each year. |
| **What-if** | A result based on published estimates for similar policies, because the data is not public. Not a prediction. |

<br />

## 1. If nothing changes (A1)

"Same as last year" was the best forecast for all three series: city property tax, city sales tax, and net new housing units. Property tax moves about ±5% a year and sales tax about ±7.5%. In the recession years, property tax fell 2.1% on average and sales tax 11.5%. The dashed line on the chart shows the 2005 to 2025 history continued (about 2.5% a year). It is for reference only: the backtest chose the flat forecast, so it is not a forecast. The ranges rest on only 5 to 6 out-of-sample years per series, so treat them as rough.

![If nothing changes](../outputs/charts/a1_status_quo/overview.png)

<br />

## 2. The alternatives

### A2: 55% threshold

**How it is forecast.** Since 2018, 14 city special taxes got 55% to under two-thirds of the vote and had a city figure (from $0.13M to $22.5M a year; a 2024 renewal is excluded, since it adds no new revenue). The model assumes about 1.7 such measures a year, and each one keeps paying. It is a floor: measures without a figure add nothing.

![A2 compared with doing nothing](../outputs/charts/a2_special_tax_threshold/comparison.png)

### A3: proportional reassessment (what-if)

**How it is shown.** A3's data is not public, so it is not forecast. It uses BOE's estimates for two similar bills: $26M a year (SB 259, 2016) and $73M (AB 2372, 2014). In 2026 dollars these are $36.6M and $104.1M for all local governments. Each is converted to added taxable value at the 1% rate and split as today: cities 12.2% ($4.5M and $12.7M), schools 53.5%. The LAO's Prop 15 estimates are in the tables only, since that policy was broader.

TODO: weigh this against the memo's "new, stable revenue" claim.

![A3 compared with doing nothing](../outputs/charts/a3_reassessment/comparison.png)

### A4: housing growth allocation

**The housing case.** Whether the allocation makes cities approve more homes is unknown. Low = no extra homes (the LAO found little evidence of fiscal incentives in land use). High = up to 2.2 times the homes, from a Bay Area comparison of cities with high and low property-tax shares. The high case is an upper bound.

<!-- a4-model:begin (generated by analysis/08_doc_numbers.py; do not edit by hand) -->
**How A4 works.** Each new home's city gets an extra 0.1% of the home's value a year for 10 years. Counties and special districts pay it in proportion to their shares of the 1%. Schools and the state pay nothing.

- **Year 10:** $914.5M a year to cities. Counties pay $375.9M (41.1%) and special districts $538.6M (58.9%).
- **Who receives it:** the 10 biggest builders get 36.3%; Los Angeles alone 17.7%.
- **High case** (the allocation adds homes, up to 2.25 times the forecast): $2.05B a year. An upper bound.
- The new homes' tax is paid whether or not A4 passes, so it is not counted as a gain.
<!-- a4-model:end -->

**Precedent.** The Jobs-Housing Balance program paid $500–$1,300 per unit (HCD, 2007). A4 is about $780 a year per $777K home for 10 years.

![A4 compared with doing nothing](../outputs/charts/a4_housing_allocation/comparison.png)

## 3. What the model can't estimate yet

- **A2:** no city figures for 15 of the 30 measures since 2018. Measures before 2018 have no source.
- **Status quo:** the forecast ranges for city property tax, city sales tax and housing rest on only 5 to 6 backtest years each. The model cannot yet tell whether a better forecast exists, so the ranges are indicative, not precise.
- **A3:** not forecastable. Company-owned property values and transfer frequency are not public.
- **A4:** Census values are owner-reported, not assessor values. HCD completions are gross.

<br />

## 4. Summary

TODO: the memo's recommendation (A4 near term, A3 longer term).
