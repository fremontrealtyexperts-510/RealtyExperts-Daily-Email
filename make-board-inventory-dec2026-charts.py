#!/usr/bin/env python3
"""
make-board-inventory-dec2026-charts.py  WEEKLY_JSON  CSV_2025_12_01  CSV_2026_12_01  [outdir]

12/01/26 daily (Harv: "talk about the inventory, how it's kind of getting low ... compared to
last year"). Two charts on the RE-Daily-1 board basis: 14 cities that are on both boards
(Milpitas joined in January 2026), "for sale" = ACTV, PCH, BOMK, NEW and "in contract" = PEND,
property types TH, CO, DU, DE, PT (exactly the mls-csv-to-images.py buckets).

  WEEKLY_JSON  counts only, one Paragon export per week from 10/07/2025 (first upload of each
               Monday to Sunday week), built from the Drive archive by the scratch helper
               hist/weekly.py (reference-mls-export-archive-on-drive). No listing rows.
  CSV_*        the two full exports a year apart (12/01/2025 xlsx converted with openpyxl, and
               today's /tmp/mls-today.csv). Read here only to count; never commit them.

Chart A  board-inventory-trend-120126.png   weekly for sale + in contract, Oct 2025 to today
Chart B  board-inventory-cities-120126.png  homes for sale by city, Dec 1, 2025 vs Dec 1, 2026
Each also writes the -hb variant (chart_brand.save_pair).
"""
import csv
import json
import os
import sys
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

WEEKLY, OLD, NEW = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else "."
STAMP = "120126"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
CORAL = "#d9534f"
SLATE = "#3d5a73"
GREEN = "#2e9e5b"
SAND = "#c9b48f"

CITIES = [("Fremont", "FREMONT"), ("Union City", "UNION CITY"), ("Newark", "NEWARK"),
          ("Hayward", "HAYWARD"), ("Danville", "DANVILLE"), ("Oakland", "OAKLAND"),
          ("Livermore", "LIVERMORE"), ("Castro Valley", "CASTROVAEY"), ("Pleasanton", "PLEASANTON"),
          ("San Ramon", "SAN RAMON"), ("Dublin", "DUBLIN"), ("Sunol", "SUNOL"),
          ("San Lorenzo", "SANLORENZO"), ("San Leandro", "SANLEANDRO")]
K14 = {k for _, k in CITIES}
ACTIVE = {"ACTV", "PCH", "BOMK", "NEW"}
BOARD_BT = {"TH", "CO", "DU", "DE", "PT"}


