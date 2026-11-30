# Data

Shared files sit here; each part of the analysis has its own folder. Paths are set in
`prop13_model/src/prop13_forecast/config.py`; every source is listed in `docs/04_sources.md`.

| Folder | Holds |
|---|---|
| `data/` (shared) | `impact_assumptions.csv`: every alternatives-model input with its source. `reference/`: the State Controller city list |
| `status_quo/` | Part 1 (what happens if nothing changes): city revenue by source, BLS CPI-U, assessed value, city budget gaps, DOF housing estimates |
| `a2/` | A2 (55% threshold): city tax measures from the election reports, and each failed special tax's city-reported revenue and tax type |
| `a3/` | A3 has no data files: its data is not public, so it is a what-if (see `docs/02_methods.md`) |
| `a4/` | A4 (housing growth allocation): HCD completions by city and year, Census median value of new homes |
| `warehouse/` | The DuckDB warehouse (not tracked) |

Dollar amounts are converted to 2026 dollars (October 2026 prices) by `modeling/prices.py`.
