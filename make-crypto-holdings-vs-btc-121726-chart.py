#!/usr/bin/env python3
"""
make-crypto-holdings-vs-btc-121726-chart.py  BTC_DAILY_UTC_JSON  [outdir]

12/17/26 daily (Crypto section). Recreates the supplied graphic "Trump-Family
Crypto Holdings Sink 88%" (Briefs Finance) as a neutral market chart: the drop
next to bitcoin's own drop over the same stretch. Information only, per Harv
(12/17/26): no political framing, not the day's theme.

CHECKED at the source, CNBC, Dec. 16, 2026 ("Trump family's crypto holdings
lose nearly $4 billion in 2026"): three holdings (World Liberty Financial's WLFI
token, Trump Media, American Bitcoin) fell "this year through Dec. 8, an 88%
decline from about $4.5 billion to $540 million", per CNBC's analysis of
financial disclosures, corporate records and FactSet data, "compared with
bitcoin's 46% decline". Paper values; CNBC assumes no trades after the latest
disclosures and leaves out the meme coin.

Bitcoin is recomputed here from BTC_DAILY_UTC_JSON (Yahoo Finance BTC-USD daily
bars, UTC days): Dec. 31, 2025 close $87,508.83 to Dec. 8, 2026 close, which
must round to CNBC's 46%.

Emits BOTH:
  crypto-holdings-vs-btc-121726.png      plain HB monogram    -> RE email + Agent Hub
  crypto-holdings-vs-btc-121726-hb.png   monogram + wordmark  -> Harv's sites
"""
import datetime
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

BTCJ = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "121726"
UTC = ZoneInfo("UTC")

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
SLATE = "#4f6d8a"
CORAL = "#e2574c"
AMBER = "#f59e0b"
MINUS = "−"

START = Decimal("4.5")      # $ billions, start of 2026 (CNBC)
END = Decimal("0.54")       # $ billions, Dec. 8, 2026 (CNBC)


def btc_drop():
    r = json.load(open(BTCJ))
    rows = {datetime.datetime.fromtimestamp(t, UTC).date(): c
            for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c}
    a, b = rows[datetime.date(2025, 12, 31)], rows[datetime.date(2026, 12, 8)]
    assert 87500 < a < 87520 and 47000 < b < 47600, (a, b)
    d = (Decimal(str(b)) / Decimal(str(a)) - 1) * 100
    assert d.quantize(Decimal("1"), rounding=ROUND_HALF_UP) == -46, d
    return float(d), a, b


def build():
    drop = (1 - END / START) * 100
    assert drop == Decimal("88")
    bd, a, b = btc_drop()

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)

    # left: the two values
    ax = fig.add_axes([0.05, 0.15, 0.46, 0.54])
    ax.set_facecolor(CREAM)
    w = 0.52
    ax.bar(0, float(START), width=w, color=SLATE, zorder=3)
    ax.bar(1, float(END), width=w, color=CORAL, zorder=3)
    ax.text(0, float(START) + 0.08, "$4.5B", ha="center", va="bottom", fontsize=32, fontweight="bold", color=INK)
    ax.text(1, float(END) + 0.08, "$540M", ha="center", va="bottom", fontsize=32, fontweight="bold", color=INK)
    ax.add_patch(FancyArrowPatch((0.33, 3.0), (0.86, 1.25), arrowstyle="-|>", mutation_scale=22,
                                 color=CORAL, lw=2.2, ls=(0, (4, 3)), connectionstyle="arc3,rad=-0.25", zorder=4))
    ax.text(0.62, 2.55, f"{MINUS}88%", ha="center", va="center", fontsize=26, fontweight="bold", color="white",
            zorder=5, bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.8", facecolor=CORAL, edgecolor="none"))
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Start of 2026", "Dec. 8, 2026"], fontsize=15, fontweight="bold", color=INK)
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(0, 5.3)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=10)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=INK, lw=1.2, zorder=2)

    # right: same stretch, percent drop
    bx = fig.add_axes([0.60, 0.20, 0.35, 0.38])
    bx.set_facecolor(CREAM)
    vals = [abs(bd), float(drop)]
    names = ["Bitcoin", "The three\nholdings"]
    cols = [AMBER, CORAL]
    bx.barh([1, 0], vals, height=0.56, color=cols, zorder=3)
    for y, v in zip([1, 0], vals):
        bx.text(v + 2, y, f"{MINUS}{v:.0f}%", ha="left", va="center", fontsize=24, fontweight="bold", color=INK)
    bx.set_yticks([1, 0])
    bx.set_yticklabels(names, fontsize=15, fontweight="bold", color=INK)
    bx.set_xlim(0, 112)
    bx.set_xticks([])
    bx.tick_params(length=0, pad=10)
    for sp in bx.spines.values():
        sp.set_visible(False)
    bx.axvline(0, color=INK, lw=1.2, zorder=2)
    fig.text(0.60, 0.655, "Same stretch, start of 2026 to Dec. 8", fontsize=15, fontweight="bold", color=MUTED,
             ha="left", va="center")

    fig.text(0.04, 0.955, f"Bitcoin Fell 46%. These Crypto Holdings Fell 88%.", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "CNBC's estimate of three crypto-linked holdings of the Trump family:\n"
             "WLFI tokens and stakes in Trump Media and American Bitcoin.", fontsize=15, color=MUTED,
             ha="left", va="top", linespacing=1.35)
    fig.text(0.04, 0.80, "Paper values, not realized losses.", fontsize=14, color=INK, ha="left", va="top",
             style="italic")
    fig.text(0.04, 0.03,
             "Source: CNBC analysis of financial disclosures, corporate records and FactSet data, Dec. 16, 2026 (assumes no "
             "trades after the latest disclosures;\nleaves out the meme coin). Bitcoin: Yahoo Finance daily closes, "
             f"Dec. 31, 2025 (\\${a:,.0f}) to Dec. 8, 2026 (\\${b:,.0f}).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, bd


if __name__ == "__main__":
    fig, bd = build()
    out = os.path.join(OUTDIR, f"crypto-holdings-vs-btc-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("bitcoin %.2f%%" % bd)
