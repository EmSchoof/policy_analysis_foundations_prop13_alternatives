"""One-page overview charts for a general audience: the status quo, and each alternative with its results.

Plain words, big numbers, direct labels, one idea per panel. Every builder takes plain data (lists, arrays,
dicts) so it can be tested without the model; `analysis/07_overviews.py` assembles the data from the model's
output tables. "Middle result" and "shaded area" mean the model's 50th percentile and its 10th to 90th
percentile range.
"""

from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

# Presentation palette, from the Canva template (dark slate, cream, tan, grey-teal). Overview pages only.
INK, INK_2, SURFACE, GRID = "#232c2b", "#35434e", "#ffffff", "#cebbaa"
# Lato is the template font; it falls back to DejaVu Sans where Lato is not installed.
plt.rcParams["font.family"] = ["Lato", "DejaVu Sans"]

BLUE, AMBER, GRAY, GREEN, ORANGE, PURPLE = "#2a78d6", "#eda100", "#8a8985", "#1fa97a", "#ee6a35", "#7a5bd1"
# One color per alternative, the same on every page and in the shared revenue chart. The other colors keep
# their status-quo meaning (property tax blue, sales tax amber, other taxes gray, new homes green).
ALT_COLORS = {"A2": "#dc143c", "A3": "#2b0f6b", "A4": "#1f3f7a"}  # crimson, deep indigo, twilight blue
FIG_SIZE = (15, 10)


def short_dollars(v: float) -> str:
    """'$17.81B', '$913M' for tight spaces (billions carry two decimals)."""
    a = abs(v)
    if a >= 1e9:
        return f"\\${v / 1e9:,.2f} B"
    if a >= 1e6:
        return f"\\${v / 1e6:,.0f} M"
    return f"\\${v / 1e3:,.0f} K"


def _esc(text: str) -> str:
    """Escape dollar signs so matplotlib does not read a pair of them as math (e.g. '$26M ... $73M')."""
    return text.replace("$", r"\$")


def _wrap(text: str, width: int) -> str:
    return "\n".join(textwrap.fill(p, width) if p else "" for p in text.split("\n"))


def _page(
    title: str,
    subtitle: str,
    source: str,
    rows: int = 2,
    cols: int = 2,
    height: float = FIG_SIZE[1],
    top_in: float = 3.3,
    **grid,
):
    """A titled page with a grid of panels; returns (fig, gridspec). Sizes are set in inches so that panel
    titles, notes and axis labels always have room."""
    fig = plt.figure(figsize=(FIG_SIZE[0], height))
    fig.patch.set_facecolor(SURFACE)
    fig.text(0.04, 1 - 0.30 / height, title, fontsize=28, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(
        0.04, 1 - 0.95 / height, _esc(_wrap(subtitle, 92)), fontsize=15, color=INK_2, ha="left", va="top",
        linespacing=1.35,
    )  # fmt: skip
    fig.text(0.04, 0.2 / height, _esc(_wrap(source, 150)), fontsize=10.5, color=INK_2, ha="left", va="bottom")
    top_in, bottom_in, gap_in = top_in, 1.35, 1.25  # gap between panel rows holds the next panel's title
    axes_h = (height - top_in - bottom_in - (rows - 1) * gap_in) / rows
    gs = GridSpec(
        rows, cols, figure=fig, left=0.06, right=0.97, top=1 - top_in / height, bottom=bottom_in / height,
        hspace=gap_in / axes_h, wspace=0.22, **grid,
    )  # fmt: skip
    return fig, gs


def _heading(ax, title: str, note: str | None = None) -> None:
    """A panel title and optional note, placed above the axes in points so they never overlap."""
    note_text = _wrap(note, 60) if note else ""
    note_h = 16.0 * (note_text.count("\n") + 1) if note else 0.0
    if note:
        ax.annotate(
            note_text, (0, 1), xycoords="axes fraction", xytext=(0, 5), textcoords="offset points",
            fontsize=12.5, color=INK_2, va="bottom", linespacing=1.25,
        )  # fmt: skip
    ax.annotate(
        _wrap(title, 46), (0, 1), xycoords="axes fraction", xytext=(0, 9 + note_h),
        textcoords="offset points",
        fontsize=16, fontweight="bold", color=INK, va="bottom", linespacing=1.15,
    )  # fmt: skip


def _panel(ax, title: str, note: str | None = None) -> None:
    """Panel with a plain-language question as its title and a clean, quiet frame."""
    _heading(ax, title, note)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, labelsize=13, colors=INK_2)
    ax.set_facecolor(SURFACE)


