"""Final chart styling (matplotlib; analysis/reporting only, never imported by the model).

Encoding: one measure per chart -> one hue (blue). Actuals solid, central forecast
dashed, P10-P90 band as a 10% wash with thin edge lines. Text is ink-colored, never
the series color. The three outcomes are direct-labeled at the right edge.
"""

from __future__ import annotations

import textwrap
from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MaxNLocator

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
GRID = "#e6e5e1"
SERIES = "#2a78d6"  # categorical slot 1 / sequential 450
SERIES_EDGE = "#6da7ec"  # sequential 300: band edges

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 10,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK_2,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
    }
)


def usd(v: float) -> str:
    """'$1.3M', '$85K', '−$0.2M'. The $ is escaped: matplotlib reads text between two
    unescaped $ signs as a math formula (it rendered '−0.2*M*(' on the pathway page)."""
    sign = "−" if v < 0 else ""
    a = abs(v)
    if a == 0:
        return "\\$0"
    for scale, suffix, digits in ((1e12, "T", 1), (1e9, "B", 1), (1e6, "M", 1), (0, "K", 0)):
        if a >= scale:
            body = f"{a / max(scale, 1e3):,.{digits}f}{suffix}"
            break
    return f"{sign}\\${body}"


def _spread(ys: list[float], gap: float) -> list[float]:
    """Nudge label y-positions apart (top to bottom) so they never overlap."""
    order = np.argsort(ys)[::-1]
    out = np.array(ys, float)
    for i in range(1, len(order)):
        above, here = order[i - 1], order[i]
        out[here] = min(out[here], out[above] - gap)
    return out.tolist()


# ---------------------------------------------------------------------------
# Shared chart scaffolding (every chart below uses these)
# ---------------------------------------------------------------------------
# Categorical slots 1-4 (validated order), one per alternative; never cycled.
REC_COLORS = {"A2": "#2a78d6", "A3": "#eb6834", "A4": "#1baf7a", "A5": "#eda100"}
BASELINE = "#8a8984"  # neutral gray for the status quo
DIVERGE_LOW, DIVERGE_HIGH = "#e34948", "#2a78d6"  # red <-> blue poles


def _new_figure(right: float = 0.80):
    """Top and bottom margins are set later by _frame, once the text heights are known."""
    fig, ax = plt.subplots(figsize=(10, 6.2))
    fig.subplots_adjust(left=0.08, right=right)
    return fig, ax


def _style_axes(
    ax, fmt: Callable[[float], str], x_label: Callable[[float], str] | None = None, value_axis: str = "y"
) -> None:
    """Recessive hairline grid on the value axis, no box, formatted ticks."""
    getattr(ax, f"{value_axis}axis").grid(True, color=GRID, lw=1)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    getattr(ax, f"{value_axis}axis").set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
    if x_label is not None:
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=12))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: x_label(v)))


def _forecast_divider(ax, x: float, text: str = "Forecast →") -> None:
    ax.axvline(x, color=GRID, lw=1, zorder=0)
    ax.text(x + 0.15, ax.get_ylim()[1], text, color=INK_2, fontsize=9, va="top")


def _end_labels(ax, x: float, values: list[float], names: list[str], fmt) -> None:
    """Direct labels at the right edge, spread so they never collide.

    Labels are two lines tall, so they're kept >= 11% of the axis apart. If spreading pushes
    the lowest label below the axis, the axis is extended so it never meets the tick labels.
    """
    ymin, ymax = ax.get_ylim()
    gap = 0.11 * (ymax - ymin)
    ys = _spread(values, gap=gap)
    if min(ys) - gap / 2 < ymin:
        ax.set_ylim(min(ys) - gap / 2, ymax)
    for name, v, y in zip(names, values, ys, strict=True):
        ax.annotate(
            f"{name}\n{fmt(v)}",
            xy=(x, v),
            xytext=(x + 0.6, y),
            textcoords="data",
            va="center",
            ha="left",
            fontsize=9.5,
            color=INK,
            annotation_clip=False,
            arrowprops=dict(arrowstyle="-", color=GRID, lw=1, shrinkA=0, shrinkB=4),
        )


def _wrap(text: str, width: int) -> str:
    """Wrap each paragraph to `width` characters (explicit newlines are kept)."""
    return "\n".join(textwrap.fill(p, width) if p else "" for p in text.split("\n"))


