#!/usr/bin/env python3
"""
make-byd-ford-europe-2026-chart.py  ACEA_TXT  [outdir]

12/02/26 daily (Stocks section): new car registrations in Europe (EU + EFTA + UK),
January to October 2025 vs 2026, Ford vs BYD. Recreates a newsletter graphic
("BYD Just Passed Ford in Europe"), which is a design brief, not a data source.

Every number is parsed from ACEA's own press release, "New car registrations: +5.4% in
October 2026 year-to-date" (embargoed 24 November 2026), converted with
`pdftotext -layout`:
  https://www.acea.auto/files/Press_release_car_registrations_October_2026.pdf
The EU + EFTA + UK manufacturer table (page 6): BYD 322,818 (2025: 138,736, +132.7%),
Ford 303,930 (2025: 360,413, -15.7%). The graphic's 139K / 360K / 304K / 323K agree.
ACEA notes 2026 figures are provisional. Its release permits quoting with ACEA named
as the source; reproduction of the document itself needs ACEA's consent.

Emits BOTH:
  byd-ford-europe-120226.png      plain HB monogram    -> RE email + Agent Hub
  byd-ford-europe-120226-hb.png   monogram + wordmark  -> Harv's sites
"""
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
STAMP = "120226"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
FORD = "#5b6b7a"
BYD = "#2e9e5b"


def half_up(x, places=0):
    q = Decimal(1).scaleb(-places)
    return Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)


def n(s):
    return int(s.replace(",", ""))


def parse():
    t = open(SRC).read()
    assert "January-October 2026" in t and "24 November 2026" in t
    i = t.index("EU + EFTA + UK5")          # the wider-Europe manufacturer table
    blk = t[i:]
    out = {}
    for name in ("BYD", "Ford"):
        m = re.search(r"\n%s\s+([\d.]+)\s+([\d.]+)\s+([\d,]+)\s+([\d,]+)\s+([+-][\d.]+)\s+"
                      r"([\d.]+)\s+([\d.]+)\s+([\d,]+)\s+([\d,]+)\s+([+-][\d.]+)" % name, blk)
        g = m.groups()
        out[name] = {"ytd26": n(g[7]), "ytd25": n(g[8]), "chg": g[9], "share26": g[5], "share25": g[6]}
    return out


def build():
    d = parse()
    assert (d["Ford"]["ytd25"], d["Ford"]["ytd26"]) == (360413, 303930), d
    assert (d["BYD"]["ytd25"], d["BYD"]["ytd26"]) == (138736, 322818), d
    for k in d:   # our own percent must equal ACEA's printed one
        mine = half_up((d[k]["ytd26"] / d[k]["ytd25"] - 1) * 100, 1)
        assert str(mine) == d[k]["chg"].lstrip("+"), (k, mine, d[k]["chg"])
    K = lambda v: str(half_up(v / 1000)) + "K"
    assert [K(d["Ford"]["ytd25"]), K(d["BYD"]["ytd25"]), K(d["Ford"]["ytd26"]), K(d["BYD"]["ytd26"])] == \
        ["360K", "139K", "304K", "323K"]

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.06, 0.15, 0.90, 0.62])
    ax.set_facecolor(CREAM)
    w = 0.36
    years = ("2025", "2026")
    for i, yr in enumerate(years):
        key = "ytd" + yr[2:]
        for j, (name, col) in enumerate((("Ford", FORD), ("BYD", BYD))):
            x = i + (j - 0.5) * (w + 0.02)
            v = d[name][key] / 1000
            ax.bar(x, v, width=w, color=col, zorder=3)
            ax.text(x, v + 7, K(d[name][key]), ha="center", va="bottom", fontsize=23,
                    fontweight="bold", color=INK)
            ax.text(x, 12, name, ha="center", va="bottom", fontsize=19, fontweight="bold", color="white")
            if yr == "2026":
                pct = half_up(abs(d[name]["ytd26"] / d[name]["ytd25"] - 1) * 100)
                word = "up" if d[name]["ytd26"] > d[name]["ytd25"] else "down"
                ax.text(x, v - 12, "%s %s%%" % (word, pct), ha="center", va="top", fontsize=15,
                        fontweight="bold", color="white")
    ax.set_xticks(range(len(years)))
    ax.set_xticklabels(years, fontsize=19, color=INK, fontweight="bold")
    ax.set_xlim(-0.6, len(years) - 0.4)
    ax.set_ylim(0, 410)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=12)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=GRID, lw=1.4, zorder=2)

    fig.text(0.04, 0.955, "BYD Has Passed Ford in Europe", fontsize=27, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "New car registrations, January to October, in the EU, EFTA and UK.\n"
             "BYD's market share rose to %s%% from %s%%. Ford's fell to %s%% from %s%%."
             % (d["BYD"]["share26"], d["BYD"]["share25"], d["Ford"]["share26"], d["Ford"]["share25"]),
             fontsize=14.5, color=MUTED, ha="left", va="top", linespacing=1.4)
    fig.text(0.04, 0.03, "2026 figures are provisional. EFTA is Iceland, Liechtenstein, Norway and Switzerland.\n"
             "Source: ACEA (European Automobile Manufacturers' Association), press release of Nov. 24, 2026.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"byd-ford-europe-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
