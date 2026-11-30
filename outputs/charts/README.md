# Charts

PNG only, one folder per alternative (folder names are set in `CHART_FOLDERS` in `prop13_model/src/prop13_forecast/config.py`).
Each alternative has one **overview** page written for non-technical readers: what it is, what it could do, who gains
and who pays, and how it compares with doing nothing. They are built by `analysis/07_overviews.py`
(`pnpm nx run prop13-forecast:overviews`, part of `report`).

| Folder | What is in it |
|---|---|
| `a1_status_quo/` | `status_quo_overview.png`: city taxes and their forecast, how much each source swings, new homes, why it matters |
| `a2_special_tax_threshold/` | `overview.png`: the failed measures, the 10-year build-up, A2 against doing nothing, the scorecard |
| `a3_reassessment/` | `overview.png`: the four documented estimates and who gets the money, A3 against doing nothing, state savings |
| `a4_housing_allocation/` | `overview.png`: A4 against doing nothing (tax and new homes, low and high case), who ends up with the tax, which cities gain; `cost_splits.png` (side analysis) |
| `all_alternatives/` | The criteria matrix (CAM), cost-effectiveness and break-even targets |
