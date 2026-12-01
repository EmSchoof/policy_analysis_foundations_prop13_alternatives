# Status-quo data (A1)

Raw data pulled for the status-quo forecast. Each file is exactly what the source returned.

<br />

## Files

**`sco_city_revenues_statewide_by_line.csv`**

- *Source:* California State Controller, City – Revenues (data.ca.gov; Socrata dataset `rrtv-rsj9`), FY 2003–2025
- *How it was pulled:* API query of the statewide sum of `value` and count of cities, grouped by `fiscal_year`, `category`, `subcategory_1`, `subcategory_2`, `line_description`
- *Pulled:* 2026-11-28

**`city_tax_revenue_fy.csv`**

- *Source:* built from the two raw files by `python -m prop13_forecast.ingest.status_quo`
- *What it holds:* statewide city property tax, sales tax and other taxes by fiscal year, nominal and real (2026 dollars, October 2026 price level)
- *Pulled:* 2026-11-28

**`bls_cpi_u_us_city_average_all_items.csv`**

- *Source:* BLS CPI-U, U.S. city average, all items (series `CUUR0000SA0`), the index in the BLS CPI news-release tables
- *How it was pulled:* BLS public API v1, monthly, 2002–October 2026
- *Pulled:* 2026-11-28

<br />

## Notes

- The State Controller renamed revenue lines in FY 2017 and FY 2018. The same tax appears under up to three names.
- October 2025 is "-" (not collected during the 2025 lapse in appropriations), so FY 2025-26 has 11 months of CPI.
- The CPI is a national index, as chosen. It is not specific to California.

<br />

## Model window

Every series runs from **FY 2005 (2004-05) to the latest year**.

FY 2005 is the first year after the 2004 vehicle license fee swap and the start of the sales-tax "triple flip", so earlier years aren't comparable with later ones.

<br />

## Data excluded, and why

- **Voter-approved debt levies:** property taxes voters approve to repay specific bonds. They can't be spent as general city revenue, so they aren't part of the city revenue the alternatives would add to.
- **Redevelopment wind-down payments** (residual and pass-through property taxes, tax increment): one-time flows from dissolving redevelopment agencies (2012 onward), not the ongoing 1% property tax base.
- **Pre-2005 "Motor Vehicle In-Lieu Tax":** state aid before the 2004 swap, not a property tax, and outside the FY 2005 window.

`city_tax_revenue_fy.csv` keeps the excluded amounts in an `excluded` column so they stay visible.