def _tiles(
    ax, items: list[tuple[str, str, str]], title: str | None = None, colors=None, highlight=None
) -> None:
    """Stacked 'scorecard' boxes: (heading, big text, small text), each with a colored edge. One text size for
    all tiles (the largest at which they fit); each box is as tall as its own text needs, and any spare
    height is shared out equally."""
    ax.axis("off")
    if title:
        _heading(ax, title)
    total_pt = ax.get_position().height * ax.figure.get_figheight() * 72
    gap = 6.0

    def layout(scale: float):
        out = []
        for _, big, small in items:
            big_t, small_t = _wrap(big, int(40 / scale)), _wrap(small, int(52 / scale))
            off_big = 26 * scale
            off_small = off_big + 21 * scale * (big_t.count("\n") + 1) + 4
            need = off_small + 17.5 * scale * (small_t.count("\n") + 1) + 8
            out.append((big_t, small_t, off_big, off_small, need))
        return out

    scale = 0.6  # the smallest size tried
    for cand in (1.0, 0.92, 0.85, 0.78, 0.7, 0.65, 0.6):
        if sum(r[4] for r in layout(cand)) + gap * (len(items) - 1) <= total_pt:
            scale = cand
            break
    rows = layout(scale)
    spare = max(0.0, total_pt - gap * (len(items) - 1) - sum(r[4] for r in rows)) / len(items)
    top = total_pt
    for i, ((head, _, _), (big_t, small_t, off_big, off_small, need)) in enumerate(
        zip(items, rows, strict=True)
    ):
        tile_h = need + spare
        edge = colors[i] if colors else BLUE

        def frac(pt: float, top=top) -> float:
            return (top - pt) / total_pt

        ax.add_patch(FancyBboxPatch(
            (0, frac(tile_h)), 1, tile_h / total_pt, boxstyle="round,pad=0,rounding_size=0.02",
            fc="white", ec=(edge if i == highlight else GRID), lw=(2.4 if i == highlight else 1.2),
            transform=ax.transAxes,
        ))  # fmt: skip
        ax.add_patch(FancyBboxPatch(
            (0, frac(tile_h)), 0.012, tile_h / total_pt, boxstyle="square,pad=0", fc=edge, ec="none",
            transform=ax.transAxes,
        ))  # fmt: skip
        kw = dict(va="top", transform=ax.transAxes)
        ax.text(0.04, frac(8), head.upper(), fontsize=10.5 * scale, color=INK_2, fontweight="bold", **kw)
        ax.text(0.04, frac(off_big), big_t, fontsize=17 * scale, color=INK, fontweight="bold",
                linespacing=1.15, **kw)  # fmt: skip
        ax.text(0.04, frac(off_small), small_t, fontsize=13.5 * scale, color=INK_2, linespacing=1.3, **kw)
        top -= tile_h + gap


def _slope_m(b: float) -> str:
    return f"{'+' if b >= 0 else '−'}\\${abs(b):,.1f} M"


