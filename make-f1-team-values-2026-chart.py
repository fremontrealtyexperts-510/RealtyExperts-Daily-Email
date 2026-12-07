#!/usr/bin/env python3
"""
make-f1-team-values-2026-chart.py  CNBC_TEXT  [outdir]

12/07/26 daily (Stocks section). Recreates a newsletter graphic, "Ferrari Is F1's Most
Valuable Team, latest team valuations" (Briefs Finance: Ferrari $10B, Mercedes $6B,
McLaren $6B, Aston Martin $4.75B), which is a design brief, not a data source.

CNBC_TEXT is the plain text of CNBC's "CNBC's Official Formula 1 Team Valuations 2026"
(Michael Ozanian, Dec 4, 2026), fetched 12/07/26 from
https://www.cnbc.com/2026/12/04/formula-1-team-valuations-2026-ferrari-leads-at-10-billion.html

VERIFICATION 12/07/26: the graphic MIXES two kinds of number, so the bars are labeled:
  * Ferrari $10 billion and the 11-team average $5.4 billion are CNBC's OWN estimates,
    valuations as of Nov. 9, 2026.
  * Mercedes $6B, McLaren $6B and Aston Martin $4.75B are DEAL prices CNBC reports from
    people familiar with each sale: McLaren, MSP Sports Capital's stake sold Sept 2025 at
    $6B; Mercedes, George Kurtz bought 5% "two months after" that (Nov 2025) at $6B;
    Aston Martin, Woody Johnson bought 18% in Aug 2026 at $4.75B. The fetched text carries
    no CNBC estimate for those three teams, so none is drawn.
  Every number is asserted against the CNBC text below.

Emits BOTH (chart_brand.save_pair):
  f1-team-values-120726.png      plain HB monogram    -> RE email + Agent Hub
  f1-team-values-120726-hb.png   monogram + wordmark  -> Harv's sites
"""
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "120726"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
FERRARI = "#c8323f"
SAGE = "#8fb3a3"
CORAL = "#e0623f"

BARS = [
    ("Ferrari", 10.0, "CNBC estimate,\nNov 2026"),
    ("Mercedes", 6.0, "5% stake sale,\nNov 2025"),
    ("McLaren", 6.0, "Stake sale,\nSept 2025"),
    ("Aston Martin", 4.75, "18% stake sale,\nAug 2026"),
]
AVG = 5.4


def check_source():
    t = re.sub(r"\s+", " ", open(SRC, encoding="utf-8").read())
    must = [
        "Ferrari leads CNBC’s Official Formula 1 Team Valuations 2026 at $10 billion",
        "the average value of all 11 F1 teams is $5.4 billion",
        "In September 2025, MSP Sports Capital sold its interest in McLaren",
        "at a $6 billion valuation",
        "Two months after MSP Sports Capital sold its McLaren stake",
        "bought 5% of Mercedes F1 at a $6 billion valuation",
        "In August 2026, New York Jets owner Woody Johnson bought 18% of Aston Martin",
        "at a $4.75 billion valuation",
        "Valuations are as of Nov. 9, 2026",
    ]
    for m in must:
        assert m in t, f"CNBC text is missing: {m!r}"


def build():
    check_source()
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.06, 0.20, 0.90, 0.57])
    ax.set_facecolor(CREAM)

    x = list(range(len(BARS)))
    for i, (name, v, note) in enumerate(BARS):
        ax.bar(i, v, width=0.62, color=(FERRARI if name == "Ferrari" else SAGE), zorder=3)
        lab = f"${v:g}B" if v != 4.75 else "$4.75B"
        # cream backing so the $5.4B average line runs BEHIND the value (it struck
        # through "$4.75B" on the second render, 12/07/26)
        ax.text(i, v + 0.22, lab, ha="center", va="bottom", fontsize=26, fontweight="bold", color=INK,
                zorder=7, bbox=dict(facecolor=CREAM, edgecolor="none", pad=1.5))
        ax.text(i, -0.42, name, ha="center", va="top", fontsize=17, fontweight="bold", color=INK)
        ax.text(i, -1.22, note, ha="center", va="top", fontsize=12, color=MUTED, linespacing=1.25)
    ax.axhline(AVG, color=CORAL, lw=1.8, ls=(0, (6, 4)), zorder=5)
    # The average is keyed under the subtitle, not labeled on the line: a label at the
    # line's right end overprinted Aston Martin's "$4.75B" (first render, 12/07/26).
    from matplotlib.lines import Line2D
    fig.add_artist(Line2D([0.04, 0.0685], [0.832, 0.832], color=CORAL, lw=2.2, ls=(0, (5, 3))))
    fig.text(0.077, 0.832, "Average of all 11 teams, CNBC estimate: $5.4B", ha="left", va="center",
             fontsize=13.5, color=CORAL, fontweight="bold")
    ax.axhline(0, color="#8a7f6a", lw=1.4, zorder=4)
    ax.set_xlim(-0.55, 3.55)
    ax.set_ylim(0, 11.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Ferrari Is F1’s Most Valuable Team", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "CNBC values Ferrari’s team at $10 billion. The other three bars are the prices "
             "in each team’s latest reported stake sale.", fontsize=14.5, color=MUTED, ha="left",
             va="top")
    fig.text(0.04, 0.025, "Ferrari and the average are CNBC estimates as of Nov. 9, 2026, racing teams only. "
             "Stake sale values are as CNBC reported them\nfrom people familiar with each deal. "
             "Source: CNBC, Official Formula 1 Team Valuations 2026 (December 4, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"f1-team-values-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
