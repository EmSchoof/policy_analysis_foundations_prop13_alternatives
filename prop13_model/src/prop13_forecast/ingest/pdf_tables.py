"""Reusable PDF -> CSV extraction: download PDFs to a temporary folder, read their text line by line,
turn matching lines into rows, check the rows, write one CSV, and delete the downloads.

Only the code and the CSV live in the repo; the PDFs are re-downloadable from their URLs.

Use it by writing a small "spec" module for each source:

    from prop13_forecast.ingest import pdf_tables as pt

    sources = [pt.Source("report_2024", "https://example.org/report_2024.pdf"), ...]

    def parse(source, lines):          # -> list of dict rows for that PDF
        ...

    def check(source, lines, rows):    # -> list of problems ([] = OK); optional
        ...

    def summarize(source, lines, rows):  # -> extra columns for the checks file; optional
        ...

    pt.run(sources, parse, out_csv=Path("data/x/rows.csv"), check=check, summarize=summarize)

`run` returns a report of row counts and problems per PDF, and writes `<out_csv stem>_checks.csv` next to
the CSV so every check result is tracked with the data.
"""

from __future__ import annotations

import csv
import re
import shutil
import tempfile
import urllib.request
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

USER_AGENT = "data-client"


@dataclass(frozen=True)
class Source:
    name: str  # short id, kept in every row (e.g. "report_2024")
    url: str


def download(source: Source, folder: Path, timeout: int = 120) -> Path:
    """Download one PDF into `folder` and confirm it is a PDF."""
    path = folder / f"{source.name}.pdf"
    req = urllib.request.Request(source.url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r, open(path, "wb") as f:  # noqa: S310 (https)
        shutil.copyfileobj(r, f)
    if path.read_bytes()[:5] != b"%PDF-":
        raise ValueError(f"{source.url} did not return a PDF")
    return path


def pdf_lines(path: Path) -> list[str]:
    """Every text line of a PDF, whitespace collapsed, empty lines dropped."""
    from pypdf import PdfReader

    lines = []
    for page in PdfReader(path).pages:
        for line in (page.extract_text() or "").splitlines():
            line = re.sub(r"\s+", " ", line).strip()
            if line:
                lines.append(line)
    return lines


def squash(text: str) -> str:
    """Lower case with no spaces: PDF text often breaks words ('Hum boldt'), so match on this form."""
    return re.sub(r"\s+", "", text).lower()


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


Parse = Callable[[Source, list[str]], list[dict]]
Check = Callable[[Source, list[str], list[dict]], list[str]]
Summarize = Callable[[Source, list[str], list[dict]], dict]


def run(
    sources: Iterable[Source],
    parse: Parse,
    out_csv: Path,
    check: Check | None = None,
    summarize: Summarize | None = None,
    keep_pdfs: Path | None = None,
) -> list[dict]:
    """Download -> extract -> check -> write CSV -> delete downloads. Returns one check row per source.

    check: returns a list of problems for one PDF ([] = OK).
    summarize: returns extra per-PDF columns for the checks file (e.g. the PDF's own totals).
    keep_pdfs: a folder to copy the PDFs into instead of deleting them (for debugging only).
    """
    rows, report = [], []
    tmp = Path(tempfile.mkdtemp(prefix="pdf_tables_"))
    try:
        for s in sources:
            lines = pdf_lines(download(s, tmp))
            found = parse(s, lines)
            problems = check(s, lines, found) if check else []
            rows += found
            extra = summarize(s, lines, found) if summarize else {}
            report.append(
                {"source": s.name, "url": s.url, "rows": len(found), **extra, "problems": "; ".join(problems)}
            )
            print(f"  {s.name}: {len(found)} rows" + (f"  ! {'; '.join(problems)}" if problems else ""))
        if keep_pdfs:
            keep_pdfs.mkdir(parents=True, exist_ok=True)
            for p in tmp.glob("*.pdf"):
                shutil.copy(p, keep_pdfs / p.name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    write_csv(rows, out_csv)
    write_csv(report, out_csv.with_name(f"{out_csv.stem}_checks.csv"))
    n_bad = sum(bool(r["problems"]) for r in report)
    print(f"Wrote {out_csv} ({len(rows)} rows); {n_bad} of {len(report)} sources have problems")
    return report
