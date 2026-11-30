"""One-page overview charts for a general audience: the status quo, and each alternative with its results.

Plain words, big numbers, direct labels, one idea per panel. Every builder takes plain data (lists, arrays,
dicts) so it can be tested without the model; `analysis/07_overviews.py` assembles the data from the model's
output tables. "Middle estimate" and "likely range" mean the model's 50th percentile and its 10th to 90th
percentile range.
"""

from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch

from prop13_forecast.reporting.charts import GRID, INK, INK_2, SURFACE

BLUE, AMBER, GRAY, GREEN, ORANGE, PURPLE = "#2a78d6", "#eda100", "#8a8985", "#1fa97a", "#ee6a35", "#7a5bd1"
SOURCE_COLORS = {"property": BLUE, "sales": AMBER, "other": GRAY}
ALT = PURPLE  # "with the alternative", on every page; the other colors keep their status-quo meaning
FIG_SIZE = (15, 10)


def dollars(v: float) -> str:
    """'$913 million', '$1.1 billion', '$37 million' in plain words ($ escaped for matplotlib)."""
    a = abs(v)
    sign = "−" if v < 0 else ""
    if a >= 1e9:
        body = f"{a / 1e9:,.1f} billion"
    elif a >= 1e6:
        body = f"{a / 1e6:,.0f} million" if a >= 1e7 else f"{a / 1e6:,.1f} million"
    elif a >= 1e3:
        body = f"{a / 1e3:,.0f} thousand"
    else:
        body = f"{a:,.0f}"
    return f"{sign}\\${body}"


def short_dollars(v: float) -> str:
    """'$17.8B', '$913M' for tight spaces."""
    a = abs(v)
    if a >= 1e9:
        return f"\\${v / 1e9:,.1f}B"
    if a >= 1e6:
        return f"\\${v / 1e6:,.0f}M"
    return f"\\${v / 1e3:,.0f}K"


def _wrap(text: str, width: int) -> str:
    return "\n".join(textwrap.fill(p, width) if p else "" for p in text.split("\n"))


def _page(
    title: str,
    subtitle: str,
    source: str,
    rows: int = 2,
    cols: int = 2,
    height: float = FIG_SIZE[1],
    **grid,
):
    """A titled page with a grid of panels; returns (fig, gridspec). Sizes are set in inches so that panel
    titles, notes and axis labels always have room."""
    fig = plt.figure(figsize=(FIG_SIZE[0], height))
    fig.patch.set_facecolor(SURFACE)
    fig.text(0.04, 1 - 0.30 / height, title, fontsize=22, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(
        0.04, 1 - 0.95 / height, _wrap(subtitle, 118), fontsize=12.5, color=INK_2, ha="left", va="top",
        linespacing=1.35,
    )  # fmt: skip
    fig.text(0.04, 0.2 / height, _wrap(source, 175), fontsize=8, color=INK_2, ha="left", va="bottom")
    top_in, bottom_in, gap_in = 2.45, 0.95, 1.25  # gap between panel rows holds the next panel's title
    axes_h = (height - top_in - bottom_in - (rows - 1) * gap_in) / rows
    gs = GridSpec(
        rows, cols, figure=fig, left=0.06, right=0.97, top=1 - top_in / height, bottom=bottom_in / height,
        hspace=gap_in / axes_h, wspace=0.22, **grid,
    )  # fmt: skip
    return fig, gs


def _heading(ax, title: str, note: str | None = None) -> None:
    """A panel title and optional note, placed above the axes in points so they never overlap."""
    note_text = _wrap(note, 74) if note else ""
    note_h = 13.0 * (note_text.count("\n") + 1) if note else 0.0
    if note:
        ax.annotate(
            note_text, (0, 1), xycoords="axes fraction", xytext=(0, 5), textcoords="offset points",
            fontsize=10, color=INK_2, va="bottom", linespacing=1.25,
        )  # fmt: skip
    ax.annotate(
        _wrap(title, 55), (0, 1), xycoords="axes fraction", xytext=(0, 9 + note_h),
        textcoords="offset points",
        fontsize=13.5, fontweight="bold", color=INK, va="bottom", linespacing=1.15,
    )  # fmt: skip


def _panel(ax, title: str, note: str | None = None) -> None:
    """Panel with a plain-language question as its title and a clean, quiet frame."""
    _heading(ax, title, note)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, labelsize=10.5, colors=INK_2)
    ax.set_facecolor(SURFACE)


