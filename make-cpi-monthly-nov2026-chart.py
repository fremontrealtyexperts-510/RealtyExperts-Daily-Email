#!/usr/bin/env python3.13
"""
make-cpi-monthly-nov2026-chart.py: "Prices Actually Fell in November" (Economy).

Recreates Harv's 12/11/26 Market Briefs graphic from the BLS file, never from the
picture. Every bar is computed from the seasonally adjusted index (CUSR0000SA0)
and asserted against the 11 values the graphic printed.

    python3.13 make-cpi-monthly-nov2026-chart.py BLS_JSON [OUTDIR]

BLS_JSON = POST api.bls.gov/publicAPI/v1/timeseries/data/ with
  {"seriesid":["CUSR0000SA0","CUUR0000SA0","CUSR0000SETB01","CUSR0000SAF11"],
   "startyear":"2025","endyear":"2026"}   (bls.gov pages 403 curl; the API is fine)

Emits cpi-monthly-121126.png + -hb.png via chart_brand.save_pair.
"""
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

BLS = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "121126"

CREAM, INK, MUTED, GRID = "#fdf6e8", "#1f2933", "#8a8172", "#e6dcc8"
RED, GREEN = "#d64545", "#0f8a5f"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
GRAPHIC = [0.2, 0.3, 0.9, 0.6, 0.5, -0.4, 0.1, 0.4, 0.6, 0.4, -0.1]   # what the supplied picture printed
MINUS = "−"


def series(d, sid):
    for s in d["Results"]["series"]:
        if s["seriesID"] == sid:
            return {(int(r["year"]), int(r["period"][1:])): Decimal(r["value"])
                    for r in s["data"] if r["period"].startswith("M") and r["period"] != "M13" and r["value"] != "-"}
    raise KeyError(sid)


def pct(a, b, q="0.1"):
    return ((a / b - 1) * 100).quantize(Decimal(q), rounding=ROUND_HALF_UP)


def fmt(v):
    return (f"+{v}%" if v > 0 else (f"{MINUS}{abs(v)}%" if v < 0 else "0.0%"))


def build():
    d = json.load(open(BLS))
    sa = series(d, "CUSR0000SA0")
    nsa = series(d, "CUUR0000SA0")
    gas = series(d, "CUSR0000SETB01")
    food_home = series(d, "CUSR0000SAF11")

    vals = []
    for m in range(1, 12):
        prev = (2026, m - 1) if m > 1 else (2025, 12)
        vals.append(pct(sa[(2026, m)], sa[prev]))
    assert [float(v) for v in vals] == GRAPHIC, [str(v) for v in vals]
    yoy = pct(nsa[(2026, 11)], nsa[(2025, 11)])
    gas_m = pct(gas[(2026, 11)], gas[(2026, 10)])
    food_m = pct(food_home[(2026, 11)], food_home[(2026, 10)])
    food_since = max(m for m in range(1, 11) if pct(food_home[(2026, m)], food_home[(2026, m - 1) if m > 1 else (2025, 12)]) >= food_m)
    assert (str(yoy), str(gas_m), str(food_m), food_since) == ("3.7", "-8.6", "0.6", 4), (yoy, gas_m, food_m, food_since)

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.07, 0.15, 0.66, 0.62])
    ax.set_facecolor(CREAM)
    xs = range(len(vals))
    ys = [float(v) for v in vals]
    cols = [RED if y > 0 else GREEN for y in ys]
    ax.bar(xs, ys, width=0.64, color=cols, zorder=3)
    for x, y, v in zip(xs, ys, vals):
        last = x == len(vals) - 1
        ax.text(x, y + (0.035 if y > 0 else -0.035), fmt(v), ha="center", va=("bottom" if y > 0 else "top"),
                fontsize=(17 if last else 13.5), fontweight="bold", color=(RED if y > 0 else GREEN))
        ax.text(x, (-0.035 if y > 0 else 0.035), MONTHS[x], ha="center", va=("top" if y > 0 else "bottom"),
                fontsize=12.5, color=INK, fontweight=("bold" if last else "normal"))
    ax.axhline(0, color="#5b5446", lw=1.6, zorder=4)
    for yv in (-0.5, 0.5, 1.0):
        ax.axhline(yv, color=GRID, lw=1, ls="--", zorder=0)
        lab = f"{MINUS}0.5%" if yv < 0 else f"+{yv:.1f}%"
        ax.text(-0.75, yv, lab, ha="right", va="center", fontsize=11.5, color=MUTED)
    ax.text(-0.75, 0, "0", ha="right", va="center", fontsize=11.5, color=MUTED)
    ax.set_ylim(-0.62, 1.08)
    ax.set_xlim(-0.6, len(vals) - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.text(0.07, 0.80, "Monthly change in consumer prices (CPI), seasonally adjusted, 2026",
             fontsize=13.5, color=INK, fontweight="bold", ha="left", va="bottom")

    # right panel: what moved in November
    px = 0.775
    fig.text(px, 0.74, "Inside November", fontsize=15, fontweight="bold", color=INK, ha="left", va="top")
    rows = [("Gasoline", fmt(gas_m), GREEN, "month over month"),
            ("Groceries", fmt(food_m), RED, "biggest rise since April"),
            ("All prices", f"+{yoy}%", RED, "from November 2025")]
    y = 0.665
    for name, v, c, sub in rows:
        fig.text(px, y, name, fontsize=13.5, color=INK, ha="left", va="top")
        fig.text(px, y - 0.04, v, fontsize=27, fontweight="bold", color=c, ha="left", va="top")
        fig.text(px, y - 0.105, sub, fontsize=11.5, color=MUTED, ha="left", va="top")
        y -= 0.175

    fig.text(0.05, 0.955, "Prices Actually Fell in November", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "The first monthly drop since June, thanks mostly to cheaper gas. "
             "Prices are still up 3.7% from a year ago.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.025, "Bars: all items CPI for urban consumers, seasonally adjusted, percent change from the "
             "prior month. Year over year: not seasonally adjusted.\n"
             "Source: U.S. Bureau of Labor Statistics, Consumer Price Index (released December 10, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    print("bars", [str(v) for v in vals], "yoy", yoy, "gas", gas_m, "food at home", food_m)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"cpi-monthly-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
