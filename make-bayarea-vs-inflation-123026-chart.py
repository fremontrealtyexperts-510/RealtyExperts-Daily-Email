#!/usr/bin/env python3
"""
make-bayarea-vs-inflation-123026-chart.py  <release_dir> <bls_cpi.json> [outdir]

12/30/26 daily (Real Estate section). Recreates a newsletter graphic ("Home Prices Keep Losing To
Inflation") as a design brief, and makes it local by adding the San Francisco metro.

Nothing here is typed by hand. The script reads:
  <release_dir>/r_<Month>-2026.html   S&P Cotality Case-Shiller press releases (press.spglobal.com),
                                      January to October 2026. Each month is the one-year change AS FIRST
                                      PUBLISHED, before seasonal adjustment.
  <bls_cpi.json>                      BLS public API, series CUUR0000SA0 (CPI-U, all items).

What the newsletter had right: U.S. home prices up 1.9%, inflation 3.7%.
What it left out: 3.7% for October is S&P's figure, not an official BLS rate. The 2025 shutdown left
BLS with no October 2025 index, so there is no official one-year change for October 2026. BLS shows
3.7% for both September and November. That point is drawn hollow, with a dashed leg, and footnoted.

The S&P "San Francisco" index covers Alameda, Contra Costa, Marin, San Francisco and San Mateo
counties. It does NOT cover Santa Clara County (Milpitas).

Emits BOTH the plain (RE email + Agent Hub) and -hb (Harv's sites) variants.
"""
import html
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

STAMP = "123026"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
CORAL = "#d9532c"
BLUE = "#1f5f8b"
GRAY = "#7b8794"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October"]


def cells(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)))


def one_year(text, name):
    m = re.search(re.escape(name) + r"\s*\|\s*([\d.,]+)\s*\|\s*(-?[\d.]+)\s*%\s*\|\s*(-?[\d.]+)\s*%\s*\|\s*(-?[\d.]+)\s*%",
                  text)
    if not m:
        raise SystemExit(f"no one-year change found for {name}")
    return float(m.group(4))


def load(rel_dir, cpi_path):
    sf, us = [], []
    for mon in MONTHS:
        t = cells(os.path.join(rel_dir, f"r_{mon}-2026.html"))
        sf.append(one_year(t, "San Francisco"))
        us.append(one_year(t, "U.S. National"))
    last = cells(os.path.join(rel_dir, "r_October-2026.html"))
    m = re.search(r"consumer inflation moderated slightly to ([\d.]+)%", last)
    sp_oct = float(m.group(1))
    assert "17 consecutive months" in last
    idx = {(d["year"], d["period"]): d["value"]
           for d in json.load(open(cpi_path))["Results"]["series"][0]["data"]}
    assert idx[("2025", "M10")] == "-"                      # still no official October 2025 index
    cpi = [(float(idx[("2026", f"M{i:02d}")]) / float(idx[("2025", f"M{i:02d}")]) - 1) * 100 for i in range(1, 10)]
    nov = (float(idx[("2026", "M11")]) / float(idx[("2025", "M11")]) - 1) * 100
    return sf, us, cpi, sp_oct, nov