def _tiles(ax, items: list[tuple[str, str, str]], title: str | None = None) -> None:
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
            big_t, small_t = _wrap(big, int(50 / scale)), _wrap(small, int(66 / scale))
            off_big = 22 * scale
            off_small = off_big + 17 * scale * (big_t.count("\n") + 1) + 4
            need = off_small + 14.0 * scale * (small_t.count("\n") + 1) + 8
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
    for (head, _, _), (big_t, small_t, off_big, off_small, need) in zip(items, rows, strict=True):
        tile_h = need + spare

        def frac(pt: float, top=top) -> float:
            return (top - pt) / total_pt

        ax.add_patch(FancyBboxPatch(
            (0, frac(tile_h)), 1, tile_h / total_pt, boxstyle="round,pad=0,rounding_size=0.02",
            fc="white", ec=GRID, lw=1.2, transform=ax.transAxes,
        ))  # fmt: skip
        ax.add_patch(FancyBboxPatch(
            (0, frac(tile_h)), 0.012, tile_h / total_pt, boxstyle="square,pad=0", fc=BLUE, ec="none",
            transform=ax.transAxes,
        ))  # fmt: skip
        kw = dict(va="top", transform=ax.transAxes)
        ax.text(0.04, frac(8), head.upper(), fontsize=8.5 * scale, color=INK_2, fontweight="bold", **kw)
        ax.text(0.04, frac(off_big), big_t, fontsize=13 * scale, color=INK, fontweight="bold",
                linespacing=1.15, **kw)  # fmt: skip
        ax.text(0.04, frac(off_small), small_t, fontsize=10.5 * scale, color=INK_2, linespacing=1.3, **kw)
        top -= tile_h + gap


def _corner_label(ax, text: str, color: str) -> None:
    """A bold label in the top-left of a panel (keeps clear of the band on the right)."""
    ax.text(0.03, 0.96, text, transform=ax.transAxes, fontsize=11.5, fontweight="bold", color=color,
            va="top", linespacing=1.3)  # fmt: skip


def _slope_b(b: float) -> str:
    return f"{'+' if b >= 0 else '−'}\\${abs(b):.2f}B"


def _slope_k(b: float) -> str:
    return f"{'+' if b >= 0 else '−'}{abs(b):,.1f}K"


def _slope_m(b: float) -> str:
    return f"{'+' if b >= 0 else '−'}\\${abs(b):,.1f}M"


