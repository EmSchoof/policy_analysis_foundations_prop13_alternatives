import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from prop13_forecast import config
from prop13_forecast.reporting import export


def test_chart_key_files_a_chart_under_its_alternative():
    assert export.chart_key("A4", "cost_splits") == "a4_housing_allocation/cost_splits"
    assert export.chart_key("all", "impact_break_even") == "all_alternatives/impact_break_even"
    assert set(config.CHART_FOLDERS) == {"A1", "A2", "A3", "A4", "all"}


def test_export_writes_only_pngs_in_the_alternatives_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT", tmp_path)
    fig = plt.figure()
    export.export_figures([(export.chart_key("A3", "demo"), fig)], tmp_path / "charts")
    plt.close(fig)
    files = sorted(
        p.relative_to(tmp_path / "charts").as_posix() for p in (tmp_path / "charts").rglob("*") if p.is_file()
    )
    assert files == ["a3_reassessment/demo.png"]  # no SVG, no PDF
