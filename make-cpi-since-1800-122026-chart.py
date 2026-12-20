#!/usr/bin/env python3
"""
make-cpi-since-1800-122026-chart.py  MPLS_FED_CPI_HTML  [outdir]

12/20/26 daily (Economy section). Recreates the supplied graphic "Consumer Price
Index, United States, 1775-2012 (level, 1775=1)" (BLS, Historical Statistics of
the United States, Reinhart and Rogoff) from a public series we can cite and
carry to 2025: the Minneapolis Fed's table "Consumer Price Index, 1800-".

DATA (every value is read from the file, never typed):
  MPLS_FED_CPI_HTML  minneapolisfed.org/about-us/monetary-policy/inflation-calculator/
                     consumer-price-index-1800- (1967 = 100, annual averages).
                     1800 to 1851 Vermont farmers' prices paid, 1851 to 1890 Hoover,
                     1890 to 1912 Rees, 1913 to 1977 CPI, 1978 on CPI-U.
We plot the level with 1800 = 1, read as "what $1 of 1800 stuff cost". The
supplied graphic starts in 1775; the 1775 to 1799 years are not in this table,
so we start in 1800 and say so.

Emits BOTH:
  cpi-since-1800-122026.png      plain HB monogram    -> RE email + Agent Hub
  cpi-since-1800-122026-hb.png   monogram + wordmark  -> Harv's sites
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
STAMP = "122026"

CREAM = "#fdf6e8"
INK = "#1f2933"
MUTED = "#8a8172"
GRID = "#e6dcc8"
GREEN = "#16a34a"
LINE = "#2f6f9f"
CORAL = "#e2574c"
GOLD = "#e0a526"


def q(x, p="0.01"):
    return Decimal(repr(x)).quantize(Decimal(p), rounding=ROUND_HALF_UP)


def load():
    t = open(SRC, encoding="utf-8", errors="replace").read()
    assert "1967" in t and "Vermont" in t
    d = {}
    for rr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", rr)]
        if cells and re.fullmatch(r"\d{4}", cells[0]):
            d[int(cells[0])] = float(cells[1].replace(",", ""))
    assert min(d) == 1800 and max(d) == 2025 and len(d) == 226, (min(d), max(d), len(d))
    return d


def build():
    d = load()
    base = d[1800]
    lvl = {y: v / base for y, v in d.items()}
    before = d[1971] / d[1800]
    after = d[2025] / d[1971]
    assert q(before, "0.1") == Decimal("2.4") and q(after, "0.1") == Decimal("7.9"), (before, after)
    assert q(lvl[1900]) == Decimal("0.49") and q(lvl[1971]) == Decimal("2.39") and q(lvl[2025]) == Decimal("18.97")
    falls_since_1971 = [y for y in range(1972, 2026) if d[y] < d[y - 1]]
    assert falls_since_1971 == [2009], falls_since_1971
    falls_before = sum(1 for y in range(1801, 1972) if d[y] < d[y - 1])

    yrs = sorted(lvl)
    fig = plt.figure(figsize=(14.0, 8.6), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.075, 0.13, 0.88, 0.60])
    ax.set_facecolor(CREAM)
    pre = [y for y in yrs if y <= 1971]
    post = [y for y in yrs if y >= 1971]
    ax.plot(pre, [lvl[y] for y in pre], color=LINE, lw=3.2, zorder=3, solid_capstyle="round")
    ax.plot(post, [lvl[y] for y in post], color=CORAL, lw=3.6, zorder=3, solid_capstyle="round")

    for y, lab, ytxt in [(1913, "1913\nFederal Reserve founded,\nmodern CPI begins", 7.4),
                         (1971, "1971\nDollar's gold link for\nforeign governments ends", 20.6)]:
        ax.axvline(y, color=MUTED, lw=1.2, ls=(0, (4, 3)), zorder=2)
        ax.text(y - 2, ytxt, lab, ha="right", va="top", fontsize=12.5, color=INK, linespacing=1.3)

    # level callouts
    ax.scatter([1900, 1971, 2025], [lvl[1900], lvl[1971], lvl[2025]], s=60, color=INK, zorder=5)
    ax.text(1900, lvl[1900] + 1.0, f"1900: {q(lvl[1900])*100:.0f}\u00a2", ha="center", va="bottom",
            fontsize=13.5, fontweight="bold", color=LINE)
    ax.text(1971 + 3, lvl[1971] - 0.2, f"1971: \\${q(lvl[1971])}", ha="left", va="top",
            fontsize=13.5, fontweight="bold", color=INK)
    ax.text(2025 - 2, lvl[2025] + 0.3, f"2025: \\${q(lvl[2025])}", ha="right", va="bottom",
            fontsize=15, fontweight="bold", color=CORAL)

    # the two eras
    ax.text(1862, 10.0, f"1800 to 1971\nprices rose {q(before, '0.1')}x in 171 years,\n"
            f"falling in {falls_before} of those years", ha="center", va="center", fontsize=14, color=LINE,
            fontweight="bold", linespacing=1.35)
    ax.text(2004, 4.3, f"1971 to 2025\nup {q(after, '0.1')}x in 54 years,\nfalling in one (2009)",
            ha="center", va="center", fontsize=14, color=CORAL, fontweight="bold", linespacing=1.35)

    ax.set_xlim(1798, 2030)
    ax.set_ylim(0, 21)
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_yticklabels(["\\$0", "\\$5", "\\$10", "\\$15", "\\$20"], fontsize=12, color=MUTED)
    ax.set_xticks(list(range(1800, 2030, 25)))
    ax.tick_params(axis="x", labelsize=12, colors=MUTED)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="y", color=GRID, lw=1, zorder=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color=INK, lw=1.2, zorder=2)

    fig.text(0.04, 0.955, "Prices Rose 2.4x in 171 Years. Then 7.9x in 54.",
             fontsize=29, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.893, "What \\$1 of everyday stuff from 1800 cost in later years, U.S. consumer prices "
             "(annual average).", fontsize=15.5, color=MUTED, ha="left", va="top")
    fig.text(0.04, 0.848, "Fun fact: it got cheaper first. The 1800 dollar's worth cost 49 cents by 1900.",
             fontsize=15.5, color=INK, ha="left", va="top", style="italic")
    fig.text(0.04, 0.03,
             "Data: Federal Reserve Bank of Minneapolis, Consumer Price Index, 1800 to present (BLS CPI from 1913, "
             "CPI-U from 1978; earlier years are historical\nestimates compiled by the BLS). Annual averages, 1800 "
             "through 2025.",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig, before, after, lvl


if __name__ == "__main__":
    fig, before, after, lvl = build()
    out = os.path.join(OUTDIR, f"cpi-since-1800-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
    print("1800->1971 x%.3f  1971->2025 x%.3f  1900 %.3f  2025 %.3f" % (before, after, lvl[1900], lvl[2025]))
