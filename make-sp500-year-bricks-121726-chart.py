#!/usr/bin/env python3
"""
make-sp500-year-bricks-121726-chart.py  DAMODARAN_HTML  SP500TR_DAILY_JSON  [outdir]

12/17/26 daily (Stocks section). A creative redo of the supplied table
"S&P 500: Total Returns (1928 - 2026 YTD)": every calendar year becomes one
brick, stacked into 10 point piles, so the shape of a century shows at a glance.

DATA (every value is read from the files, never typed):
  DAMODARAN_HTML      NYU Stern, Aswath Damodaran, histretSP.html
                      ("S&P 500 (includes dividends)"), used for 1928 to 1987.
  SP500TR_DAILY_JSON  Yahoo Finance chart API dump of ^SP500TR (S&P 500 Total
                      Return index) daily closes, Jan. 4, 1988 onward, used for
                      1988 to 2025 and for 2026 through the Dec. 16 close.
1988 needs the Dec. 31, 1987 base, which the Yahoo series does not carry: the
index was based at the S&P 500's 1987 close, 247.08 (its Jan. 4, 1988 value of
256.02 sits next to the price index's 255.94), which gives 16.61%, the official
figure and the supplied table's 16.6%.

CHECKED against the supplied table: all 98 full years match at one decimal
except 1984, where Damodaran prints 6.15% (two decimals) and the table shows
6.1%: a rounding tie in the published value, not a different number. The table's
"2026 +1.8% YTD through Dec 15" equals our 1.83%. We plot 2026 through Dec. 16
(3.03%).

Emits BOTH:
  sp500-year-bricks-121726.png      plain HB monogram    -> RE email + Agent Hub
  sp500-year-bricks-121726-hb.png   monogram + wordmark  -> Harv's sites
"""
import datetime
import html
import json
import math
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

DAM, TRJ = sys.argv[1], sys.argv[2]
OUTDIR = sys.argv[3] if len(sys.argv) > 3 else "."
STAMP = "121726"
ET = ZoneInfo("America/New_York")

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GREEN = "#2f7d4f"
CORAL = "#e2574c"
GOLD = "#e0a526"
MINUS = "−"

SUPPLIED = {
    1928: 43.8, 1929: -8.3, 1930: -25.1, 1931: -43.8, 1932: -8.6, 1933: 50.0, 1934: -1.2, 1935: 46.7, 1936: 31.9,
    1937: -35.3, 1938: 29.3, 1939: -1.1, 1940: -10.7, 1941: -12.8, 1942: 19.2, 1943: 25.1, 1944: 19.0, 1945: 35.8,
    1946: -8.4, 1947: 5.2, 1948: 5.7, 1949: 18.3, 1950: 30.8, 1951: 23.7, 1952: 18.2, 1953: -1.2, 1954: 52.6,
    1955: 32.6, 1956: 7.4, 1957: -10.5, 1958: 43.7, 1959: 12.1, 1960: 0.3, 1961: 26.6, 1962: -8.8, 1963: 22.6,
    1964: 16.4, 1965: 12.4, 1966: -10.0, 1967: 23.8, 1968: 10.8, 1969: -8.2, 1970: 3.6, 1971: 14.2, 1972: 18.8,
    1973: -14.3, 1974: -25.9, 1975: 37.0, 1976: 23.8, 1977: -7.0, 1978: 6.5, 1979: 18.5, 1980: 31.7, 1981: -4.7,
    1982: 20.4, 1983: 22.3, 1984: 6.1, 1985: 31.2, 1986: 18.5, 1987: 5.8, 1988: 16.6, 1989: 31.7, 1990: -3.1,
    1991: 30.5, 1992: 7.6, 1993: 10.1, 1994: 1.3, 1995: 37.6, 1996: 23.0, 1997: 33.4, 1998: 28.6, 1999: 21.0,
    2000: -9.1, 2001: -11.9, 2002: -22.1, 2003: 28.7, 2004: 10.9, 2005: 4.9, 2006: 15.8, 2007: 5.5, 2008: -37.0,
    2009: 26.5, 2010: 15.1, 2011: 2.1, 2012: 16.0, 2013: 32.4, 2014: 13.7, 2015: 1.4, 2016: 12.0, 2017: 21.8,
    2018: -4.4, 2019: 31.5, 2020: 18.4, 2021: 28.7, 2022: -18.1, 2023: 26.3, 2024: 25.0, 2025: 17.9}


