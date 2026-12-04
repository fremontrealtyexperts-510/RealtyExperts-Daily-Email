#!/usr/bin/env python3
"""
make-btc-2026-ytd-dec-chart.py  COINMETRICS_JSON  [outdir]

12/04/26 daily (Crypto section). Recreates a newsletter graphic ("Bitcoin's Rough 2026",
Financial Modeling Prep, $88,738 on Jan 1 to $53,097 on Dec 3, -40%, 2026 high $96,955) as a
design brief, from Coin Metrics Community data instead.

COINMETRICS_JSON is the Coin Metrics community API response for BTC PriceUSD, daily, from
2024-01-01 through 2026-12-03, pulled 12/04/26:
  https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD
    &frequency=1d&start_time=2024-01-01&end_time=2026-12-04&page_size=2000
Checked: Jan 1 $88,684; 2026 high $97,044 on Jan 14; Dec 3 $52,985 = down 40.25% for the year
and the lowest daily close since Feb 25, 2024. The vendor figures differ by under 0.3%.

Emits BOTH:
  btc-2026-ytd-120426.png      plain HB monogram    -> RE email + Agent Hub
  btc-2026-ytd-120426-hb.png   monogram + wordmark  -> Harv's sites
"""
import json
import os
import sys
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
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
GOLD = "#e8892b"
CORAL = "#e0623f"


def build():
    rows = [(date.fromisoformat(r["time"][:10]), float(r["PriceUSD"])) for r in json.load(open(SRC))["data"]]
    yr = [(d, p) for d, p in rows if d.year == 2026]
    first, last = yr[0], yr[-1]
    assert first[0] == date(2026, 1, 1) and last[0] == date(2026, 12, 3), (first, last)
    hi = max(yr, key=lambda r: r[1])
    chg = (last[1] / first[1] - 1) * 100
    assert round(first[1]) == 88684 and round(last[1]) == 52985 and round(hi[1]) == 97044, (first, last, hi)
    assert hi[0] == date(2026, 1, 14)
    assert -40.5 < chg < -40.0, chg
    earlier_below = [r for r in rows if r[0] < last[0] and r[1] < last[1]]
    assert earlier_below[-1][0] == date(2024, 2, 25), earlier_below[-1]

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.085, 0.13, 0.85, 0.64])
    ax.set_facecolor(CREAM)
    xs = [d for d, _ in yr]
    ys = [p / 1000 for _, p in yr]
    ax.fill_between(xs, ys, 45, color="#f6dfc0", alpha=0.6, lw=0, zorder=2)
    ax.plot(xs, ys, color=GOLD, lw=2.8, zorder=3)
    ax.plot([first[0]], [first[1] / 1000], marker="o", ms=10, color=GOLD, zorder=4)
    ax.text(first[0], first[1] / 1000 - 3.2, "Jan 1\n$%s" % format(round(first[1]), ","), ha="left",
            va="top", fontsize=13, color=INK, fontweight="bold", linespacing=1.2)
    ax.plot([hi[0]], [hi[1] / 1000], marker="o", ms=10, color=GOLD, zorder=4)
    ax.text(hi[0] + (xs[1] - xs[0]) * 6, hi[1] / 1000 + 0.4, "2026 high, Jan 14: $%s" % format(round(hi[1]), ","),
            ha="left", va="center", fontsize=14, color=INK, fontweight="bold")
    ax.plot([last[0]], [last[1] / 1000], marker="o", ms=14, color="white", mec=CORAL, mew=3.5, zorder=5)
    ax.text(last[0] - (xs[1] - xs[0]) * 4, last[1] / 1000 - 1.6, "Dec 3: $%s" % format(round(last[1]), ","),
            ha="right", va="top", fontsize=18, color=CORAL, fontweight="bold")

    ax.set_xlim(date(2025, 12, 24), date(2026, 12, 20))
    ax.set_ylim(45, 102)
    ax.set_yticks([50, 60, 70, 80, 90, 100])
    ax.set_yticklabels(["$50K", "$60K", "$70K", "$80K", "$90K", "$100K"], fontsize=13, color=MUTED)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    for t in ax.get_xticklabels():
        t.set_fontsize(14)
        t.set_color(INK)
    ax.tick_params(length=0, pad=10)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Bitcoin's Rough 2026", fontsize=28, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "Price per bitcoin, daily. Dec 3 was its lowest close since February 2024.",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.955, 0.955, "Down %d%%" % round(-chg), fontsize=34, fontweight="bold", color=CORAL, ha="right",
             va="top")
    fig.text(0.955, 0.87, "this year", fontsize=15, color=MUTED, ha="right", va="top")
    fig.text(0.04, 0.03, "Source: Coin Metrics Community Data, bitcoin reference rate in U.S. dollars, daily close (UTC).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"btc-2026-ytd-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
