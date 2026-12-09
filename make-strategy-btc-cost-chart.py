#!/usr/bin/env python3
"""
make-strategy-btc-cost-chart.py  COINMETRICS_JSON  COINGECKO_JSON  [outdir]

12/09/26 daily (Crypto section). Recreates a Briefs Finance graphic, "Saylor's Bitcoin Bet
Is Underwater" (all-time high vs. Strategy's average cost vs. bitcoin today).

Inputs pulled 12/09/26:
  COINMETRICS_JSON  community-api.coinmetrics.io asset-metrics btc PriceUSD 1d from 2026-12-01
  COINGECKO_JSON    api.coingecko.com/api/v3/coins/bitcoin (market_data.ath)

VERIFICATION 12/09/26:
  * Strategy 8-K filed Dec 7, 2026 (as of Dec 6): 853,000 BTC, aggregate cost $64.32 billion,
    average $75,409 per bitcoin including fees (graphic "~$75K": right). sec.gov Archives
    refuse scripts, so this one number is typed from the filing:
    https://www.sec.gov/Archives/edgar/data/1050446/000119312526488929/mstr-20261207.htm
  * All-time high: CoinGecko $126,080 on Oct 6, 2025 (graphic $126.2K is another venue's print).
  * Bitcoin on Dec 8 (Coin Metrics daily): $47,362. The graphic used Dec 7 ($47.8K; Coin
    Metrics has $47,682). We show the latest close.
  * 853,000 x $47,362 = $40.4B, about $23.9B below cost (the newsletter said "over $24B").

Emits BOTH (chart_brand.save_pair): strategy-btc-120926.png and strategy-btc-120926-hb.png
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

CM, CG = sys.argv[1], sys.argv[2]
OUTDIR = sys.argv[3] if len(sys.argv) > 3 else "."
STAMP = "120926"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
TAN = "#d9a066"
GOLD = "#f0b44c"
CORAL = "#e0614f"

AVG_COST = 75409          # Strategy 8-K, Dec 7, 2026
HOLDINGS = 853000
AGG_COST = 64.32e9


def build():
    cm = {r["time"][:10]: float(r["PriceUSD"]) for r in json.load(open(CM))["data"]}
    today = cm["2026-12-08"]
    md = json.load(open(CG))["market_data"]
    ath, ath_date = md["ath"]["usd"], md["ath_date"]["usd"][:10]
    assert ath_date == "2025-10-06" and round(ath) == 126080, (ath, ath_date)
    assert round(today) == 47362, today
    assert abs(AGG_COST / HOLDINGS - AVG_COST) < 10  # aggregate is rounded to $0.01B
    gap = AGG_COST - HOLDINGS * today
    assert 23.8e9 < gap < 24.0e9, gap

    bars = [("All-time high", "Oct. 6, 2025", ath, TAN, f"${ath/1000:.1f}K"),
            ("Strategy's average cost", "per bitcoin", AVG_COST, GOLD, f"${AVG_COST/1000:.1f}K"),
            ("Bitcoin", "Dec. 8, 2026 close", today, CORAL, f"${today/1000:.1f}K")]

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.08, 0.2, 0.84, 0.58])
    ax.set_facecolor(CREAM)
    for i, (lab, sub, v, c, txt) in enumerate(bars):
        ax.bar(i, v, width=0.62, color=c, zorder=3)
        ax.text(i, v + 2500, txt, ha="center", va="bottom", fontsize=30, fontweight="bold", color=INK)
        ax.text(i, -5000, lab, ha="center", va="top", fontsize=18, fontweight="bold", color=INK)
        ax.text(i, -14000, sub, ha="center", va="top", fontsize=14, color=MUTED)
    ax.set_ylim(0, 145000)
    ax.set_xlim(-0.6, 2.6)
    ax.axhline(0, color="#8a7f6a", lw=1.5, zorder=4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_clip_on(False)

    fig.text(0.05, 0.955, "Saylor's Bitcoin Bet Is Underwater", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, f"Strategy owns 853,000 bitcoin. At Tuesday's daily close they were worth about "
             f"\\${HOLDINGS*today/1e9:.1f} billion, \\${gap/1e9:.1f} billion less than it paid.",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.03, "Average cost includes fees, as of December 6, 2026. Sources: Strategy Form 8-K "
             "(December 7, 2026), CoinGecko (all-time high), Coin Metrics (daily close).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"strategy-btc-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