def r1(x):
    return float(Decimal(repr(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def load():
    t = open(DAM, encoding="latin-1").read()
    dam = {}
    for rr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", rr)]
        if cells and re.fullmatch(r"\d{4}", cells[0]):
            dam[int(cells[0])] = float(cells[1].replace("%", ""))
    r = json.load(open(TRJ))
    rows = [(datetime.datetime.fromtimestamp(ts, ET).date(), c)
            for ts, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c]
    byd = dict(rows)
    assert rows[0][0] == datetime.date(1988, 1, 4)
    ye = {}
    for d, c in rows:
        if d <= datetime.date(2026, 12, 16):
            ye[d.year] = c
    ret = {y: dam[y] for y in range(1928, 1988)}
    ret[1988] = (ye[1988] / 247.08 - 1) * 100
    for y in range(1989, 2026):
        ret[y] = (ye[y] / ye[y - 1] - 1) * 100
    ytd15 = (byd[datetime.date(2026, 12, 15)] / ye[2025] - 1) * 100
    ytd16 = (byd[datetime.date(2026, 12, 16)] / ye[2025] - 1) * 100
    # the supplied table, cell by cell
    bad = [y for y in SUPPLIED if r1(ret[y]) != SUPPLIED[y]]
    assert bad == [1984], bad
    assert dam[1984] == 6.15 and abs(Decimal("6.15") - Decimal(str(SUPPLIED[1984]))) == Decimal("0.05")
    assert r1(ytd15) == 1.8 and r1(ytd16) == 3.0, (ytd15, ytd16)
    return ret, ytd16


def build():
    ret, ytd = load()
    vals = [ret[y] for y in range(1928, 2026)]
    n = len(vals)
    up = sum(v > 0 for v in vals)
    mean = sum(vals) / n
    near = [y for y in range(1928, 2026) if abs(ret[y] - mean) <= 2]
    assert (n, up, n - up) == (98, 72, 26)
    assert r1(mean) == 11.9 and len(near) == 7, (mean, near)
    worst = min(ret, key=ret.get)
    best = max(ret, key=ret.get)
    assert (worst, best) == (1931, 1954)

    piles = {}
    for y in range(1928, 2026):
        piles.setdefault(math.floor(ret[y] / 10), []).append(y)
    assert sorted(piles) == list(range(-5, 6))
    assert max(len(v) for v in piles.values()) == 22
    cols = list(range(-5, 6))

    fig = plt.figure(figsize=(14.0, 10.2), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.035, 0.155, 0.93, 0.62])
    ax.set_facecolor(CREAM)
    bw, bh = 0.86, 0.80
    for i, b in enumerate(cols):
        years = sorted(piles[b])
        for j, y in enumerate(years):
            fc = CORAL if ret[y] < 0 else GREEN
            ax.add_patch(FancyBboxPatch((i - bw / 2, j + (1 - bh) / 2), bw, bh,
                                        boxstyle="round,pad=0,rounding_size=0.12", facecolor=fc,
                                        edgecolor="none", zorder=3))
            ax.text(i, j + 0.5, str(y), ha="center", va="center", fontsize=11.5, fontweight="bold",
                    color="white", zorder=4)
        top = len(years)
        if b == 0:   # 2026 so far sits on its pile, in gold
            ax.add_patch(FancyBboxPatch((i - bw / 2, top + (1 - bh) / 2), bw, bh,
                                        boxstyle="round,pad=0,rounding_size=0.12", facecolor=GOLD,
                                        edgecolor=INK, linewidth=1.6, zorder=3))
            ax.text(i, top + 0.5, "2026*", ha="center", va="center", fontsize=11.5, fontweight="bold",
                    color=INK, zorder=4)
            top += 1
        ax.text(i, top + 0.25, f"{len(years)}", ha="center", va="bottom", fontsize=12.5,
                fontweight="bold", color=MUTED)

    # callouts sit directly above the pile they describe (each is that pile's top brick)
    assert sorted(piles[-4])[-1] == 2008 and piles[-5] == [1931] and piles[5] == [1954]
    ax.text(-0.06, 2.3, f"Worst year\n1931: {MINUS}{abs(ret[1931]):.1f}%", ha="center", va="bottom", fontsize=12,
            fontweight="bold", color=CORAL, linespacing=1.25)
    ax.text(1.08, 3.0, f"2008\n{MINUS}{abs(ret[2008]):.1f}%", ha="center", va="bottom", fontsize=12,
            fontweight="bold", color=CORAL, linespacing=1.25)
    ax.text(10, 2.3, f"Best year\n1954: +{ret[1954]:.1f}%", ha="center", va="bottom", fontsize=12,
            fontweight="bold", color=GREEN, linespacing=1.25)
    i26 = cols.index(0)
    ax.annotate(f"2026 so far: +{ytd:.1f}%", xy=(i26 - bw / 2, len(piles[0]) + 0.5), xytext=(3.1, 17.6),
                fontsize=13, fontweight="bold", color=INK, ha="center", va="center", zorder=5,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, shrinkA=4, shrinkB=2))

    ax.axvline(4.5, color=MUTED, lw=1.4, ls=(0, (5, 4)), zorder=1)
    ax.text(1.6, 10.0, f"DOWN YEARS: {n - up}", ha="center", va="center", fontsize=15, fontweight="bold", color=CORAL)
    ax.text(9.55, 17.0, f"UP YEARS: {up}", ha="center", va="center", fontsize=15, fontweight="bold", color=GREEN)

    def lab(b):
        lo, hi = b * 10, b * 10 + 10
        f = lambda v: f"{MINUS}{abs(v)}" if v < 0 else f"{v}"
        return f"{f(lo)} to\n{f(hi)}%"
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([lab(b) for b in cols], fontsize=12, color=INK, fontweight="bold")
    ax.tick_params(axis="x", length=0, pad=6)
    ax.set_yticks([])
    ax.set_xlim(-0.6, len(cols) - 0.4)
    ax.set_ylim(0, 23.2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=INK, lw=1.2, zorder=2)

    fig.text(0.035, 0.965, "Every S&P 500 Year Since 1928, One Brick Each", fontsize=27, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.035, 0.912, "Total return with dividends, each calendar year sorted into 10 point piles. "
             f"Up years beat down years {up} to {n - up}.", fontsize=14, color=MUTED, ha="left", va="top")
    fig.text(0.035, 0.872, f"The average year returned +{mean:.1f}%. Only {len(near)} of {n} years actually landed "
             "within 2 points of it. The market does not do average.", fontsize=14, color=INK,
             ha="left", va="top", style="italic")
    fig.text(0.035, 0.03,
             "*2026 through the Dec. 16 close. Sources: 1928 to 1987, NYU Stern (Aswath Damodaran), S&P 500 with dividends; "
             "1988 to 2026, S&P 500 Total Return index\n(Yahoo Finance), each year's last close. Piles use the unrounded return, "
             f"so 1966 ({MINUS}9.97%) sits in the {MINUS}10 to 0% pile and 1933 (+49.98%) in the 40 to 50% pile.",
             fontsize=10.2, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, ret, ytd, mean, near, piles


if __name__ == "__main__":
    fig, ret, ytd, mean, near, piles = build()
    out = os.path.join(OUTDIR, f"sp500-year-bricks-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("mean %.2f near %s ytd %.2f" % (mean, near, ytd))
    print({k * 10: len(v) for k, v in sorted(piles.items())})
