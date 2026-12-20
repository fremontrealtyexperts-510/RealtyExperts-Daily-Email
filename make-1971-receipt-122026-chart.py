#!/usr/bin/env python3
"""
make-1971-receipt-122026-chart.py  HOUSING_INCOME_CSV  MPLS_FED_CPI_HTML  LIVE_INVENTORY_JSON  [outdir]

12/20/26 daily (Real Estate section, the day's humor piece). Recreates the
supplied card "1971 Cost of Living" (thepeoplehistory.com) as a receipt with
a "today" column, keeping ONLY the lines we could source both then and now.

CHECKED, 12/20/26 (the card's eight lines):
  New house $25,200     CONFIRMED  Census NRS price_cust.xlsx, 1971 annual median 25200
  Average income $10,622  NO MATCH  no Census 1971 figure equals it (H-5 mean household
                        $10,380; F-5 median family $10,290, mean $11,580). We use the
                        Census median household income instead: $9,028 (H-5).
  New car $3,560        UNSOURCED  no primary source found; dropped
  Rent $150/month       NOT CONFIRMED  1970 Census median gross rent was $108; dropped
  Harvard $2,600        HALF RIGHT  that was 1970-71; 1971-72 was $2,800 (Harvard Crimson,
                        Jan. 5, 1971: "raised from $2600 to $2800 for 1971-72")
  Movie $1.50           NOT CONFIRMED  NATO average 1971 $1.65; no official 2026 figure; dropped
  Gasoline 40 cents     NOT CONFIRMED  DOE Fact of the Week #741 (EIA data): 1971 $0.36
  Stamp 8 cents         CONFIRMED  USPS rate history, "May 16, 1971 8"

TODAY (sources):
  New house  $417,400   Census NRS price_cust.xlsx, 2025 annual median (read from CSV)
  Income     $87,460    Census CPS Table H-5, 2025 median household income (read from CSV)
  Harvard    $62,226    registrar.fas.harvard.edu/tuition-and-fees, 2026-27 tuition only
  Stamp      82 cents   usps.com/ship/first-class-mail.htm: "Forever stamps cost $0.82"
                        (since July 12, 2026)
  Gasoline   $3.342     gasprices.aaa.com, U.S. average regular, "Price as of 12/20/26"
  CPI 1971 -> 2025      Minneapolis Fed CPI table (read from HTML): 7.9x
  Fremont    median list price of houses on the market, live-inventory.json (12/20/26)

Emits BOTH:
  receipt-1971-122026.png      plain HB monogram    -> RE email + Agent Hub
  receipt-1971-122026-hb.png   monogram + wordmark  -> Harv's sites
"""
import csv
import html
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

CSV_IN, MPLS, LIVE = sys.argv[1], sys.argv[2], sys.argv[3]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else "."
STAMP = "122026"

CREAM = "#fdf6e8"
PAPER = "#fffdf7"
INK = "#1f2933"
MUTED = "#8a8172"
ORANGE = "#ea580c"
GREEN = "#2f7d4f"
RED = "#c2321f"
MONO = "DejaVu Sans Mono"

HARVARD_1971, HARVARD_NOW = 2800, 62226
STAMP_1971, STAMP_NOW = Decimal("0.08"), Decimal("0.82")
GAS_1971, GAS_NOW = Decimal("0.36"), Decimal("3.342")


