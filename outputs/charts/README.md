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

Every page opens the same way:

1. **The shared revenue chart:** the extra revenue each alternative gives cities each year, compared with doing nothing. It is identical on all four pages (the page's own alternative is drawn stronger), with the size of the problem for scale.
2. **How the options compare in year 10:** one summary card each for doing nothing, A2, A3 and A4.

The page-specific charts come second, with the same titles and order on every alternative's page. Each alternative has its own color on every page.

Built by `analysis/07_overviews.py`:

```bash
pnpm nx run prop13-forecast:overviews
```

It is also part of `report`.

<br />

## The comparison charts (used in the conclusions)

Each alternative also has a larger `comparison.png`: the shared revenue chart plus that alternative's side-by-side with doing nothing. These are the only charts the conclusions page uses.

<br />

## What is in each folder

**`a1_status_quo/`**

- `overview.png`: the shared revenue chart, then city taxes and their forecast, how much each source swings, new homes, why it matters

**`a2_special_tax_threshold/`**

- `overview.png`: after the shared top row: how much it adds each year, the failed measures, A2 against doing nothing, the scorecard
- `comparison.png`: A2 against doing nothing (used in the conclusions)

**`a3_reassessment/`**

- `overview.png`: after the shared top row: the four documented estimates, A3 against doing nothing, state savings
- `comparison.png`: A3 against doing nothing (used in the conclusions)

**`a4_housing_allocation/`**

- `overview.png`: after the shared top row: how much it adds each year, A4 against doing nothing (tax and new homes, low and high case), who gains and pays, which cities gain, the scorecard
- `comparison.png`: A4 against doing nothing, tax and new homes (used in the conclusions)
- `cost_splits.png`: side analysis of who could bear the cost

**`all_alternatives/`**

- the criteria matrix (CAM)
- cost-effectiveness
- break-even targets
