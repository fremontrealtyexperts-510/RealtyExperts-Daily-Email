#!/usr/bin/env python3.13
"""
make-fed-odds-jan-apr-2027-chart.py: "80% Odds of Another Fed Hike in January" (Real Estate).

Harv's 12/12/26 screenshots were CME FedWatch (Jan 27 and Apr 28, 2027 meetings). We do not scrape
FedWatch: the odds are computed here from Friday's 30-day fed funds futures settlements with the same
method (memory: session-2026-11-07 "Fed odds from fed funds futures"), then checked against the
screenshot to within a point.

    python3.13 make-fed-odds-jan-apr-2027-chart.py YAHOO_DIR EFFR_JSON [OUTDIR]

YAHOO_DIR = folder with yahoo-ZQ{F,G,H,J,K}27.CBT.json (query1.finance.yahoo.com/v8/finance/chart/<sym>?range=1mo&interval=1d)
EFFR_JSON = markets.newyorkfed.org/api/rates/unsecured/effr/last/8.json

Method: no meeting in February or May, so the Feb contract = the rate after Jan 27 and the May contract
= the rate after Apr 28. March (meeting Mar 17, new rate from Mar 18): post = (Mar avg x 31 - Feb rate x 17) / 14.
Each meeting's hike odds = implied change / 0.25; the path tree multiplies them (moves of 0 or +25 bp).

Emits fed-odds-121226.png + -hb.png via chart_brand.save_pair.
"""
import datetime as dt
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

YDIR, EFFR_JSON = sys.argv[1], sys.argv[2]
OUTDIR = sys.argv[3] if len(sys.argv) > 3 else "."
STAMP = "121226"
DAY = dt.date(2026, 12, 11)

CREAM, INK, MUTED, GRID = "#fdf6e8", "#1f2933", "#8a8172", "#e6dcc8"
HOLD, HIKE, HIKE_HI = "#a9a293", "#f0a36b", "#d9582b"
SCREENSHOT = {"jan": (19.6, 80.4), "apr": (4.8, 30.5, 48.2, 16.5)}   # what the supplied FedWatch pictures printed


def settle(sym):
    res = json.load(open(os.path.join(YDIR, f"yahoo-{sym}.json")))["chart"]["result"][0]
    ny = ZoneInfo("America/New_York")
    for t, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]):
        if dt.datetime.fromtimestamp(t, ny).date() == DAY and c is not None:
            return Decimal(str(round(c, 4)))
    raise SystemExit(f"no {DAY} settlement for {sym}")


def pct1(x):
    return (x * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def build():
    effr = json.load(open(EFFR_JSON))["refRates"]
    cur = next(r for r in effr if r["effectiveDate"] >= "2026-12-10")
    start = Decimal(str(cur["percentRate"]))
    assert (start, cur["targetRateFrom"], cur["targetRateTo"]) == (Decimal("4.14"), 4.0, 4.25), cur

    rate = {m: 100 - settle(f"ZQ{m}27.CBT") for m in "FGHJK"}
    post_jan = rate["G"]
    post_mar = (rate["H"] * 31 - post_jan * 17) / 14
    post_apr = rate["K"]
    p = {"jan": (post_jan - start) / Decimal("0.25"),
         "mar": (post_mar - post_jan) / Decimal("0.25"),
         "apr": (post_apr - post_mar) / Decimal("0.25")}
    for k, v in p.items():
        assert 0 <= v <= 1, (k, v)

    jan = (1 - p["jan"], p["jan"])
    # path tree for the number of hikes by the end of the April meeting
    dist = [Decimal(1)]
    for k in ("jan", "mar", "apr"):
        nd = [Decimal(0)] * (len(dist) + 1)
        for n, pr in enumerate(dist):
            nd[n] += pr * (1 - p[k])
            nd[n + 1] += pr * p[k]
        dist = nd
    assert abs(sum(dist) - 1) < Decimal("1e-12")
    jan_p = [pct1(x) for x in jan]
    apr_p = [pct1(x) for x in dist]
    expected = sum(n * x for n, x in enumerate(dist))

    # the claims, at printed precision, and the screenshot within a point
    assert [str(x) for x in jan_p] == ["20.0", "80.0"], jan_p
    assert [str(x) for x in apr_p] == ["4.6", "29.6", "49.0", "16.8"], apr_p
    for ours, theirs in zip(jan_p + apr_p, SCREENSHOT["jan"] + SCREENSHOT["apr"]):
        assert abs(float(ours) - theirs) <= 1.0, (ours, theirs)
    assert expected.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) == Decimal("1.8"), expected

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    a1 = fig.add_axes([0.06, 0.20, 0.30, 0.54])
    a2 = fig.add_axes([0.43, 0.20, 0.54, 0.54])

    def panel(ax, labels, subs, vals, title):
        ax.set_facecolor(CREAM)
        top = max(range(len(vals)), key=lambda i: vals[i])
        cols = [HOLD if i == 0 else (HIKE_HI if i == top else HIKE) for i in range(len(vals))]
        ax.bar(range(len(vals)), [float(v) for v in vals], width=0.62, color=cols, zorder=3)
        for i, v in enumerate(vals):
            ax.text(i, float(v) + 2.0, f"{v}%", ha="center", va="bottom", fontsize=(22 if i == top else 17),
                    fontweight="bold", color=(HIKE_HI if i == top else INK))
            ax.text(i, -4.5, labels[i], ha="center", va="top", fontsize=13, color=INK, fontweight="bold")
            ax.text(i, -11.5, subs[i], ha="center", va="top", fontsize=11.5, color=MUTED)
        ax.axhline(0, color="#5b5446", lw=1.4, zorder=4)
        ax.set_ylim(0, 100)
        ax.set_xlim(-0.6, len(vals) - 0.4)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.text(-0.55, 104, title, fontsize=15, fontweight="bold", color=INK, ha="left", va="bottom")

    panel(a1, ["4.00 to 4.25%", "4.25 to 4.50%"], ["hold", "one hike"], jan_p, "Jan. 27 meeting")
    panel(a2, ["4.00 to 4.25%", "4.25 to 4.50%", "4.50 to 4.75%", "4.75 to 5.00%"],
          ["no change", "one hike", "two hikes", "three hikes"], apr_p, "Where rates stand after the Apr. 28 meeting")

    fig.text(0.05, 0.955, "80% Odds of Another Fed Hike in January", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "The Fed raised its target to 4.00 to 4.25% on Dec. 9. Futures traders are betting on nearly "
             "two more hikes by the end of April.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.022, "Odds implied by 30 day fed funds futures settlements on Dec. 11, 2026 and the New York Fed's "
             "effective rate of 4.14%, by the CME FedWatch method; CME FedWatch\nshowed about 80% for January too. "
             "Sources: CME Group fed funds futures (via Yahoo Finance); Federal Reserve Bank of New York.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    print("start", start, "rates", {k: str(v) for k, v in rate.items()}, "post", post_jan, post_mar.quantize(Decimal('0.0001')), post_apr)
    print("p", {k: str(pct1(v)) for k, v in p.items()}, "jan", jan_p, "apr", apr_p, "expected hikes", expected.quantize(Decimal('0.01')))
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"fed-odds-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
