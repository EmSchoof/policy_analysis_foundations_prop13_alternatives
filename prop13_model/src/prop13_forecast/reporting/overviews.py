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
TAX_COLORS = {"sales tax": AMBER, "parcel tax": BLUE, "hotel tax": GREEN, "cannabis business tax": PURPLE}
RECIPIENT_COLORS = {"Schools": GRAY, "Counties": GREEN, "Cities": BLUE, "Special districts": AMBER}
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


def _compare(ax, items: list[tuple], fmt) -> None:
    """Horizontal bars, status quo versus an alternative: (label, value, color, tag[, (low, high)]).
    The optional range is a line through the end of the bar (the likely range, P10 to P90)."""
    n = len(items)
    y = np.arange(n)[::-1]
    spans = [it[4] if len(it) > 4 and it[4] else (it[1], it[1]) for it in items]
    top = max(hi for _, hi in spans)
    for yi, it, (lo, hi) in zip(y, items, spans, strict=True):
        lab, v, c, tag = it[:4]
        ax.barh(yi, v, color=c, height=0.46)
        if hi > lo:
            ax.plot([lo, hi], [yi, yi], color=INK, lw=1.6, solid_capstyle="butt")
            ax.plot([lo, lo], [yi - 0.12, yi + 0.12], color=INK, lw=1.6)
            ax.plot([hi, hi], [yi - 0.12, yi + 0.12], color=INK, lw=1.6)
        ax.text(0, yi + 0.3, lab, va="bottom", fontsize=10, color=INK_2)
        label = f"{fmt(v)}  {tag}".strip()
        ax.text(hi + top * 0.015, yi, label, va="center", fontsize=10.5, fontweight="bold", color=INK)
    ax.set_yticks([])
    ax.set_ylim(-0.5, n - 0.1)
    ax.set_xlim(0, top * 2.0)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)


def _corner_label(ax, text: str, color: str) -> None:
    """A bold label in the top-left of a panel (keeps clear of the band on the right)."""
    ax.text(0.03, 0.96, text, transform=ax.transAxes, fontsize=11.5, fontweight="bold", color=color,
            va="top", linespacing=1.3)  # fmt: skip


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
        "are in 2026 prices. The shaded areas are the likely range from the model; the line inside is its "
        "middle estimate.",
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
    ax.text(fy[-1] + 0.3, top * 0.03, "forecast →", fontsize=9.5, color=INK_2, va="bottom")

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
    """A2 (55% threshold) on one page.

    d: measures [{label, amount, tax_type}], years, revenue (p10,p50,p90), compare [(label, value, color,
    tag)], tiles [(heading, big, small)].
    """
    fig, gs = _page(
        "A2: Lower the vote needed for a city tax from two-thirds to 55%",
        "A constitutional amendment: cities could pass special taxes (sales, parcel, hotel) with 55% of "
        "voters. Dollars are in 2026 prices.",
        d["source"],
        height=12.0,
    )
    ax = fig.add_subplot(gs[0, 0])
    _panel(
        ax,
        "What failed city taxes with 55-67% yes would have raised",
        "One bar per measure since 2018 with a city-reported yearly amount (15 of 30).",
    )
    ms = sorted(d["measures"], key=lambda m: m["amount"])
    y = np.arange(len(ms))
    ax.barh(y, [m["amount"] / 1e6 for m in ms], color=[TAX_COLORS.get(m["tax_type"], GRAY) for m in ms],
            height=0.72)  # fmt: skip
    for yi, m in zip(y, ms, strict=True):
        ax.text(m["amount"] / 1e6 + 0.3, yi, m["label"], va="center", fontsize=9, color=INK)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:,.0f}M")
    ax.set_xlim(0, max(m["amount"] for m in ms) / 1e6 * 1.5)
    ax.spines["left"].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in TAX_COLORS.values()]
    ax.legend(handles, list(TAX_COLORS), loc="lower right", frameon=False, fontsize=9.5, labelcolor=INK_2)

    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, "If measures like these keep passing, how much builds up?",
           "New revenue per year, as each year's measures keep collecting.")  # fmt: skip
    p10, p50, p90 = (np.asarray(v) / 1e6 for v in d["revenue"])
    _band(ax, d["years"], p10, p50, p90, BLUE)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}M")
    ax.set_xlabel("Years after the amendment", fontsize=10.5, color=INK_2)
    ax.set_xticks(d["years"])
    ax.set_ylim(0, None)
    _corner_label(ax, f"Year 10: {dollars(p50[-1] * 1e6)} a year\n(likely {dollars(p10[-1] * 1e6)} to "
                  f"{dollars(p90[-1] * 1e6)})", BLUE)  # fmt: skip

    ax = fig.add_subplot(gs[1, 0])
    _panel(ax, "Compared with doing nothing", d["compare_note"])
    _compare(ax, d["compare"], lambda v: short_dollars(v))

    ax = fig.add_subplot(gs[1, 1])
    _tiles(ax, d["tiles"], title="The scorecard")
    return fig


