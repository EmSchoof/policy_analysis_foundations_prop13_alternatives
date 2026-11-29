"""Revenue stability (effectiveness criterion): how much each city revenue source swings.

The memo scores each alternative partly on whether its new revenue comes from a stable source (the
property tax) or a volatile one (sales or income tax). This turns that into a measured comparison
from the State Controller's history of California cities' revenue, in real dollars:

    volatility      standard deviation of real log-growth (all years)
    worst_year      lowest real log-growth
    worst_fy        the fiscal year in which that happened
    recession_mean  average real log-growth in recession fiscal years (config.RECESSION_FYS)
"""

from __future__ import annotations

import numpy as np


def stability(fy: np.ndarray, level_real: np.ndarray, recession_fys) -> dict[str, float]:
    fy, y = np.asarray(fy), np.asarray(level_real, float)
    ok = np.isfinite(y) & (y > 0)
    fy, y = fy[ok], y[ok]
    if len(y) < 3:
        return {
            "n_years": len(y),
            "volatility": np.nan,
            "worst_year": np.nan,
            "worst_fy": None,
            "recession_mean": np.nan,
        }
    g, gy = np.diff(np.log(y)), fy[1:]
    rec = np.isin(gy, list(recession_fys))
    return {
        "n_years": int(len(g)),
        "volatility": float(np.std(g, ddof=1)),
        "worst_year": float(g.min()),
        "worst_fy": int(gy[np.argmin(g)]),
        "recession_mean": float(g[rec].mean()) if rec.any() else np.nan,
    }
