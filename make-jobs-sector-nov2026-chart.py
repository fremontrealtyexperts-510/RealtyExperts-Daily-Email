#!/usr/bin/env python3
"""
make-jobs-sector-nov2026-chart.py  BLS_JSON  [outdir]

12/07/26 daily (Economy section). Recreates a newsletter graphic, "Leisure Jobs Took the
Biggest Hit, job changes by sector, November 2026" (Briefs Finance), which is a design
brief, not a data source. Every bar is re-pulled from BLS and asserted below.

BLS_JSON is the BLS public API v1 response pulled 12/07/26:
  curl -X POST -H "Content-Type: application/json" \
    -d '{"seriesid":["CES0000000001","CES6562000101","CES3000000001","CES5500000001",
         "CES4200000001","CES9000000001","CES4300000001","CES7000000001"],
         "startyear":"2026","endyear":"2026"}' \
    https://api.bls.gov/publicAPI/v1/timeseries/data/

VERIFICATION 12/07/26 (change = November level minus October level, thousands, SA):
  * Health care is CES6562000101 (+17.0K = ambulatory 2.6 + hospitals 7.8 + nursing 6.6).
    Do NOT use CES6562000001, which is health care AND social assistance (+24.5K); this run
    briefly did and called the graphic wrong. The graphic was right.
  * Manufacturing +13.0, financial activities -5.0, retail trade -5.7 (graphic -6),
    government -12.0, transportation and warehousing -12.6 (graphic -13), leisure and
    hospitality -31.0. All seven match the graphic at whole thousands.
  * Total nonfarm -6.0K (159,209 vs 159,215). November is preliminary.

Emits BOTH (chart_brand.save_pair):
  jobs-sector-120726.png      plain HB monogram    -> RE email + Agent Hub
  jobs-sector-120726-hb.png   monogram + wordmark  -> Harv's sites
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
STAMP = "120726"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
AXIS = "#8a7f6a"
GREEN = "#2e8b57"
SOFTRED = "#e39a8c"
RED = "#c8323f"
MINUS = "−"

SECTORS = [
    ("CES6562000101", "Health care", 17),
    ("CES3000000001", "Manufacturing", 13),
    ("CES5500000001", "Financial activities", -5),
    ("CES4200000001", "Retail trade", -6),
    ("CES9000000001", "Government", -12),
    ("CES4300000001", "Transportation and warehousing", -13),
    ("CES7000000001", "Leisure and hospitality", -31),
]


def half_up(x):
    return int(Decimal(str(x)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def load():
    d = json.load(open(SRC))
    assert d["status"] == "REQUEST_SUCCEEDED", d.get("message")
    out = {}
    for s in d["Results"]["series"]:
        by = {r["period"]: float(r["value"]) for r in s["data"] if r["year"] == "2026"}
        prelim = any(f and f.get("code") == "P"
                     for r in s["data"] if r["year"] == "2026" and r["period"] == "M11"
                     for f in r.get("footnotes", []))
        assert "M12" not in by, "December is out: this is a November chart"
        out[s["seriesID"]] = (round(by["M11"] - by["M10"], 1), prelim)
    return out


def build():
    ch = load()
    total, total_p = ch["CES0000000001"]
    assert total == -6.0 and total_p, ch["CES0000000001"]
    vals = []
    for sid, name, supplied in SECTORS:
        v, p = ch[sid]
        assert p, f"{sid} should still be preliminary"
        assert half_up(v) == supplied, (name, v, supplied)
        vals.append((name, v))
    assert min(vals, key=lambda t: t[1])[0] == "Leisure and hospitality"

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.335, 0.13, 0.60, 0.65])
    ax.set_facecolor(CREAM)

    n = len(vals)
    for i, (name, v) in enumerate(vals):
        y = n - 1 - i
        if v >= 0:
            color = GREEN
        elif name == "Leisure and hospitality":
            color = RED
        else:
            color = SOFTRED
        ax.barh(y, v, height=0.64, color=color, zorder=3)
        k = half_up(v)
        lab = (f"+{k}K" if k > 0 else f"{MINUS}{abs(k)}K")
        off = 0.7 if v >= 0 else -0.7
        ax.text(v + off, y, lab, ha="left" if v >= 0 else "right", va="center", fontsize=17,
                fontweight="bold", color=(GREEN if v >= 0 else (RED if color == RED else "#b4584a")), zorder=4)
        ax.text(-0.035, y, name, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=16, color=INK, fontweight=("bold" if color == RED else "normal"))
    for xv in (-30, -20, -10, 10, 20):
        ax.axvline(xv, color=GRID, lw=1, zorder=1)
        ax.text(xv, -0.85, (f"+{xv}K" if xv > 0 else f"{MINUS}{abs(xv)}K"), ha="center", va="top",
                fontsize=11.5, color=MUTED)
    ax.axvline(0, color=AXIS, lw=1.8, zorder=4)
    ax.set_xlim(-38, 25)
    ax.set_ylim(-0.75, n - 0.35)
    ax.set_yticks([])
    ax.set_xticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.text(0.04, 0.955, "Leisure Jobs Took the Biggest Hit", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "Change in U.S. payroll jobs from October to November 2026, selected industries. "
             "All industries together: down 6,000.", fontsize=14.5, color=MUTED,
             ha="left", va="top")
    fig.text(0.04, 0.03, "Seasonally adjusted. November is preliminary and will be revised.\n"
             "Source: U.S. Bureau of Labor Statistics, Current Employment Statistics "
             "(Employment Situation, released December 4, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"jobs-sector-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
