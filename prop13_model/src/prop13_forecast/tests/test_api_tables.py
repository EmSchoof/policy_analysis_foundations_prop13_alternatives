"""The reusable API -> CSV/JSON process and the shared writers, with the network replaced by fakes."""

import csv
import json

import pytest

from prop13_forecast.ingest import api_tables as at
from prop13_forecast.ingest import table_io


def test_write_rows_picks_format_by_extension(tmp_path):
    rows = [{"a": 1}, {"a": 2, "b": "x"}]
    table_io.write_rows(rows, tmp_path / "r.csv")
    table_io.write_rows(rows, tmp_path / "r.json")
    assert list(csv.DictReader(open(tmp_path / "r.csv"))) == [{"a": "1", "b": ""}, {"a": "2", "b": "x"}]
    assert json.loads((tmp_path / "r.json").read_text()) == rows
    with pytest.raises(ValueError):
        table_io.write_rows(rows, tmp_path / "r.txt")


def test_odata_pages_until_a_short_page(monkeypatch):
    data = [{"i": i} for i in range(5)]
    seen = []

    def fake(url, params):
        seen.append(params["$skip"])
        return {"value": data[params["$skip"] : params["$skip"] + params["$top"]]}

    monkeypatch.setattr(at, "get_json", fake)
    assert at.odata_rows("u", {"$filter": "x"}, page_size=2) == data
    assert seen == [0, 2, 4]


def test_socrata_pages_with_offset(monkeypatch):
    data = [{"i": i} for i in range(4)]
    monkeypatch.setattr(at, "get_json", lambda url, p: data[p["$offset"] : p["$offset"] + p["$limit"]])
    assert at.socrata_rows("u", page_size=2) == data  # pages of 2, 2, then an empty page


def test_save_records_the_source(tmp_path):
    at.save([{"a": 1}], tmp_path / "d.csv", source={"url": "https://example.org/api"})
    meta = json.loads((tmp_path / "d_source.json").read_text())[0]
    assert meta["url"] == "https://example.org/api" and meta["rows"] == 1 and "pulled_utc" in meta


def test_json_rows_reads_the_top_level_list_or_the_list_under_a_key(monkeypatch):
    monkeypatch.setattr(at, "get_json", lambda url, params=None: {"data": [{"a": 1}], "n": 1})
    assert at.json_rows("u", rows_key="data") == [{"a": 1}]
    monkeypatch.setattr(at, "get_json", lambda url, params=None: [{"a": 2}])
    assert at.json_rows("u") == [{"a": 2}]


def test_odata_stops_on_an_empty_page_even_with_a_next_link(monkeypatch):
    # A server that keeps sending a nextLink with no rows must not make the loop run forever.
    calls = []

    def fake(url, params):
        calls.append(params["$skip"])
        return {"value": [{"i": 0}] if len(calls) == 1 else [], "@odata.nextLink": "more"}

    monkeypatch.setattr(at, "get_json", fake)
    assert at.odata_rows("u", page_size=2) == [{"i": 0}]
    assert calls == [0, 1]