def linear_fit(x, y) -> tuple[float, float, float]:
    """Ordinary least squares y = a + b*x. Returns (slope b, intercept a, R squared)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    b, a = np.polyfit(x, y, 1)
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum((y - (a + b * x)) ** 2)) / ss_tot if ss_tot > 0 else 1.0
    return float(b), float(a), r2


def regression_stats(x, y) -> dict[str, float]:
    """OLS y = a + b*x with the statistics a reader needs: slope and its 95% confidence interval, R squared,
    the p-value of the slope (two-sided t test) and n. The same numbers go to the regression table."""
    from scipy import stats

    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    b, a, r2 = linear_fit(x, y)
    resid = y - (a + b * x)
    sxx = float(np.sum((x - x.mean()) ** 2))
    se = float(np.sqrt(np.sum(resid**2) / (n - 2) / sxx))
    t = stats.t.ppf(0.975, n - 2)
    p = float(2 * stats.t.sf(abs(b / se), n - 2))
    return {
        "n": n,
        "slope": b,
        "intercept": a,
        "r2": r2,
        "slope_se": se,
        "slope_ci_low": b - t * se,
        "slope_ci_high": b + t * se,
        "p_value": p,
    }


def _band(ax, x, p10, p50, p90, color, label: str | None = None) -> None:
    ax.fill_between(x, p10, p90, color=color, alpha=0.14, lw=0)
    ax.plot(x, p50, color=color, lw=2.6, label=label, solid_capstyle="round")


def _end_label(ax, x, y, text, color=INK, dy=0, ha="left") -> None:
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(6 if ha == "left" else -6, dy),
        textcoords="offset points",
        fontsize=13,
        color=color,
        va="center",
        ha=ha,
        fontweight="bold",
    )


_SPREAD_NOTE = (
    "Line = median simulated future (half above, half below). Shaded = where 8 in 10 land each year."
)


def revenue_note(highlight: str | None) -> str:
    if highlight == "A3":
        return "A what-if: the dashed lines are published estimates, so there is no spread of outcomes."
    if highlight is None:
        return _SPREAD_NOTE + " Dashed = A3 what-if."
    return _SPREAD_NOTE


def _revenue_chart(ax, rev: dict, highlight: str | None) -> None:
    """THE chart of the project: the extra revenue an alternative gives cities, compared with doing nothing.
    With highlight set ('A2', 'A3' or 'A4') only doing nothing and that alternative are drawn; with None
    (the status quo page) all three alternatives are drawn, for comparison.

    rev: fyears, a2 (p10, p50, p90 in dollars), a3 (low, high; fixed what-if amounts), a4_low and a4_high
    ((p10, p50, p90)). Doing nothing is the zero line. All lines are statewide totals."""
    fy = np.asarray(rev["fyears"])
    m = 1e6

    def shown(key: str) -> bool:
        return highlight in (None, key)

    ax.hlines(0, fy[0], fy[-1], color=INK_2, lw=1.8, zorder=2)
    c2, c3, c4 = ALT_COLORS["A2"], ALT_COLORS["A3"], ALT_COLORS["A4"]
    p10, p50, p90 = (np.asarray(v) / m for v in rev["a2"])
    lo, hi = rev["a3"][0] / m, rev["a3"][1] / m
    tops = []  # the largest value drawn, to size the y-axis to what is shown
    fits = []  # the least-squares line through each line's middle estimate
    items = [(0.0, "Doing nothing  \\$0", INK_2)]
    if shown("A2"):
        ax.fill_between(fy, p10, p90, color=c2, alpha=0.16, lw=0)
        ax.plot(fy, p50, color=c2, lw=2.6)
        tops.append(np.max(p90))
        fits.append(("55% vote", c2, p50))
        items.append((p50[-1], f"55% vote  {short_dollars(rev['a2'][1][-1])}", c2))
    if shown("A3"):
        ax.fill_between(fy, lo, hi, facecolor="none", edgecolor=c3, hatch="////", lw=0)
        for v in (lo, hi):  # a what-if: dashed, fixed amounts (no likely range)
            ax.plot(fy, np.full(len(fy), v), color=c3, lw=2.2, ls=(0, (5, 3)))
        tops.append(hi)
        items.append(((lo + hi) / 2, f"What-if  {short_dollars(lo * m)} to {short_dollars(hi * m)}", c3))
    if shown("A4"):
        for key, name, light in (("a4_high", "High case", True), ("a4_low", "Low case", False)):
            q10, q50, q90 = (np.asarray(v) / m for v in rev[key])
            ax.fill_between(fy, q10, q90, color=c4, alpha=0.07 if light else 0.14, lw=0)
            ax.plot(fy, q50, color=c4, lw=2.6, alpha=0.6 if light else 1.0)
            tops.append(np.max(q90))
            fits.append((name, c4, q50))
            items.append((q50[-1], f"{name}  {short_dollars(rev[key][1][-1])}", c4))
    top = max(tops)
    fit_handles = []
    for name, color, y in fits:
        b, a, r2 = linear_fit(fy, y)
        ax.plot(fy, a + b * fy, color=INK, lw=1.3, ls=(0, (5, 3)), zorder=4)
        fit_handles.append((name, color, b, r2))
    ax.set_ylim(-0.04 * top, top * 1.6)
    ax.set_xlim(fy[0], fy[-1] + 6.0)
    _trim_x(ax, fy[0], fy[-1], 2)
    ax.yaxis.set_major_formatter(lambda v, _: f"\\${v / 1000:.1f} B" if v >= 1000 else f"\\${v:,.0f} M")
    ax.xaxis.set_major_formatter(lambda v, _: _year(v))
    _spread_labels(ax, fy[-1], items)
    handles = []
    for name, color, b, r2 in fit_handles:
        handles.append(
            Line2D([0], [0], color=color, lw=2.6, label=f"{name}: {_slope_m(b)} a year, R² = {r2:.2f}")
        )
    if shown("A3"):
        handles.append(
            Line2D([0], [0], color=c3, lw=2.2, ls=(0, (5, 3)), label="What-if: dashed, fixed estimates")
        )
    key_title = "Key (dashed = trend line: slope, R²)" if highlight != "A3" else "Key"
    ax.legend(
        handles=handles, loc="upper left", fontsize=12, frameon=True, facecolor=SURFACE, edgecolor=GRID,
        framealpha=0.95, handlelength=2.4, title=key_title, title_fontsize=12, alignment="left",
    )  # fmt: skip


def _trim_x(ax, first: float, last: float, step: int) -> None:
    """End the x-axis at the last year of data. The blank space to its right only holds the end labels."""
    ax.spines["bottom"].set_bounds(first, last)
    ax.set_xticks(list(range(int(first), int(last) + 1, step)))


def _year(v: float) -> str:
    return f"{int(v)}"


def _spread_labels(ax, x, items: list[tuple[float, str, str]]) -> None:
    """End-of-line labels at the right of the lines, moved apart so that none overlap: (y, text, color)."""
    fig = ax.figure
    px_per_pt = fig.dpi / 72
    ys = [ax.transData.transform((x, y))[1] for y, _, _ in items]
    order = sorted(range(len(items)), key=lambda i: -ys[i])
    placed: list[float] = []
    for i in order:
        y = ys[i] if not placed else min(ys[i], placed[-1] - 19 * px_per_pt)
        placed.append(y)
        _, text, color = items[i]
        arrow = None
        if abs(y - ys[i]) > 4:
            arrow = dict(arrowstyle="-", color=color, lw=0.6, alpha=0.5, shrinkA=0, shrinkB=0)
        ax.annotate(
            text, xy=(x, items[i][0]), xytext=(6, (y - ys[i]) / px_per_pt), textcoords="offset points",
            fontsize=13, color=color, va="center", fontweight="bold", arrowprops=arrow,
        )  # fmt: skip


def top_label_y(ax, hist, p90) -> float:
    """Height for a label at the top-left of the do-nothing chart (in $B)."""
    return float(max(np.max(hist), np.max(p90))) * 1.10


def _doing_nothing_chart(ax, total: dict) -> None:
    """City taxes if nothing changes (all three sources, 2026 dollars, in $B): history as a line, and the
    simulated forecast as a middle line with its 10th-to-90th percentile band.

    total: fy, history (per fiscal year), years (forecast), forecast (p10, p50, p90 per year)."""
    fy = np.asarray(total["fy"])
    hist = np.asarray(total["history"]) / 1e9
    years = np.asarray(total["years"])
    p10, p50, p90 = (np.asarray(v) / 1e9 for v in total["forecast"])
    ax.plot(fy, hist, color=INK_2, lw=2.6)
    _band(ax, years, p10, p50, p90, INK_2)
    ax.axvline(fy[-1], color=GRID, lw=1.2)
    # Reference only: the history's own growth rate (a log-linear trend), continued to the forecast's end.
    # It is not the forecast: the forecast is "same as last year", the model chosen by the backtest.
    b, a = np.polyfit(fy, np.log(hist), 1)
    xs = np.arange(fy[0], years[-1] + 1)
    trend = np.exp(a + b * xs)
    ax.plot(xs, trend, color=INK_2, lw=1.6, ls=(0, (5, 3)), alpha=0.8)
    ax.text(
        fy[0], top_label_y(ax, hist, p90), f"Dashed: history's trend, {100 * (np.exp(b) - 1):.1f}% a year "
        "(reference only)", fontsize=9, color=INK_2, va="bottom", ha="left",
    )  # fmt: skip
    top = max(np.max(hist), np.max(p90), np.max(trend))
    ax.set_ylim(0, top * 1.18)
    ax.set_xlim(fy[0], years[-1] + 9.0)  # room for the end label
    _trim_x(ax, fy[0], years[-1], 5)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f} B")
    ax.xaxis.set_major_formatter(lambda v, _: _year(v))
    _end_label(ax, years[-1], p50[-1], f"Doing nothing  {short_dollars(p50[-1] * 1e9)}", color=INK_2)


def status_quo_overview(d: dict):
    """The status quo on one page, in two panels: doing nothing (city taxes, history and forecast) and the
    feasibility scorecard (one card per alternative, with its approval path).

    d: source, total (history, forecast), summary [{heading, big, small, color, key}]. Years are fiscal years
    (July to June), labeled by the year they end.
    """
    fig, gs = _page(
        "If nothing changes: California's city tax revenue",
        "City taxes in 2026 dollars, with no policy change. Each forecast year is the middle of 20,000 "
        "simulated futures; the shaded band is where 8 in 10 of them land.",
        d["source"],
        rows=1,
        height=10.5,
        top_in=3.1,
    )
    ax = fig.add_subplot(gs[0, 0])
    _panel(
        ax,
        "City taxes: history and forecast",
        "Solid: the middle forecast (flat, same as last year). Shaded: the 8 in 10 range. "
        "Dashed: the 2005 to 2025 trend, for reference only.",
    )
    _doing_nothing_chart(ax, d["total"])
    ax = fig.add_subplot(gs[0, 1])
    _tiles(
        ax,
        [(r["heading"], r["big"], r["small"]) for r in d["summary"]],
        title="Does it raise local revenue? (year 10), and who must approve it",
        colors=[r["color"] for r in d["summary"]],
    )
    return fig


# ---------------------------------------------------------------------------
# The three alternatives share one layout: the shared revenue chart and summary first, then the same
# panels in the same order with the same titles, then the scorecard (the same five headings on every page).
# ---------------------------------------------------------------------------


def _alternative_page(d: dict, key: str, title: str, subtitle: str):
    """An alternative's overview: two panels only, the shared revenue chart and who gains and who pays.

    d: source, revenue (as in _revenue_chart) and panels (one 'gain_pay' panel, as in comparison_chart)."""
    source = d["source"] + ("  " + d["inputs"] if d.get("inputs") else "")
    fig, gs = _page(title, subtitle, source, rows=1, height=10.5)
    ax = fig.add_subplot(gs[0, 0])
    _panel(
        ax,
        "Extra revenue for cities, compared with doing nothing",
        revenue_note(key),
    )
    _revenue_chart(ax, d["revenue"], key)
    pn = d["panels"][0]
    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, pn["title"], pn["note"])
    _gain_pay_bars(ax, pn["rows"], pn["color"], pn.get("whatif", False), pn.get("scale"))
    return fig


def stability_chart(rows: list[dict], title: str, subtitle: str, source: str):
    """How steady each city revenue source is: the worst single year, with a typical year's move beside each
    name. rows: label, color, swing (typical move, percent), worst (worst year, percent, negative)."""
    fig, gs = _page(title, subtitle, source, rows=1, height=7.0)
    ax = fig.add_subplot(gs[0, 0])
    _panel(ax, "Worst single year", STABILITY_NOTE)
    pos = ax.get_position()
    ax.set_position([pos.x0 + 0.12, pos.y0, pos.width - 0.12, pos.height])  # room for the source names
    _stability_bars(ax, rows)
    return fig


STABILITY_NOTE = "The biggest one-year drop, 2005 to 2025. Typical move shown under each name."


def _stability_bars(ax, rows: list[dict]) -> None:
    """One bar per source: its worst year. The name carries the typical year's move."""
    y = np.arange(len(rows))[::-1].astype(float)
    for yi, r in zip(y, rows, strict=True):
        ax.barh(yi, r["worst"], height=0.5, color=r["color"])
        ax.text(r["worst"] - 0.3, yi, f"{r['worst']:.1f}%", va="center", ha="right", fontsize=12,
                fontweight="bold", color=INK)  # fmt: skip
    ax.axvline(0, color=GRID, lw=1.2)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['label']}\n±{r['swing']:.1f}% typical year" for r in rows],
                       fontsize=12, color=INK, linespacing=1.4)  # fmt: skip
    ax.tick_params(length=0)
    ax.set_xlim(min(r["worst"] for r in rows) * 1.25, 0)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_ylim(-0.6, len(rows) - 0.4)


