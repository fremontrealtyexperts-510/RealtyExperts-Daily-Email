#!/usr/bin/env python3
"""
make-nvidia-half-49-sessions-121626-chart.py  YAHOO_NVDA_JSON  [outdir]

12/16/26 daily (Stocks section, the day's theme). Built from data, no supplied graphic:
GuruFocus "First Look" (CNBC) said Nvidia lost about $3 trillion of market value over 49
sessions and closed below $120 for the first time since May 2025; Market Briefs said NVDA
fell 3.56% Tuesday to its lowest since May 2025.

YAHOO_NVDA_JSON is the Yahoo chart API response pulled 12/16/26:
  https://query1.finance.yahoo.com/v8/finance/chart/NVDA?period1=1767052800&period2=1797465600&interval=1d
Checked: all 242 closes Dec. 30, 2025 to Dec. 15, 2026 equal Nasdaq's historical API to the cent.
Record close $239.24 on Oct. 6, 2026; Dec. 15 close $119.22 = down 50.17% in 49 sessions;
last close below $120 before that was May 9, 2025 ($116.65); Dec. 31, 2025 close $186.50.

Emits BOTH:
  nvidia-half-49-sessions-121626.png      plain HB monogram    -> RE email + Agent Hub
  nvidia-half-49-sessions-121626-hb.png   monogram + wordmark  -> Harv's sites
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
STAMP = "121626"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GREEN = "#2f9e6a"
CORAL = "#e0623f"
NY = ZoneInfo("America/New_York")


def money(x):
    return "$" + format(x, ",.2f")


def build():
    r = json.load(open(SRC))["chart"]["result"][0]
    assert r["meta"]["symbol"] == "NVDA"
    rows = [(datetime.fromtimestamp(t, NY).date(), round(c, 2))
            for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c is not None]
    win = [(d, p) for d, p in rows if date(2025, 12, 31) <= d <= date(2026, 12, 15)]
    start, last = win[0], win[-1]
    assert start == (date(2025, 12, 31), 186.50), start
    assert last == (date(2026, 12, 15), 119.22), last
    hi = max(win, key=lambda x: x[1])
    assert hi == (date(2026, 10, 6), 239.24), hi
    i_hi = win.index(hi)
    sessions = len(win) - 1 - i_hi
    assert sessions == 49, sessions
    drop = (last[1] / hi[1] - 1) * 100
    assert -50.2 < drop < -50.1, drop
    assert min(p for _, p in win) == last[1]  # the lowest close of 2026
    ytd = (last[1] / start[1] - 1) * 100
    assert round(-ytd) == 36, ytd

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.13, 0.80, 0.64])
    ax.set_facecolor(CREAM)
    pre = win[: i_hi + 1]
    post = win[i_hi:]
    ax.fill_between([d for d, _ in pre], [p for _, p in pre], 90, color="#d7eee2", alpha=0.7, lw=0, zorder=2)
    ax.fill_between([d for d, _ in post], [p for _, p in post], 90, color="#f8d6ca", alpha=0.8, lw=0, zorder=2)
    ax.plot([d for d, _ in pre], [p for _, p in pre], color=GREEN, lw=2.4, zorder=3)
    ax.plot([d for d, _ in post], [p for _, p in post], color=CORAL, lw=2.8, zorder=3)

    ax.plot([start[0]], [start[1]], marker="o", ms=10, color=GREEN, zorder=4)
    ax.text(start[0] + timedelta(days=4), start[1] + 9, "Dec 31, 2025\n" + money(start[1]),
            ha="left", va="bottom", fontsize=13.5, color=INK, fontweight="bold", linespacing=1.15)
    ax.plot([hi[0]], [hi[1]], marker="o", ms=12, color=GREEN, zorder=4)
    ax.text(hi[0] - timedelta(days=6), hi[1] + 4, "Record close, Oct 6: " + money(hi[1]),
            ha="right", va="bottom", fontsize=14.5, color=INK, fontweight="bold")
    ax.plot([last[0]], [last[1]], marker="o", ms=14, color="white", mec=CORAL, mew=3.5, zorder=5)
    ax.text(last[0] - timedelta(days=4), last[1] - 7, "Dec 15: " + money(last[1]) + "\nlowest close since May 2025",
            ha="right", va="top", fontsize=13.5, color=CORAL, fontweight="bold", linespacing=1.2)
    bx = last[0] + timedelta(days=16)
    ax.annotate("", xy=(bx, last[1]), xytext=(bx, hi[1]),
                arrowprops=dict(arrowstyle="-|>", color=CORAL, lw=2.4, mutation_scale=24), zorder=4)
    ax.text(bx + timedelta(days=5), (hi[1] + last[1]) / 2, "down\n%d%%\nin %d\nsessions" % (round(-drop), sessions),
            ha="left", va="center", fontsize=19, color=CORAL, fontweight="bold", linespacing=1.05)

    ax.set_xlim(date(2025, 12, 20), date(2027, 2, 15))
    ax.set_ylim(90, 262)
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

    fig.text(0.04, 0.955, "Nvidia Gave Back Half in 49 Sessions", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "NVDA daily closing price, Dec. 31, 2025 to Dec. 15, 2026. Down %d%% for 2026."
             % round(-ytd), fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Source: Yahoo Finance daily closes, matched to Nasdaq's historical data to the cent.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"nvidia-half-49-sessions-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
