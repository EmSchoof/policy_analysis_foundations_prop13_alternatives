"""The reusable PDF -> CSV process (download -> extract -> check -> CSV -> delete), on made-up data."""

import csv

from prop13_forecast.ingest import pdf_tables as pt

SRC = pt.Source("report1", "https://example.invalid/report1.pdf")


def test_squash_joins_broken_words():
    assert pt.squash("Hum boldt  County") == "humboldtcounty"


def test_write_csv_unions_columns(tmp_path):
    p = tmp_path / "x.csv"
    pt.write_csv([{"a": 1}, {"a": 2, "b": 3}], p)
    assert list(csv.DictReader(open(p))) == [{"a": "1", "b": ""}, {"a": "2", "b": "3"}]


def test_run_writes_rows_and_checks_and_cleans_up(tmp_path, monkeypatch):
    made = []

    def fake_download(source, folder):
        made.append(folder)
        return folder / "x.pdf"

    monkeypatch.setattr(pt, "download", fake_download)
    monkeypatch.setattr(pt, "pdf_lines", lambda path: ["Alpha 1", "Beta 2"])
    out = tmp_path / "rows.csv"
    report = pt.run(
        [SRC],
        parse=lambda s, lines: [{"line": x} for x in lines],
        out_csv=out,
        check=lambda s, lines, rows: [] if len(rows) == 2 else ["wrong"],
        summarize=lambda s, lines, rows: {"n_lines": len(lines)},
    )
    assert report == [{"source": SRC.name, "url": SRC.url, "rows": 2, "n_lines": 2, "problems": ""}]
    assert len(list(csv.DictReader(open(out)))) == 2
    assert (tmp_path / "rows_checks.csv").exists()
    assert not made[0].exists()  # the temporary download folder is deleted