def housing_chart(title: str, subtitle: str, source: str, hist, fc, a4=None):
    """Net new housing units: the history, the status-quo forecast (median and 8 in 10 replays), and, if `a4`
    is given, the A4 high case (status quo plus the extra homes, median only).

    hist: (fiscal years, units); fc: (fiscal years, (p10, p50, p90)); a4: (fiscal years, median units)."""
    fig, gs = _page(title, subtitle, source, rows=1, height=8.5)
    ax = fig.add_subplot(gs[0, 0])
    _panel(ax, "Net new housing units a year", "Fiscal years. The forecast is the status quo: no policy change.")
    hy, hv = hist
    ax.plot(hy, hv, color=INK, lw=2)
    fy_, (p10, p50, p90) = fc
    _band(ax, fy_, p10, p50, p90, GRAY, "Status quo")
    ax.plot(fy_, p50, color=GRAY, lw=2, ls="--")
    if a4 is not None:
        ay, am = a4
        ax.plot(ay, am, color=ALT_COLORS["A4"], lw=2.5)
        _end_label(ax, ay[-1], am[-1], "A4, high case", color=ALT_COLORS["A4"])
    return fig


def a2_overview(d: dict):
    """A2 (55% threshold): d as in _alternative_page, plus fyears."""
    return _alternative_page(
        d,
        "A2",
        "Lower the vote needed for a city tax from two-thirds to 55%",
        "A constitutional amendment: cities could pass special taxes with 55% of voters. 2026 dollars.",
    )


