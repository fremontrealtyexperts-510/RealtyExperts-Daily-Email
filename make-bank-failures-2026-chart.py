#!/usr/bin/env python3
"""
make-bank-failures-2026-chart.py  FDIC_BANKLIST_CSV  [outdir]

11/30/26 daily: U.S. bank failures per year, 2020 to 2026, after the OCC closed
United Fidelity Bank, fsb (Evansville, Indiana) on Friday, Nov. 27, 2026, the
seventh failure of the year. Recreates a newsletter graphic (a design brief, not a
data source). Every count is computed from the FDIC Failed Bank List CSV:
  curl -sL -o banklist.csv https://www.fdic.gov/bank-failures/download-data.csv
Asset size from the FDIC press release (Nov. 27, 2026): "approximately $5.9 billion
in total assets and $5.4 billion in total deposits" as of Sept. 30, 2026.
Checked 11/30/26: 2020 4, 2021 0, 2022 0, 2023 5, 2024 2, 2025 2, 2026 7.

Emits BOTH:
  bank-failures-113026.png      plain HB monogram    -> RE email + Agent Hub
  bank-failures-113026-hb.png   monogram + wordmark  -> Harv's sites
"""
import collections
import csv
import io
import os
import sys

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
SAND = "#c9b48f"
YEARS = list(range(2020, 2027))


def load():
    raw = open(SRC, "rb").read().decode("latin-1")
    rows = list(csv.reader(io.StringIO(raw)))
    head = [h.replace("\xa0", "").strip() for h in rows[0]]
    ni, ci = head.index("Bank Name"), head.index("Closing Date")
    counts = collections.Counter()
    names = collections.defaultdict(list)
    for r in rows[1:]:
        if not r:
            continue
        yy = int(r[ci].strip()[-2:])
        year = 2000 + yy
        counts[year] += 1
        names[year].append(r[ni].strip())
    return counts, names


def build():
    counts, names = load()
    series = [counts.get(y, 0) for y in YEARS]
    assert series == [4, 0, 0, 5, 2, 2, 7], series
    assert any("United Fidelity" in n for n in names[2026]), names[2026]
    for n in ("Silicon Valley Bank", "Signature Bank", "First Republic Bank"):
        assert any(n in x for x in names[2023]), n

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.06, 0.15, 0.90, 0.62])
    ax.set_facecolor(CREAM)
    for i, (y, v) in enumerate(zip(YEARS, series)):
        hot = y == 2026
        h = v if v else 0.06
        ax.bar(i, h, width=0.66, color=CORAL if hot else SAND, zorder=3)
        ax.text(i, h + 0.18, str(v), ha="center", va="bottom", fontsize=24 if hot else 20,
                fontweight="bold", color=CORAL if hot else INK)
    ax.set_xticks(range(len(YEARS)))
    ax.set_xticklabels([str(y) for y in YEARS], fontsize=15, color=INK)
    for lab in ax.get_xticklabels():
        if lab.get_text() == "2026":
            lab.set_fontweight("bold")
            lab.set_color(CORAL)
    ax.set_ylim(0, 8.6)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=10)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=GRID, lw=1.2, zorder=2)

    ax.annotate("Included Silicon Valley Bank,\nSignature and First Republic",
                xy=(3, 5.95), xytext=(3, 6.95), ha="center", va="bottom", fontsize=11.5, color=MUTED,
                linespacing=1.35, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.annotate("No. 7: United Fidelity,\nabout $5.9 billion in assets",
                xy=(6 - 0.33, 6.2), xytext=(4.55, 7.35), ha="center", va="bottom", fontsize=12.5,
                color=CORAL, fontweight="bold", linespacing=1.35,
                arrowprops=dict(arrowstyle="-", color=CORAL, lw=0.9))

    fig.text(0.04, 0.955, "Bank Failures Are Back", fontsize=27, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "U.S. bank failures per year. 2026 through Nov. 30.", fontsize=14.5,
             color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.03, "Counts are banks closed in each calendar year. United Fidelity's assets as of "
             "Sept. 30, 2026.\nSource: FDIC Failed Bank List and FDIC press release, Nov. 27, 2026.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"bank-failures-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
