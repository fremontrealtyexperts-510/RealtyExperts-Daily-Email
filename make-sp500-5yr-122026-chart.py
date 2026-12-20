#!/usr/bin/env python3
"""
make-sp500-5yr-122026-chart.py  DAMODARAN_HTML  SP500TR_DAILY_JSON  [outdir]

12/20/26 daily (Stocks section). Recreates the supplied Market Briefs graphic
"How the S&P 500 Has Done Every 5 Years" (1976 to 2025, 10 of 10 positive,
12.0% annualized) from the underlying annual total returns.

DATA (every value is read from the files, never typed):
  DAMODARAN_HTML      NYU Stern, Aswath Damodaran, histretSP.html, "S&P 500
                      (includes dividends)", used for 1976 to 1987.
  SP500TR_DAILY_JSON  Yahoo Finance chart API dump of ^SP500TR (S&P 500 Total
                      Return index) daily closes from Jan. 4, 1988, used for
                      1988 to 2025 and for 2026 through the Dec. 18 close.
1988 uses the index base, the S&P 500's 1987 close of 247.08 (16.61%, the
official figure), as in make-sp500-year-bricks-121726-chart.py.

CHECKED against the supplied graphic: 7 of 10 stretches agree within 0.1 point
(data vintage rounding). Three do not: the graphic printed 92.7% for 1976 to
1980, 98.3% for 1981 to 1985 and 85.9% for 1986 to 1990; the annual returns
compound to 91.6%, 95.6% and 86.5%.
The 10 of 10 and the 12.0% a year both hold.

Emits BOTH:
  sp500-5yr-122026.png      plain HB monogram    -> RE email + Agent Hub
  sp500-5yr-122026-hb.png   monogram + wordmark  -> Harv's sites
"""
import datetime
import html
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

DAM, TRJ = sys.argv[1], sys.argv[2]
OUTDIR = sys.argv[3] if len(sys.argv) > 3 else "."
STAMP = "122026"
ET = ZoneInfo("America/New_York")
LAST = datetime.date(2026, 12, 18)

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GREEN = "#2f7d4f"
GOLD = "#e0a526"

SUPPLIED = [92.7, 98.3, 85.9, 115.5, 132.0, 2.7, 12.0, 80.7, 103.1, 96.2]


def r1(x):
    return Decimal(repr(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def load():
    t = open(DAM, encoding="latin-1").read()
    dam = {}
    for rr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", rr)]
        if cells and re.fullmatch(r"\d{4}", cells[0]):
            dam[int(cells[0])] = float(cells[1].replace("%", ""))
    r = json.load(open(TRJ))
    if "chart" in r:
        r = r["chart"]["result"][0]
    rows = [(datetime.datetime.fromtimestamp(ts, ET).date(), c)
            for ts, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c]
    assert rows[0][0] == datetime.date(1988, 1, 4)
    byd = dict(rows)
    ye = {}
    for d, c in rows:
        if d <= LAST:
            ye[d.year] = c
    ret = {y: dam[y] for y in range(1976, 1988)}
    ret[1988] = (ye[1988] / 247.08 - 1) * 100
    for y in range(1989, 2026):
        ret[y] = (ye[y] / ye[y - 1] - 1) * 100
    ytd = (byd[LAST] / ye[2025] - 1) * 100
    return ret, ytd


def build():
    ret, ytd = load()
    starts = list(range(1976, 2026, 5))
    per, growth = [], 1.0
    for s in starts:
        p = 1.0
        for y in range(s, s + 5):
            p *= 1 + ret[y] / 100
        growth *= p
        per.append((p - 1) * 100)
    ann = (growth ** (1 / 50) - 1) * 100
    # the supplied graphic, stretch by stretch
    diffs = [abs(float(r1(v)) - s) for v, s in zip(per, SUPPLIED)]
    big = [starts[i] for i, d in enumerate(diffs) if d > 0.11]
    assert big == [1976, 1981, 1986], (big, [float(r1(v)) for v in per])
    assert [float(r1(v)) for v in per[:3]] == [91.6, 95.6, 86.5]
    assert all(v > 0 for v in per) and r1(ann) == Decimal("12.0"), ann
    assert round(growth) == 289, growth
    assert r1(ytd) == Decimal("7.9"), ytd

    fig = plt.figure(figsize=(14.0, 9.6), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.165, 0.125, 0.76, 0.66])
    ax.set_facecolor(CREAM)

    n = len(starts)
    ys = list(range(n, 0, -1))          # first stretch on top; row 0 = 2026 to 2030
    h = 0.66
    for y, s, v in zip(ys, starts, per):
        weak = v < 20
        fc = GOLD if weak else GREEN
        ax.barh(y, v, height=h, color=fc, edgecolor="none", zorder=3)
        ax.text(v + 2.2, y, f"+{r1(v)}%", ha="left", va="center", fontsize=19, fontweight="bold", color=INK)
        ax.text(-3, y, f"{s} to {s + 4}", ha="right", va="center", fontsize=16, fontweight="bold", color=INK)
    # the stretch now under way
    ax.barh(0, ytd, height=h, facecolor="none", edgecolor=GREEN, lw=2.0, ls=(0, (4, 3)), zorder=3)
    ax.text(ytd + 2.2, 0, f"+{r1(ytd)}% so far, one year in (through Dec. 18)", ha="left", va="center",
            fontsize=15, fontweight="bold", color=GREEN)
    ax.text(-3, 0, "2026 to 2030", ha="right", va="center", fontsize=16, fontweight="bold", color=MUTED)

    # the lost decade callout
    ax.annotate("The 2000s: a dot com bust and a housing\ncrash later, still positive. Barely.",
                xy=(33, 4.5), xytext=(52, 4.5), fontsize=14.5, color=INK, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.4))

    ax.set_xlim(0, 150)
    ax.set_ylim(-0.7, n + 0.7)
    ax.set_yticks([])
    ax.set_xticks([0, 25, 50, 75, 100, 125])
    ax.set_xticklabels(["0%", "+25%", "+50%", "+75%", "+100%", "+125%"], fontsize=12, color=MUTED)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="x", color=GRID, lw=1, zorder=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axvline(0, color=INK, lw=1.2, zorder=4)

    fig.text(0.04, 0.955, "Ten Five Year Stretches. Ten Wins.", fontsize=30, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.892, "S&P 500 total return with dividends reinvested, 1976 to 2025.", fontsize=16,
             color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.848, f"\\$1 became about \\${round(growth)}, or {r1(ann)}% a year for 50 years.",
             fontsize=16, color=INK, fontweight="bold", ha="left", va="top")
    fig.text(0.04, 0.03,
             "Data: NYU Stern, Aswath Damodaran, annual S&P 500 returns with dividends (1976 to 1987); Yahoo Finance "
             "S&P 500 Total Return index (^SP500TR)\nyear end closes (1988 to 2025) and Dec. 18, 2026 close. "
             "Past returns do not predict future returns.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, per, ann, growth, ytd


if __name__ == "__main__":
    fig, per, ann, growth, ytd = build()
    out = os.path.join(OUTDIR, f"sp500-5yr-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("stretches", [float(r1(v)) for v in per], "annualized %.3f" % ann, "x%.2f" % growth, "ytd %.3f" % ytd)
