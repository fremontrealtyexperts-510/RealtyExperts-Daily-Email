#!/usr/bin/env python3
"""
make-rents-bayarea-dec2026-chart.py  YOY_CSV  [outdir]

12/04/26 daily (Real Estate section). Recreates a newsletter graphic ("Rents Are Back in
the Green", Apartment List, U.S. median apartment rent vs a year earlier: Sep -0.4%,
Oct +0.1%, Nov +0.5%) as a design brief, then keeps it local: the same publisher's
city file, same month, for the Tri-City area and its counties.

YOY_CSV = Apartment List "Rent_Growth_YoY_2026_11.csv" (data page
apartmentlist.com/research/category/data-rent-estimates, November 2026 vintage,
released with the December 1, 2026 National Rent Report).

Checked 12/04/26: U.S. Sep -0.42%, Oct +0.02%, Nov +0.45%. The graphic's October +0.1%
does not match this vintage (+0.02%), so the chart prints two decimals for the U.S.
Newark, CA is not in the city file.

Emits BOTH:
  rents-bayarea-120426.png      plain HB monogram    -> RE email + Agent Hub
  rents-bayarea-120426-hb.png   monogram + wordmark  -> Harv's sites
"""
import csv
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
STAMP = "120426"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GREEN = "#2e9e5b"
CORAL = "#e0623f"
ORANGE = "#e8892b"
SAND = "#cdbd9c"

LOCAL = [("Alameda County, CA", "County", "Alameda County"),
         ("Milpitas, CA", "City", "Milpitas"),
         ("Union City, CA", "City", "Union City"),
         ("Santa Clara County, CA", "County", "Santa Clara County"),
         ("Fremont, CA", "City", "Fremont"),
         ("San Jose, CA", "City", "San Jose"),
         ("Hayward, CA", "City", "Hayward")]


def pct(x, places=1):
    q = Decimal(1).scaleb(-places)
    return (Decimal(str(x)) * 100).quantize(q, rounding=ROUND_HALF_UP)


def build():
    rows = {(r["location_name"], r["location_type"]): r for r in csv.DictReader(open(SRC))}
    us = rows[("United States", "National")]
    usv = [float(us[k]) for k in ("2026_09", "2026_10", "2026_11")]
    # the published headline numbers, at the graphic's precision where this vintage agrees
    assert str(pct(usv[0])) == "-0.4" and str(pct(usv[2])) == "0.5", usv
    assert 0 < usv[1] < 0.0005, usv  # October flipped positive, by 0.02 point in this vintage
    assert ("Newark, CA", "City") not in rows
    loc = [(lab, float(rows[(n, t)]["2026_11"])) for n, t, lab in LOCAL]
    loc.sort(key=lambda p: p[1])
    assert loc[-1][0] == "Alameda County" and loc[0][0] == "Hayward"
    assert all(v > usv[2] for _, v in loc)

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)

    # left: the national three months
    ax = fig.add_axes([0.06, 0.15, 0.30, 0.60])
    ax.set_facecolor(CREAM)
    labels = ["Sep", "Oct", "Nov"]
    cols = [CORAL if v < 0 else GREEN for v in usv]
    ax.bar(range(3), [v * 100 for v in usv], color=cols, width=0.62, zorder=3)
    ax.axhline(0, color=INK, lw=1.2, zorder=4)
    for i, v in enumerate(usv):
        s = "%+.2f%%" % (v * 100)
        ax.text(i, v * 100 + (0.06 if v >= 0 else -0.06), s, ha="center", va="bottom" if v >= 0 else "top",
                fontsize=17, fontweight="bold", color=cols[i])
    ax.set_xticks(range(3))
    ax.set_xticklabels(labels, fontsize=15, color=INK)
    ax.set_ylim(-0.75, 0.85)
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.set_title("United States, 2026", fontsize=16, fontweight="bold", color=INK, loc="left", pad=12)

    # right: November, local
    bx = fig.add_axes([0.53, 0.15, 0.41, 0.60])
    bx.set_facecolor(CREAM)
    names = [n for n, _ in loc] + ["United States"]
    vals = [v * 100 for _, v in loc] + [usv[2] * 100]
    names = ["United States"] + [n for n, _ in loc]
    vals = [usv[2] * 100] + [v * 100 for _, v in loc]
    colors = [SAND] + [ORANGE if n == "Fremont" else GREEN for n in names[1:]]
    y = list(range(len(names)))
    bx.barh(y, vals, color=colors, height=0.62, zorder=3)
    for yi, (n, v) in enumerate(zip(names, vals)):
        lab = ("+%s%%" % pct(round(v / 100, 6), 1)) if n != "United States" else "+%.2f%%" % v
        bx.text(v + 0.25, yi, lab, va="center", ha="left", fontsize=14, fontweight="bold",
                color=INK if n != "United States" else MUTED)
    bx.set_yticks(y)
    bx.set_yticklabels(names, fontsize=14, color=INK)
    for t in bx.get_yticklabels():
        if t.get_text() == "Fremont":
            t.set_fontweight("bold")
    bx.set_xlim(0, 13.5)
    bx.set_xticks([])
    for sp in bx.spines.values():
        sp.set_visible(False)
    bx.tick_params(length=0, pad=8)
    bx.set_title("Here, November 2026", fontsize=16, fontweight="bold", color=INK, loc="left", pad=12)

    fig.text(0.04, 0.955, "U.S. Rents Are Barely Back in the Green. Ours Never Left.", fontsize=26,
             fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "Median apartment rent, change vs. a year earlier", fontsize=15, color=MUTED,
             ha="left", va="top")
    fig.text(0.04, 0.03, "Source: Apartment List rent estimates, November 2026 data released December 1, 2026. "
             "Newark is not in Apartment List's city file.", fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"rents-bayarea-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