def x1(a, b):
    return (Decimal(str(b)) / Decimal(str(a))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def load():
    rows = {}
    for r in csv.DictReader(open(CSV_IN)):
        if r["year"].isdigit() and r["median_hh_income"]:
            rows[int(r["year"])] = (int(r["median_new_home_price"]), int(r["median_hh_income"]))
    assert rows[1971] == (25200, 9028) and rows[2025] == (417400, 87460)
    t = open(MPLS, encoding="utf-8", errors="replace").read()
    cpi = {}
    for rr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", rr)]
        if cells and re.fullmatch(r"\d{4}", cells[0]):
            cpi[int(cells[0])] = Decimal(cells[1].replace(",", ""))
    live = json.load(open(LIVE))
    assert live["date"] == "12/20/26"
    fre = live["cities"]["Fremont"]["market"]["medianLPByType"]["DE"]
    return rows, cpi, fre


def build():
    rows, cpi, fre = load()
    cpi_x = (cpi[2025] / cpi[1971]).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    lines = [
        ("NEW HOUSE (U.S. median)", f"${rows[1971][0]:,}", f"${rows[2025][0]:,}", x1(rows[1971][0], rows[2025][0])),
        ("HOUSEHOLD INCOME (median)", f"${rows[1971][1]:,}", f"${rows[2025][1]:,}", x1(rows[1971][1], rows[2025][1])),
        ("HARVARD TUITION", f"${HARVARD_1971:,}", f"${HARVARD_NOW:,}", x1(HARVARD_1971, HARVARD_NOW)),
        ("FIRST CLASS STAMP", "8\u00a2", "82\u00a2", x1(STAMP_1971, STAMP_NOW)),
        ("GALLON OF REGULAR", "36\u00a2", f"${GAS_NOW.quantize(Decimal('0.01'))}", x1(GAS_1971, GAS_NOW)),
    ]
    got = [str(l[3]) for l in lines]
    assert got == ["16.6", "9.7", "22.2", "10.3", "9.3"] and str(cpi_x) == "7.9", (got, cpi_x)
    fre_x = (Decimal(fre) / Decimal(rows[1971][0])).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    assert fre_x == 61, fre_x

    fig = plt.figure(figsize=(14.0, 10.0), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1400)
    ax.set_ylim(0, 1000)
    ax.axis("off")

    # paper with torn top and bottom edges
    L, R, T, B = 150, 1250, 770, 95
    zz = []
    n = 44
    for i in range(n + 1):
        zz.append((L + (R - L) * i / n, T + (8 if i % 2 else 0)))
    bot = []
    for i in range(n, -1, -1):
        bot.append((L + (R - L) * i / n, B - (8 if i % 2 else 0)))
    ax.add_patch(Polygon([(L + 3, T + 2)] + [(x + 6, y - 6) for x, y in zz] + [(x + 6, y - 6) for x, y in bot],
                         closed=True, facecolor="#e9dcc2", edgecolor="none", zorder=1))
    ax.add_patch(Polygon(zz + bot, closed=True, facecolor=PAPER, edgecolor="#d9ccb2", lw=1, zorder=2))

    def mono(x, y, s, size=21, ha="left", color=INK, weight="bold"):
        ax.text(x, y, s, fontsize=size, family=MONO, ha=ha, va="center", color=color, fontweight=weight, zorder=4)

    mono(700, 735, "THE PRICE CHECK  *  1971 vs TODAY", size=23, ha="center")
    mono(700, 700, "store #1971  .  register: everything  .  cashier: time", size=14, ha="center",
         color=MUTED, weight="normal")
    cols = (190, 820, 1010, 1215)
    yh = 655
    mono(cols[0], yh, "ITEM", size=16, color=MUTED)
    mono(cols[1], yh, "1971", size=16, ha="right", color=MUTED)
    mono(cols[2], yh, "TODAY", size=16, ha="right", color=MUTED)
    mono(cols[3], yh, "TIMES", size=16, ha="right", color=MUTED)
    ax.plot([cols[0], cols[3]], [632, 632], color=INK, lw=1.2, ls=(0, (2, 3)), zorder=3)
    y = 595
    for name, a, b, x in lines:
        mono(cols[0], y, name, size=19)
        mono(cols[1], y, a, size=19, ha="right", weight="normal")
        mono(cols[2], y, b, size=19, ha="right", weight="normal")
        col = RED if x > cpi_x * Decimal("1.5") else INK
        mono(cols[3], y, f"{x}x", size=21, ha="right", color=col)
        y -= 52
    ax.plot([cols[0], cols[3]], [y + 20, y + 20], color=INK, lw=1.2, ls=(0, (2, 3)), zorder=3)
    y -= 22
    mono(cols[0], y, "EVERYTHING, ON AVERAGE (CPI)", size=19)
    mono(cols[3], y, f"{cpi_x}x", size=21, ha="right", color=GREEN)
    y -= 62
    mono(cols[0], y, "BONUS: FREMONT HOUSE, TODAY", size=19, color=ORANGE)
    mono(cols[2], y, f"${fre:,}", size=19, ha="right", color=ORANGE, weight="normal")
    mono(cols[3], y, f"{fre_x}x", size=21, ha="right", color=ORANGE)
    mono(cols[0], y - 32, "(median list price of houses on the market vs the 1971 new house)", size=13,
         color=MUTED, weight="normal")
    mono(700, 150, "THANK YOU FOR SHOPPING IN THE AGE OF ASSETS", size=15, ha="center", color=MUTED,
         weight="normal")

    # stamp
    ax.text(1168, 748, "PRICES MAY\nVARY BY\nDECADE", fontsize=15, family=MONO, fontweight="bold", color=RED,
            ha="center", va="center", rotation=-12, alpha=0.8, zorder=6, linespacing=1.15,
            bbox=dict(boxstyle="round,pad=0.4,rounding_size=0.3", facecolor="none", edgecolor=RED, lw=2.6,
                      alpha=0.8))

    ax.text(56, 955, "1971 Called. It Wants Its \\$25,200 House Back.", fontsize=30, fontweight="bold",
            color=INK, ha="left", va="top")
    ax.text(56, 893, "Pay grew a little faster than prices (9.7x vs 7.9x). Houses and Harvard grew a lot "
            "faster.", fontsize=16, color=MUTED, ha="left", va="top")
    ax.text(56, 30,
            "Sources: Census New Residential Sales (1971 and 2025 annual medians) and CPS Table H-5 (2025); Harvard "
            "Crimson (1971-72) and Harvard registrar (2026-27);\nUSPS; DOE/EIA (1971 regular, leaded) and AAA U.S. "
            "average, Dec. 20, 2026; Minneapolis Fed CPI (1971 to 2025); MLS export, Dec. 20, 2026.",
            fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, lines, cpi_x, fre, fre_x


if __name__ == "__main__":
    fig, lines, cpi_x, fre, fre_x = build()
    out = os.path.join(OUTDIR, f"receipt-1971-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print([(l[0], str(l[3])) for l in lines], "cpi", cpi_x, "fremont", fre, fre_x)
