#!/usr/bin/env python3
"""
make-income-growth-122026-chart.py  SAEZ_TABFIG2024_XLSX  [outdir]

12/20/26 daily (Economy section). Recreates the supplied graphic "Income
Growth, From 1917-2012" (top 1% vs bottom 90%, "Growth stalled right here" at
the early 1970s) from Piketty and Saez's updated tables, carried to 2024.

DATA (read from the file, never typed):
  SAEZ_TABFIG2024_XLSX  eml.berkeley.edu/~saez/TabFig2024.xlsx (updated to 2024,
      June 2026), sheet "Table A4": average real income EXCLUDING capital gains,
      2024 dollars; column D = top 1% (P99-100), column I = bottom 90% (P0-90).
      Pre-tax income reported on tax returns: before taxes and government
      transfers, excluding capital gains. 2023 and 2024 rest on IRS tabulations
      Saez calls quasi-complete.

CHECKED: excluding capital gains reproduces the supplied graphic best (top 1%
only +4% by 1965, flat like the graphic). 2012: +233% / +172% here; the 2013
file (TabFig2012prel.xls) gave +241% / +170%, the graphic's ~+240% / ~+170%.

Emits BOTH:
  income-growth-122026.png      plain HB monogram    -> RE email + Agent Hub
  income-growth-122026-hb.png   monogram + wordmark  -> Harv's sites
"""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "122026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
TEAL = "#2a9d8f"
CORAL = "#e2574c"


def q0(x):
    return Decimal(repr(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def load():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Table A4"]
    hdr = None
    top, bot = {}, {}
    for row in ws.iter_rows(min_row=1, max_col=9, values_only=True):
        if row[3] == "P99-100" and row[8] == "P0-90":
            hdr = True
            continue
        if hdr and isinstance(row[0], int) and row[3] and row[8]:
            top[row[0]], bot[row[0]] = float(row[3]), float(row[8])
    assert min(bot) == 1917 and max(bot) == 2024, (min(bot), max(bot))
    years = sorted(y for y in bot if y in top)
    t = {y: (top[y] / top[1917] - 1) * 100 for y in years}
    b = {y: (bot[y] / bot[1917] - 1) * 100 for y in years}
    assert (round(t[2012], 2), round(b[2012], 2)) == (233.35, 171.93)
    assert (round(t[2024], 2), round(b[2024], 2)) == (276.96, 210.80)
    assert round(b[1973], 2) == 209.59 and round(t[1965], 1) == 4.0
    return years, t, b


def build():
    years, t, b = load()
    fig = plt.figure(figsize=(14.0, 8.4), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.07, 0.14, 0.82, 0.60])
    ax.set_facecolor(CREAM)
    ax.plot(years, [b[y] for y in years], color=TEAL, lw=3.4, zorder=3)
    ax.plot(years, [t[y] for y in years], color=CORAL, lw=3.4, zorder=3)
    end = years[-1]
    ax.text(end + 1.2, t[end] + 6, f"Top 1%\n+{q0(t[end])}%", ha="left", va="center", fontsize=15.5,
            fontweight="bold", color=CORAL, linespacing=1.2)
    ax.text(end + 1.2, b[end] - 18, f"Bottom 90%\n+{q0(b[end])}%", ha="left", va="center", fontsize=15.5,
            fontweight="bold", color=TEAL, linespacing=1.2)
    ax.scatter([1973, end], [b[1973], b[end]], s=70, color=TEAL, zorder=4)
    ax.plot([1973, end], [b[1973], b[1973]], color=TEAL, lw=1.3, ls=(0, (4, 3)), zorder=2)
    ax.text(1919, 330, f"Bottom 90%: +{q0(b[1973])}% by 1973,\nand +{q0(b[end])}% in {end}.",
            ha="left", va="center", fontsize=15, fontweight="bold", color=TEAL, linespacing=1.35)
    ax.annotate("", xy=(1972.5, b[1973] + 8), xytext=(1950, 312),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4, connectionstyle="arc3,rad=-0.2"))
    ax.set_xlim(1915, 2036)
    ax.set_ylim(-55, 410)
    ax.set_yticks([-50, 0, 100, 200, 300, 400])
    ax.set_yticklabels(["\u221250%", "0%", "+100%", "+200%", "+300%", "+400%"], fontsize=12, color=MUTED)
    ax.set_xticks([1917, 1940, 1960, 1973, 1990, 2010, 2024])
    ax.tick_params(axis="x", labelsize=12, colors=MUTED)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="y", color=GRID, lw=1, zorder=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=INK, lw=1.2, zorder=2)

    fig.text(0.04, 0.955, f"The Bottom 90% Reached +{q0(b[1973])}% by 1973. In {end}: +{q0(b[end])}%.",
             fontsize=23, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "Growth in average income since 1917, after inflation: top 1% vs bottom 90% of "
             "earners.\nPre-tax income on tax returns, before government transfers, excluding capital gains.",
             fontsize=15, color=MUTED, ha="left", va="top", linespacing=1.4)
    fig.text(0.04, 0.03,
             "Data: Thomas Piketty and Emmanuel Saez, Income Inequality in the United States, tables updated to "
             "2024 (TabFig2024.xlsx, Table A4), 2024 dollars.\n2023 and 2024 rest on preliminary IRS tabulations. "
             "Leaves out taxes, transfers and employer benefits.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, t, b


if __name__ == "__main__":
    fig, t, b = build()
    out = os.path.join(OUTDIR, f"income-growth-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("2024 top1 %.2f bottom90 %.2f; 1973 bottom90 %.2f" % (t[2024], b[2024], b[1973]))
