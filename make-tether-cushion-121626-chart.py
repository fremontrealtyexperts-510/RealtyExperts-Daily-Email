#!/usr/bin/env python3
"""
make-tether-cushion-121626-chart.py  [outdir]

12/16/26 daily (Crypto section). Recreates a newsletter graphic ("Tether's Cushion Gets Thin",
Briefs Finance) as a design brief.

Checked: Tether's Q3 2026 attestation (BDO) shows $191.45 billion of assets against $183.50
billion of liabilities, an excess of $7.95 billion. Bloomberg's Dec. 15, 2026 analysis marked
Tether's September holdings ($8.37 billion of bitcoin, $19.08 billion of gold) to bitcoin's Dec. 5
low ($40,875.81) and gold at $3,770 an ounce, leaving about $1.9 billion, down 76%. Our own
cross check with Sept. 30 prices (bitcoin about $83,554, gold about $4,187) gives a hit of about
$6.2 billion, close to Bloomberg's $6.06 billion. A paper loss, not a realized one; Tether says
its excess reserves are above $6 billion now and did not give updated figures.

Emits BOTH:
  tether-cushion-121626.png      plain HB monogram    -> RE email + Agent Hub
  tether-cushion-121626-hb.png   monogram + wordmark  -> Harv's sites
"""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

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
GREEN = "#2f9e6a"
CORAL = "#e0623f"

ASSETS = Decimal("191.45")
LIABS = Decimal("183.50")
LEFT = Decimal("1.89")


def build():
    surplus = ASSETS - LIABS
    assert surplus == Decimal("7.95")
    hit = surplus - LEFT
    assert hit == Decimal("6.06")
    pct = (hit / surplus * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    assert pct == 76
    # our own cross check of Bloomberg's mark to market
    our = 8.37 * (1 - 40875.81 / 83553.85) + 19.08 * (1 - 3770 / 4186.7)
    assert 5.9 < our < 6.4, our

    s, h, l = float(surplus), float(hit), float(LEFT)
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.09, 0.14, 0.86, 0.60])
    ax.set_facecolor(CREAM)
    w = 0.56
    ax.bar(0, s, width=w, color=GREEN, zorder=3)
    ax.bar(1, h, width=w, bottom=l, color=CORAL, zorder=3)
    ax.bar(2, l, width=w, color=GREEN, zorder=3)
    ax.plot([0 + w / 2, 1 - w / 2], [s, s], color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
    ax.plot([1 + w / 2, 2 - w / 2], [l, l], color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
    ax.text(0, s + 0.18, "$%.2fB" % s, ha="center", va="bottom", fontsize=30, fontweight="bold", color=INK)
    ax.text(1, l + h / 2, "minus\n$%.2fB" % h, ha="center", va="center", fontsize=27, fontweight="bold",
            color="white", linespacing=1.1)
    ax.text(2, l + 0.18, "about $%.1fB" % l, ha="center", va="bottom", fontsize=28, fontweight="bold",
            color=INK)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["Excess reserves\n(Sept. attestation)", "Bitcoin and gold\nmarked to recent lows",
                        "What would be left"], fontsize=15, color=INK, fontweight="bold")
    ax.set_xlim(-0.55, 2.55)
    ax.set_ylim(0, 9.4)
    ax.set_yticks([0, 2, 4, 6, 8])
    ax.set_yticklabels(["$0", "$2B", "$4B", "$6B", "$8B"], fontsize=13, color=MUTED)
    ax.tick_params(length=0, pad=10)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Tether's Cushion Gets Thin", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Bloomberg's estimate of Tether's excess reserves with bitcoin and gold at recent lows:"
             " down %d%%" % pct, fontsize=15.5, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.845, "A paper loss, not a realized one. Tether says its excess reserves are above $6 billion"
             " today.", fontsize=13.5, color=INK, ha="left", va="top", style="italic")
    fig.text(0.04, 0.03, "Source: Tether Q3 2026 attestation (BDO); Bloomberg analysis, Dec. 15, 2026, using"
             " bitcoin's Dec. 5 low and gold at $3,770 an ounce.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"tether-cushion-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
