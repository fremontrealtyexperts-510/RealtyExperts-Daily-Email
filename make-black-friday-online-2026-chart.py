#!/usr/bin/env python3
"""
make-black-friday-online-2026-chart.py  REUTERS_2026_HTML  [outdir]

11/30/26 daily: U.S. online spending on Black Friday, 2020 to 2026, Adobe Analytics.
Recreates a newsletter graphic (a design brief, not a data source).

2026 is asserted from the saved Reuters story (Nov. 28, 2026, via whbl.com):
  "US online spending rose 11% to $13.1 billion on Black Friday, data from Adobe
   Analytics showed" and "beat Adobe's forecast of about $12.9 billion".
Earlier years are Adobe's figures as reported at the time (checked 11/30/26):
  2025 $11.8B and 2024 $10.8B  TechCrunch, Nov. 29, 2025 ("$11.8 billion ...
       up from $10.8 billion spent on Black Friday last year, Adobe says")
  2023 $9.8B and 2022 $9.12B   Adobe newsroom release slugs
  2021 $8.9B (first ever decline) and 2020 $9.0B   Adobe, as widely reported
The newsletter graphic shows the same seven values. Its "up 11.10%" is not used:
Reuters prints 11%, and 13.1 / 11.8 rounds to 11.0%.

Emits BOTH:
  black-friday-online-113026.png      plain HB monogram    -> RE email + Agent Hub
  black-friday-online-113026-hb.png   monogram + wordmark  -> Harv's sites
"""
import html
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "113026"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
CORAL = "#d9534f"
ORANGE = "#d9822b"

SERIES = [(2020, Decimal("9.0")), (2021, Decimal("8.9")), (2022, Decimal("9.12")),
          (2023, Decimal("9.8")), (2024, Decimal("10.8")), (2025, Decimal("11.8")),
          (2026, Decimal("13.1"))]


def text():
    s = open(SRC, encoding="utf-8", errors="ignore").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", s)
    s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))
    return re.sub(r"[​‌‍⁠﻿]", "", s)


def fmt(v):
    return f"${v:.2f}B" if v == Decimal("9.12") else f"${v:.1f}B"


def build():
    t = text()
    assert "US online spending rose 11% to $13.1 billion on Black Friday" in t
    assert "forecast of about $12.9 billion" in t
    yoy = ((SERIES[-1][1] / SERIES[-2][1] - 1) * 100).quantize(Decimal("1"), ROUND_HALF_UP)
    assert yoy == 11, yoy

    xs = [y for y, _ in SERIES]
    ys = [float(v) for _, v in SERIES]
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.07, 0.15, 0.86, 0.63])
    ax.set_facecolor(CREAM)
    ax.fill_between(xs, ys, 7.0, color=ORANGE, alpha=0.10, zorder=1)
    ax.plot(xs, ys, color=ORANGE, lw=3.2, zorder=3)
    ax.scatter(xs[:-1], ys[:-1], s=90, color=CREAM, edgecolor=ORANGE, linewidth=2.6, zorder=4)
    ax.scatter(xs[-1:], ys[-1:], s=170, color=CORAL, zorder=5)
    for (y, v) in SERIES[:-1]:
        ax.text(y, float(v) + 0.28, fmt(v), ha="center", va="bottom", fontsize=15,
                fontweight="bold", color=INK)
    ax.text(2026, 13.1 + 0.32, "$13.1B", ha="center", va="bottom", fontsize=24,
            fontweight="bold", color=CORAL)
    ax.text(2026.13, 12.55, "up 11%,\na record", ha="left", va="center", fontsize=13,
            color=CORAL, fontweight="bold", linespacing=1.3)
    ax.set_xlim(2019.6, 2026.75)
    ax.set_ylim(7.0, 14.6)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(x) for x in xs], fontsize=15, color=INK)
    for lab in ax.get_xticklabels():
        if lab.get_text() == "2026":
            lab.set_fontweight("bold")
            lab.set_color(CORAL)
    ax.set_yticks([8, 10, 12, 14])
    ax.set_yticklabels(["$8B", "$10B", "$12B", "$14B"], fontsize=12, color=MUTED)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(length=0, pad=10)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Black Friday Goes Online", fontsize=27, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "U.S. online spending on Black Friday, billions of dollars",
             fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Online sales only, not in store. Dollars as reported each year, not adjusted "
             "for inflation.\nSource: Adobe Analytics (2026 as reported by Reuters, Nov. 28, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"black-friday-online-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
