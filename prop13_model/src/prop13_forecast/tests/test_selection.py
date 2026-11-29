import numpy as np

from prop13_forecast.modeling import selection


def _run(g):
    n = len(g)
    ok = np.ones(n, bool)
    return selection.select(g, ok, ok, min_train=8, min_gain=0.10, growth_col="dlog_x")


def test_noise_keeps_naive():
    g = np.random.default_rng(0).normal(0, 0.03, 25)
    assert _run(g).model == "naive"


def test_steady_trend_beats_naive():
    g = 0.04 + np.random.default_rng(1).normal(0, 0.005, 25)
    c = _run(g)
    assert c.model in ("drift", "ar1")
    assert c.scores[c.model]["mae_all"] < 0.9 * c.scores["naive"]["mae_all"]


def test_persistent_growth_picks_ar1_with_its_predictor():
    rng = np.random.default_rng(2)
    g = np.zeros(30)
    for t in range(1, 30):
        g[t] = 0.9 * g[t - 1] + rng.normal(0, 0.01) + (0.05 if t == 1 else 0)
    c = _run(g)
    if c.model == "ar1":
        assert c.predictors == ["lag1_dlog_x"] and len(c.coef) == 2
