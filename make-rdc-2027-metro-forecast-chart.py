#!/usr/bin/env python3
"""
make-rdc-2027-metro-forecast-chart.py  RDC_TOP_MARKETS_HTML  [outdir]

12/10/26 daily (Real Estate). Harv supplied a screenshot of realtor.com's 2027 national
forecast table (Weekly Housing Outlook email, Dec 10). KEEP IT LOCAL: this chart puts the
national 2027 forecast next to realtor.com's own metro forecasts for our area.

RDC_TOP_MARKETS_HTML = curl of https://www.realtor.com/research/top-housing-markets-2027/
(Dec 9, 2026; the 100-metro table is live HTML). Metro values are parsed from it.
National values (+1.2% price, -2.9% sales) are from the 2027 National Housing Forecast
(https://www.realtor.com/research/2027-national-housing-forecast/, Dec 2, 2026), whose
table is an image; they match Harv's screenshot and the page's commented HTML table.

Emits BOTH (chart_brand.save_pair): rdc-2027-metros-121026.png and -hb.png
"""
import html
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "121026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
PRICE = "#c8553d"
SALES = "#5b7f95"
MINUS = "−"

NATIONAL = ("United States", 1.2, -2.9)
METROS = [("San Francisco-Oakland-Fremont", "S.F., Oakland, Fremont metro"),
          ("Sacramento-Roseville-Folsom", "Sacramento metro"),
          ("San Jose-Sunnyvale-Santa Clara", "San Jose metro")]


def pct(s):
    return float(s.replace("−", "-").replace("%", "").replace("+", ""))


def parse():
    t = open(SRC, errors="ignore").read()
    t = re.sub(r"<[^>]+>", "|", t)
    t = re.sub(r"\s+", " ", html.unescape(t))
    t = re.sub(r"(\|\s*)+", "|", t)
    out = {}
    for key, _ in METROS:
        m = re.search(r"\|(\d+)\|" + re.escape(key) + r"[^|]*\|([^|]+)\|([^|]+)\|", t)
        assert m, key
        out[key] = (int(m.group(1)), pct(m.group(2)), pct(m.group(3)))
    return out


def lab(v):
    return f"+{v:.1f}%" if v > 0 else (f"{MINUS}{abs(v):.1f}%" if v < 0 else "0.0%")


def build():
    m = parse()
    assert m["San Francisco-Oakland-Fremont"] == (13, -4.0, 8.6), m
    assert m["San Jose-Sunnyvale-Santa Clara"] == (89, -3.1, -1.2), m
    assert m["Sacramento-Roseville-Folsom"] == (49, -1.0, 2.3), m
    rows = [(NATIONAL[0], NATIONAL[1], NATIONAL[2], None)]
    for key, name in METROS:
        rk, sales, price = m[key]
        rows.append((name, price, sales, rk))

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.36, 0.15, 0.57, 0.63])
    ax.set_facecolor(CREAM)
    n = len(rows)
    h = 0.34
    for i, (name, price, sales, rk) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y + h / 2, price, height=h, color=PRICE, zorder=3)
        ax.barh(y - h / 2, sales, height=h, color=SALES, zorder=3)
        for v, yy, c in ((price, y + h / 2, PRICE), (sales, y - h / 2, SALES)):
            ax.text(v + (0.25 if v >= 0 else -0.25), yy, lab(v), ha="left" if v >= 0 else "right",
                    va="center", fontsize=15, fontweight="bold", color=c)
        sub = "" if rk is None else f"\nrealtor.com rank {rk} of 100"
        ax.text(-0.03, y, name + sub, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=16, color=INK, fontweight=("bold" if rk is None or rk == 13 else "normal"),
                linespacing=1.3)
    for xv in (-4, -2, 2, 4, 6, 8):
        ax.axvline(xv, color=GRID, lw=1, zorder=1)
        ax.text(xv, -0.75, (f"+{xv}%" if xv > 0 else f"{MINUS}{abs(xv)}%"), ha="center", va="top",
                fontsize=11.5, color=MUTED)
    ax.axvline(0, color="#8a7f6a", lw=1.8, zorder=4)
    ax.set_xlim(-6.2, 10.5)
    ax.set_ylim(-0.7, n - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.05, 0.955, "2027 Forecast: Our Metro Leads on Price, Not Sales", fontsize=27,
             fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "Realtor.com's forecast change for 2027, home prices and home sales",
             fontsize=15, color=MUTED, ha="left", va="top")
    fig.patches.extend([
        plt.Rectangle((0.05, 0.825), 0.016, 0.026, transform=fig.transFigure, color=PRICE, figure=fig),
        plt.Rectangle((0.18, 0.825), 0.016, 0.026, transform=fig.transFigure, color=SALES, figure=fig),
    ])
    fig.text(0.071, 0.838, "Home prices", fontsize=13, color=INK, va="center")
    fig.text(0.201, 0.838, "Home sales", fontsize=13, color=INK, va="center")
    fig.text(0.05, 0.03, "Metros ranked by forecast sales change plus price change, 100 largest metros. "
             "U.S. sales are existing homes (3.89 million forecast).\nSources: Realtor.com 2027 National "
             "Housing Forecast (Dec. 2, 2026) and Top Housing Markets for 2027 (Dec. 9, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"rdc-2027-metros-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
