#!/usr/bin/env python3
"""
make-gas-outlook-2027-chart.py  EIA_DIR  [outdir]

12/09/26 daily (Economy section). Recreates a Briefs Finance graphic, "Gas Prices Should
Ease in 2027" (U.S. regular gas by year, EIA December 2026 STEO), and localizes it with
San Francisco's own annual average next to each U.S. bar.

EIA_DIR holds files pulled 12/09/26:
  EMM_EPMR_PTE_NUS_DPG.A.html   U.S. regular, annual   (eia.gov dnav LeafHandler, f=A)
  EMM_EPMR_PTE_Y05SF_DPG.A.html San Francisco regular, annual
  EMM_EPMR_PTE_Y05SF_DPG.W.html San Francisco regular, weekly (2026 average of weekly prices)
  2tab.txt                      pdftotext -layout of STEO Table 2 (December 2026)

VERIFICATION 12/09/26: the graphic's six U.S. bars all match EIA at the cent
($3.951, $3.519, $3.304, $3.097 history; STEO $3.84 for 2026 and $3.52 for 2027).
November's STEO had 2027 at $3.73. San Francisco 2026 is OUR mean of EIA weekly prices
Jan 5 to Dec 7 (EIA publishes no year-to-date average), labeled as such.

Emits BOTH (chart_brand.save_pair): gas-outlook-120926.png and gas-outlook-120926-hb.png
"""
import html
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "120926"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
US = "#d9a066"
FC = "#f0b44c"
SF = "#c8553d"


def money(x):
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def text(name):
    t = open(os.path.join(SRC, name)).read()
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t))


def annual(name):
    t = text(name)
    m = re.search(r"2020's ((?:[\d.]+ ){1,10})", t)
    vals = [float(v) for v in m.group(1).split()]
    return {2020 + i: v for i, v in enumerate(vals)}


def sf_2026_weekly_mean():
    t = text("EMM_EPMR_PTE_Y05SF_DPG.W.html")
    # rows look like: 2026-Jan 01/05 5.123 01/12 5.100 ...
    vals = []
    for m in re.finditer(r"2026-[A-Z][a-z]{2} ((?:\d\d/\d\d [\d.]+ ?)+)", t):
        vals += [float(v) for v in re.findall(r"\d\d/\d\d ([\d.]+)", m.group(1))]
    return sum(vals) / len(vals), len(vals)


def steo():
    line = [l for l in open(os.path.join(SRC, "2tab.txt")) if "Gasoline Regular Grade" in l][0]
    nums = [float(v) for v in re.findall(r"\d+\.\d\d", line)]
    return nums[-3], nums[-2], nums[-1]


def build():
    us = annual("EMM_EPMR_PTE_NUS_DPG.A.html")
    sf = annual("EMM_EPMR_PTE_Y05SF_DPG.A.html")
    s25, s26, s27 = steo()
    sf26, n = sf_2026_weekly_mean()
    supplied = {2022: "3.95", 2023: "3.52", 2024: "3.30", 2025: "3.10"}
    for y, v in supplied.items():
        assert money(us[y]) == Decimal(v), (y, us[y])
    assert (s25, s26, s27) == (3.10, 3.84, 3.52), (s25, s26, s27)
    assert n == 49, n

    years = [2022, 2023, 2024, 2025, 2026, 2027]
    usv = [us[2022], us[2023], us[2024], us[2025], s26, s27]
    sfv = [sf[2022], sf[2023], sf[2024], sf[2025], sf26, None]

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.05, 0.17, 0.90, 0.60])
    ax.set_facecolor(CREAM)
    w = 0.36
    for i, y in enumerate(years):
        c = US if y <= 2025 else FC
        hatch = "//" if y == 2027 else None
        ax.bar(i - w / 2 if sfv[i] else i, usv[i], width=w, color=c, hatch=hatch,
               edgecolor=("#d8952f" if hatch else c), lw=0, zorder=3)
        ax.text(i - w / 2 if sfv[i] else i, usv[i] + 0.08, f"${money(usv[i])}", ha="center",
                va="bottom", fontsize=15, fontweight="bold", color=INK)
        if sfv[i]:
            ax.bar(i + w / 2, sfv[i], width=w, color=SF, zorder=3)
            ax.text(i + w / 2, sfv[i] + 0.08, f"${money(sfv[i])}", ha="center", va="bottom",
                    fontsize=15, fontweight="bold", color=SF)
        sub = {2026: "\nU.S. estimate", 2027: "\nU.S. forecast"}.get(y, "")
        ax.text(i, -0.18, f"{y}{sub}", ha="center", va="top", fontsize=15, color=INK,
                fontweight="bold", linespacing=1.25)
    ax.set_ylim(0, 6.3)
    ax.set_xlim(-0.7, len(years) - 0.3)
    ax.axhline(0, color="#8a7f6a", lw=1.5, zorder=4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.05, 0.955, "Gas Should Ease in 2027. The Bay Area Still Pays More.", fontsize=27,
             fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "Average price of a gallon of regular gas by year: United States vs. San Francisco",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.patches.extend([
        plt.Rectangle((0.05, 0.825), 0.016, 0.026, transform=fig.transFigure, color=US, figure=fig),
        plt.Rectangle((0.165, 0.825), 0.016, 0.026, transform=fig.transFigure, color=SF, figure=fig),
    ])
    fig.text(0.071, 0.838, "United States", fontsize=13, color=INK, va="center")
    fig.text(0.186, 0.838, "San Francisco", fontsize=13, color=INK, va="center")
    fig.text(0.05, 0.025,
             "U.S. 2026 is EIA's estimate and 2027 its forecast (December 2026 Short-Term Energy Outlook; "
             "November's had 2027 at $3.73).\nSan Francisco 2026 is the average of EIA weekly prices "
             "January 5 to December 7. Source: U.S. Energy Information Administration.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"gas-outlook-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
