#!/usr/bin/env python3
"""
make-california-cyber-losses-122226-chart.py  [outdir]

12/22/26 daily (Stocks section, beside the cybersecurity stocks story). Harv supplied a newsletter
graphic ("Cyber Defense Gets Pricier", Gartner spending totals). Gartner's Content Compliance Policy
requires its approval, and licensed access, for outside use of its forecasts, so this draws the same
story from public data instead: what cybercrime costs Californians, from the FBI.

Source: FBI Internet Crime Complaint Center (IC3) annual reports, "States by Complaint Loss" tables,
2020 to 2025 editions, read from the PDFs at ic3.gov with pdftotext on 12/22/26:
  California  2020 $621,452,320     2021 $1,227,989,139   2022 $2,012,806,866
              2023 $2,159,454,513   2024 $2,539,041,635   2025 $3,674,716,305
  Texas 2025 $1,825,636,181 (second)
  Real Estate crime type, nationwide  2024 $173,586,820   2025 $275,110,419
    (IC3 definition: real estate investment, rental or timeshare fraud; NOT closing wire fraud)
  Business Email Compromise, nationwide  2024 $2,770,151,146   2025 $3,046,598,558
    (this is the one that covers fake wire instructions at closing)
Losses are what victims reported, so the true totals are higher.

Emits BOTH:
  california-cyber-losses-122226.png      plain HB monogram    -> RE email + Agent Hub
  california-cyber-losses-122226-hb.png   monogram + wordmark  -> Harv's sites
"""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "."
STAMP = "122226"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
CORAL = "#d9532c"
SOFT = "#f2b77a"
PANEL = "#fbead2"

CA = [(2020, 621452320), (2021, 1227989139), (2022, 2012806866),
      (2023, 2159454513), (2024, 2539041635), (2025, 3674716305)]
TX_2025 = 1825636181
RE_2024, RE_2025 = 173586820, 275110419
BEC_2024, BEC_2025 = 2770151146, 3046598558


def rnd(x, places):
    return Decimal(x).quantize(Decimal(places), rounding=ROUND_HALF_UP)


def build():
    v = dict(CA)
    up1 = rnd((Decimal(v[2025]) / v[2024] - 1) * 100, "1")
    mult = Decimal(v[2025]) / v[2020]
    re_up = rnd((Decimal(RE_2025) / RE_2024 - 1) * 100, "1")
    bec_up = rnd((Decimal(BEC_2025) / BEC_2024 - 1) * 100, "1")
    assert bec_up == 10 and rnd(Decimal(BEC_2025) / 10**9, "0.01") == Decimal("3.05")
    assert rnd(Decimal(RE_2025) / 10**6, "1") == 275
    assert up1 == 45 and Decimal("5.8") < mult < 6 and re_up == 58
    assert Decimal("1.95") < Decimal(v[2025]) / TX_2025 < Decimal("2.05")
    assert all(b > a for (_, a), (_, b) in zip(CA, CA[1:]))

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.045, 0.145, 0.60, 0.585])
    ax.set_facecolor(CREAM)
    for i, (yr, loss) in enumerate(CA):
        b = Decimal(loss) / Decimal(10**9)
        last = yr == 2025
        ax.bar(i, float(b), width=0.62, color=CORAL if last else SOFT, zorder=3)
        ax.text(i, float(b) + 0.07, "\\$" + str(rnd(b, "0.01")) + "B", ha="center", va="bottom",
                fontsize=22 if last else 17, fontweight="bold", color=INK)
        ax.text(i, -0.11, str(yr), ha="center", va="top", fontsize=17,
                fontweight="bold" if last else "normal", color=INK)
    ax.set_xlim(-0.55, len(CA) - 0.45)
    ax.set_ylim(0, 4.15)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=MUTED, lw=1, zorder=4)

    px, pw = 0.675, 0.285
    pan = fig.add_axes([px, 0.145, pw, 0.585])
    pan.set_facecolor(PANEL)
    pan.set_xticks([]); pan.set_yticks([])
    for sp in pan.spines.values():
        sp.set_visible(False)
    cx = px + 0.020
    fig.text(cx, 0.703, "Reported nationwide in 2025", fontsize=14, color=MUTED, ha="left", va="top",
             fontweight="bold")
    fig.text(cx, 0.655, "\\$275M", fontsize=32, color=INK, ha="left", va="top", fontweight="bold")
    fig.text(cx, 0.584, "rental, timeshare and property\ninvestment scams, up 58%", fontsize=14.5, color=INK,
             ha="left", va="top", linespacing=1.4)
    fig.text(cx, 0.492, "\\$3.05B", fontsize=32, color=INK, ha="left", va="top", fontweight="bold")
    fig.text(cx, 0.421, "hijacked or fake emails that\nreroute payments, up 10%", fontsize=14.5, color=INK,
             ha="left", va="top", linespacing=1.4)
    fig.add_artist(plt.Line2D([cx, px + pw - 0.020], [0.318, 0.318], color="#e3cda8", lw=1.2))
    fig.text(cx, 0.297, "Before any wire, call escrow at\na number you already had, not\none from the email.",
             fontsize=13.8, color=INK, ha="left", va="top", linespacing=1.4, fontweight="bold")

    fig.text(0.04, 0.955, "California's Cybercrime Bill Keeps Climbing", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Losses Californians reported to the FBI, by year", fontsize=16.5, color=MUTED,
             ha="left", va="top")
    fig.text(0.04, 0.845, "Up 45% in one year and nearly six times the 2020 total. That is twice what Texas, the next"
             " state, reported.", fontsize=14, color=INK, ha="left", va="top", style="italic")
    fig.text(0.04, 0.03, "Source: FBI Internet Crime Complaint Center annual reports, 2020 to 2025. Reported losses only.",
             fontsize=11, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"california-cyber-losses-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
