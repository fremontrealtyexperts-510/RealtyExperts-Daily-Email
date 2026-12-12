#!/usr/bin/env python3.13
"""
make-m2-money-supply-2026-chart.py: "The Money Supply Hit a Record $23.5 Trillion" (Economy).

Recreates Harv's 12/12/26 FRED M2 screenshot (M2SL, 1959 to 2026, recession shading) from the
Federal Reserve's own H.6 release, never from the picture, and adds a growth panel underneath.

    python3.13 make-m2-money-supply-2026-chart.py H6_CSV [OUTDIR]

H6_CSV = the Fed Data Download Program H.6 package (FRED was timing out 12/12/26):
  https://www.federalreserve.gov/datadownload/Output.aspx?rel=H6&series=798e2796917702a5f8423426ba7e6b42
  &lastobs=&from=&to=&filetype=csv&label=include&layout=seriescolumn&type=package
  Column "M2.M" = M2, seasonally adjusted, billions (= FRED M2SL).

Recession shading = NBER business cycle peak to trough months (nber.org/research/data/us-business-cycle-expansions-and-contractions).

Emits m2-121226.png + -hb.png via chart_brand.save_pair.
"""
import csv
import datetime as dt
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

H6 = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."
STAMP = "121226"

CREAM, INK, MUTED, GRID = "#fdf6e8", "#1f2933", "#8a8172", "#e6dcc8"
LINE, SHADE, POS, NEG = "#1f6fb8", "#e9e1d0", "#1f6fb8", "#d64545"

NBER = [((1960, 4), (1961, 2)), ((1969, 12), (1970, 11)), ((1973, 11), (1975, 3)), ((1980, 1), (1980, 7)),
        ((1981, 7), (1982, 11)), ((1990, 7), (1991, 3)), ((2001, 3), (2001, 11)), ((2007, 12), (2009, 6)),
        ((2020, 2), (2020, 4))]


