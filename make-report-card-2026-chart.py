#!/usr/bin/env python3
"""
make-report-card-2026-chart.py  <data.json> [outdir]

12/30/26 daily (Stocks section). Recreates a newsletter graphic ("2026 Stock Market Report Card") as a
design brief: a school report card with grades and teacher's comments, made local by adding Bay Area
home prices and mortgage rates.

<data.json> is written by make-report-card-2026-data.py from the downloaded price files, so no figure
is typed here. Fields:
  through        "Dec. 30"            last session in the stock figures
  moderna, sp500, bitcoin, fico       percent change since Dec. 31, 2025
  bayarea        San Francisco metro home prices, October against a year earlier (S&P Cotality Case-Shiller)
  inflation      the inflation rate S&P compared that with
  mortgage_now, mortgage_year_ago     30-year fixed, Mortgage News Daily

What the newsletter had right (checked against Yahoo Finance closes, base Dec. 31, 2025, through Dec. 28):
S&P 500 +8.38%, Nasdaq +7.95%, Dow +5.03%, Moderna +696%, Sandisk +196%, FIS and FICO down 62%.

The grades are jokes and the footnote says so. Emits BOTH the plain (RE email + Agent Hub) and -hb
(Harv's sites) variants.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Ellipse, FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

STAMP = "123026"
CREAM = "#fdf6e8"
PAPER = "#fffdf7"
INK = "#1f2933"
MUTED = "#8a8172"
RULE = "#d8cdb6"
RED_PEN = "#c0322b"
BLUE_PEN = "#1f4e8c"
FONT_DIR = os.path.expanduser("~/Library/Fonts")


def hand(name):
    path = os.path.join(FONT_DIR, name)
    if not os.path.exists(path):
        raise SystemExit(f"missing handwriting font: {path}")
    font_manager.fontManager.addfont(path)
    return font_manager.FontProperties(fname=path)


def pct(v, places=0):
    r = f"{abs(v):,.{places}f}%"
    return ("+" if v > 0 else "\u2212") + r


def rows(d):
    return [
        ("Moderna", "The top stock in the S&P 500" if d.get("moderna_top") else "Vaccine maker", pct(d["moderna"]),
         "A+", "Skipped three grades."),
        ("Bay Area home prices", "October, against a year earlier", pct(d["bayarea"], 1), "A\u2212",
         "Beat inflation. Showed their work."),
        ("S&P 500", "Since New Year's Eve", pct(d["sp500"], 1), "B", "Good year. Daydreams about AI."),
        ("Mortgage rates", "30-year fixed, against a year ago",
         f"{d['mortgage_year_ago']:.2f}% to {d['mortgage_now']:.2f}%", "D", "Will not stay seated."),
        ("Bitcoin", "Since New Year's Eve", pct(d["bitcoin"]), "D\u2212", "See me in summer school."),
        ("FICO", "The credit score company", pct(d["fico"]), "F", "Grades everyone else. Forgot to study."),
    ]


def build(d):
    # The jokes have to be true.
    assert d["moderna"] > 100 and d["bayarea"] > d["inflation"]                  # "Beat inflation"
    assert 0 < d["sp500"] < 20 and d["mortgage_now"] - d["mortgage_year_ago"] > 1
    assert d["bitcoin"] < -30 and d["fico"] < d["bitcoin"]                       # FICO did worse than bitcoin

    kalam, kalam_b = hand("Kalam-Regular.ttf"), hand("Kalam-Bold.ttf")
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1400); ax.set_ylim(790, 0)
    ax.axis("off")

    ax.text(56, 34, "2026 Report Card", fontsize=30, fontweight="bold", color=INK, ha="left", va="top")
    ax.text(56, 88, "Student: The Market.  Homeroom: Fremont, California.", fontsize=16.5, color=MUTED,
            ha="left", va="top")

    x0, x1, top, head, row_h = 56, 1344, 128, 44, 88
    r = rows(d)
    bottom = top + head + row_h * len(r)
    ax.add_patch(FancyBboxPatch((x0, top), x1 - x0, bottom - top, boxstyle="round,pad=0,rounding_size=10",
                                fc=PAPER, ec=RULE, lw=1.6, zorder=1))
    cx = dict(subject=84, year=450, grade=770, note=846)
    for key, label, ha in (("subject", "SUBJECT", "left"), ("year", "THIS YEAR", "left"), ("grade", "GRADE", "center"),
                           ("note", "TEACHER'S COMMENT", "left")):
        ax.text(cx[key], top + head / 2 + 2, label, fontsize=12.5, fontweight="bold", color=MUTED, ha=ha, va="center",
                zorder=3)
    for i, (subject, detail, year, grade, note) in enumerate(r):
        y = top + head + row_h * i
        ax.plot([x0, x1], [y, y], color=RULE, lw=1.2, zorder=2)
        mid = y + row_h / 2
        ax.text(cx["subject"], mid - 13, subject, fontsize=19, fontweight="bold", color=INK, ha="left", va="center",
                zorder=3)
        ax.text(cx["subject"], mid + 19, detail, fontsize=13, color=MUTED, ha="left", va="center", zorder=3)
        ax.text(cx["year"], mid + 1, year, fontsize=23 if len(year) < 9 else 20, fontweight="bold", color=INK, ha="left",
                va="center", zorder=3)
        ax.text(cx["grade"], mid + 3, grade, fontproperties=kalam_b, fontsize=39, color=RED_PEN, ha="center",
                va="center", rotation=4, zorder=5)
        ax.text(cx["note"], mid + 4, note, fontproperties=kalam, fontsize=20.5, color=BLUE_PEN, ha="left", va="center",
                zorder=4)
    # The red circle every student remembers.
    fy = top + head + row_h * (len(r) - 0.5)
    for w, h, a in ((82, 68, 8), (88, 64, -6)):
        ax.add_patch(Ellipse((cx["grade"] - 1, fy), w, h, angle=a, fill=False, ec=RED_PEN, lw=2.6, alpha=0.9, zorder=4))

    fig.canvas.draw()
    for t in ax.texts:
        bb = t.get_window_extent(renderer=fig.canvas.get_renderer())
        assert bb.x1 <= x1 - 14 or t.get_position()[1] < top, f"runs off the card: {t.get_text()} ({bb.x1:.0f})"

    fig.text(0.04, 0.026,
             f"Grades are for fun, not investment advice. Stocks and bitcoin: Dec. 31, 2025 to {d['through']}, 2026"
             " (Yahoo Finance, Coin Metrics, CoinGecko).\nHome prices: San Francisco metro, S&P Cotality Case-Shiller."
             " Mortgage rates: Mortgage News Daily.",
             fontsize=11, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    data = json.load(open(sys.argv[1]))
    outdir = sys.argv[2] if len(sys.argv) > 2 else "."
    fig = build(data)
    save_pair(fig, os.path.join(outdir, f"report-card-2026-{STAMP}.png"), facecolor=CREAM)
    plt.close(fig)
