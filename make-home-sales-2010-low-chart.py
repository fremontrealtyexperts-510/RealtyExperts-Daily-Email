#!/usr/bin/env python3
"""
make-home-sales-2010-low-chart.py  MLS_2025_CSV  MLS_2026_CSV  [outdir]

12/10/26 daily LEAD chart (Real Estate). Recreates a Briefs Finance graphic, "Home Sales
Sink to a 2010-Level Low" (U.S. existing-home sales, SAAR, Dec 2025 to Nov 2026), and adds a
LOCAL panel: homes in contract on our own MLS board today vs the same day a year ago.

National series: NAR monthly Existing-Home Sales releases, as first reported, except October
2026, which NAR revised from 3.75 to 3.72 in the November release (Dec 9, 2026). With the
revised October, the drawn Oct to Nov step equals NAR's stated -6.2%. All 12 graphic points
matched NAR's first-reported values. NAR: November's 3.49 million is "the lowest since July
2010 (3.45 million)"; down 14.7% year over year. (Hand-typed from the releases; NAR
publishes no machine-readable monthly series to the public.)

Local panel: MLS_2025_CSV = MLS_Defined_Spread_Sheet_4 - 121025 - 734am.xlsx (converted),
MLS_2026_CSV = today's export. Counts PEND on the board basis (TH, CO, DU, DE, PT) in the 14
cities on the board a year ago (Milpitas joined in January 2026, so it is excluded).
Pending = in contract, a lead indicator, not closed sales.

Emits BOTH (chart_brand.save_pair): home-sales-121026.png and -hb.png
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

OLD, NEW = sys.argv[1], sys.argv[2]
OUTDIR = sys.argv[3] if len(sys.argv) > 3 else "."
STAMP = "121026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
LINE = "#1f5fbf"
RED = "#c8323f"
TAN = "#d9a066"

NAR = [("Dec '25", 4.35), ("Jan", 3.91), ("Feb", 4.09), ("Mar", 3.98), ("Apr", 4.02), ("May", 4.17),
       ("Jun", 4.09), ("Jul", 4.06), ("Aug", 3.98), ("Sep", 3.99), ("Oct", 3.72), ("Nov", 3.49)]
CITIES = {"FREMONT", "UNION CITY", "NEWARK", "HAYWARD", "DANVILLE", "OAKLAND", "LIVERMORE",
          "CASTROVAEY", "PLEASANTON", "SAN RAMON", "DUBLIN", "SUNOL", "SANLORENZO", "SANLEANDRO"}
BOARD_BT = {"TH", "CO", "DU", "DE", "PT"}


def pend(path, cities=CITIES):
    with open(path, newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        h = [x.strip().lower() for x in next(r)]
        ci, si, bi = h.index("city"), h.index("status"), h.index("bt")
        return sum(1 for row in r if len(row) > bi and row[ci].strip().upper() in cities
                   and row[bi].strip().upper() in BOARD_BT and row[si].strip().upper() == "PEND")


def build():
    assert round((NAR[-1][1] / NAR[-2][1] - 1) * 100, 1) == -6.2
    p25, p26 = pend(OLD), pend(NEW)
    f25, f26 = pend(OLD, {"FREMONT"}), pend(NEW, {"FREMONT"})
    assert (p25, p26, f25, f26) == (582, 481, 65, 53), (p25, p26, f25, f26)
    chg = (p26 / p25 - 1) * 100

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.06, 0.16, 0.60, 0.60])
    ax.set_facecolor(CREAM)
    xs = list(range(len(NAR)))
    ys = [v for _, v in NAR]
    ax.fill_between(xs, ys, 3.2, color=LINE, alpha=0.08, zorder=1)
    ax.plot(xs, ys, color=LINE, lw=3, zorder=3)
    ax.scatter(xs[:-1], ys[:-1], s=60, color="white", edgecolor=LINE, lw=2.2, zorder=4)
    ax.scatter([xs[-1]], [ys[-1]], s=170, color=RED, zorder=5)
    for x, (lab, v) in zip(xs, NAR):
        if x == len(NAR) - 1:
            continue
        up = x == 0 or v >= ys[x - 1]
        ax.text(x, v + (0.05 if up else -0.05), f"{v:.2f}", ha="center", va=("bottom" if up else "top"),
                fontsize=12.5, fontweight="bold", color=INK)
        ax.text(x, 3.17, lab, ha="center", va="top", fontsize=12.5, color=INK)
    ax.text(xs[-1], 3.17, NAR[-1][0], ha="center", va="top", fontsize=12.5, color=INK, fontweight="bold")
    ax.text(xs[-1] - 0.25, ys[-1] - 0.09, "3.49M", ha="right", va="top", fontsize=22, fontweight="bold",
            color="white", bbox=dict(boxstyle="round,pad=0.3", fc=RED, ec="none"), zorder=6)
    for yv in (3.6, 4.0, 4.4):
        ax.axhline(yv, color=GRID, lw=1, ls="--", zorder=0)
        ax.text(-0.55, yv, f"{yv:.1f}M", ha="right", va="center", fontsize=11.5, color=MUTED)
    ax.set_ylim(3.2, 4.55)
    ax.set_xlim(-0.5, len(NAR) - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.text(0.06, 0.80, "United States: existing-home sales, seasonally adjusted annual pace",
             fontsize=13.5, color=INK, fontweight="bold", ha="left", va="bottom")

    bx = fig.add_axes([0.74, 0.16, 0.22, 0.52])
    bx.set_facecolor(CREAM)
    bx.bar([0, 1], [p25, p26], width=0.62, color=[TAN, RED], zorder=3)
    for x, v, lab in ((0, p25, "Dec. 10,\n2025"), (1, p26, "Dec. 10,\n2026")):
        bx.text(x, v + 12, f"{v}", ha="center", va="bottom", fontsize=22, fontweight="bold", color=INK)
        bx.text(x, -14, lab, ha="center", va="top", fontsize=12.5, color=INK, linespacing=1.2)
    bx.set_ylim(0, 700)
    bx.set_xlim(-0.6, 1.6)
    bx.axhline(0, color="#8a7f6a", lw=1.5, zorder=4)
    bx.set_xticks([]); bx.set_yticks([])
    for sp in bx.spines.values():
        sp.set_visible(False)
    fig.text(0.85, 0.80, "Our board: homes in contract", fontsize=13.5, color=INK, fontweight="bold",
             ha="center", va="bottom")
    fig.text(0.85, 0.745, f"14 East Bay cities, down {abs(chg):.0f}%", fontsize=12.5, color=RED,
             fontweight="bold", ha="center", va="bottom")

    fig.text(0.05, 0.955, "Home Sales Sink to a 2010-Level Low", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "November's pace was the slowest since July 2010. Locally, fewer homes are going "
             "into contract than a year ago.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.025, "U.S.: monthly figures as first reported, October as revised (3.72 million). "
             "Local: pending listings on the Bay East MLS export, same 14 cities both years.\n"
             "Sources: National Association of REALTORS® Existing-Home Sales (December 9, 2026); "
             "Bay East MLS daily exports.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"home-sales-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
