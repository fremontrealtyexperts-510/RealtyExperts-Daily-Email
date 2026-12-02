#!/usr/bin/env python3
"""
make-jolts-openings-2026-chart.py  BLS_JSON  [outdir]

12/02/26 daily (Economy section): U.S. job openings by month, January to October 2026,
with 2025 for comparison. Recreates a newsletter graphic ("Job Openings Hit a 2 1/2 Year
High"), which is a design brief, not a data source.

BLS_JSON is the BLS public API v1 response for series JTS000000000000000JOL (job openings,
total nonfarm, seasonally adjusted, thousands), 2024 to 2026, pulled 12/02/26:
  curl -X POST -H "Content-Type: application/json" \
    -d '{"seriesid":["JTS000000000000000JOL"],"startyear":"2024","endyear":"2026"}' \
    https://api.bls.gov/publicAPI/v1/timeseries/data/
Checked: 2026 Jan 7,240 ... Mar 6,887 (low) ... Oct 7,739 (preliminary), the most since
May 2024 (7,782). The graphic's ten points all agree at two decimals.

Emits BOTH:
  jolts-openings-120226.png      plain HB monogram    -> RE email + Agent Hub
  jolts-openings-120226-hb.png   monogram + wordmark  -> Harv's sites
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

SRC = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "120226"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
SAND = "#cdbd9c"
BLUE = "#2f7fc1"
CORAL = "#e0623f"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def half_up(x, places=2):
    q = Decimal(1).scaleb(-places)
    return Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)


def load():
    d = json.load(open(SRC))
    s = [x for x in d["Results"]["series"] if x["seriesID"] == "JTS000000000000000JOL"][0]
    by = {}
    prelim = set()
    for r in s["data"]:
        if r["period"].startswith("M") and r["period"] != "M13":
            k = (int(r["year"]), int(r["period"][1:]))
            by[k] = int(r["value"])
            if any(f and f.get("code") == "P" for f in r.get("footnotes", [])):
                prelim.add(k)
    return by, prelim


def build():
    by, prelim = load()
    y26 = [by[(2026, m)] for m in range(1, 11)]
    y25 = [by[(2025, m)] for m in range(1, 11)]
    assert (2026, 11) not in by
    assert (2026, 10) in prelim
    # the graphic's points, to two decimals
    assert [str(half_up(v / 1000)) for v in y26] == \
        ["7.24", "6.92", "6.89", "7.59", "7.54", "7.18", "7.34", "7.19", "7.53", "7.74"], y26
    oct26 = y26[-1]
    # "highest since May 2024": every month after May 2024 is lower, May 2024 is higher
    after = [v for k, v in by.items() if (2024, 5) < k < (2026, 10)]
    assert max(after) < oct26 < by[(2024, 5)], (max(after), oct26, by[(2024, 5)])
    low_i = y26.index(min(y26))
    assert MONTHS[low_i] == "Mar"

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.15, 0.86, 0.62])
    ax.set_facecolor(CREAM)
    x = list(range(10))
    m26 = [v / 1000 for v in y26]
    m25 = [v / 1000 for v in y25]
    base = 6.5
    ax.fill_between(x, m26, base, color="#d9e7f3", alpha=0.75, zorder=2, lw=0)
    ax.plot(x, m25, color=SAND, lw=2.6, zorder=3, marker="o", ms=5)
    ax.plot(x, m26, color=BLUE, lw=3.6, zorder=4, marker="o", ms=8)
    ax.plot([9], [m26[-1]], marker="o", ms=15, color="white", mec=BLUE, mew=3.5, zorder=5)
    # May 2024 reference
    may24 = by[(2024, 5)] / 1000
    ax.axhline(may24, color=CORAL, lw=1.6, ls=(0, (5, 4)), zorder=2)
    ax.text(0.05, may24 + 0.025, "May 2024: %sM, the last time openings were higher" % half_up(may24),
            fontsize=12.5, color=CORAL, ha="left", va="bottom", fontweight="bold")
    # callouts
    ax.text(9, m26[-1] - 0.10, "%sM" % half_up(m26[-1]), fontsize=22, fontweight="bold", color=INK,
            ha="center", va="top")
    ax.text(9, m26[-1] - 0.24, "October,\npreliminary", fontsize=11.5, color=MUTED, ha="center", va="top",
            linespacing=1.2)
    ax.text(low_i, m26[low_i] - 0.07, "%sM" % half_up(m26[low_i]), fontsize=17, fontweight="bold",
            color=INK, ha="center", va="top")
    ax.text(9.25, m25[-1], "2025", fontsize=13, color=MUTED, fontweight="bold", ha="left", va="center")
    ax.text(9.25, m26[-1] - 0.035, "2026", fontsize=13, color=BLUE, fontweight="bold", ha="left",
            va="center")

    ax.set_xticks(x)
    ax.set_xticklabels(MONTHS[:10], fontsize=15, color=INK)
    ax.set_xlim(-0.35, 9.9)
    ax.set_ylim(base, 8.0)
    ax.set_yticks([6.6, 6.8, 7.0, 7.2, 7.4, 7.6, 7.8, 8.0])
    ax.set_yticklabels(["6.6M", "6.8M", "7.0M", "7.2M", "7.4M", "7.6M", "7.8M", "8.0M"], fontsize=13,
                       color=MUTED)
    ax.tick_params(length=0, pad=10)
    ax.grid(axis="y", color=GRID, lw=1, zorder=1)
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Job Openings Hit Their Highest Since May 2024", fontsize=27, fontweight="bold",
             color=INK, ha="left", va="top")
    above = [a > b for a, b in zip(y26, y25)]
    assert sum(above) == 6 and all(above[-4:]) and not above[-5], above
    fig.text(0.04, 0.893, "U.S. job openings each month, in millions, seasonally adjusted. "
             "2026 has run above 2025 for four months in a row.", fontsize=14.5, color=MUTED, ha="left",
             va="top")
    fig.text(0.04, 0.03, "October 2026 is preliminary and will be revised.\n"
             "Source: U.S. Bureau of Labor Statistics, Job Openings and Labor Turnover Survey (JOLTS).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"jolts-openings-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
