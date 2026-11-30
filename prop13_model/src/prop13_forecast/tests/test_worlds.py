import numpy as np
import pytest

from prop13_forecast.modeling import worlds


def test_save_and_load_round_trip(tmp_path):
    a = np.arange(6.0).reshape(2, 3)
    worlds.save_paths(tmp_path / "p.npz", {"x": a})
    np.testing.assert_array_equal(worlds.load_paths(tmp_path / "p.npz")["x"], a)


def test_paired_rows_difference_is_per_draw_not_a_difference_of_ranges():
    base = np.array([[10.0], [20.0], [30.0], [40.0], [50.0]])
    alt = base + np.array(
        [[5.0], [4.0], [3.0], [2.0], [1.0]]
    )  # the effect is larger where the base is smaller
    (row,) = worlds.paired_rows("x", base, alt, np.array([1]))
    assert row["diff_p50"] == pytest.approx(3.0)
    assert row["diff_p10"] == pytest.approx(1.4) and row["diff_p90"] == pytest.approx(4.6)
    # subtracting the two ranges would give 5 at every quantile and hide that the effect varies
    assert row["with_p50"] - row["base_p50"] == pytest.approx(row["diff_p50"])


def test_paired_rows_rejects_mismatched_draws():
    with pytest.raises(ValueError):
        worlds.paired_rows("x", np.zeros((3, 2)), np.zeros((4, 2)), np.array([1, 2]))
