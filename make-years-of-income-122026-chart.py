#!/usr/bin/env python3
"""
make-years-of-income-122026-chart.py  HOUSING_INCOME_CSV  ACS_B19013_DAT  LIVE_INVENTORY_JSON  [outdir]

12/20/26 daily (Real Estate section). Recreates the supplied graphic "How Long
Does it Take to Save for a House?" (Mark Moss; "Source: FRED, thepeoplehistory
.com"), which claimed an average house cost 2.4 years of average income in
1970 and 6.9 in 2020 (7.0 in 2000 and 2010). KEEP IT LOCAL: adds Fremont.

DATA (every value is read from the files, never typed):
  HOUSING_INCOME_CSV  built 12/20/26 from two Census files:
                      census.gov/construction/nrs/xls/price_cust.xlsx (Nov. 25, 2026),
                      annual median sales price of new houses sold, and
                      CPS ASEC Table H-5 (h05.xlsx, Sept. 15, 2026), median
                      household income, current dollars, all races.
  ACS_B19013_DAT      Census ACS 1-year 2025 summary file, table B19013 (median
                      household income), acsdt1y2025-b19013.dat (Oct. 29, 2026).
  LIVE_INVENTORY_JSON this run's live-inventory.json (MLS export of 12/20/26):
                      Fremont median list price of houses (DE) on the market.

CHECKED against the supplied graphic: on Census medians the ratio is 2.68
(1970), 3.65, 4.10, 4.02, 4.50, 4.87 (2020) and 4.77 (2025). Census averages
give 2.66 to 4.13. Neither gets near the graphic's 7.0 for 2000 and 2010 or 6.9
for 2020, and Census new home prices start in 1963, so its 1950 and 1960 bars
are dropped.

Emits BOTH:
  years-of-income-122026.png      plain HB monogram    -> RE email + Agent Hub
  years-of-income-122026-hb.png   monogram + wordmark  -> Harv's sites
"""
import csv
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

CSV_IN, DAT, LIVE = sys.argv[1], sys.argv[2], sys.argv[3]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else "."
STAMP = "122026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
SLATE = "#4f6d8a"
ORANGE = "#ea580c"


def q(x, p="0.1"):
    return Decimal(repr(x)).quantize(Decimal(p), rounding=ROUND_HALF_UP)


def load():
    rows = {}
    for r in csv.DictReader(open(CSV_IN)):
        if r["year"].isdigit() and r["median_hh_income"]:
            rows[int(r["year"])] = (int(r["median_new_home_price"]), int(r["median_hh_income"]))
    assert rows[1971] == (25200, 9028) and rows[2025] == (417400, 87460), (rows[1971], rows[2025])
    acs = {}
    for line in open(DAT):
        p = line.strip().split("|")
        if p[0] in ("0500000US06001", "0500000US06085"):
            acs[p[0]] = (int(p[1]), int(p[2]))
    alameda, moe = acs["0500000US06001"]
    assert alameda == 127749 and moe == 4321
    live = json.load(open(LIVE))
    assert live["date"] == "12/20/26", live["date"]
    fm = live["cities"]["Fremont"]["market"]
    fre_house = fm["medianLPByType"]["DE"]
    fre_n = fm["types"]["DE"]
    return rows, alameda, fre_house, fre_n


def build():
    rows, alameda, fre_house, fre_n = load()
    years = [1970, 1980, 1990, 2000, 2010, 2020, 2025]
    ratios = [rows[y][0] / rows[y][1] for y in years]
    assert [float(q(r, "0.01")) for r in ratios] == [2.68, 3.65, 4.10, 4.02, 4.50, 4.87, 4.77]
    fre = fre_house / alameda

    fig = plt.figure(figsize=(14.0, 8.8), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.05, 0.17, 0.90, 0.54])
    ax.set_facecolor(CREAM)
    xs = list(range(len(years)))
    ax.bar(xs, ratios, width=0.62, color=SLATE, zorder=3)
    for x, r in zip(xs, ratios):
        ax.text(x, r + 0.22, f"{q(r)}", ha="center", va="bottom", fontsize=21, fontweight="bold", color=INK)
    fx = len(years) + 0.35
    ax.bar(fx, fre, width=0.82, color=ORANGE, zorder=3)
    ax.text(fx, fre + 0.22, f"{q(fre)}", ha="center", va="bottom", fontsize=25, fontweight="bold", color=ORANGE)
    ax.annotate("Fremont: bring snacks.", xy=(fx - 0.45, fre * 0.80), xytext=(fx - 2.1, fre * 0.80),
                fontsize=16, color=INK, ha="center", va="center", style="italic",
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4))
    ax.set_xticks(xs + [fx])
    ax.set_xticklabels([str(y) for y in years] + ["Fremont\ntoday"], fontsize=15, fontweight="bold", color=INK)
    ax.get_xticklabels()[-1].set_color(ORANGE)
    ax.axvline(len(years) - 0.35, color=GRID, lw=1.5, zorder=1)
    ax.set_ylim(0, 13.6)
    ax.set_xlim(-0.6, fx + 0.65)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=10)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=INK, lw=1.2, zorder=4)
    ax.text(3, 8.3, "United States: median price of a new house\ndivided by median household income",
            ha="center", va="center", fontsize=14.5, color=SLATE, fontweight="bold", linespacing=1.35)

    fig.text(0.04, 0.955, f"A New House Cost {q(ratios[0])} Years of Income in 1970. Now {q(ratios[-1])}.",
             fontsize=24, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, f"In Fremont it is {q(fre)}: the median list price of the {fre_n} houses on the market "
             f"today (\\${fre_house:,.0f})\nagainst Alameda County's median household income (\\${alameda:,.0f}).",
             fontsize=15.5, color=MUTED, ha="left", va="top", linespacing=1.4)
    fig.text(0.04, 0.79, "Years of pay, not years of saving. Nobody lives on air for 12 years.",
             fontsize=15, color=INK, ha="left", va="top", style="italic")
    fig.text(0.04, 0.03,
             "Data: U.S. Census Bureau, New Residential Sales (annual median sales price of new houses sold) and CPS "
             "Table H-5 (median household income),\ncurrent dollars; American Community Survey 2025 1-year, table "
             "B19013 (Alameda County). Fremont: MLS export, Dec. 20, 2026, houses on the market.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, ratios, fre, fre_house, alameda, fre_n


if __name__ == "__main__":
    fig, ratios, fre, fre_house, alameda, fre_n = build()
    out = os.path.join(OUTDIR, f"years-of-income-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("US", [round(r, 3) for r in ratios], "Fremont %.3f" % fre, fre_house, alameda, fre_n)
