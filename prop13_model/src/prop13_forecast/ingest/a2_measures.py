"""A2 data: every CITY local tax measure from CaliforniaCityFinance's election reports, June 2009-Nov 2026.

    python -m prop13_forecast.ingest.a2_measures

Writes data/a2/city_tax_measures.csv (one row per city measure found) and city_tax_measures_checks.csv
(per election: our count of city two-thirds measures and passes vs. the report's own summary table).
Built on the reusable `pdf_tables` process; the PDFs are downloaded to a temporary folder and deleted.

How a row is read
- City: the line starts with "City of X" / "Town of X", or with a California city name (State Controller
  list, data/reference/california_cities_sco.csv) followed by a county name or "Measure". This keeps out
  county, special district and school rows that start with a city's name ("Pasadena Unified ...").
- Yes % and outcome: the percentage just before the row's PASS/FAIL. Rows without PASS/FAIL are skipped.
- Vote needed: from the row's "needed %" when printed; otherwise a city measure that failed with more
  than 50% yes needed two-thirds (cities have no 55% threshold). Otherwise left blank.
- Kind: "bond" when the table heading says bond / G.O., or the rate is per $100k of assessed value;
  otherwise "tax". A2 covers special taxes, so bonds are kept but flagged.
Rows the rules can't read fully are kept with empty fields, never guessed; the checks file lists any
election where the counts differ from the report's own summary.
"""

from __future__ import annotations

import csv
import re

from prop13_forecast import config
from prop13_forecast.ingest import pdf_tables as pt

BASE_URL = "https://www.californiacityfinance.com/"
REPORTS = tuple(
    f"Votes{code}"
    for code in (
        "0906final 0911final 1006final 1011final 1111final 1206final 1211final 1311final "
        "1406final 1411final 1511final 1606final 1611final 1711final 1806final 1811final "
        "1911final 2003final 2011final 2206final 2211final 2403final 2411final 2606final "
        "2611prelim"
    ).split()
)
SOURCES = [pt.Source(r, f"{BASE_URL}{r}.pdf") for r in REPORTS]
OUT_CSV = config.DATA_DIR / "a2" / "city_tax_measures.csv"
CITIES_CSV = config.DATA_DIR / "reference" / "california_cities_sco.csv"
# Counties with no incorporated city do not appear in the State Controller city list.
COUNTIES_WITHOUT_CITIES = ("Alpine", "Mariposa", "Trinity")

PCT = r"(\d{1,3}(?:\.\d)?)\s*%"
OUTCOME = re.compile(r"\b(PASS|FAIL)\w*\s*$", re.I)
HEADING = re.compile(r"(2/3|two.thirds|majority|maj\.?\s*vote|55\s*%\s*vote)", re.I)
SUMMARY = re.compile(r"^City\s*(?:2/3\s*Vote|Special\s*Tax.*\(2/3\s*Vote\))\s+(\d+)\s+(\d+)\s+\d+%", re.I)


def load_places() -> tuple[list[tuple[str, str]], list[str]]:
    """(squashed city name, official name) longest first, and squashed county names."""
    with open(CITIES_CSV, newline="") as f:
        rows = list(csv.DictReader(f))
    cities = sorted({(pt.squash(r["entity_name"]), r["entity_name"]) for r in rows}, key=lambda c: -len(c[0]))
    counties = {pt.squash(r["county"]) for r in rows} | {pt.squash(c) for c in COUNTIES_WITHOUT_CITIES}
    return cities, sorted(counties, key=len, reverse=True)


CITIES, COUNTIES = load_places()


def city_of(line: str) -> str | None:
    m = re.match(r"^(?:City|Town)\s+of\s+", line, re.I)
    s = pt.squash(line[m.end() :] if m else line)
    for key, name in CITIES:
        if s.startswith(key):
            rest = s[len(key) :]
            # "County" right after the name means a county agency ("Santa Barbara County ..."), except in
            # the old "City of X <county> County Measure" format, which starts with "City of".
            if (
                m
                or rest.startswith(("measure", "prop"))
                or any(rest.startswith(c) and not rest.startswith(f"{c}county") for c in COUNTIES)
            ):
                return name
    return None


NEEDED = {50.0: "majority", 55.0: "55_percent", 66.7: "two_thirds"}