def linear_fit(x, y) -> tuple[float, float, float]:
    """Ordinary least squares y = a + b*x. Returns (slope b, intercept a, R squared)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    b, a = np.polyfit(x, y, 1)
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum((y - (a + b * x)) ** 2)) / ss_tot if ss_tot > 0 else 1.0
    return float(b), float(a), r2


def _fit_line(ax, x, y, color, label: str, slope_fmt, xy: tuple[float, float]) -> None:
    """Dashed line of best fit through (x, y), with its slope per year and R squared written in the panel."""
    b, a, r2 = linear_fit(x, y)
    xs = np.array([np.min(x), np.max(x)], float)
    ax.plot(xs, a + b * xs, color=color, lw=1.4, ls=(0, (5, 3)), alpha=0.9, zorder=3)
    ax.text(xy[0], xy[1], f"Best-fit line, {label}: {slope_fmt(b)} a year, R² = {r2:.2f}",
            transform=ax.transAxes, fontsize=9.5, color=color, va="bottom", fontweight="bold")  # fmt: skip


def _band(ax, x, p10, p50, p90, color, label: str | None = None) -> None:
    ax.fill_between(x, p10, p90, color=color, alpha=0.14, lw=0)
    ax.plot(x, p50, color=color, lw=2.6, label=label, solid_capstyle="round")


def _end_label(ax, x, y, text, color=INK, dy=0, ha="left") -> None:
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(6 if ha == "left" else -6, dy),
        textcoords="offset points",
        fontsize=10.5,
        color=color,
        va="center",
        ha=ha,
        fontweight="bold",
    )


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
        y = ys[i] if not placed else min(ys[i], placed[-1] - 15 * px_per_pt)
        placed.append(y)
        _, text, color = items[i]
        arrow = None
        if abs(y - ys[i]) > 4:
            arrow = dict(arrowstyle="-", color=color, lw=0.6, alpha=0.5, shrinkA=0, shrinkB=0)
        ax.annotate(
            text, xy=(x, items[i][0]), xytext=(6, (y - ys[i]) / px_per_pt), textcoords="offset points",
            fontsize=10.5, color=color, va="center", fontweight="bold", arrowprops=arrow,
        )  # fmt: skip


def _compare_lines(ax, years, base, base_label: str, base_color: str, alts: list[tuple], unit: str) -> None:
    """The status quo and an alternative as lines with likely-range bands, in the status-quo chart's style.
    base: (p10, p50, p90); alts: [(label, (p10, p50, p90), color, strong)]; unit: 'B' or 'K'."""
    _band(ax, years, *base, base_color)
    for _, q, color, strong in alts:
        ax.fill_between(years, q[0], q[2], color=color, alpha=0.13 if strong else 0.07, lw=0)
        ax.plot(years, q[1], color=color, lw=2.6 if strong else 2.0, alpha=1.0 if strong else 0.65)
    top = max([np.max(base[2])] + [np.max(q[2]) for _, q, _, _ in alts])
    ax.set_ylim(0, top * 1.18)
    ax.set_xlim(years[0], years[-1] + 6.0)
    ax.yaxis.set_major_formatter(lambda v, _: _axis_label(v, unit))
    ax.xaxis.set_major_formatter(lambda v, _: _year(v))
    items = [(base[1][-1], f"{base_label}  {_unit_label(base[1][-1], unit)}", base_color)]
    items += [(q[1][-1], f"{label}  {_unit_label(q[1][-1], unit)}", color) for label, q, color, _ in alts]
    _spread_labels(ax, years[-1], items)


def _axis_label(v: float, unit: str) -> str:
    return f"\\${v:,.0f}B" if unit == "B" else f"{v:,.0f}K"


def _unit_label(v: float, unit: str) -> str:
    return f"\\${v:,.1f}B" if unit == "B" else f"{v:,.0f}K"


def _hbars(ax, rows: list[tuple[str, float, str]], fmt, color: str = ALT) -> None:
    """Plain horizontal bars, label above each bar and value at its end: (label, value, optional note)."""
    n = len(rows)
    y = np.arange(n)[::-1]
    top = max(abs(v) for _, v, _ in rows) or 1.0
    for yi, (label, v, note) in zip(y, rows, strict=True):
        ax.barh(yi, v, color=color, height=0.46)
        ax.text(0, yi + 0.3, label, va="bottom", fontsize=10, color=INK_2)
        ax.text(max(v, 0) + top * 0.015, yi, f"{fmt(v)}{note}", va="center", fontsize=10.5,
                fontweight="bold", color=INK)  # fmt: skip
    ax.set_yticks([])
    ax.set_ylim(-0.5, n - 0.1)
    ax.set_xlim(min(0, min(v for _, v, _ in rows)) * 1.6, top * 1.9)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)


# ---------------------------------------------------------------------------
# Status quo
# ---------------------------------------------------------------------------
def status_quo_overview(d: dict):
    """Everything about the status quo on one page.

    d: fy, property/sales/other (history, 2026 dollars), forecast {years, property:(p10,p50,p90),
    sales:(...)}, stability [{label, key, swing, worst_pct, worst_pct_abs, worst_fy}], housing {years, values,
    forecast_years, forecast:(p10,p50,p90)}, facts [(heading, big text, small text)]. Years are fiscal years
    (July to June), labeled by the year they end.
    """
    fig, gs = _page(
        "If nothing changes: California's city tax revenue",
        "What cities collect in taxes, how much it bounces around, and how many homes are built. All dollars "
        "are in 2026 prices. The model replays the next ten years 20,000 times with realistic good and bad "
        "years. Each line is the middle result; each shaded area holds 8 in 10 of the replays.",
        d["source"],
    )
    ax = fig.add_subplot(gs[0, 0])
    _panel(
        ax,
        "How much do cities collect each year?",
        "Property tax and sales tax are forecast to 2035; other taxes are shown as they were.",
    )
    fy = np.asarray(d["fy"])
    for key in ("property", "sales", "other"):
        ax.plot(fy, np.asarray(d[key]) / 1e9, color=SOURCE_COLORS[key], lw=2.4)
    fc = d["forecast"]
    for key in ("property", "sales"):
        p10, p50, p90 = (np.asarray(v) / 1e9 for v in fc[key])
        _band(ax, fc["years"], p10, p50, p90, SOURCE_COLORS[key])
    top = max(np.max(d[k]) for k in ("property", "sales", "other")) / 1e9
    ax.set_ylim(0, top * 1.18)
    ax.set_xlim(fy[0], fc["years"][-1] + 7)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}B")
    ax.xaxis.set_major_formatter(lambda v, _: _year(v))
    names = {"property": "Property tax", "sales": "Sales tax", "other": "Other taxes"}
    for k in ("property", "sales"):
        _end_label(
            ax, fc["years"][-1], fc[k][1][-1] / 1e9, f"{names[k]}  {short_dollars(fc[k][1][-1])}",
            color=SOURCE_COLORS[k],
        )  # fmt: skip
    ax.annotate(
        f"{names['other']}  {short_dollars(d['other'][-1])}", (fy[-1], d["other"][-1] / 1e9),
        xytext=(0, 12), textcoords="offset points", ha="center", fontsize=10.5, color=INK_2,
        fontweight="bold",
    )  # fmt: skip
    ax.axvline(fy[-1], color=GRID, lw=1.2)
    ax.text(fy[-1] + 0.3, top * 0.30, "forecast →", fontsize=9.5, color=INK_2, va="bottom")
    span = f"{int(fy[0])}-{int(fy[-1])}"
    for i, key in enumerate(("other", "property", "sales")):
        color = SOURCE_COLORS[key] if key != "other" else INK_2
        _fit_line(
            ax,
            fy,
            np.asarray(d[key]) / 1e9,
            color,
            f"{names[key].lower()} {span}",
            _slope_b,
            (0.03, 0.02 + 0.075 * i),
        )

    ax = fig.add_subplot(gs[0, 1])
    _panel(
        ax,
        "How much does each source bounce around?",
        "Percent change in a typical year (dark bar), and in the worst recession year (light bar).",
    )
    st = d["stability"]
    ypos = np.arange(len(st))[::-1] * 3.0
    for yp, sv in zip(ypos, st, strict=True):
        c = SOURCE_COLORS[sv["key"]]
        ax.barh(yp + 0.45, sv["swing"], height=0.8, color=c)
        ax.barh(yp - 0.45, -sv["worst_pct_abs"], height=0.8, color=c, alpha=0.45)
        ax.text(sv["swing"] + 0.4, yp + 0.45, f"±{sv['swing']:.1f}% in a typical year", va="center",
                fontsize=10.5, color=INK)  # fmt: skip
        ax.text(0.4, yp - 0.45, f"{sv['worst_pct']:+.1f}% in {_year(sv['worst_fy'])}", va="center",
                fontsize=10.5, color=INK)  # fmt: skip
        ax.text(
            -19, yp + 1.35, sv["label"], ha="left", va="center", fontsize=12, fontweight="bold", color=INK
        )
    ax.set_yticks([])
    ax.set_xlim(-19, 21)
    ax.set_ylim(-1.2, ypos[0] + 2.0)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)

    ax = fig.add_subplot(gs[1, 0])
    h = d["housing"]
    _panel(
        ax,
        "How many new homes are built each year?",
        "Net new homes in California (new homes less lost ones).",
    )
    ax.plot(h["years"], np.asarray(h["values"]) / 1e3, color=GREEN, lw=2.6)
    p10, p50, p90 = (np.asarray(v) / 1e3 for v in h["forecast"])
    _band(ax, h["forecast_years"], p10, p50, p90, GREEN)
    ax.set_ylim(0, max(h["values"]) / 1e3 * 1.12)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}K")
    peak, low = int(np.argmax(h["values"])), int(np.argmin(h["values"]))
    ax.annotate(f"peak {h['values'][peak] / 1e3:,.0f}K ({h['years'][peak]})",
                (h["years"][peak], h["values"][peak] / 1e3), xytext=(10, 0), textcoords="offset points",
                va="center", fontsize=10, color=INK_2)  # fmt: skip
    ax.annotate(f"low {h['values'][low] / 1e3:,.0f}K ({h['years'][low]})",
                (h["years"][low], h["values"][low] / 1e3), xytext=(0, -16), textcoords="offset points",
                ha="center", va="top", fontsize=10, color=INK_2)  # fmt: skip
    span = f"{int(h['years'][0])}-{int(h['years'][-1])}"
    _fit_line(ax, h["years"], np.asarray(h["values"]) / 1e3, INK_2, span, _slope_k, (0.40, 0.04))
    ax.axvline(h["years"][-1] + 0.5, color=GRID, lw=1.2)
    ax.set_xlim(h["years"][0], h["forecast_years"][-1] + 5)
    _end_label(ax, h["forecast_years"][-1], p50[-1], f"{p50[-1]:,.0f}K a year\nby {h['forecast_years'][-1]}",
               color=GREEN)  # fmt: skip

    ax = fig.add_subplot(gs[1, 1])
    _tiles(ax, list(d["facts"]), title="Why it matters")
    return fig


# ---------------------------------------------------------------------------
# A2
# ---------------------------------------------------------------------------
def a2_overview(d: dict):
    """A2 (55% threshold) on one page, in the same chart types and colors as the status-quo page.

    d: measures [{label, amount, tax_type}], fyears, revenue (p10,p50,p90 in dollars), base and with_a2
    ((p10,p50,p90) of all city taxes, in dollars, from the same simulated futures), tiles, source.
    """
    fig, gs = _page(
        "A2: Lower the vote needed for a city tax from two-thirds to 55%",
        "A constitutional amendment: cities could pass special taxes (sales, parcel, hotel) with 55% of "
        "voters. Dollars are in 2026 prices. Assumes it starts in the first forecast year (FY"
        f"{int(d['fyears'][0])}).",
        d["source"],
        height=12.0,
    )
    ax = fig.add_subplot(gs[0, 0])
    _panel(ax, "What failed city taxes with 55-67% yes would have raised",
           "One bar per measure since 2018 with a city-reported yearly amount (15 of 30).")  # fmt: skip
    ms = sorted(d["measures"], key=lambda m: m["amount"])
    y = np.arange(len(ms))
    ax.barh(y, [m["amount"] / 1e6 for m in ms], color=ALT, height=0.72)
    for yi, m in zip(y, ms, strict=True):
        ax.text(m["amount"] / 1e6 + 0.3, yi, f"{m['label']} · {m['tax_type']}", va="center", fontsize=9,
                color=INK)  # fmt: skip
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:,.0f}M")
    ax.set_xlim(0, max(m["amount"] for m in ms) / 1e6 * 1.9)
    ax.spines["left"].set_visible(False)

    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, "If measures like these keep passing, how much builds up?",
           "New revenue per year, as each year's measures keep collecting.")  # fmt: skip
    p10, p50, p90 = (np.asarray(v) / 1e6 for v in d["revenue"])
    fy = np.asarray(d["fyears"])
    _band(ax, fy, p10, p50, p90, ALT)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}M")
    ax.xaxis.set_major_formatter(lambda v, _: _year(v))
    ax.set_ylim(0, None)
    _corner_label(ax, f"Year 10: {dollars(p50[-1] * 1e6)} a year\n(likely {dollars(p10[-1] * 1e6)} to "
                  f"{dollars(p90[-1] * 1e6)})", ALT)  # fmt: skip
    _fit_line(ax, fy, p50, INK_2, "middle estimate", _slope_m, (0.03, 0.74))

    ax = fig.add_subplot(gs[1, 0])
    _panel(ax, "All city taxes: doing nothing and with A2",
           "Both lines come from the same simulated futures, so the gap is what A2 adds.")  # fmt: skip
    base = tuple(np.asarray(v) / 1e9 for v in d["base"])
    alt = tuple(np.asarray(v) / 1e9 for v in d["with_a2"])
    _compare_lines(ax, fy, base, "Doing nothing", INK, [("With A2", alt, ALT, True)], "B")

    ax = fig.add_subplot(gs[1, 1])
    _tiles(ax, d["tiles"], title="The scorecard")
    return fig


# ---------------------------------------------------------------------------
# A3
# ---------------------------------------------------------------------------
def a3_overview(d: dict):
    """A3 (proportional reassessment, a what-if) on one page, in the status-quo page's chart types and colors.

    d: scenarios [{label, total, schools, counties, cities, other, state_savings}], shares_note, fyears,
    base (p10,p50,p90 of city property tax, in dollars), low and high ((p10,p50,p90) with A3 at the
    Legislative Analyst's low and high Prop 15 estimates), tiles, source.
    """
    fig, gs = _page(
        "A3: Reassess company-owned property when its ownership changes",
        "When part of a company changes hands, the same part of its property is reassessed at today's value. "
        "This is a what-if, not a prediction: how much it raises depends on data that is not public, so it "
        "is shown at estimates published for similar policies (2026 dollars).",
        d["source"],
        height=12.0,
    )
    ax = fig.add_subplot(gs[0, 0])
    _panel(ax, "How much new property tax would each estimate raise?", d["shares_note"])
    sc = d["scenarios"]
    biggest = max(sv["total"] for sv in sc)
    rows = []
    for sv in sc:
        tiny = " (too small to see)" if sv["total"] < 0.03 * biggest else ""
        rows.append((sv["label"], sv["total"] / 1e9, " a year" + tiny))
    _hbars(ax, rows, lambda v: dollars(v * 1e9))

    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, "City property tax: doing nothing and with A3",
           "A what-if: cities' share of the Legislative Analyst's low and high estimates is added. "
           "The two BOE estimates are too small to show.")  # fmt: skip
    fy = np.asarray(d["fyears"])
    base = tuple(np.asarray(v) / 1e9 for v in d["base"])
    lo = tuple(np.asarray(v) / 1e9 for v in d["low"])
    hi = tuple(np.asarray(v) / 1e9 for v in d["high"])
    alts = [("High estimate", hi, ALT, True), ("Low estimate", lo, ALT, False)]
    _compare_lines(ax, fy, base, "Doing nothing", BLUE, alts, "B")

    ax = fig.add_subplot(gs[1, 0])
    _panel(ax, "What the state could save",
           "Schools get 53.5% of the new tax. The saving depends on the Prop 98 test in force.")  # fmt: skip
    rows = [(sv["label"], sv["state_savings"] / 1e9, " a year" if sv["state_savings"] else "") for sv in sc]
    _hbars(ax, rows, lambda v: dollars(v * 1e9) if v else "\\$0")

    ax = fig.add_subplot(gs[1, 1])
    _tiles(ax, d["tiles"], title="The scorecard")
    return fig


# ---------------------------------------------------------------------------
# A4
# ---------------------------------------------------------------------------
def a4_overview(d: dict):
    """A4 (housing growth allocation) on one page, in the status-quo page's chart types and colors.

    d: fyears, allocation (p10,p50,p90, dollars), tax_base / tax_low / tax_high (city property tax, dollars),
    homes_base / homes_high (net new homes), recipients [{name, ends, extra_or_lost}], cities [(name, share)],
    tiles, source.
    """
    fig, gs = _page(
        "A4: Give cities an extra share of the property tax from each new home",
        "For 10 years after a home is built, its city gets an extra 0.1% of the home's assessed value. New "
        "homes bring property tax that did not exist before; counties and special districts pay for the "
        "extra from their shares of it. Schools and the state pay nothing. Dollars are in 2026 prices. "
        f"Assumes it starts in the first forecast year (FY{int(d['fyears'][0])}).",
        d["source"],
        rows=3,
        height=16.5,
    )
    fy = np.asarray(d["fyears"])
    ax = fig.add_subplot(gs[0, 0])
    _panel(ax, "City property tax: doing nothing and with A4",
           "Low case: no extra homes. High case: extra homes too. Same simulated futures.")  # fmt: skip
    billions = lambda key: tuple(np.asarray(v) / 1e9 for v in d[key])  # noqa: E731
    alts = [("High case", billions("tax_high"), ALT, False), ("Low case", billions("tax_low"), ALT, True)]
    _compare_lines(ax, fy, billions("tax_base"), "Doing nothing", BLUE, alts, "B")

    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, "New homes a year: doing nothing and with A4",
           "Low case = no extra homes, same as doing nothing. High case = an upper bound.")  # fmt: skip
    thousands = lambda key: tuple(np.asarray(v) / 1e3 for v in d[key])  # noqa: E731
    alts = [("High case", thousands("homes_high"), ALT, True)]
    _compare_lines(ax, fy, thousands("homes_base"), "Doing nothing", GREEN, alts, "K")

    ax = fig.add_subplot(gs[1, 0])
    _panel(ax, "How much extra do cities get as the homes add up?",
           "Yearly extra for cities, as each year's new homes join the earlier ones.")  # fmt: skip
    p10, p50, p90 = (np.asarray(v) / 1e6 for v in d["allocation"])
    _band(ax, fy, p10, p50, p90, ALT)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}M")
    ax.xaxis.set_major_formatter(lambda v, _: _year(v))
    ax.set_ylim(0, None)
    _corner_label(ax, f"Year 10: {dollars(p50[-1] * 1e6)} a year\n(likely {dollars(p10[-1] * 1e6)} to "
                  f"{dollars(p90[-1] * 1e6)})", ALT)  # fmt: skip
    _fit_line(ax, fy, p50, INK_2, "middle estimate", _slope_m, (0.03, 0.74))

    ax = fig.add_subplot(gs[1, 1])
    _panel(ax, "Who gains and who pays? (year 10)",
           "Change from doing nothing, per year. Counties and districts still end up with more than before "
           "the homes were built.")  # fmt: skip
    order = ["Cities", "Schools", "Counties", "Special districts"]
    by_name = {r["name"]: r for r in d["recipients"]}
    rows = [(n, by_name[n]["extra_or_lost"] / 1e6, "") for n in order]
    n = len(rows)
    yy = np.arange(n)[::-1]
    top = max(abs(v) for _, v, _ in rows) or 1.0
    for yi, (name, v, _) in zip(yy, rows, strict=True):
        ax.barh(yi, v, color=ALT if v >= 0 else GRAY, height=0.46)
        ax.text(0, yi + 0.3, name, va="bottom", fontsize=10, color=INK_2)
        sign = "no change" if v == 0 else f"{'+' if v > 0 else '−'}\\${abs(v):,.0f}M a year"
        ax.text(v + (top * 0.02 if v >= 0 else -top * 0.02), yi, sign, va="center", fontsize=10.5,
                fontweight="bold", color=INK, ha="left" if v >= 0 else "right")  # fmt: skip
    ax.axvline(0, color=GRID, lw=1.2)
    ax.set_yticks([])
    ax.set_ylim(-0.5, n - 0.1)
    ax.set_xlim(-top * 2.0, top * 2.0)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)

    ax = fig.add_subplot(gs[2, 0])
    _panel(ax, "Which cities would benefit most?", "Share of the extra, by each city's new homes (2025).")
    cities = list(reversed(d["cities"]))
    ax.barh(range(len(cities)), [c[1] * 100 for c in cities], color=ALT, height=0.7)
    for i, (name, sh) in enumerate(cities):
        ax.text(sh * 100 + 0.3, i, f"{name.title()}  {sh * 100:.1f}%", va="center", fontsize=10, color=INK)
    ax.set_yticks([])
    ax.set_xlim(0, max(c[1] for c in cities) * 100 * 1.5)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.spines["left"].set_visible(False)

    ax = fig.add_subplot(gs[2, 1])
    _tiles(ax, d["tiles"], title="The scorecard")
    return fig
