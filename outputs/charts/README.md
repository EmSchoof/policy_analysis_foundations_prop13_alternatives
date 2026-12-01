# Charts

PNG only, one folder per alternative. Folder names are set in `CHART_FOLDERS` in `prop13_model/src/prop13_forecast/config.py`.

Every chart is built by `analysis/07_overviews.py` (and the cost and exhibit charts by their own steps) from the tables in `outputs/tables/`. Run the pipeline with `pnpm nx run prop13-forecast:report`.

<br />

## Reading the charts

- **Line:** the median simulated future (half of the simulated futures above it, half below).
- **Shaded area:** where 8 in 10 simulated futures land each year.
- **Dashed (A3):** a what-if at published estimates, not a forecast.
- **Dashed (status quo):** the 2005 to 2025 history continued, for reference only. The forecast is flat ("same as last year").

<br />

## The one-page overviews

Each alternative has an `overview.png` with two panels: the revenue chart (doing nothing and that alternative only) and a scorecard (who must approve it, what it could add, cost to the state, how steady the money is, who gains and pays).

The status-quo overview has two panels: doing nothing (city taxes, history and forecast) and the feasibility scorecard for each alternative.

## The comparison charts (used in the conclusions)

Each alternative's `comparison.png` has two panels, on the same scale as its overview:

1. **Who gains and who pays** in year 10 (cities, schools, counties, special districts, and the state budget), with each group's share of its own property tax base where that applies.
2. **Extra revenue for cities** each year, against doing nothing.

<br />

## What is in each folder

**`a1_status_quo/`**

- `overview.png`: doing nothing (city taxes, history and forecast) and the scorecard

**`a2_special_tax_threshold/`**

- `overview.png`: the revenue chart and the scorecard
- `comparison.png`: A2 against doing nothing (used in the conclusions)

**`a3_reassessment/`**

- `overview.png`: the revenue chart and the scorecard
- `comparison.png`: A3 against doing nothing (used in the conclusions)

**`a4_housing_allocation/`**

- `overview.png`: the revenue chart and the scorecard
- `comparison.png`: A4 against doing nothing (used in the conclusions)
- `cost_splits.png`: side analysis of who could bear the cost

**`all_alternatives/`**

- `exhibit_3_cam_table.png`: the criteria matrix
- `exhibit_4_cost_effectiveness.png`: state cost per dollar
- `impact_break_even.png`: what each alternative must achieve