def q1(x):
    return Decimal(str(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def load():
    rows = list(csv.reader(open(H6)))
    hdr = next(r for r in rows if r and r[0] == "Time Period")
    i = hdr.index("M2.M")
    start = rows.index(hdr) + 1
    out = {}
    for r in rows[start:]:
        if len(r) > i and r[i]:
            y, m = map(int, r[0].split("-"))
            out[(y, m)] = Decimal(r[i])
    return out


def build():
    m2 = load()
    keys = sorted(m2)
    assert keys[0] == (1959, 1) and keys[-1] == (2026, 10), (keys[0], keys[-1])
    last = keys[-1]
    yoy = {k: (m2[k] / m2[(k[0] - 1, k[1])] - 1) * 100 for k in keys if (k[0] - 1, k[1]) in m2}

    # the claims, asserted at printed precision
    assert m2[last] == Decimal("23532.8")
    assert str(q1(yoy[last])) == "5.9", yoy[last]
    since = max(k for k in yoy if k < last and yoy[k] >= yoy[last])
    assert since == (2022, 5), since
    pk = max(yoy, key=yoy.get)
    assert pk == (2021, 2) and str(q1(yoy[pk])) == "26.8", (pk, yoy[pk])
    neg = sorted(k for k in yoy if yoy[k] < 0)
    assert neg[0] == (2022, 12) and neg[-1] == (2024, 2) and len(neg) == 15, (neg[0], neg[-1], len(neg))
    assert min(keys) == (1959, 1)    # so "first yearly declines since the series began in 1959" holds
    first23 = min(k for k in keys if m2[k] >= 23000)
    assert first23 == (2026, 6)

    def d(k):
        return dt.date(k[0], k[1], 15)

    fig = plt.figure(figsize=(14.0, 8.6), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.405, 0.80, 0.42])
    ax2 = fig.add_axes([0.075, 0.13, 0.80, 0.20], sharex=ax)
    for a in (ax, ax2):
        a.set_facecolor(CREAM)
        for (p, t) in NBER:
            a.axvspan(dt.date(*p, 1), dt.date(*t, 28), color=SHADE, zorder=0, lw=0)
        for sp in a.spines.values():
            sp.set_visible(False)
        a.set_yticks([])

    xs = [d(k) for k in keys]
    ys = [float(m2[k]) / 1000 for k in keys]
    ax.plot(xs, ys, color=LINE, lw=3.2, zorder=3)
    ax.fill_between(xs, ys, 0, color=LINE, alpha=0.07, zorder=2)
    for yv in (0, 5, 10, 15, 20, 25):
        ax.axhline(yv, color=GRID, lw=1, zorder=1)
        ax.text(dt.date(1957, 6, 1), yv, f"${yv}T" if yv else "0", ha="right", va="center", fontsize=11.5, color=MUTED)
    ax.set_ylim(0, 26.5)
    ax.scatter([xs[-1]], [ys[-1]], s=60, color=LINE, zorder=5)
    ax.text(dt.date(2027, 3, 1), ys[-1], f"${q1(m2[last] / 1000)}\ntrillion\nOct. 2026", fontsize=14, fontweight="bold",
            color=LINE, ha="left", va="center", linespacing=1.15)
    ax.annotate("2020 to 2021: up $4.1 trillion\nin a year (+26.8%)", xy=(dt.date(2020, 9, 1), 18.5),
                xytext=(dt.date(2003, 1, 1), 19.8), fontsize=12, color=INK, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.1))
    ax.text(dt.date(1959, 6, 1), 24.4, "M2 money supply, trillions of dollars", fontsize=13, color=INK,
            fontweight="bold", ha="left", va="center")

    gx = [d(k) for k in sorted(yoy)]
    gy = [float(yoy[k]) for k in sorted(yoy)]
    ax2.fill_between(gx, gy, 0, where=[v >= 0 for v in gy], color=POS, alpha=0.30, lw=0, interpolate=True, zorder=2)
    ax2.fill_between(gx, gy, 0, where=[v < 0 for v in gy], color=NEG, alpha=0.85, lw=0, interpolate=True, zorder=3)
    ax2.plot(gx, gy, color=POS, lw=1.4, zorder=3)
    ax2.axhline(0, color="#5b5446", lw=1.2, zorder=4)
    for yv in (-10, 10, 20, 30):
        ax2.axhline(yv, color=GRID, lw=1, zorder=1)
    for yv in (-10, 0, 10, 20, 30):
        ax2.text(dt.date(1957, 6, 1), yv, (f"+{yv}%" if yv > 0 else f"\u2212{abs(yv)}%") if yv else "0", ha="right", va="center", fontsize=11, color=MUTED)
    ax2.set_ylim(-12, 31)
    ax2.text(dt.date(1959, 6, 1), 27.5, "Change from a year earlier", fontsize=12.5, color=INK, fontweight="bold",
             ha="left", va="center")
    ax2.annotate("2023: the first yearly\ndeclines on record", xy=(dt.date(2023, 4, 1), -3.5),
                 xytext=(dt.date(2012, 6, 1), -7.6), fontsize=11.5, color=NEG, ha="center", va="center", zorder=6,
                 bbox=dict(boxstyle="round,pad=0.25", fc=CREAM, ec="none"),
                 arrowprops=dict(arrowstyle="-", color=NEG, lw=1.0))
    ax2.text(dt.date(2027, 3, 1), float(yoy[last]), f"+{q1(yoy[last])}%", fontsize=14, fontweight="bold", color=LINE,
             ha="left", va="center")

    ticks = [dt.date(y, 1, 1) for y in range(1960, 2030, 10)]
    ax2.set_xticks(ticks)
    ax2.set_xticklabels([str(t.year) for t in ticks], fontsize=12.5, color=INK)
    ax2.tick_params(axis="x", length=0, pad=8)
    plt.setp(ax.get_xticklabels(), visible=False)
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(dt.date(1959, 1, 1), dt.date(2026, 12, 31))

    fig.text(0.05, 0.96, "The Money Supply Hit a Record $23.5 Trillion", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.902, "M2 grew 5.9% in the year to October, the fastest since May 2022. Faster money growth can "
             "keep prices rising.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.05, 0.022, "M2, seasonally adjusted, monthly, January 1959 to October 2026. Shaded: U.S. recessions (NBER).\n"
             "Sources: Federal Reserve Board, H.6 Money Stock Measures (Data Download Program); National Bureau of "
             "Economic Research.", fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    print("M2", m2[last], "yoy", q1(yoy[last]), "since", since, "peak", pk, q1(yoy[pk]), "neg", neg[0], neg[-1], len(neg))
    print("2020-02 to 2021-02 dollars", m2[(2021, 2)] - m2[(2020, 2)])
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"m2-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