def _frame(
    fig,
    title: str,
    subtitle: str,
    source: str,
    *,
    legend_ax=None,
    legend_handles=None,
    ncol: int = 3,
    adjust: bool = True,
) -> tuple[float, float]:
    """Title, subtitle, legend and footnote, with the plot area sized so nothing overlaps.

    Text is wrapped to the figure width up front (not left to matplotlib), so the number
    of lines is known and the axes are placed below the subtitle and above the legend
    and footnote. Returns (top, bottom) of the free area in figure fractions.
    """
    w, h = fig.get_size_inches()
    pt = 1 / (72 * h)  # one typographic point as a fraction of the figure height
    left = 0.08
    sub, src = _wrap(subtitle, int(w * 10.5)), _wrap(source, int(w * 15))
    n_sub, n_src = sub.count("\n") + 1, src.count("\n") + 1

    title_y = 1 - 24 * pt
    fig.text(left, title_y, title, fontsize=15, fontweight="bold", color=INK, ha="left", va="top")
    sub_y = title_y - 26 * pt
    fig.text(left, sub_y, sub, fontsize=10, color=INK_2, ha="left", va="top", linespacing=1.35)
    src_y = 10 * pt
    fig.text(left, src_y, src, fontsize=7.5, color=INK_2, ha="left", va="bottom", linespacing=1.3)
    src_top = src_y + n_src * 10 * pt

    handles = legend_handles
    labels = [hd.get_label() for hd in handles] if handles else None
    if handles is None and legend_ax is not None:
        handles, labels = legend_ax.get_legend_handles_labels()
    rows = 0
    if handles:
        rows = -(-len(handles) // ncol)
        fig.legend(
            handles,
            labels,
            loc="lower left",
            bbox_to_anchor=(left, src_top + 6 * pt),
            ncol=ncol,
            frameon=False,
            fontsize=8.5,
            labelcolor=INK_2,
            borderaxespad=0,
        )

    top = sub_y - n_sub * 13.5 * pt - 26 * pt  # clearance for in-plot labels and panel titles
    bottom = src_top + 6 * pt + rows * 16 * pt + 36 * pt  # legend rows + x tick labels
    if adjust:
        fig.subplots_adjust(top=top, bottom=bottom)
    return top, bottom


# ---------------------------------------------------------------------------
# Alternatives charts (break-even, what-if, sensitivity)
# ---------------------------------------------------------------------------
def pathway_chart(
    rows: list[dict],
    headers: tuple[str, ...],
    *,
    title: str,
    subtitle: str,
    source: str,
    height: float = 7.2,
    xs: tuple[float, ...] = (0.0, 0.19, 0.54, 0.75, 0.875),
    widths: tuple[int, ...] = (24, 50, 28, 16, 16),
    muted: tuple[str, ...] = ("chain", "kpi"),
):
    """One-page table chart: alternative | description | three value columns.

    rows: {rec, name, chain, kpi, short, long}. Color bar = alternative identity
    . xs/widths set each column's start and wrap
    width (characters); keys in `muted` print in secondary ink, the rest in ink.
    """
    fig = plt.figure(figsize=(12, height))
    free_top, free_bottom = _frame(fig, title, subtitle, source, adjust=False)
    header_h = 34 / (72 * height)  # two-line column headers sit above the table
    ax = fig.add_axes(
        [0.04, free_bottom - 20 / (72 * height), 0.93, free_top - header_h - free_bottom + 20 / (72 * height)]
    )
    ax.axis("off")
    for h, x in zip(headers, xs, strict=True):
        ax.text(x, 1.03, h, fontsize=9.5, fontweight="bold", color=INK, va="bottom", transform=ax.transAxes)
    step = 1.0 / len(rows)
    for i, r in enumerate(rows):
        top = 1.0 - i * step
        ax.plot([0, 1], [top, top], color=GRID, lw=1, transform=ax.transAxes)
        ax.add_patch(
            Rectangle(
                (-0.015, top - step + 0.02),
                0.007,
                step - 0.04,
                color=REC_COLORS.get(r["rec"], INK_2),
                transform=ax.transAxes,
                clip_on=False,
            )
        )
        for key, x, w in zip(("name", "chain", "kpi", "short", "long"), xs, widths, strict=True):
            ax.text(
                x,
                top - 0.02,
                textwrap.fill(str(r[key]), w),
                fontsize=8.6,
                va="top",
                color=INK_2 if key in muted else INK,
                fontweight="bold" if key == "name" else "normal",
                transform=ax.transAxes,
            )
    return fig


def lines_chart(
    x: np.ndarray,
    series: dict[str, tuple[np.ndarray, str]],
    *,
    title: str,
    subtitle: str,
    source: str,
    fmt: Callable[[float], str],
    x_label: Callable[[float], str],
):
    """One line per series over fiscal years, each direct-labeled at the right edge. Axis starts at zero."""
    fig, ax = _new_figure()
    for y, color in series.values():
        ax.plot(x, y, color=color, lw=2, solid_capstyle="round")
        ax.plot(x[-1], y[-1], marker="o", ms=7, color=color, mec=SURFACE, mew=2, ls="none", zorder=5)
    _style_axes(ax, fmt, x_label)
    ax.set_xlim(x[0] - 0.5, x[-1] + 0.4)
    ax.set_ylim(0, ax.get_ylim()[1])
    _end_labels(ax, x[-1], [y[-1] for y, _ in series.values()], list(series), fmt)
    _frame(fig, title, subtitle, source)
    return fig
