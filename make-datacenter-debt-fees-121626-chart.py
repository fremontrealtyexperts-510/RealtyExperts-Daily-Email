#!/usr/bin/env python3
"""
make-datacenter-debt-fees-121626-chart.py  [outdir]

12/16/26 daily (Real Estate section: data centers as the hot property trend). Recreates a
newsletter graphic ("Wall Street's Data-Center Payday", Briefs Finance) as a design brief.

Checked against Bloomberg, Dec. 15, 2026, "Morgan Stanley, Goldman Data Center Debt Fees Top
Energy Deals" (syndicated by the Spokesman-Review the same day), which reports the Anthropocene
Fixed Income Institute league table built on Bloomberg data, Dec. 2025 to Nov. 2026:
Morgan Stanley about $195 million, Goldman Sachs about $183 million, JPMorgan about $120 million.
Morgan Stanley and Goldman each made more on data center deals than on fossil fuel and green
energy deals combined. Values are league table estimates, not bank reported revenue.

Emits BOTH:
  datacenter-debt-fees-121626.png      plain HB monogram    -> RE email + Agent Hub
  datacenter-debt-fees-121626-hb.png   monogram + wordmark  -> Harv's sites
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "."
STAMP = "121626"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
ORANGE = "#e8892b"
SOFT = "#f2b77a"

BANKS = [("Morgan Stanley", 195), ("Goldman Sachs", 183), ("JPMorgan", 120)]


def build():
    assert BANKS[0][1] + BANKS[1][1] == 378  # the combined figure several outlets carry
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.22, 0.14, 0.66, 0.62])
    ax.set_facecolor(CREAM)
    ys = list(range(len(BANKS)))[::-1]
    for y, (name, v) in zip(ys, BANKS):
        ax.barh(y, v, height=0.62, color=ORANGE if v > 150 else SOFT, zorder=3)
        ax.text(v + 4, y, "$%dM" % v, ha="left", va="center", fontsize=26, fontweight="bold", color=INK)
        ax.text(-6, y, name, ha="right", va="center", fontsize=20, fontweight="bold", color=INK)
    ax.set_xlim(0, 240)
    ax.set_ylim(-0.6, len(BANKS) - 0.4)
    ax.set_yticks([])
    ax.set_xticks([0, 50, 100, 150, 200])
    ax.set_xticklabels(["$0", "$50M", "$100M", "$150M", "$200M"], fontsize=12.5, color=MUTED)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="x", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Wall Street's Data Center Payday", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Estimated fees from data center debt deals, Dec. 2025 to Nov. 2026", fontsize=15.5,
             color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.845, "Morgan Stanley and Goldman each earned more here than on fossil fuel and green energy"
             " deals combined", fontsize=13.5, color=INK, ha="left", va="top", style="italic")
    fig.text(0.04, 0.03, "Source: Anthropocene Fixed Income Institute league table on Bloomberg data, reported by"
             " Bloomberg, Dec. 15, 2026. Estimates, not bank reported revenue.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"datacenter-debt-fees-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
