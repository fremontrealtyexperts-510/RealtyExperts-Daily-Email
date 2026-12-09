#!/usr/bin/env python3
"""
make-muni-2027-forecasts-chart.py  [outdir]

12/09/26 daily (Real Estate section: muni bonds are paid back through property taxes).
Recreates a Briefs Finance graphic, "Wall Street Sees Record Muni Sales in 2027" (six bank
forecasts for 2027 municipal bond sales vs. $570B sold so far this year).

VERIFICATION 12/09/26 (the graphic is a design brief, not a data source):
  * Bank of America $650B: BofA Municipals Weekly (Oct 23, 2026), "$470bn of new money and
    $180bn of refundings"; Finexus (Dec 8) "high-end forecast of $650 billion". KEPT.
  * Barclays $580B to $600B: Bloomberg via Advisor Perspectives (Nov 19, 2026). The graphic
    showed only the top, $600B. KEPT as a range.
  * J.P. Morgan $590B: Finexus (Dec 8), "more cautious estimate of $590 billion". KEPT.
  * Morgan Stanley ($610B to $640B), Hilltop ($630B), Ramirez ($625B): traced only to the
    newsletter's own write-up of a paywalled Bloomberg story. DROPPED (not sourced).
  * $570B sold through Dec 8, 2026 (Bloomberg data, per Finexus and Briefs). The 2025 record
    ($586.2B) is LSEG's count, a different vendor, so it is NOT drawn on this axis.
No logos (trademarks). Values typed from the articles above; nothing else is plotted.

Emits BOTH (chart_brand.save_pair): muni-2027-120926.png and muni-2027-120926-hb.png
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "."
STAMP = "120926"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
TRACK = "#e6dcc8"
BLUE = "#1f5fbf"
REF = "#c8553d"

FORECASTS = [  # (bank, low, high) in $ billions
    ("Bank of America", 650, 650),
    ("J.P. Morgan", 590, 590),
    ("Barclays", 580, 600),
]
YTD = 570
LO, HI = 540, 670


def build():
    assert all(lo <= hi for _, lo, hi in FORECASTS)
    assert all(hi > YTD for _, _, hi in FORECASTS)
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.25, 0.2, 0.52, 0.56])
    ax.set_facecolor(CREAM)
    n = len(FORECASTS)
    for i, (bank, lo, hi) in enumerate(FORECASTS):
        y = n - 1 - i
        ax.plot([LO, HI], [y, y], color=TRACK, lw=14, solid_capstyle="round", zorder=1)
        if hi > lo:
            ax.plot([lo, hi], [y, y], color=BLUE, lw=14, solid_capstyle="round", zorder=3)
            lab = f"\\${lo}B to \\${hi}B"
        else:
            ax.scatter([hi], [y], s=900, color=BLUE, zorder=3)
            lab = f"\\${hi}B"
        ax.text(-0.03, y, bank, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=22, fontweight="bold", color=INK)
        ax.text(1.03, y, lab, transform=ax.get_yaxis_transform(), ha="left", va="center",
                fontsize=22, fontweight="bold", color=BLUE)
    ax.axvline(YTD, color=REF, lw=2.2, ls=(0, (5, 4)), zorder=2)
    ax.text(YTD, n - 0.35, f"\\${YTD}B sold so far in 2026", ha="center", va="bottom",
            fontsize=14, color=REF, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.25", fc=CREAM, ec="none"), zorder=5)
    for xv in (550, 600, 650):
        ax.text(xv, -0.6, f"\\${xv}B", ha="center", va="top", fontsize=12, color=MUTED)
    ax.set_xlim(LO - 5, HI + 5)
    ax.set_ylim(-0.7, n - 0.1)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.05, 0.955, "Banks See Cities and States Borrowing More in 2027", fontsize=27,
             fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "Bank forecasts for 2027 municipal bond sales, the loans behind local schools, "
             "roads and utilities", fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.03, "2026 total is through December 8 (Bloomberg data). Barclays gave a range. "
             "Banks may define issuance differently.\nSources: Bank of America Municipals Weekly (Oct. 23, 2026); "
             "Barclays via Bloomberg (Nov. 19, 2026); J.P. Morgan as reported December 8, 2026.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"muni-2027-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
