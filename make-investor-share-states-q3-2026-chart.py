#!/usr/bin/env python3
"""
make-investor-share-states-q3-2026-chart.py  BATCHDATA_TXT  [outdir]

12/14/26 daily (Real Estate section). Recreates a newsletter graphic ("Where Investors Own the Most
Homes", BatchData Q3 2026 Investor Pulse Report) as a design brief, with every value parsed from
BatchData's own report page, and California added as the local bar (KEEP IT LOCAL rule).

BATCHDATA_TXT is the text of https://batchdata.io/investor-pulse-q3-2026 (tags stripped), pulled 12/14/26.
Checked against the supplied graphic:
  Maine 31% (graphic 31.0%), Wyoming 30.5%, Montana 28.9%, New Hampshire 25.53% (25.5%),
  Hawaii 24.99% (25.0%), U.S. 18.3%: all match.
  The graphic ranks Alaska 6th at 24.6%. The report names only a top five; it gives Alaska 24.58%
  and says North Carolina, Nevada and Arizona "also top 24%" (North Carolina is listed at about 25%),
  so Alaska's sixth place is not supported. Alaska is dropped from the ranking and mentioned in the note.
  California: 17.11% of single-family homes, 1.3M+ investor-owned (its five-state table).

Emits BOTH:
  investor-share-states-121426.png      plain HB monogram    -> RE email + Agent Hub
  investor-share-states-121426-hb.png   monogram + wordmark  -> Harv's sites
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
STAMP = "121426"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GOLD = "#e8892b"
CORAL = "#e0623f"
STONE = "#b3a892"


def parse(txt):
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    i = lines.index("Highest % investor-owned (states)")
    top = []
    for k in range(5):
        name, val = lines[i + 1 + 2 * k], lines[i + 2 + 2 * k]
        assert re.fullmatch(r"[\d.]+%", val), (name, val)
        top.append((name, float(val[:-1])))
    assert "Investors own 18.3% of U.S. single-family homes." in txt
    j = lines.index("Five states hold ≈⅓ of investor-owned homes")
    k = lines.index("California", j)
    assert lines[k + 2] == "17.11%", lines[k:k + 3]
    ak = re.search(r"Alaska fell out of the top five but remains above average at ([\d.]+)%", txt)
    assert ak and ak.group(1) == "24.58", ak
    assert "North Carolina, Nevada, and Arizona also top 24%" in txt
    return top, 18.3, 17.11


def build():
    top, us, ca = parse(open(SRC, encoding="utf-8").read())
    assert [n for n, _ in top] == ["Maine", "Wyoming", "Montana", "New Hampshire", "Hawaii"], top
    assert [v for _, v in top] == [31.0, 30.5, 28.9, 25.53, 24.99], top

    rows = [(n, v, GOLD, "%.1f%%" % v) for n, v in top]
    rows += [("U.S. overall", us, STONE, "%.1f%%" % us), ("California", ca, CORAL, "%.1f%%" % ca)]
    labels = ["31.0%", "30.5%", "28.9%", "25.5%", "25.0%", "18.3%", "17.1%"]
    assert [r[3] for r in rows] == labels, [r[3] for r in rows]

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.20, 0.18, 0.70, 0.60])
    ax.set_facecolor(CREAM)
    ys = [0, 1, 2, 3, 4, 5.55, 6.55]
    for y, (n, v, c, lab) in zip(ys, rows):
        ax.barh(y, v, height=0.72, color=c, zorder=3)
        ax.text(v - 0.5, y, lab, ha="right", va="center", fontsize=17, color="white", fontweight="bold", zorder=4)
        ax.text(-0.6, y, n, ha="right", va="center", fontsize=17, color=INK,
                fontweight="bold" if n != "California" else "heavy")
    ax.axhline(4.78, color=MUTED, lw=1.1, ls=(0, (4, 4)), xmin=-0.25, clip_on=False, zorder=2)
    ax.text(ca + 0.6, 6.55, "our state: over 1.3 million investor-owned homes", ha="left", va="center", fontsize=13.5,
            color=CORAL, fontweight="bold")
    ax.text(us + 0.6, 5.55, "national average", ha="left", va="center", fontsize=13.5, color=MUTED)
    ax.set_xlim(0, 33)
    ax.set_ylim(7.1, -0.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Where Investors Own the Most Homes", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Share of single-family homes and townhouses owned by investors, Q3 2026. Top five states.",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.090, "Alaska (24.6%), North Carolina, Nevada and Arizona also top 24%.",
             fontsize=12, color=INK, ha="left", va="bottom")
    fig.text(0.04, 0.058, "All five top states lean on tourism, so many of these homes are likely vacation homes and "
             "short-term rentals.", fontsize=12, color=INK, ha="left", va="bottom")
    fig.text(0.04, 0.025, "Source: BatchData, Q3 2026 Investor Pulse Report.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"investor-share-states-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