def a3_overview(d: dict):
    """A3 (proportional reassessment, a what-if): d as in _alternative_page."""
    return _alternative_page(
        d,
        "A3",
        "Reassess company property when its ownership changes",
        "When part of a company changes hands, its property is reassessed. A what-if, not a forecast: "
        "shown at published estimates.",
    )


def a4_overview(d: dict):
    """A4 (housing growth allocation): d as in _alternative_page, plus fyears."""
    return _alternative_page(
        d,
        "A4",
        "Give cities an extra share of tax from each new home",
        "For 10 years after a home is built, its city gets an extra 0.1% of the home's assessed value. "
        "Counties and special districts pay for it. 2026 dollars.",
    )


def _gain_pay_bars(
    ax, rows: list[tuple[str, float]], color: str, whatif: bool = False, scale: float | None = None
) -> None:
    """Change from doing nothing for each recipient, in $M a year: gains in its color, losses gray."""
    n = len(rows)
    step = 1.45  # space between rows, so two-line names clear the value labels above them
    yy = np.arange(n)[::-1] * step
    top = scale or max(abs(v) for _, v in rows) or 1.0
    left, right = -top * 1.25, top * 1.7  # the zero line sits near the left third: room for gains, and losses
    for yi, (name, v) in zip(yy, rows, strict=True):
        c = color if v >= 0 else GRAY
        if whatif:
            ax.barh(yi, v, facecolor="none", edgecolor=c, hatch="////", lw=1.6, height=0.42)
        else:
            ax.barh(yi, v, color=c, height=0.42)
        ax.text(left, yi + 0.27, name, va="bottom", ha="left", fontsize=10.5, color=INK_2)  # names at the left edge
        if name.startswith("Cities:"):  # its name line already states the amounts: no separate value label
            continue
        sign = "no change" if v == 0 else f"{'+' if v > 0 else '−'}\\${abs(v):,.0f} M a year"
        ax.text(v + (top * 0.02 if v >= 0 else -top * 0.02), yi, sign, va="center", fontsize=11,
                fontweight="bold", color=INK, ha="left" if v >= 0 else "right")  # fmt: skip
    ax.axvline(0, color=GRID, lw=1.2)
    ax.set_yticks([])
    ax.set_ylim(-0.6, (n - 1) * step + 0.5)
    ax.set_xlim(left, right)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)


