#!/usr/bin/env python3.13
"""
make-cpi-yoy-headline-core-nov2026-chart.py: "Prices Rose 3.7% From a Year Earlier; Core 2.9%" (Economy).

Recreates Harv's 12/12/26 graphic (BLS CPI, all items vs core, 12 month change, Jan 2022 to Nov 2026)
from the BLS file, never from the picture.

    python3.13 make-cpi-yoy-headline-core-nov2026-chart.py BLS_JSON [OUTDIR]

BLS_JSON = POST api.bls.gov/publicAPI/v1/timeseries/data/ with
  {"seriesid":["CUUR0000SA0","CUUR0000SA0L1E"],"startyear":"2021","endyear":"2026"}
  (bls.gov pages 403 curl; the API is fine)

★ The supplied graphic drew one unbroken line. BLS published NO October 2025 index (the federal
shutdown, value "-"), so October 2025 AND October 2026 have no 12 month change. Ours leaves those
two months as visible gaps, bridged with a faint dotted line, and says so in the footnote.

Emits cpi-yoy-121226.png + -hb.png via chart_brand.save_pair.
"""
import datetime as dt
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

BLS = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "121226"

CREAM, INK, MUTED, GRID = "#fdf6e8", "#1f2933", "#8a8172", "#e6dcc8"
HEAD, CORE = "#1f8fb8", "#b07a12"          # teal blue = all items, amber = core (the graphic's pairing)


def series(d, sid):
    for s in d["Results"]["series"]:
        if s["seriesID"] == sid:
            return {(int(r["year"]), int(r["period"][1:])): r["value"]
                    for r in s["data"] if r["period"].startswith("M") and r["period"] != "M13"}
    raise KeyError(sid)


