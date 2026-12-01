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

Each alternative's page has two panels:

1. **The revenue chart:** doing nothing and this alternative only, the extra revenue it gives cities each year. The status quo page shows all three alternatives on one chart for comparison. Every line is a statewide total, so all lines share one scale.
2. **The scorecard:** who must approve it, what it could add, cost to the state, how steady the money is, who gains and pays.

The charts for each alternative are in its `comparison.png`, the same three on every alternative. Each alternative has its own color on every page. A3 is dashed and hatched because it is a what-if, not a forecast.

Built by `analysis/07_overviews.py`:

```bash
pnpm nx run prop13-forecast:overviews
```

It is also part of `report`.

<br />

## The comparison charts (used in the conclusions)

Each alternative also has a larger `comparison.png`: the same three charts for every alternative: extra revenue per city, who gains and who pays (both on one scale across the three), and the revenue chart (doing nothing and that alternative only). These are the only charts the conclusions page uses.

<br />

## What is in each folder

**`a1_status_quo/`**

- `overview.png`: the shared revenue chart, then city taxes and their forecast, how much each source swings, new homes, why it matters

**`a2_special_tax_threshold/`**

- `overview.png`: the shared revenue chart and the scorecard
- `comparison.png`: A2 against doing nothing (used in the conclusions)

**`a3_reassessment/`**

- `overview.png`: the shared revenue chart and the scorecard
- `comparison.png`: A3 against doing nothing (used in the conclusions)

**`a4_housing_allocation/`**

- `overview.png`: the shared revenue chart and the scorecard
- `comparison.png`: A4 against doing nothing (used in the conclusions)
- `cost_splits.png`: side analysis of who could bear the cost

**`all_alternatives/`**

- the criteria matrix (CAM)
- cost-effectiveness
- break-even targets