def read_vote(line: str) -> tuple[float | None, str, float | None]:
    """(yes %, outcome, needed %) from one result row; blanks where the row doesn't say.

    Rows read "... [needed %] yes % [no %] PASS|FAIL ...". A tax rate such as "5%" can precede these numbers.
    Rows without PASS/FAIL are not result rows.
    """
    hits = list(re.finditer(r"\b(PASS|FAIL)", line, re.I))
    if not hits:
        return None, "", None
    hit = hits[-1]  # the last PASS/FAIL on the line is the result
    p = [float(x) for x in re.findall(PCT, line[: hit.start()])]
    if not p:
        return None, "", None
    if len(p) >= 2 and abs(p[-2] + p[-1] - 100) <= 1.5:  # yes % and no %
        yes, before = p[-2], p[-3] if len(p) >= 3 else None
    else:
        yes, before = p[-1], p[-2] if len(p) >= 2 else None
    needed = before if before in NEEDED else None
    return yes, hit.group(1).upper(), needed


def is_bond(heading: str, line: str) -> bool:
    """General obligation bonds: the table heading says so, or the rate is per $100k of assessed value."""
    return bool(
        re.search(r"bond|g\.\s*o\.", pt.squash(heading)) or re.search(r"/\s*\$\s*100\s*k", line, re.I)
    )


def parse(source: pt.Source, lines: list[str]) -> list[dict]:
    rows, heading = [], ""
    for i, raw in enumerate(lines):
        line = re.sub(r"^\d{1,2}/\d{1,2}/\d{2,4}\s+", "", raw)  # some tables start with the date
        if not re.search(PCT, line):
            if HEADING.search(line) and len(line) < 140 and line[0].isupper():
                heading = line  # a table heading (narrative sentences start lower case mid-paragraph)
            continue
        city = city_of(line)
        if not city:
            continue
        yes, outcome, needed = read_vote(line)
        if yes is None:
            continue
        if needed is not None:
            vote = NEEDED[needed]
        elif outcome == "FAIL" and yes > 50:
            vote = "two_thirds"  # cities have no 55% threshold, so failing above 50% means two-thirds
        else:
            vote = ""
        rows.append(
            {
                "report": source.name,
                "election": source.name[5:9],  # YYMM
                "city": city,
                "yes_pct": yes,
                "outcome": outcome,
                "vote_needed": vote,
                "vote_needed_from": "printed" if needed is not None else ("failed above 50%" if vote else ""),
                "would_pass_at_55": vote == "two_thirds" and outcome == "FAIL" and 55 <= yes < 66.67,
                "kind": "bond" if is_bond(heading, line) else "tax",
                "table_heading": heading,
                "line": raw,
                "line_no": i,
            }
        )
    return rows


def summary_counts(lines: list[str]) -> tuple[int, int] | None:
    """The report's own count of city two-thirds measures and passes."""
    for x in lines:
        m = SUMMARY.search(x)
        if m:
            return int(m.group(1)), int(m.group(2))
    return None


def check(source: pt.Source, lines: list[str], rows: list[dict]) -> list[str]:
    """Our two-thirds failures can't exceed the report's own count of city two-thirds failures."""
    s = summary_counts(lines)
    if s is None:
        return ["no city two-thirds summary line in the report"]
    fails = sum(r["vote_needed"] == "two_thirds" and r["outcome"] == "FAIL" for r in rows)
    if fails > s[0] - s[1]:
        return [f"{fails} city two-thirds failures extracted; report counts {s[0] - s[1]}"]
    return []


def summarize(source: pt.Source, lines: list[str], rows: list[dict]) -> dict:
    """One row per election for the checks file: the report's own totals next to what we extracted."""
    s = summary_counts(lines)
    return {
        "election": source.name[5:9],
        "report_city_two_thirds_measures": s[0] if s else "",
        "report_city_two_thirds_passed": s[1] if s else "",
        "extracted_city_rows": len(rows),
        "extracted_two_thirds_failures": sum(
            r["vote_needed"] == "two_thirds" and r["outcome"] == "FAIL" for r in rows
        ),
        "extracted_would_pass_at_55": sum(r["would_pass_at_55"] for r in rows),
        "extracted_would_pass_at_55_taxes": sum(r["would_pass_at_55"] and r["kind"] == "tax" for r in rows),
    }


def main() -> None:
    pt.run(SOURCES, parse, OUT_CSV, check=check, summarize=summarize)


if __name__ == "__main__":
    main()