# ---------------------------------------------------------------------------
# The conclusions' charts: only what compares an alternative with the status quo
# ---------------------------------------------------------------------------
def comparison_chart(d: dict):
    """One alternative against doing nothing, for the conclusions: two charts side by side. Left: who gains
    and who pays in year 10 (d['panels'][0], a 'gain_pay' panel). Right: the shared revenue chart over the
    years (doing nothing and this alternative only).

    If d has 'stability' rows (see stability_chart), a third panel shows how steady each city tax source is.

    d: title, subtitle, source, key ('A2', 'A3' or 'A4'), revenue (as in _revenue_chart), one gain_pay
    panel, and optionally stability."""
    pn = d["panels"][0]
    stab = d.get("stability")
    # Top row: the revenue line across the full width. Bottom row: who gains and who pays, beside the worst year
    # for each city source (when stability rows are given).
    height = 14.0 if stab else 10.5
    fig = plt.figure(figsize=(16.0, height))
    fig.patch.set_facecolor(SURFACE)
    fig.text(
        0.03, 1 - 0.3 / height, d["title"], fontsize=21, fontweight="bold", color=INK, ha="left", va="top"
    )
    fig.text(
        0.03, 1 - 0.95 / height, _esc(_wrap(d["subtitle"], 140)), fontsize=12, color=INK_2, ha="left", va="top"
    )
    fig.text(0.03, 0.2 / height, _esc(_wrap(d["source"], 190)), fontsize=8, color=INK_2, ha="left", va="bottom")
    top_in, bottom_in, gap_in = 3.1, 0.9, 2.3  # gap holds the top row's year labels and the bottom row's title and note
    axes_h = (height - top_in - bottom_in - gap_in) / 2
    gs = GridSpec(
        2, 2, figure=fig, left=0.05, right=0.98, top=1 - top_in / height, bottom=bottom_in / height,
        hspace=gap_in / axes_h, wspace=0.3,
    )  # fmt: skip
    ax = fig.add_subplot(gs[0, :])
    _panel(ax, "Extra revenue for cities, compared with doing nothing", revenue_note(d["key"]))
    _revenue_chart(ax, d["revenue"], d["key"])
    ax = fig.add_subplot(gs[1, 0] if stab else gs[1, :])
    _panel(ax, pn["title"], pn["note"])
    _gain_pay_bars(ax, pn["rows"], pn["color"], pn.get("whatif", False), pn.get("scale"))
    if stab:
        ax = fig.add_subplot(gs[1, 1])
        _panel(ax, "Worst single year", STABILITY_NOTE)
        _stability_bars(ax, stab)
    return fig
