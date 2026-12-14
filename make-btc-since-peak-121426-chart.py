#!/usr/bin/env python3
"""
make-btc-since-peak-121426-chart.py  COINMETRICS_JSON  [outdir]

12/14/26 daily (Crypto section). Recreates a newsletter graphic ("Bitcoin Has Lost 62% Since Its
Peak", Financial Modeling Prep weekly closes, peak $124.7K, $47.8K on Dec. 12) as a design brief,
from Coin Metrics Community data instead (daily closes, UTC).

COINMETRICS_JSON is the Coin Metrics community API response for BTC PriceUSD, daily, pulled 12/14/26:
  https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD
    &frequency=1d&start_time=2025-01-01&end_time=2026-12-15&page_size=2000
Checked: peak close $124,824 on Oct 6, 2025; Dec 13, 2026 close $47,662 = down 61.82% (the
graphic's 62% holds); the 2026 low close was $42,835 on Dec 5.

Emits BOTH:
  btc-since-peak-121426.png      plain HB monogram    -> RE email + Agent Hub
  btc-since-peak-121426-hb.png   monogram + wordmark  -> Harv's sites
"""
import json
import os
import sys
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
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


def money(x):
    return "$" + format(round(x), ",")


def build():
    rows = [(date.fromisoformat(r["time"][:10]), float(r["PriceUSD"])) for r in json.load(open(SRC))["data"]]
    win = [(d, p) for d, p in rows if date(2025, 10, 1) <= d <= date(2026, 12, 13)]
    assert win[0][0] == date(2025, 10, 1) and win[-1][0] == date(2026, 12, 13), (win[0], win[-1])
    assert len(win) == (date(2026, 12, 13) - date(2025, 10, 1)).days + 1, len(win)
    peak = max(rows, key=lambda r: r[1])
    last = win[-1]
    low = min((r for r in win if r[0].year == 2026), key=lambda r: r[1])
    drop = (last[1] / peak[1] - 1) * 100
    assert peak[0] == date(2025, 10, 6) and round(peak[1]) == 124824, peak
    assert round(last[1]) == 47662, last
    assert low[0] == date(2026, 12, 5) and round(low[1]) == 42835, low
    assert -62.0 < drop < -61.6 and round(-drop) == 62, drop

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.085, 0.13, 0.80, 0.64])
    ax.set_facecolor(CREAM)
    xs = [d for d, _ in win]
    ys = [p / 1000 for _, p in win]
    ax.fill_between(xs, ys, 35, color="#f6dfc0", alpha=0.6, lw=0, zorder=2)
    ax.plot(xs, ys, color=GOLD, lw=2.4, zorder=3)

    # peak
    ax.axhline(peak[1] / 1000, color=MUTED, lw=1.2, ls=(0, (4, 4)), zorder=2, xmax=0.97)
    ax.plot([peak[0]], [peak[1] / 1000], marker="o", ms=11, color=GOLD, zorder=4)
    ax.text(peak[0] + timedelta(days=12), peak[1] / 1000 + 0.6, "Peak, Oct 6, 2025: " + money(peak[1]),
            ha="left", va="bottom", fontsize=15, color=INK, fontweight="bold")
    # low
    ax.plot([low[0]], [low[1] / 1000], marker="o", ms=8, color=GOLD, zorder=4)
    ax.text(low[0] - timedelta(days=6), low[1] / 1000 - 1.2, "Dec 5 low: " + money(low[1]),
            ha="right", va="top", fontsize=12.5, color=INK)
    # latest
    ax.plot([last[0]], [last[1] / 1000], marker="o", ms=14, color="white", mec=CORAL, mew=3.5, zorder=5)
    ax.text(last[0] + timedelta(days=9), last[1] / 1000 + 1.0, "Dec 13\n" + money(last[1]), ha="left", va="bottom",
            fontsize=17, color=CORAL, fontweight="bold", linespacing=1.15)
    # the drop, as a bracket at the right edge
    bx = last[0] + timedelta(days=66)
    ax.annotate("", xy=(bx, last[1] / 1000), xytext=(bx, peak[1] / 1000),
                arrowprops=dict(arrowstyle="-|>", color=CORAL, lw=2.2, mutation_scale=22), zorder=4)
    ax.text(bx + timedelta(days=6), (peak[1] + last[1]) / 2000, "down\n%d%%" % round(-drop), ha="left",
            va="center", fontsize=20, color=CORAL, fontweight="bold", linespacing=1.05)

    ax.set_xlim(date(2025, 9, 20), date(2027, 3, 28))
    ax.set_ylim(35, 130)
    ax.set_yticks([40, 60, 80, 100, 120])
    ax.set_yticklabels(["$40K", "$60K", "$80K", "$100K", "$120K"], fontsize=13, color=MUTED)
    ax.set_xticks([date(2025, 10, 1), date(2026, 1, 1), date(2026, 4, 1), date(2026, 7, 1), date(2026, 10, 1),
                   date(2026, 12, 1)])
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    for t in ax.get_xticklabels():
        t.set_fontsize(13.5)
        t.set_color(INK)
    ax.tick_params(length=0, pad=10)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Bitcoin Has Lost 62% Since Its Peak", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Price per bitcoin, daily close, Oct. 1, 2025 to Dec. 13, 2026",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Source: Coin Metrics Community Data, bitcoin reference rate in U.S. dollars, daily close (UTC).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"btc-since-peak-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
