# A2 data: 55% voter threshold for local special taxes

**Scope (approved 2026-11-28): city measures only.** The amendment would lower the threshold for every local
agency, but only measures placed by cities add city revenue, which is what the alternatives are assessed on.

## Context

- **The two-thirds threshold** for city special taxes comes from Proposition 13 (1978), Cal. Const. art. XIII A, § 4,
  later restated by Proposition 218 (art. XIII C). A2 would lower it to 55%.
- **What A2 changes, compared with the status quo:** city special taxes that got 55% to under 66.7% yes. They failed
  under two-thirds and would pass at 55%.
- **Dollar amounts on the ballot since 2018:** Elections Code § 13119(b), added by AB 195 (2017, effective January 1,
  2018), requires the ballot for a local measure that imposes or raises a tax to state "the amount of money to be raised
  annually" and the tax's rate and duration. It changes the ballot wording, not the threshold. Verified on
  leginfo.legislature.ca.gov, 2026-11-28.

## Files

| File | What it holds |
|---|---|
| `city_tax_measures.csv` | Every city tax or bond measure found in the 25 reports below: election, city, yes %, PASS/FAIL, vote needed, whether it would have passed at 55%, tax or bond, and the report line as printed (rate or revenue included) |
| `city_tax_measures_checks.csv` | One row per election: the report's own count of city two-thirds measures and passes next to what was extracted, and any problem found |
| `ballot_stated_revenue.csv` | For each city special tax that failed with 55% to under 66.7% yes from June 2018 on: the city's own estimate of annual revenue, the official document it appears in, a short quote and the link, or a status explaining why there is no amount |

Rebuild the first two with `python -m prop13_forecast.ingest.a2_measures` (from `prop13_model/`). It downloads the reports to a
temporary folder, extracts the rows, checks them and deletes the downloads (reusable process:
`prop13_forecast/ingest/pdf_tables.py`).

## Source

CaliforniaCityFinance.com, *Local Revenue Measure Results*, one report per election:
`https://www.californiacityfinance.com/VotesYYMM{final,prelim}.pdf` (list in `a2_measures.REPORTS`). Pulled 2026-11-28.
Elections: June 2009 through November 2026, every November plus the March and June primaries where a report exists. City
names come from the State Controller city list
(`data/reference/california_cities_sco.csv`).

## How rows are read, and the check

- **City rows only:** "City of X …", or a city name followed by its county or "Measure". County, special district and
  school rows that begin with a city's name are left out.
- **Vote needed:** printed in some 2010 rows; otherwise, a city measure that **failed with more than
  50% yes must have needed two-thirds**, since cities have no 55% threshold. Passed measures and failures at 50% or
  less are left blank, not guessed.
- **Would pass at 55%:** two-thirds, failed, with 55% to under 66.7% yes. 80 measures: 61 special taxes, 19 bonds.
- **Check:** the city two-thirds failures extracted can't exceed the report's own count. All 23 elections with a summary
  line pass. Two have no city two-thirds summary line (June 2009, November 2009) and are flagged in the checks file.

## Notes

- **November 2026 is preliminary** (results as of November 4, 2026); rerun when the final report is posted.
- **No report was found for 2021, 2023 or 2025**, so special elections in those years aren't covered.
- Revenue is as printed: a dollar amount for some measures, a rate (e.g. $/parcel) for others. It is not yet
  converted to annual revenue.

## Missed funding: what the data supports so far

| Measures that failed with 55% to under 66.7% (June 2009–Nov 2026) | Count | Dollar figure |
|---|---|---|
| City special taxes | 61 | None in the reports: each row prints a rate only ("½ cent", "$95/parcel") |
| of which on the ballot from June 2018 on | 30 | City-reported annual estimates from official documents, collected in `ballot_stated_revenue.csv` (see below) |
| of which before 2018 | 31 | No official dollar figure exists; counts only |
| City bonds | 19 | $3.16 billion in total, as printed. This is borrowing authority (a one-time total repaid over decades), not annual revenue. The memo's A2 covers special taxes, so bonds count only if the amendment includes them |

## City-reported revenue estimates (`ballot_stated_revenue.csv`)

- **Sources:** county voter information guides and sample ballots, and city council documents. Official documents only;
  search results, news articles and aggregator sites are not used as the source of a figure.
- **What the amounts are:** each city's own pre-election estimate, recorded as stated and used as background. They are
  not adjusted, and not checked against what the tax would have raised. Where no official document could be read, the
  row says so and carries no amount.
- **2022–2026 (14 measures):** 8 have a city-reported estimate, together about $58.2 million a year (Gilroy, Red Bluff,
  Williams, Fresno, Orange Cove, Firebaugh, San Clemente, Pasadena). Huntington Beach's official analysis states none.
  Four have no official document found yet (San Marino, Pomona, Lompoc, Ferndale). The "City of Merced" row is not a
  city measure (it was the West Side Community Healthcare District's) and is excluded.
- **2018–2020 (16 measures):** 7 have a city-reported estimate (Barstow, Orange Cove, Atwater, Richmond, American Canyon, East Palo Alto, Eureka), about $12.0 million a year. San Diego and Parlier state none. Six have no readable official document (Union City, Albany, Davis, Tracy, Isleton, Willows). Santa Cruz does not match a city measure. Atwater (city web page), American Canyon (copy on a non-government host), East Palo Alto (draft) and Eureka (city newsletter) are flagged in the file.
- **Identity check:** the report extraction can name the wrong agency, as it did for Merced, so every measure is
  confirmed against its official document before an amount is recorded.