def yoy(s, y, m):
    a, b = s.get((y, m)), s.get((y - 1, m))
    if a in (None, "-") or b in (None, "-"):
        return None
    return ((Decimal(a) / Decimal(b) - 1) * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def build():
    d = json.load(open(BLS))
    h, c = series(d, "CUUR0000SA0"), series(d, "CUUR0000SA0L1E")
    assert h[(2025, 10)] == "-" and c[(2025, 10)] == "-", "October 2025 is expected to be missing (shutdown)"

    months = [(y, m) for y in range(2022, 2027) for m in range(1, 13) if (y, m) <= (2026, 11)]
    H = [yoy(h, y, m) for y, m in months]
    C = [yoy(c, y, m) for y, m in months]
    gaps = [ym for ym, v in zip(months, H) if v is None]
    assert gaps == [(2025, 10), (2026, 10)], gaps

    # the claims the art makes, asserted at printed precision
    assert (str(H[-1]), str(C[-1])) == ("3.7", "2.9"), (H[-1], C[-1])
    peak_i = max(range(len(H)), key=lambda i: H[i] or 0)
    assert months[peak_i] == (2022, 6) and str(H[peak_i]) == "9.1"
    low_i = min((i for i in range(len(H)) if H[i] is not None), key=lambda i: H[i])
    assert months[low_i] == (2025, 4) and str(H[low_i]) == "2.3", (months[low_i], H[low_i])
    hi26 = max((i for i, ym in enumerate(months) if ym[0] == 2026 and H[i] is not None), key=lambda i: H[i])
    assert months[hi26] == (2026, 5) and str(H[hi26]) == "4.2"
    core_pk = max(range(len(C)), key=lambda i: C[i] or 0)
    assert months[core_pk] == (2022, 9) and str(C[core_pk]) == "6.6"
    # core 2.9 = highest since September 2025 (3.0)
    prev_hi = max(i for i in range(len(C) - 1) if C[i] is not None and C[i] > C[-1])
    assert months[prev_hi] == (2025, 9), months[prev_hi]

    xs = [dt.date(y, m, 15) for y, m in months]
    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.065, 0.15, 0.78, 0.62])
    ax.set_facecolor(CREAM)

    def runs(vals):
        cur = []
        for x, v in zip(xs, vals):
            if v is None:
                if cur:
                    yield cur
                cur = []
            else:
                cur.append((x, float(v)))
        if cur:
            yield cur

    for vals, col in ((H, HEAD), (C, CORE)):
        segs = list(runs(vals))
        for seg in segs:
            ax.plot([p[0] for p in seg], [p[1] for p in seg], color=col, lw=3.6, solid_capstyle="round", zorder=3)
        for a, b in zip(segs, segs[1:]):      # faint dotted bridge across each missing month
            ax.plot([a[-1][0], b[0][0]], [a[-1][1], b[0][1]], color=col, lw=2.0, ls=(0, (1, 2.2)), alpha=0.6, zorder=2)

    ax.axhline(2.0, color="#5b5446", lw=1.3, ls="--", zorder=1)
    ax.text(dt.date(2022, 1, 20), 2.08, "Fed target: 2%", fontsize=11.5, color="#5b5446", ha="left", va="bottom")

    # annotations
    px, py = xs[peak_i], float(H[peak_i])
    ax.annotate(f"{H[peak_i]}%  June 2022 peak", xy=(px, py), xytext=(dt.date(2022, 11, 1), 9.15),
                fontsize=12.5, color=HEAD, fontweight="bold", va="center",
                arrowprops=dict(arrowstyle="-", color=HEAD, lw=1.2))
    ax.annotate(f"{H[hi26]}% in May", xy=(xs[hi26], float(H[hi26])), xytext=(dt.date(2025, 11, 1), 5.15),
                fontsize=12, color=HEAD, fontweight="bold", ha="center",
                arrowprops=dict(arrowstyle="-", color=HEAD, lw=1.2))
    for gx, gy in ((dt.date(2025, 10, 15), 2.8), (dt.date(2026, 10, 15), 2.75)):
        ax.annotate("", xy=(gx, gy), xytext=(dt.date(2025, 4, 1), 1.45),
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.0))
    ax.text(dt.date(2025, 4, 1), 1.25, "No October 2025 index (shutdown),\nso no reading for either October",
            fontsize=10.5, color=MUTED, ha="center", va="top", linespacing=1.25)

    # end labels
    end = xs[-1]
    ax.scatter([end], [float(H[-1])], s=60, color=HEAD, zorder=5)
    ax.scatter([end], [float(C[-1])], s=60, color=CORE, zorder=5)
    lx = dt.date(2027, 1, 10)
    ax.text(lx, float(H[-1]) + 0.12, f"All items {H[-1]}%", fontsize=15, fontweight="bold", color=HEAD, va="center")
    ax.text(lx, float(C[-1]) - 0.12, f"Core {C[-1]}%", fontsize=15, fontweight="bold", color=CORE, va="center")
    ax.text(lx, float(C[-1]) - 0.45, "excludes food\nand energy", fontsize=11, color=CORE, va="top", linespacing=1.2)

    ax.set_ylim(0.2, 10.0)
    ax.set_xlim(dt.date(2021, 12, 1), dt.date(2026, 12, 31))
    for yv in (2, 4, 6, 8, 10):
        if yv != 2:
            ax.axhline(yv, color=GRID, lw=1, zorder=0)
        ax.text(dt.date(2021, 11, 20), yv, f"{yv}%", ha="right", va="center", fontsize=11.5, color=MUTED)
    ax.set_yticks([])
    ticks = [dt.date(y, 1, 15) for y in range(2022, 2027)]
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(t.year) for t in ticks], fontsize=12.5, color=INK)
    ax.tick_params(axis="x", length=0, pad=8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.spines["bottom"].set_visible(True)
    ax.spines["bottom"].set_color("#5b5446")
    ax.set_clip_on(False)

    fig.text(0.05, 0.955, "Prices Rose 3.7% From a Year Earlier in November", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, "Core prices, which leave out food and energy, rose 2.9%, the most since September 2025. "
             "Still well above the Fed's 2% goal.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.065, 0.80, "Change in consumer prices from a year earlier", fontsize=13.5, color=INK,
             fontweight="bold", ha="left", va="bottom")
    fig.text(0.05, 0.025, "CPI for all urban consumers, not seasonally adjusted, 12 month change. Dotted: October 2025 and "
             "October 2026 have no reading.\n"
             "Source: U.S. Bureau of Labor Statistics, Consumer Price Index (released December 10, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    print("headline", [str(v) for v in H[-6:]], "core", [str(v) for v in C[-6:]])
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"cpi-yoy-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
