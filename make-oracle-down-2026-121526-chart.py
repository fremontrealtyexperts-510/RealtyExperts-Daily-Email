#!/usr/bin/env python3
"""
make-oracle-down-2026-121526-chart.py  YAHOO_ORCL_JSON  [outdir]

12/15/26 daily (Stocks section). Recreates a newsletter graphic ("Oracle Is Down 49% in 2026",
FMP daily closes Dec. 31, 2025 to Dec. 14, 2026, Briefs Finance) as a design brief, from Yahoo
Finance daily closes instead.

YAHOO_ORCL_JSON is the Yahoo chart API response pulled 12/15/26:
  https://query1.finance.yahoo.com/v8/finance/chart/ORCL?period1=1767052800&period2=1797379200&interval=1d
Checked: all 241 closes Dec. 30, 2025 to Dec. 14, 2026 equal Nasdaq's historical API to the cent.
Dec. 31, 2025 close $194.91; 2026 high close $248.15 on June 1; 2026 low close $94.80 on Dec. 7;
Dec. 14 close $98.60 = down 49.41% (the graphic's 49% holds).

Emits BOTH:
  oracle-down-2026-121526.png      plain HB monogram    -> RE email + Agent Hub
  oracle-down-2026-121526-hb.png   monogram + wordmark  -> Harv's sites
"""
import json
import os
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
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
GOLD = "#e8892b"
CORAL = "#e0623f"
NY = ZoneInfo("America/New_York")


def money(x):
    return "$" + format(x, ",.2f")


def build():
    r = json.load(open(SRC))["chart"]["result"][0]
    assert r["meta"]["symbol"] == "ORCL"
    rows = [(datetime.fromtimestamp(t, NY).date(), round(c, 2))
            for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c is not None]
    win = [(d, p) for d, p in rows if date(2025, 12, 31) <= d <= date(2026, 12, 14)]
    start, last = win[0], win[-1]
    assert start == (date(2025, 12, 31), 194.91), start
    assert last == (date(2026, 12, 14), 98.60), last
    hi = max(win, key=lambda x: x[1])
    lo = min(win, key=lambda x: x[1])
    assert hi == (date(2026, 6, 1), 248.15), hi
    assert lo == (date(2026, 12, 7), 94.80), lo
    ytd = (last[1] / start[1] - 1) * 100
    off_hi = (last[1] / hi[1] - 1) * 100
    assert -49.5 < ytd < -49.3 and round(-ytd) == 49, ytd
    assert round(-off_hi) == 60, off_hi

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.13, 0.80, 0.64])
    ax.set_facecolor(CREAM)
    xs = [d for d, _ in win]
    ys = [p for _, p in win]
    ax.fill_between(xs, ys, 70, color="#f6dfc0", alpha=0.6, lw=0, zorder=2)
    ax.plot(xs, ys, color=GOLD, lw=2.4, zorder=3)

    # start of the year
    ax.axhline(start[1], color=MUTED, lw=1.2, ls=(0, (4, 4)), zorder=2, xmax=0.93)
    ax.plot([start[0]], [start[1]], marker="o", ms=11, color=GOLD, zorder=4)
    ax.text(start[0] + timedelta(days=4), start[1] + 15, "Dec 31, 2025\n" + money(start[1]),
            ha="left", va="bottom", fontsize=14, color=INK, fontweight="bold", linespacing=1.15)
    # 2026 high
    ax.plot([hi[0]], [hi[1]], marker="o", ms=10, color=GOLD, zorder=4)
    ax.text(hi[0] + timedelta(days=7), hi[1] + 1, "2026 high, Jun 1: " + money(hi[1]),
            ha="left", va="bottom", fontsize=14.5, color=INK, fontweight="bold")
    # 2026 low
    ax.plot([lo[0]], [lo[1]], marker="o", ms=8, color=GOLD, zorder=4)
    ax.text(lo[0] - timedelta(days=5), lo[1] - 4, "Dec 7 low: " + money(lo[1]),
            ha="right", va="top", fontsize=12.5, color=INK)
    # latest
    ax.plot([last[0]], [last[1]], marker="o", ms=14, color="white", mec=CORAL, mew=3.5, zorder=5)
    ax.text(last[0] + timedelta(days=8), last[1] - 2, "Dec 14\n" + money(last[1]), ha="left", va="top",
            fontsize=16, color=CORAL, fontweight="bold", linespacing=1.15)
    # the drop for the year, as a bracket at the right edge
    bx = last[0] + timedelta(days=40)
    ax.annotate("", xy=(bx, last[1]), xytext=(bx, start[1]),
                arrowprops=dict(arrowstyle="-|>", color=CORAL, lw=2.2, mutation_scale=22), zorder=4)
    ax.text(bx + timedelta(days=5), (start[1] + last[1]) / 2, "down\n%d%%\nin 2026" % round(-ytd),
            ha="left", va="center", fontsize=19, color=CORAL, fontweight="bold", linespacing=1.05)

    ax.set_xlim(date(2025, 12, 20), date(2027, 2, 20))
    ax.set_ylim(70, 262)
    ax.set_yticks([100, 150, 200, 250])
    ax.set_yticklabels(["$100", "$150", "$200", "$250"], fontsize=13, color=MUTED)
    ax.set_xticks([date(2026, m, 1) for m in range(1, 13)])
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    for t in ax.get_xticklabels():
        t.set_fontsize(13.5)
        t.set_color(INK)
    ax.tick_params(length=0, pad=10)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Oracle Is Down 49% in 2026", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "ORCL daily closing price, Dec. 31, 2025 to Dec. 14, 2026, the day it reported earnings"
             " after the bell", fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Source: Yahoo Finance daily closes, matched to Nasdaq's historical data to the cent.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"oracle-down-2026-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
