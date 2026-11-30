# Charts

PNG only, one folder per alternative.

Folder names are set in `CHART_FOLDERS` in `prop13_model/src/prop13_forecast/config.py`.

<br />

## The overview pages

Each part has one **overview** page written for non-technical readers. It shows:

- what it is
- what it could do
- who gains and who pays
- how it compares with doing nothing

All pages use the same chart types and colors. Purple means "with the alternative".

Built by `analysis/07_overviews.py`:

```bash
pnpm nx run prop13-forecast:overviews
```

It is also part of `report`.

<br />

## What is in each folder

**`a1_status_quo/`**

- `status_quo_overview.png`: city taxes and their forecast, how much each source swings, new homes, why it matters

**`a2_special_tax_threshold/`**

- `overview.png`: the failed measures, the 10-year build-up, A2 against doing nothing, the scorecard

**`a3_reassessment/`**

- `overview.png`: the four documented estimates, A3 against doing nothing, state savings

**`a4_housing_allocation/`**

- `overview.png`: A4 against doing nothing (tax and new homes, low and high case), who gains and pays, which cities gain
- `cost_splits.png`: side analysis of who could bear the cost

**`all_alternatives/`**

- the criteria matrix (CAM)
- cost-effectiveness
- break-even targets