def half_up(x, places=0):
    return Decimal(str(x)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def counts(path):
    per, pend = {}, 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        h = next(r)
        idx = {x.strip().lower(): i for i, x in enumerate(h)}
        ci, si, bi = idx["city"], idx["status"], idx["bt"]
        for row in r:
            if len(row) <= max(ci, si, bi):
                continue
            c, s, b = row[ci].strip().upper(), row[si].strip().upper(), row[bi].strip().upper()
            if c in K14 and b in BOARD_BT:
                if s in ACTIVE:
                    per[c] = per.get(c, 0) + 1
                elif s == "PEND":
                    pend += 1
    return per, sum(per.values()), pend


def chart_trend(weekly, today_total, today_pend):
    d = [date.fromisoformat(w["date"]) for w in weekly] + [date(2026, 12, 1)]
    fs = [w["on14"] for w in weekly] + [today_total]
    ic = [w["pend14"] for w in weekly] + [today_pend]
    i25 = d.index(date(2025, 12, 1))
    ilow = min(range(len(d)), key=lambda i: fs[i])
    assert d[ilow] == date(2026, 1, 5) and fs[ilow] == 767, (d[ilow], fs[ilow])
    # "fewest since early March": every weekly sample from 03/09/26 to 11/30/26 is above today's count
    after = [fs[i] for i in range(len(d)) if date(2026, 3, 9) <= d[i] < date(2026, 12, 1)]
    assert min(after) > today_total and fs[d.index(date(2026, 3, 2))] < today_total, min(after)
    imonth = d.index(date(2026, 11, 2))

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.065, 0.15, 0.89, 0.62])
    ax.set_facecolor(CREAM)
    ax.plot(d, fs, color=CORAL, lw=3.2, zorder=4, solid_capstyle="round")
    ax.plot(d, ic, color=SLATE, lw=2.6, zorder=4, solid_capstyle="round")
    # labels sit to the RIGHT of each marked point (both lines fall away to the lower right there)
    from datetime import timedelta
    for i, col, val, dy in [(len(d) - 1, CORAL, fs[-1], 0), (i25, SLATE, ic[i25], 55),
                            (len(d) - 1, SLATE, ic[-1], 0)]:
        ax.scatter([d[i]], [val], s=70, color=col, zorder=5, edgecolor=CREAM, linewidth=1.5)
        ax.text(d[i] + timedelta(days=6), val + dy, f"{val:,}", ha="left", va="center", fontsize=17,
                fontweight="bold", color=col)
    # the year-ago "for sale" point is labeled to its LOWER LEFT, clear of the Jan. 5 leader line
    ax.scatter([d[i25]], [fs[i25]], s=70, color=CORAL, zorder=5, edgecolor=CREAM, linewidth=1.5)
    ax.text(d[i25] - timedelta(days=5), fs[i25] - 120, f"{fs[i25]:,}", ha="right", va="center", fontsize=17,
            fontweight="bold", color=CORAL)
    ax.text(d[i25] - timedelta(days=5), fs[i25] - 240, "Dec. 1, 2025", ha="right", va="center", fontsize=11.5,
            color=MUTED)
    ax.text(d[-1] + timedelta(days=6), fs[-1] + 120, "Today", ha="left", va="center", fontsize=11.5,
            color=MUTED)
    ax.scatter([d[ilow]], [fs[ilow]], s=46, color=CORAL, zorder=5, edgecolor=CREAM, linewidth=1.2)
    ax.annotate(f"Last winter's low:\n{fs[ilow]:,} on Jan. 5", xy=(d[ilow], fs[ilow] + 40),
                xytext=(d[ilow], 1720), ha="center", va="bottom", fontsize=11.5, color=MUTED,
                linespacing=1.35, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.text(date(2026, 6, 22), 2085, "For sale", ha="center", va="bottom", fontsize=14, fontweight="bold",
            color=CORAL)
    ax.text(date(2026, 6, 22), 905, "In contract", ha="center", va="bottom", fontsize=14,
            fontweight="bold", color=SLATE)
    ax.set_ylim(0, 2400)
    ax.set_xlim(date(2025, 9, 26), date(2027, 1, 18))
    ax.yaxis.set_major_locator(plt.MultipleLocator(500))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[10, 1, 4, 7]))
    mon = {10: "Oct.", 1: "Jan.", 4: "April", 7: "July"}
    ax.xaxis.set_major_formatter(plt.FuncFormatter(
        lambda v, _: f"{mon[mdates.num2date(v).month]} {mdates.num2date(v).year}"))
    ax.tick_params(axis="both", colors=MUTED, labelsize=12.5, length=0, pad=8)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    down_m = half_up((fs[imonth] - today_total) / fs[imonth] * 100)
    yoy_fs = half_up((today_total / fs[i25] - 1) * 100)
    yoy_ic = half_up((1 - today_pend / ic[i25]) * 100)
    assert (down_m, yoy_fs, yoy_ic) == (18, 2, 22), (down_m, yoy_fs, yoy_ic)
    fig.text(0.04, 0.955, "Listings Are Thinning for the Holidays", fontsize=27, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, f"Homes for sale fell {down_m}% in a month, but they are about even with a year ago. "
             f"Homes in contract are down {yoy_ic}%.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Weekly counts from the first MLS export of each week, plus today. 14 East Bay cities on "
             "both boards (Milpitas left out; it joined in Jan. 2026).\nFor sale = active, new, back on market "
             "and price change; townhomes, condos, houses and duplexes. Source: Bay East MLS (Paragon) daily exports.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


def chart_cities(old, new):
    rows = []
    for lab, k in CITIES:
        a, b = old.get(k, 0), new.get(k, 0)
        rows.append((lab, a, b))
    big = [r for r in rows if r[1] >= 20]
    small = [r for r in rows if r[1] < 20]
    assert {r[0] for r in small} == {"Sunol", "San Lorenzo"}, small
    big.sort(key=lambda r: (r[2] / r[1] - 1))
    ta, tb = sum(r[1] for r in rows), sum(r[2] for r in rows)
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.20, 0.13, 0.60, 0.66])
    ax.set_facecolor(CREAM)
    labels, vals = [], []
    for lab, a, b in big:
        labels.append(lab)
        vals.append(float(half_up((b / a - 1) * 100)))
    y = list(range(len(big)))
    for yi, (lab, a, b), v in zip(y, big, vals):
        col = GREEN if v > 0 else CORAL
        ax.barh(yi, v, height=0.64, color=col, zorder=3)
        txt = (f"up {int(v)}%" if v > 0 else f"down {int(-v)}%")
        if v > 0:
            ax.text(v + 1.2, yi, txt, va="center", ha="left", fontsize=13, fontweight="bold", color=col)
        else:
            ax.text(v - 1.2, yi, txt, va="center", ha="right", fontsize=13, fontweight="bold", color=col)
        ax.text(1.255, yi, f"{a:,} to {b:,}", va="center", ha="right", fontsize=12.5, color=INK,
                transform=ax.get_yaxis_transform())
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=13.5, color=INK)
    for t in ax.get_yticklabels():
        if t.get_text() in ("Fremont", "Newark", "Union City", "Hayward"):
            t.set_fontweight("bold")
    ax.axvline(0, color=INK, lw=1.0, zorder=4)
    ax.set_xlim(-40, 62)
    ax.set_xticks([])
    ax.tick_params(length=0, pad=8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.text(1.255, len(big) - 0.25, "Dec. 1, 2025 to\nDec. 1, 2026", va="bottom", ha="right", fontsize=11,
            color=MUTED, transform=ax.get_yaxis_transform(), linespacing=1.3)
    ax.set_ylim(-0.6, len(big) - 0.4)

    tot = half_up((tb / ta - 1) * 100)
    assert (ta, tb, tot) == (1400, 1426, 2), (ta, tb, tot)
    fig.text(0.04, 0.955, "Where Listings Are Up and Down", fontsize=27, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, f"Homes for sale by city, today vs Dec. 1, 2025. All 14 cities: {ta:,} to {tb:,}, "
             f"up {tot}%.", fontsize=14.5, color=MUTED, ha="left", va="top")
    sm = ", ".join(f"{lab} {a} to {b}" for lab, a, b in small)
    fig.text(0.04, 0.03, f"Not shown (too few listings for a fair percent): {sm}. For sale = active, new, back on "
             "market and price change;\ntownhomes, condos, houses and duplexes. Source: Bay East MLS (Paragon) "
             "daily exports, Dec. 1, 2025 and Dec. 1, 2026.", fontsize=10.5, color=MUTED, ha="left",
             va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    weekly = json.load(open(WEEKLY))
    old, ta, pa = counts(OLD)
    new, tb, pb = counts(NEW)
    w25 = [w for w in weekly if w["date"] == "2025-12-01"][0]
    assert (w25["on14"], w25["pend14"]) == (ta, pa) == (1400, 717), (w25, ta, pa)
    assert (tb, pb) == (1426, 561), (tb, pb)
    fa = chart_trend(weekly, tb, pb)
    save_pair(fa, os.path.join(OUTDIR, f"board-inventory-trend-{STAMP}.png"), facecolor=CREAM)
    plt.close(fa)
    fb = chart_cities(old, new)
    save_pair(fb, os.path.join(OUTDIR, f"board-inventory-cities-{STAMP}.png"), facecolor=CREAM)
    plt.close(fb)