def build(sf, us, cpi, sp_oct, nov):
    inflation = cpi + [sp_oct]
    # The claims, at the precision they are printed.
    assert len(sf) == len(us) == len(inflation) == 10
    assert all(u < c for u, c in zip(us, inflation))                      # U.S. prices trail inflation all year
    assert sf[-2] < cpi[-1] and sf[-1] > sp_oct                           # "Ours just passed it"
    assert sf[0] < 0 and sf[1] < 0 and max(sf) == sf[-1]                  # falling in winter, high in October
    assert (f"{sf[-1]:.1f}", f"{sp_oct:.1f}", f"{us[-1]:.1f}") == ("4.2", "3.7", "1.9")
    assert f"{cpi[-1]:.1f}" == "3.7" and f"{nov:.1f}" == "3.7"            # BLS on both sides of the gap

    x = list(range(10))
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.165, 0.645, 0.625])
    ax.set_facecolor(CREAM)
    for y in range(0, 6):
        ax.axhline(y, color=MUTED if y == 0 else GRID, lw=1.1 if y == 0 else 1.0, zorder=1)
        ax.text(-0.38, y, f"{y}%", ha="right", va="center", fontsize=15, color=MUTED)

    ax.plot(x, us, color=GRAY, lw=3.6, solid_capstyle="round", solid_joinstyle="round", zorder=4)
    ax.plot(x[:9], cpi, color=BLUE, lw=3.6, solid_capstyle="round", solid_joinstyle="round", zorder=5)
    ax.plot(x[8:], [cpi[-1], sp_oct], color=BLUE, lw=3.0, dashes=(1.6, 1.4), zorder=5)
    ax.plot(x, sf, color=CORAL, lw=5.6, solid_capstyle="round", solid_joinstyle="round", zorder=6)
    ax.plot([9], [us[-1]], "o", ms=13, mfc=GRAY, mec=CREAM, mew=2.4, zorder=8)
    ax.plot([9], [sp_oct], "o", ms=12, mfc=CREAM, mec=BLUE, mew=3.0, zorder=8)
    ax.plot([9], [sf[-1]], "o", ms=16, mfc=CORAL, mec=CREAM, mew=2.6, zorder=9)
    ax.plot([0], [sf[0]], "o", ms=11, mfc=CORAL, mec=CREAM, mew=2.2, zorder=9)
    ax.text(0.17, sf[0] - 0.12, f"\u2212{abs(sf[0]):.1f}%", ha="left", va="top", fontsize=17, fontweight="bold",
            color=INK, zorder=10)

    # Named at the line ends, in text ink; the colored line and dot carry the identity.
    for val, name, size, weight in ((sf[-1], "Bay Area homes", 24, "bold"),
                                    (sp_oct, "Inflation", 20, "normal"),
                                    (us[-1], "U.S. homes", 20, "normal")):
        ax.text(9.32, val, f"{val:.1f}%", ha="left", va="center", fontsize=size, fontweight="bold", color=INK,
                clip_on=False)
        ax.text(10.52, val, name, ha="left", va="center", fontsize=16.5, fontweight=weight, color=INK, clip_on=False)

    for i, m in enumerate(MONTHS):
        ax.text(i, -1.12, m[:3], ha="center", va="top", fontsize=16, color=INK,
                fontweight="bold" if i == 9 else "normal")
    ax.set_xlim(-0.30, 9.15)
    ax.set_ylim(-0.95, 5.05)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "U.S. Home Prices Trail Inflation. Ours Just Passed It.", fontsize=27, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "Change from a year earlier, January to October 2026", fontsize=16.5, color=MUTED,
             ha="left", va="top")
    fig.text(0.04, 0.848, "Bay Area is the San Francisco metro, which includes Alameda County", fontsize=14, color=INK,
             ha="left", va="top", style="italic")
    fig.text(0.04, 0.026,
             "Sources: S&P Cotality Case-Shiller indexes, as first published each month, before seasonal adjustment;"
             " Bureau of Labor Statistics CPI-U.\nOpen circle: October inflation is S&P's figure. The 2025 shutdown left"
             " no official October 2025 index to compare with. BLS shows 3.7% for Sept. and Nov.",
             fontsize=11, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    data = load(sys.argv[1], sys.argv[2])
    outdir = sys.argv[3] if len(sys.argv) > 3 else "."
    print("SF ", data[0]); print("US ", data[1]); print("CPI", [round(c, 3) for c in data[2]], "Oct (S&P)", data[3],
                                                        "Nov (BLS)", round(data[4], 3))
    fig = build(*data)
    save_pair(fig, os.path.join(outdir, f"bayarea-home-prices-vs-inflation-{STAMP}.png"), facecolor=CREAM)
    plt.close(fig)
