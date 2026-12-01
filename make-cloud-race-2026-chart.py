#!/usr/bin/env python3
"""
make-cloud-race-2026-chart.py  AMZN_EX991_TXT  MSFT_EX991_TXT  GOOGL_EX991_TXT  [outdir]

12/01/26 daily: quarterly cloud revenue, July to September 2026 vs a year earlier, for
AWS, Microsoft Azure and Google Cloud. Recreates a newsletter graphic ("The Cloud Race Is
Tightening"), which is a design brief, not a data source. Every number is parsed from the
companies' own Q3 2026 earnings releases (Exhibit 99.1 of each Item 2.02 Form 8-K on EDGAR),
saved as plain text:
  Amazon    https://www.sec.gov/Archives/edgar/data/1018724/000101872426000038/amzn-20260930xex991.htm
  Microsoft https://www.sec.gov/Archives/edgar/data/789019/000119312526436122/msft-ex99_1.htm
  Alphabet  https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm
Checked 12/01/26: AWS $45,984M (Q3 2025 $33,006M), Azure $33,165M ($22,384M, recast to
Microsoft's fiscal 2027 segments), Google Cloud $30,709M ($15,157M). The graphic had
AWS right and rounded the other two ($33.20B, $30.70B).

Emits BOTH:
  cloud-race-120126.png      plain HB monogram    -> RE email + Agent Hub
  cloud-race-120126-hb.png   monogram + wordmark  -> Harv's sites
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

AMZN, MSFT, GOOGL = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else "."
STAMP = "120126"
CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
SAND = "#d9cbae"
COLORS = {"AWS": "#e07b2a", "Microsoft Azure": "#2f7fc1", "Google Cloud": "#2e9e5b"}


def n(s):
    return int(s.replace(",", "").replace("$", ""))


def half_up(x, places=0):
    q = Decimal(1).scaleb(-places)
    return Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)


def parse():
    a = open(AMZN).read()
    # Segment table: "AWS" header line, then "Net sales | $ | Q3'25 | ... | $ | Q3'26 | ..."
    m = re.search(r"\nAWS \|[ |]*\nNet sales \| \$ \| ([\d,]+) \|[ |]*\$ \| ([\d,]+) \|", a)
    aws25, aws26 = n(m.group(1)), n(m.group(2))
    # Supplemental table, quarters Q2 2025 .. Q3 2026: must agree with the segment table
    assert re.search(r"\| Q2 2025 \| Q3 2025 \| Q4 2025 \| Q1 2026 \| Q2 2026 \| Q3 2026 \|", a)
    row = re.search(r"\nAWS \| \$ \| (.*)", a).group(1)
    q = [n(x) for x in re.findall(r"\d{1,3}(?:,\d{3})+", row)]
    assert (q[1], q[5]) == (aws25, aws26), (q, aws25, aws26)

    m_ = open(MSFT).read()
    i = m_.index("PRODUCT AND SERVICE OFFERINGS REVENUE")
    blk = m_[i:i + 1500]
    yrs = re.findall(r"\b(20\d\d)\b", blk)[:2]
    assert yrs == ["2026", "2025"], yrs
    m2 = re.search(r"Azure\s*\|\s*\|\s*\$([\d,]+)\s*\|\s*\|\s*\$([\d,]+)", blk)
    az26, az25 = n(m2.group(1)), n(m2.group(2))
    assert "Azure revenue increased 48%" in m_

    g = open(GOOGL).read()
    assert re.search(r"Quarter Ended September 30, \|[ |]*\n \| 2025 \| \| 2026", g)
    m3 = re.search(r"\nGoogle Cloud \| ([\d,]+) \|[ |]*([\d,]+) \|", g)
    gc25, gc26 = n(m3.group(1)), n(m3.group(2))
    assert "revenues increased 103% to $30.7 billion" in g
    return {"AWS": (aws25, aws26), "Microsoft Azure": (az25, az26), "Google Cloud": (gc25, gc26)}


def build():
    d = parse()
    assert d == {"AWS": (33006, 45984), "Microsoft Azure": (22384, 33165), "Google Cloud": (15157, 30709)}, d
    growth = {k: half_up((v[1] / v[0] - 1) * 100) for k, v in d.items()}
    assert growth == {"AWS": 39, "Microsoft Azure": 48, "Google Cloud": 103}, growth
    share_az = half_up(d["Microsoft Azure"][1] / d["AWS"][1] * 100)
    share_gc = half_up(d["Google Cloud"][1] / d["AWS"][1] * 100)
    assert (share_az, share_gc) == (72, 67), (share_az, share_gc)
    bil = lambda m: "$" + str(half_up(m / 1000, 2)) + "B"
    assert [bil(v[1]) for v in d.values()] == ["$45.98B", "$33.17B", "$30.71B"]

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.06, 0.17, 0.90, 0.60])
    ax.set_facecolor(CREAM)
    w = 0.36
    names = list(d)
    for i, k in enumerate(names):
        v25, v26 = d[k][0] / 1000, d[k][1] / 1000
        ax.bar(i - w / 2 - 0.01, v25, width=w, color=SAND, zorder=3)
        ax.bar(i + w / 2 + 0.01, v26, width=w, color=COLORS[k], zorder=3)
        ax.text(i - w / 2 - 0.01, v25 + 0.9, bil(d[k][0]), ha="center", va="bottom", fontsize=14,
                color=MUTED)
        ax.text(i + w / 2 + 0.01, v26 + 0.9, bil(d[k][1]), ha="center", va="bottom", fontsize=21,
                fontweight="bold", color=INK)
        ax.text(i + w / 2 + 0.01, v26 - 1.6, "up " + str(growth[k]) + "%", ha="center", va="top",
                fontsize=14.5, fontweight="bold", color="white")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, fontsize=17, color=INK, fontweight="bold")
    ax.set_xlim(-0.6, len(names) - 0.4)
    ax.set_ylim(0, 54)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=12)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=GRID, lw=1.2, zorder=2)

    # direct year labels at the foot of each bar (no legend to decode)
    for i, k in enumerate(names):
        ax.text(i - w / 2 - 0.01, 1.0, "2025", ha="center", va="bottom", fontsize=13, color=INK, alpha=0.75)
        ax.text(i + w / 2 + 0.01, 1.0, "2026", ha="center", va="bottom", fontsize=13, color="white",
                fontweight="bold")

    fig.text(0.04, 0.955, "The Cloud Race Is Tightening", fontsize=27, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.04, 0.893, "Cloud revenue, July to September. Azure is now %s%% of AWS's size and Google Cloud "
             "%s%%, up from 68%% and 46%% a year ago." % (share_az, share_gc), fontsize=14.5, color=MUTED,
             ha="left", va="top")
    fig.text(0.04, 0.03, "Microsoft's July to September quarter is its fiscal Q1 2027. Google Cloud includes "
             "Workspace and TPU systems sales.\nSource: Amazon, Microsoft and Alphabet Q3 2026 earnings releases "
             "(SEC Form 8-K, Oct. 28 to 29, 2026).", fontsize=10.5, color=MUTED, ha="left", va="bottom",
             linespacing=1.45)
    a25 = half_up(d["Microsoft Azure"][0] / d["AWS"][0] * 100)
    g25 = half_up(d["Google Cloud"][0] / d["AWS"][0] * 100)
    assert (a25, g25) == (68, 46), (a25, g25)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"cloud-race-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("wrote", out)
