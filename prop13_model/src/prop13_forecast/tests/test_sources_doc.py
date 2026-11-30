"""docs/04_sources.md is the register of every source. These tests fail when something is added to the
code or the data folder without being listed there."""

import re

from prop13_forecast import config
from prop13_forecast.modeling import impact

DOC = (config.ROOT / "docs" / "04_sources.md").read_text(encoding="utf-8")
INGEST = (config.PROJECT_DIR / "src" / "prop13_forecast" / "ingest" / "sources.py").read_text(
    encoding="utf-8"
)


def test_every_downloaded_resource_is_listed():
    resources = re.findall(r'@dlt\.resource\(name="(\w+)"', INGEST)
    assert resources
    assert [r for r in resources if f"`{r}`" not in DOC] == []


def test_every_bls_series_and_endpoint_is_listed():
    ids = [*config.BLS_SERIES, config.SCO_BASE_URL, config.SCO_CITY_REVENUES]
    ids += [config.BLS_API_URL, config.HCD_APR_URL]
    assert [i for i in ids if i not in DOC] == []


def test_every_data_file_is_listed_and_exists():
    files = [*config.REFERENCE_FILES, *config.IMPACT_INPUT_FILES]
    assert [f.name for f in files if f"`{f.name}`" not in DOC] == []
    assert all(f.exists() for f in files)


def test_every_csv_in_data_is_either_loaded_or_a_model_input():
    known = {*config.REFERENCE_FILES, *config.IMPACT_INPUT_FILES}
    # shared files sit directly in data/; the A4 and status-quo folders hold the loaded reference files
    in_use = [*config.DATA_DIR.glob("*.csv"), *config.A4_DIR.glob("*.csv")]
    assert sorted(f.name for f in in_use if f not in known) == []


def test_every_model_input_is_in_the_register():
    A = impact.load_assumptions(config.IMPACT_ASSUMPTIONS)
    assert [k for k in A if f"`{k}`" not in DOC] == []
