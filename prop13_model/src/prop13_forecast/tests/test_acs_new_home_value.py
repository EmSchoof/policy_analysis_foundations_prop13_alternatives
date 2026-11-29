from prop13_forecast.ingest import acs_new_home_value as acs


def test_pull_reads_value_and_margin_from_the_census_response(monkeypatch):
    def fake(url, params):
        assert params["id"] == "ACSDT1Y2024.B25107"
        return {"response": {"data": [["NAME", acs.VALUE, acs.MOE], ["California", "722200", "13083"]]}}

    monkeypatch.setattr(acs.at, "get_json", fake)
    assert acs.pull((2024,)) == [
        {
            "survey_year": 2024,
            "median_value_built_2020_or_later": 722200,
            "margin_of_error": 13083,
            "source": "Census ACS 1-year 2024, table B25107, California (data.census.gov)",
        }
    ]
