#!/usr/bin/env python3
"""
make-salt-winners-fremont-121526-chart.py  LIVE_INVENTORY_JSON  [outdir]

12/15/26 daily (Real Estate section). Recreates a newsletter graphic ("The SALT Hike's Biggest
Winners", IRS data via Bloomberg, Briefs Finance) as a design brief, and localizes it.

Data, checked 12/15/26:
  * Bloomberg (Gregory Korte, Caitlin Reilly, Dec. 14, 2026), via its Yahoo Finance / Fiscal Times
    syndication: households under $250,000 averaged a $11,904 SALT deduction in 2025, up from
    $7,046; households earning $250,000 to $500,000 averaged $26,939, up from $9,487 ("nearly
    triple"). IRS data on 2025 returns processed through late July (Bloomberg's own lead).
  * DROPPED: the graphic's $500K to $1M ($16,988, +76%) and $1M+ ($9,726, flat) bars. Those two
    figures appear only in Briefs Finance's own write-up; Bloomberg's readable text does not carry
    them (the full article is paywalled). Same rule as the 12/14 Alaska bar: no source, no bar.
  * Fremont: the median list price of homes on the market in today's MLS export (live-inventory.json,
    cities.Fremont.market.medianPrice) times the 1% base levy under Prop. 13 (Cal. Const. art. XIII A).
    Real bills run higher once voter-approved bonds and parcel taxes are added, so this is a floor.
  * Caps: $10,000 before 2025; $40,000 for 2025 under the 2025 law, shrinking above $500,000 of
    income and back to $10,000 at $600,000.

Emits BOTH:
  salt-winners-fremont-121526.png      plain HB monogram    -> RE email + Agent Hub
  salt-winners-fremont-121526-hb.png   monogram + wordmark  -> Harv's sites
"""
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "121526"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
PRIOR = "#cfc3ad"
GREEN = "#3f9a6b"
CORAL = "#e0623f"

GROUPS = [  # label, 2024 average, 2025 average (Bloomberg)
    ("Under $250K", 7046, 11904),
    ("$250K to $500K", 9487, 26939),
]


def pct(new, old):
    return int((Decimal(new) / Decimal(old) * 100 - 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def money(x):
    return "\\$" + format(int(x), ",")


def build():
    inv = json.load(open(SRC))
    assert inv["date"] == "12/15/26", inv["date"]
    med = inv["cities"]["Fremont"]["market"]["medianPrice"]
    levy = int((Decimal(med) / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    assert levy > 10000, levy
    assert pct(11904, 7046) == 69 and pct(26939, 9487) == 184

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.255, 0.19, 0.66, 0.57])
    ax.set_facecolor(CREAM)

    h = 0.34
    ys = {"Under $250K": 3.0, "$250K to $500K": 1.75}
    for label, old, new in GROUPS:
        y = ys[label]
        big = label.startswith("$250K")
        ax.barh(y + h / 2 + 0.02, old, height=h, color=PRIOR, zorder=3)
        ax.barh(y - h / 2 - 0.02, new, height=h, color=GREEN, zorder=3)
        ax.text(old + 350, y + h / 2 + 0.02, "2024: " + money(old), va="center", ha="left", fontsize=13,
                color=MUTED, zorder=4, bbox=dict(boxstyle="square,pad=0.15", fc=CREAM, ec="none"))
        ax.text(new + 350, y - h / 2 - 0.02, "2025: " + money(new), va="center", ha="left", fontsize=15,
                color=INK, fontweight="bold", zorder=4)
        tag = "+%d%%" % pct(new, old)
        ax.text(new - 700, y - h / 2 - 0.02, tag, va="center", ha="right", fontsize=16 if big else 14.5,
                color="white", fontweight="bold", zorder=5)
        ax.text(-600, y, label.replace("$", "\\$"), va="center", ha="right", fontsize=16, color=INK,
                fontweight="bold" if big else "normal")

    # Fremont, the local row
    fy = 0.45
    ax.barh(fy, levy, height=h + 0.06, color=CORAL, zorder=3)
    ax.text(levy + 350, fy, money(levy) + ", before any state income tax", va="center", ha="left",
            fontsize=14, color=CORAL, fontweight="bold", zorder=4)
    ax.text(-600, fy + 0.13, "Fremont median home", va="center", ha="right", fontsize=15.5, color=INK,
            fontweight="bold")
    ax.text(-600, fy - 0.2, "1% base tax on " + money(med), va="center", ha="right", fontsize=12,
            color=MUTED)

    # caps
    for x, txt in ((10000, "Old cap\n\\$10,000"), (40000, "2025 cap\n\\$40,000")):
        ax.axvline(x, color=MUTED, lw=1.3, ls=(0, (4, 4)), zorder=2, ymax=0.875)
        ax.text(x, 3.72, txt, ha="center", va="bottom", fontsize=12.5, color=MUTED, linespacing=1.1)

    ax.set_xlim(0, 45000)
    ax.set_ylim(-0.05, 4.15)
    ax.set_xticks([0, 10000, 20000, 30000, 40000])
    ax.set_xticklabels(["$0", "$10K", "$20K", "$30K", "$40K"], fontsize=12.5, color=MUTED)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="x", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "The SALT Cap Hike's Biggest Winners", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Average state and local tax (SALT) deduction by household income, 2024 vs. 2025 returns",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.085, "Source: IRS data on 2025 returns processed through late July, as reported by Bloomberg, Dec. 14, 2026."
             " The 2025 cap shrinks above \\$500,000 of income,", fontsize=10.5, color=MUTED, ha="left", va="bottom")
    fig.text(0.04, 0.057, "back to \\$10,000 at \\$600,000. Fremont: median list price of homes on the market,"
             " Bay East MLS export, Dec. 15, 2026, times the 1% base levy under Prop. 13.", fontsize=10.5,
             color=MUTED, ha="left", va="bottom")
    fig.text(0.04, 0.029, "Actual bills add voter approved bonds and parcel taxes, so they run higher.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"salt-winners-fremont-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
