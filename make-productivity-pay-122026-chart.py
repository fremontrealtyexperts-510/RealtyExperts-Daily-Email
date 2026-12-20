#!/usr/bin/env python3
"""
make-productivity-pay-122026-chart.py  EPI_PRODUCTIVITY_PAY_GAP_CSV  [outdir]

12/20/26 daily (Economy section). Recreates the supplied graphic "Growth in
productivity and hourly compensation since 1948" (Economic Policy Institute,
via the Washington Post: productivity +246%, compensation +115% by 2017) with
EPI's CURRENT data through 2025.

DATA (read from the file, never typed):
  EPI_PRODUCTIVITY_PAY_GAP_CSV  github.com/Economic/productivity_pay_gap, release
      v2026.11.6 (the data behind epi.org/productivity-pay-gap, updated Nov. 10,
      2026), file epi_productivity_pay_gap.csv, long format; annual rows
      productivity_real_index_1948 and comp_private_real_index_1948 (1948 = 100).
Productivity is net productivity of the total economy (output less depreciation
per hour worked); pay is compensation (wages and benefits) of private sector
production and nonsupervisory workers.

CHECKED: the supplied graphic's +246% / +115% (2017) and 90.84 (1972) are EPI's
August 2018 vintage. EPI's current data gives 2017 as +254.7% / +126.2% and
1972 as +106.6% / +87.0%. We plot one vintage only, the current one.

Emits BOTH:
  productivity-pay-122026.png      plain HB monogram    -> RE email + Agent Hub
  productivity-pay-122026-hb.png   monogram + wordmark  -> Harv's sites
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
STAMP = "122026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GREEN = "#16a34a"
CORAL = "#e2574c"


def q0(x):
    return Decimal(repr(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def load():
    d = {}
    for r in csv.DictReader(open(SRC)):
        if r["frequency"] == "annual" and r["name"] in ("productivity_real_index_1948", "comp_private_real_index_1948"):
            d.setdefault(int(r["year"]), {})[r["name"]] = float(r["value"])
    years = sorted(y for y in d if len(d[y]) == 2)
    assert years[0] == 1948 and years[-1] == 2025, (years[0], years[-1])
    prod = {y: d[y]["productivity_real_index_1948"] - 100 for y in years}
    pay = {y: d[y]["comp_private_real_index_1948"] - 100 for y in years}
    assert (round(prod[2017], 1), round(pay[2017], 1)) == (254.7, 126.2)
    assert (round(prod[2025], 1), round(pay[2025], 1)) == (308.3, 146.0)
    return years, prod, pay


def build():
    years, prod, pay = load()
    fig = plt.figure(figsize=(14.0, 8.4), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.07, 0.14, 0.80, 0.60])
    ax.set_facecolor(CREAM)
    ax.plot(years, [prod[y] for y in years], color=GREEN, lw=3.4, zorder=3)
    ax.plot(years, [pay[y] for y in years], color=CORAL, lw=3.4, zorder=3)
    end = years[-1]
    ax.scatter([end, end], [prod[end], pay[end]], s=70, color=[GREEN, CORAL], zorder=4)
    ax.text(end + 1.5, prod[end], f"+{q0(prod[end])}%\nproductivity", ha="left", va="center", fontsize=16,
            fontweight="bold", color=GREEN, linespacing=1.2)
    ax.text(end + 1.5, pay[end], f"+{q0(pay[end])}%\npay", ha="left", va="center", fontsize=16,
            fontweight="bold", color=CORAL, linespacing=1.2)
    ax.annotate("Early 1970s:\nthe lines part ways", xy=(1973, (prod[1973] + pay[1973]) / 2),
                xytext=(1984, 40), fontsize=14.5, color=INK, ha="center", va="center", linespacing=1.3,
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4))
    ax.set_xlim(1946, 2026)
    ax.set_ylim(-10, 330)
    ax.set_yticks([0, 100, 200, 300])
    ax.set_yticklabels(["0%", "+100%", "+200%", "+300%"], fontsize=12, color=MUTED)
    ax.set_xticks([1948, 1960, 1973, 1990, 2000, 2010, 2025])
    ax.tick_params(axis="x", labelsize=12, colors=MUTED)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="y", color=GRID, lw=1, zorder=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=INK, lw=1.2, zorder=2)

    fig.text(0.04, 0.955, f"Since 1948, Output per Hour Is Up {q0(prod[end])}%. Typical Pay, {q0(pay[end])}%.",
             fontsize=23, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "Cumulative change after inflation, 1948 to 2025. Productivity: net output of the total "
             "economy per hour worked.\nPay: wages and benefits of private sector production and nonsupervisory "
             "workers.", fontsize=15, color=MUTED, ha="left", va="top", linespacing=1.4)
    fig.text(0.04, 0.03,
             "Data: Economic Policy Institute, The Productivity-Pay Gap (analysis of BLS and BEA data), data release "
             "of Nov. 2026. EPI revises its series; its 2018\nrelease, used in the graphic we were sent, showed +246% "
             "and +115% through 2017. Other measures of pay and prices show a smaller gap.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, prod, pay


if __name__ == "__main__":
    fig, prod, pay = build()
    out = os.path.join(OUTDIR, f"productivity-pay-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("2025 prod %.2f pay %.2f; 1973 %.2f / %.2f" % (prod[2025], pay[2025], prod[1973], pay[1973]))