# ---------------------------------------------------------------------------
# A3
# ---------------------------------------------------------------------------
def a3_overview(d: dict):
    """A3 (proportional reassessment, a what-if) on one page.

    d: scenarios [{label, total, schools, counties, cities, other, state_savings}], compare, compare_note,
    tiles.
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
    _panel(ax, "How much new property tax, and who would get it?",
           "Everyone's share stays as it is today. Only the total changes.")  # fmt: skip
    sc = list(reversed(d["scenarios"]))
    y = np.arange(len(sc))
    parts = (("Schools", "schools"), ("Counties", "counties"), ("Cities", "cities"),
             ("Special districts", "other"))  # fmt: skip
    biggest = max(s["total"] for s in sc)
    for yi, sv in zip(y, sc, strict=True):
        left = 0.0
        for name, key in parts:
            ax.barh(yi, sv[key] / 1e9, left=left, color=RECIPIENT_COLORS[name], height=0.5)
            left += sv[key] / 1e9
        tiny = " (too small to see)" if sv["total"] < 0.03 * biggest else ""
        ax.text(left + 0.15, yi, f"{dollars(sv['total'])} a year{tiny}", va="center", fontsize=10.5,
                fontweight="bold", color=INK)  # fmt: skip
        ax.text(0.0, yi + 0.34, sv["label"], fontsize=9.5, color=INK_2, va="bottom")
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:,.0f}B")
    ax.set_xlim(0, biggest / 1e9 * 1.7)
    ax.set_ylim(-0.5, len(sc) - 0.15)
    ax.spines["left"].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in RECIPIENT_COLORS.values()]
    ax.legend(
        handles, list(RECIPIENT_COLORS), loc="upper right", frameon=False, fontsize=10, labelcolor=INK_2
    )

    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, "Compared with doing nothing", d["compare_note"])
    _compare(ax, d["compare"], lambda v: short_dollars(v))

    ax = fig.add_subplot(gs[1, 0])
    _panel(ax, "What the state could save", "Schools get 53.5% of the new tax. How much the state saves "
           "depends on the Prop 98 test in force.")  # fmt: skip
    items = [(sv["label"], sv["state_savings"], GRAY, "") for sv in d["scenarios"]]
    _compare(ax, items, lambda v: dollars(v) + " a year" if v else "$0")

    ax = fig.add_subplot(gs[1, 1])
    _tiles(ax, d["tiles"], title="The scorecard")
    return fig


# ---------------------------------------------------------------------------
# A4
# ---------------------------------------------------------------------------
def a4_overview(d: dict):
    """A4 (housing growth allocation) on one page.

    d: years, allocation (p10,p50,p90), recipients [{name, ends, extra_or_lost}], cities [(name, share)],
    compare_tax and compare_homes [(label, value, color, tag)] with notes, tiles.
    """
    fig, gs = _page(
        "A4: Give cities an extra share of the property tax from each new home",
        "For 10 years after a home is built, its city gets an extra 0.1% of the home's assessed value. New "
        "homes bring property tax that did not exist before; counties and special districts pay for the "
        "extra from their shares of it. Schools and the state pay nothing. Dollars are in 2026 prices.",
        d["source"],
        rows=3,
        height=16.5,
    )
    ax = fig.add_subplot(gs[0, 0])
    _panel(ax, "Compared with doing nothing: city property tax", d["compare_tax_note"])
    _compare(ax, d["compare_tax"], lambda v: short_dollars(v))

    ax = fig.add_subplot(gs[0, 1])
    _panel(ax, "Compared with doing nothing: new homes a year", d["compare_homes_note"])
    _compare(ax, d["compare_homes"], lambda v: f"{v / 1e3:,.0f}K")

    ax = fig.add_subplot(gs[1, 0])
    _panel(ax, "How much extra do cities get as the homes add up?",
           "Yearly extra for cities, as each year's new homes join the earlier ones.")  # fmt: skip
    p10, p50, p90 = (np.asarray(v) / 1e6 for v in d["allocation"])
    _band(ax, d["years"], p10, p50, p90, BLUE)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}M")
    ax.set_xlabel("Years after A4 starts", fontsize=10.5, color=INK_2)
    ax.set_xticks(d["years"])
    ax.set_ylim(0, None)
    _corner_label(ax, f"Year 10: {dollars(p50[-1] * 1e6)} a year\n(likely {dollars(p10[-1] * 1e6)} to "
                  f"{dollars(p90[-1] * 1e6)})", BLUE)  # fmt: skip

    ax = fig.add_subplot(gs[1, 1])
    _panel(ax, "Who ends up with the new homes' property tax? (year 10)",
           "Everyone gets more than before the homes were built. A4 tilts it to cities.")  # fmt: skip
    total = sum(r["ends"] for r in d["recipients"]) / 1e9
    left = 0.0
    for r in d["recipients"]:
        v = r["ends"] / 1e9
        ax.barh(0, v, left=left, color=RECIPIENT_COLORS[r["name"]], height=0.5)
        if v > 0.18 * total:
            ax.text(left + v / 2, 0, f"{r['name']}\n{short_dollars(r['ends'])}", ha="center", va="center",
                    fontsize=10, fontweight="bold", color="white")  # fmt: skip
        left += v
    ax.set_xlim(0, left * 1.02)
    ax.set_ylim(-2.6, 0.8)
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:,.0f}B")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    for i, r in enumerate(d["recipients"]):
        change = r["extra_or_lost"]
        txt = (
            "no change"
            if change == 0
            else f"{'+' if change > 0 else '−'}{dollars(abs(change))} vs. without A4"
        )
        yy = -0.75 - 0.45 * i
        ax.add_patch(plt.Rectangle((0.0, yy - 0.13), left * 0.02, 0.26, color=RECIPIENT_COLORS[r["name"]]))
        ax.text(left * 0.035, yy, f"{r['name']}: {short_dollars(r['ends'])} ({txt})", va="center",
                fontsize=10, color=INK)  # fmt: skip

    ax = fig.add_subplot(gs[2, 0])
    _panel(ax, "Which cities would benefit most?", "Share of the extra, by each city's new homes (2025).")
    cities = list(reversed(d["cities"]))
    ax.barh(range(len(cities)), [c[1] * 100 for c in cities], color=BLUE, height=0.7)
    for i, (n, sh) in enumerate(cities):
        ax.text(sh * 100 + 0.3, i, f"{n.title()}  {sh * 100:.1f}%", va="center", fontsize=10, color=INK)
    ax.set_yticks([])
    ax.set_xlim(0, max(c[1] for c in cities) * 100 * 1.5)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.spines["left"].set_visible(False)

    ax = fig.add_subplot(gs[2, 1])
    _tiles(ax, d["tiles"], title="The scorecard")
    return fig
