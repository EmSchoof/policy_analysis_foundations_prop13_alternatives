# Data

Shared files sit here. Each part of the analysis has its own folder.

Paths are set in `prop13_model/src/prop13_forecast/config.py`. Every source is listed in `docs/04_sources.md`.

<br />

## What is in each folder

**`data/` (shared)**

- `impact_assumptions.csv`: every alternatives-model input, with its source
- `reference/`: the State Controller city list

**`status_quo/`** (what happens if nothing changes)

- city revenue by source
- BLS CPI-U
- assessed value
- city budget gaps
- DOF housing estimates

**`a2/`** (55% threshold)

- city tax measures from the election reports
- each failed special tax's city-reported revenue and tax type

**`a3/`** (proportional reassessment)

- No data files. A3's data is not public, so it is a what-if (see `docs/02_methods.md`).

**`a4/`** (housing growth allocation)

- HCD completions by city and year
- Census median value of new homes
- SPUR permits by property-tax share (the housing what-if)

**`warehouse/`**

- The DuckDB warehouse and the saved simulated futures (not tracked).

<br />

Dollar amounts are converted to 2026 dollars (October 2026 prices) by `modeling/prices.py`.
