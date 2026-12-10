#!/usr/bin/env python3
"""
make-avgo-revenue-fy26-chart.py  [outdir]

12/10/26 daily (Stocks). Recreates a Briefs Finance graphic, "Broadcom's Revenue Nearly
Doubled in a Year" (quarterly revenue with year-over-year growth, Q4 FY25 to Q1 FY27 guidance).

VERIFICATION 12/10/26 against Broadcom's 8-K Exhibit 99.1 earnings releases on SEC EDGAR
(sec.gov Archives refuse scripts, so the to-the-million income statement figures are typed
here from the filings, with the year-ago quarter each release compares to):
  Q4 FY25 18,015 vs 14,054 (Dec 11, 2025)  "up 28 percent"
  Q1 FY26 19,311 vs 14,916 (Mar 4, 2026)   "up 29 percent"
  Q2 FY26 22,187 vs 15,004 (Jun 3, 2026)   "up 48 percent"
  Q3 FY26 29,591 vs 15,952 (Sep 2, 2026)   "up 86 percent"
  Q4 FY26 35,442 vs 18,015 (Dec 9, 2026)   "up 97 percent"
  Q1 FY27 guidance "approximately $38.7 billion, an increase of 100 percent" (vs 19,311)
All six graphic bars and labels match. AI semiconductor revenue Q4 FY26 $22.3B, +245%.

Emits BOTH (chart_brand.save_pair): avgo-revenue-121026.png and -hb.png
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "."
STAMP = "121026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
BAR = "#2f6db5"
GUIDE = "#8fb3de"

QUARTERS = [  # label, revenue $M, year-ago $M, stated growth %
    ("Q4 FY25", 18015, 14054, 28),
    ("Q1 FY26", 19311, 14916, 29),
    ("Q2 FY26", 22187, 15004, 48),
    ("Q3 FY26", 29591, 15952, 86),
    ("Q4 FY26", 35442, 18015, 97),
]
GUIDANCE = ("Q1 FY27", 38700, 19311, 100)


def build():
    for lab, rev, ago, g in QUARTERS + [GUIDANCE]:
        assert round((rev / ago - 1) * 100) == g, (lab, rev / ago)
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.05, 0.17, 0.90, 0.60])
    ax.set_facecolor(CREAM)
    allq = QUARTERS + [GUIDANCE]
    for i, (lab, rev, ago, g) in enumerate(allq):
        b = rev / 1000
        guide = lab == GUIDANCE[0]
        ax.bar(i, b, width=0.62, color=(CREAM if guide else BAR), edgecolor=(BAR if guide else BAR),
               hatch=("//" if guide else None), lw=(2 if guide else 0), ls=("--" if guide else "-"), zorder=3)
        ax.text(i, b + 0.8, f"\\${b:.1f}B", ha="center", va="bottom", fontsize=20, fontweight="bold", color=INK)
        ax.text(i, b - 1.6, f"+{g}%", ha="center", va="top", fontsize=15, fontweight="bold",
                color=(BAR if guide else "white"),
                bbox=(dict(boxstyle="round,pad=0.2", fc=CREAM, ec="none") if guide else None), zorder=5)
        ax.text(i, -1.2, lab + ("\nguidance" if guide else ""), ha="center", va="top", fontsize=15,
                fontweight="bold", color=INK, linespacing=1.3)
    ax.set_ylim(0, 45)
    ax.set_xlim(-0.6, len(allq) - 0.4)
    ax.axhline(0, color="#8a7f6a", lw=1.5, zorder=4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.05, 0.955, "Broadcom's Revenue Nearly Doubled in a Year", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "Quarterly revenue in billions, with growth from the same quarter a year earlier",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.03, "Fiscal quarters (Broadcom's year ends in early November). Q1 FY27 is the company's "
             "own forecast.\nSource: Broadcom quarterly earnings releases (Form 8-K, Exhibit 99.1), "
             "December 2025 to December 9, 2026.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"avgo-revenue-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
