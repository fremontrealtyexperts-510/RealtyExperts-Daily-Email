#!/usr/bin/env python3
"""
make-chinese-cars-europe-122226-chart.py  [outdir]

12/22/26 daily (Economy section). Recreates a newsletter graphic ("Chinese Cars Surge In Europe",
Dataforce) as a design brief. Every month was checked against press reports of Dataforce's figures
(EU, EFTA and UK), 12/22/26:
  Jan  7.4  70,465 cars, up 80%              ChinaEVHome, Feb. 24
  Feb  8.0  published as 8%                  Automotive News, Mar. 18
  Mar  9.4                                   Bloomberg via hi-tech.ua, April
  Apr  9.8  112,992 cars / ACEA 1,152,454    Automotive News, May 22 (published as a record 10%)
  May 10.7                                   Bloomberg via GoodCarBadCar, June 26
  Jun 10.9  150,272 cars                     The Next Web
  Jul 11.2                                   newmobility.news, Aug. 25
  Aug 11.7  97,639 cars                      TeslAnt / Automotive News
  Sep 14.5  the record                       Bloomberg, Automotive World
  Oct 13.6  151,112 cars                     AutoMusic / Bloomberg, Nov. 26
  Nov 13.8  160,311 cars / ACEA 1.158 M      Automotive World ("almost 14%")
  2025 full year 6.1 (about 811,000 cars)    ChinaEVHome, Jan. 20
EU limit on hybrids built in China: in force since Dec. 1, 2026 (Automotive World).
Other trackers define "Chinese brands" more narrowly, so the footer names Dataforce.

Emits BOTH the plain (RE email + Agent Hub) and -hb (Harv's sites) variants.
"""
import os
import sys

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
CORAL = "#d9532c"
SOFT = "#f2b77a"

SHARE = [("Jan", 7.4), ("Feb", 8.0), ("Mar", 9.4), ("Apr", 9.8), ("May", 10.7), ("Jun", 10.9),
         ("Jul", 11.2), ("Aug", 11.7), ("Sep", 14.5), ("Oct", 13.6), ("Nov", 13.8)]
FY2025 = 6.1


def build():
    s = dict(SHARE)
    assert abs(112992 / 1152454 * 100 - s["Apr"]) < 0.05
    assert abs(160311 / 1158000 * 100 - s["Nov"]) < 0.05
    assert max(s.values()) == s["Sep"] and sorted(s.values())[-2] == s["Nov"]  # record, then second best
    assert 7.0 < 100 / s["Nov"] < 7.5                                          # "1 in 7"
    assert 2.2 < s["Nov"] / FY2025 < 2.3

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.04, 0.135, 0.92, 0.60])
    ax.set_facecolor(CREAM)
    for i, (m, v) in enumerate(SHARE):
        hot = m in ("Sep", "Nov")
        ax.bar(i, v, width=0.62, color=CORAL if hot else SOFT, zorder=3)
        ax.text(i, v + 0.25, f"{v:.1f}%", ha="center", va="bottom", fontsize=21 if hot else 16,
                fontweight="bold", color=INK, zorder=6)
        ax.text(i, -0.42, m, ha="center", va="top", fontsize=16.5, fontweight="bold" if hot else "normal",
                color=INK)
    ax.text(8, 16.35, "Record", ha="center", va="bottom", fontsize=13.5, color=MUTED, fontweight="bold")
    ax.plot([-1.78, 10.42], [FY2025, FY2025], color=INK, lw=1.5, dashes=(6, 4), zorder=5)
    ax.text(-1.78, FY2025 + 0.30, "All of 2025", ha="left", va="bottom", fontsize=14.5, color=INK)
    ax.text(-1.78, FY2025 - 0.35, "6.1%", ha="left", va="top", fontsize=18, color=INK, fontweight="bold")
    ax.set_xlim(-1.80, len(SHARE) - 0.55)
    ax.set_ylim(0, 17.6)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=MUTED, lw=1, zorder=4)

    fig.text(0.04, 0.955, "Europe's New Cars: 1 in 7 Is a Chinese Brand", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Chinese brands' share of new car registrations in 2026 (EU, EFTA and UK)", fontsize=16.5,
             color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.845, "November got a push from hybrids shipped early, before a European Union import limit took effect Dec. 1",
             fontsize=14, color=INK, ha="left", va="top", style="italic")
    fig.text(0.04, 0.03, "Source: Dataforce, as published by Bloomberg, Automotive News and others. April and November"
             " calculated with ACEA registration totals.", fontsize=11, color=MUTED, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"chinese-cars-europe-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
