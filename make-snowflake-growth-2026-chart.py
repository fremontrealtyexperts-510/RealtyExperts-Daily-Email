#!/usr/bin/env python3
"""
make-snowflake-growth-2026-chart.py  RELEASE_DIR  [outdir]

12/04/26 daily (Stocks section). Recreates a newsletter graphic ("Snowflake Keeps Hitting
the Gas": product revenue growth vs a year earlier, 29% 30% 34% 37% 45% for quarters ended
Oct '25 to Oct '26) as a design brief, from Snowflake's own earnings releases.

RELEASE_DIR holds the Exhibit 99.1 press releases from SEC EDGAR (CIK 1640147), saved as
<accession>.htm, pulled 12/04/26:
  000164014725000207 fiscal 2026 Q3 (ended Oct 31, 2025)
  000162828026011631 fiscal 2026 Q4 (ended Jan 31, 2026)
  000164014726000027 fiscal 2027 Q1 (ended Apr 30, 2026)
  000164014726000033 fiscal 2027 Q2 (ended Jul 31, 2026)
  000164014726000046 fiscal 2027 Q3 (ended Oct 31, 2026), released Dec 2, 2026
Each release's headline line, "Product revenue of $X billion ... representing N% year-over-year
growth", is parsed here. The Q3 FY27 release guides Q4 to 40% to 41%.

Emits BOTH:
  snowflake-growth-120426.png      plain HB monogram    -> RE email + Agent Hub
  snowflake-growth-120426-hb.png   monogram + wordmark  -> Harv's sites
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
STAMP = "120426"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
BLUE = "#2f7fc1"
CORAL = "#e0623f"

QUARTERS = [("000164014725000207", "Oct '25"), ("000162828026011631", "Jan '26"),
            ("000164014726000027", "Apr '26"), ("000164014726000033", "Jul '26"),
            ("000164014726000046", "Oct '26")]


def text(acc):
    raw = open(os.path.join(SRC, acc + ".htm"), errors="ignore").read()
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def build():
    growth, rev = [], []
    for acc, _ in QUARTERS:
        m = re.search(r"Product revenue of \$([\d.]+) billion in the \w+ quarter, representing (\d+)% "
                      r"year-over-year growth", text(acc))
        assert m, acc
        rev.append(float(m.group(1)))
        growth.append(int(m.group(2)))
    assert growth == [29, 30, 34, 37, 45], growth
    assert rev == [1.16, 1.23, 1.33, 1.49, 1.68], rev
    g = re.search(r"Product revenue of \$1,719 million to \$1,724 million, representing (\d+)% to (\d+)% "
                  r"year-over-year growth", text(QUARTERS[-1][0]))
    assert g and (g.group(1), g.group(2)) == ("40", "41")

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.15, 0.86, 0.62])
    ax.set_facecolor(CREAM)
    x = list(range(5))
    ax.fill_between(x, growth, 20, color="#d9e7f3", alpha=0.75, lw=0, zorder=2)
    ax.plot(x, growth, color=BLUE, lw=3.8, marker="o", ms=9, zorder=4)
    ax.plot([4], [growth[-1]], marker="o", ms=16, color="white", mec=BLUE, mew=3.5, zorder=5)
    for i, (v, r) in enumerate(zip(growth, rev)):
        big = i == 4
        ax.text(i, v + (2.2 if big else 1.6), "%d%%" % v, ha="center", va="bottom",
                fontsize=26 if big else 19, fontweight="bold", color=INK)
        ax.text(i, v - 1.6, "$%.2fB" % r, ha="center", va="top", fontsize=12, color=MUTED)
    # guidance for the quarter ending Jan '27
    ax.plot([4, 5], [45, 40.5], color=CORAL, lw=2, ls=(0, (4, 4)), zorder=3)
    ax.plot([5, 5], [40, 41], color=CORAL, lw=6, solid_capstyle="round", zorder=4)
    ax.text(5, 38.6, "Guidance\n40% to 41%", ha="center", va="top", fontsize=13, color=CORAL,
            fontweight="bold", linespacing=1.15)

    ax.set_xticks(list(range(6)))
    ax.set_xticklabels([q for _, q in QUARTERS] + ["Jan '27"], fontsize=15, color=INK)
    ax.set_xlim(-0.4, 5.5)
    ax.set_ylim(20, 52)
    ax.set_yticks([20, 30, 40, 50])
    ax.set_yticklabels(["20%", "30%", "40%", "50%"], fontsize=13, color=MUTED)
    ax.tick_params(length=0, pad=10)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Snowflake Keeps Speeding Up", fontsize=28, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Product revenue growth vs. a year earlier, by fiscal quarter end, with the "
             "product revenue below each point", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Source: Snowflake quarterly earnings releases (SEC Form 8-K). Guidance for the quarter "
             "ending January 2027 is from the December 2, 2026 release.", fontsize=10.5, color=MUTED,
             ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"snowflake-growth-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
