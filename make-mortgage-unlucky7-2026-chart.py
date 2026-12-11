#!/usr/bin/env python3.13
"""
make-mortgage-unlucky7-2026-chart.py: "Unlucky Number 7" (Real Estate).

Recreates Harv's 12/11/26 Market Briefs graphic "Mortgage Rates Won't Quit 7%" from
Freddie Mac's own file, and keeps it LOCAL with a Fremont payment callout.

The supplied graphic ended its Freddie Mac weekly line on a 7.33% point that was
really Mortgage News Daily's Dec. 10 DAILY rate (its footnote said so). Two series,
one line. Here the line is Freddie Mac only (last point 7.23%, Dec. 10), and MND's
daily rate is a separate, labeled marker.

    python3.13 make-mortgage-unlucky7-2026-chart.py PMMS_CSV MND_HTML LIVE_INVENTORY_JSON [OUTDIR]

PMMS_CSV            = https://www.freddiemac.com/pmms/docs/PMMS_history.csv
MND_HTML            = https://www.mortgagenewsdaily.com/mortgage-rates/mnd (browser UA)
LIVE_INVENTORY_JSON = today's live-inventory.json (Fremont median on market list price)

Emits mortgage-unlucky7-121126.png + -hb.png via chart_brand.save_pair.
"""
import csv
import datetime as dt
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart_brand import save_pair

PMMS, MND, LIVE = sys.argv[1], sys.argv[2], sys.argv[3]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else "."
STAMP = "121126"

CREAM, INK, MUTED, GRID = "#fdf6e8", "#1f2933", "#8a8172", "#e6dcc8"
LINE, RED, ORANGE, SHADE = "#1f5fbf", "#c8323f", "#e0702a", "#f3e2d3"


def pmms():
    out = []
    for r in csv.reader(open(PMMS)):
        try:
            d = dt.datetime.strptime(r[0], "%m/%d/%Y").date()
        except ValueError:
            continue
        if r[1]:
            out.append((d, Decimal(r[1])))
    return out


def mnd():
    t = re.sub(r"<[^>]+>", " ", open(MND).read())
    t = re.sub(r"\s+", " ", t.replace("&#x2B;", "+"))
    m = re.search(r"30 Yr\. Fixed (\d\.\d\d)% ([+-]\d\.\d\d)% ([+-]\d\.\d\d)% ([+-]\d\.\d\d)% ([+-]\d\.\d\d)%", t)
    upd = re.search(r"Last Updated: (\d\d/\d\d/\d\d)", t)
    rate, one_year = Decimal(m.group(1)), Decimal(m.group(5))
    return rate, rate - one_year, dt.datetime.strptime(upd.group(1), "%m/%d/%y").date()


def pmt(loan, rate):
    r = float(rate) / 1200
    return loan * r / (1 - (1 + r) ** -360)


def build():
    rows = pmms()
    y26 = [(d, v) for d, v in rows if d.year == 2026]
    last_d, last_v = y26[-1]
    streak = 0
    for _, v in reversed(y26):
        if v > 7:
            streak += 1
        else:
            break
    start_streak = y26[-streak][0]
    yago = [v for d, v in rows if d == dt.date(2025, 12, 11)][0]
    # what the supplied graphic printed
    assert y26[0] == (dt.date(2026, 1, 8), Decimal("6.16")), y26[0]
    assert streak == 12 and start_streak == dt.date(2026, 9, 24), (streak, start_streak)
    assert last_d == dt.date(2026, 12, 10) and last_v == Decimal("7.23"), (last_d, last_v)
    assert yago == Decimal("6.22")

    m_rate, m_yago, m_date = mnd()
    fremont = json.load(open(LIVE))["cities"]["Fremont"]["market"]["medianPrice"]
    loan = fremont * 0.8
    p_now, p_then = pmt(loan, m_rate), pmt(loan, m_yago)
    diff = round(p_now) - round(p_then)
    print(f"Freddie {last_d} {last_v} streak {streak} from {start_streak}; MND {m_date} {m_rate} (year ago {m_yago});"
          f" Fremont ${fremont:,} -> ${round(p_now):,} vs ${round(p_then):,} = +${diff:,}/mo")

    fig = plt.figure(figsize=(14.0, 7.9), dpi=100)
    fig.patch.set_facecolor(CREAM)
    ax = fig.add_axes([0.07, 0.15, 0.80, 0.62])
    ax.set_facecolor(CREAM)
    xs = [d.toordinal() for d, _ in y26]
    ys = [float(v) for _, v in y26]
    x0, x1 = xs[0] - 6, dt.date(2026, 12, 31).toordinal() + 4
    # streak shading
    ax.add_patch(patches.Rectangle((start_streak.toordinal() - 3.5, 5.75), last_d.toordinal() - start_streak.toordinal() + 7,
                                   1.95, color=SHADE, zorder=0, lw=0))
    ax.text((start_streak.toordinal() + last_d.toordinal()) / 2, 6.86, f"{streak} STRAIGHT WEEKS\nABOVE 7%",
            ha="center", va="top", fontsize=14, fontweight="bold", color=ORANGE, linespacing=1.25, zorder=5)
    ax.fill_between(xs, ys, 5.75, color=LINE, alpha=0.08, zorder=1)
    ax.plot(xs, ys, color=LINE, lw=3, zorder=3)
    ax.axhline(7.0, color=ORANGE, lw=2, ls=(0, (6, 4)), zorder=2)
    ax.text(x0 - 1, 7.0, "7.0%", ha="right", va="center", fontsize=13, color=ORANGE, fontweight="bold")
    for yv in (6.0, 6.5, 7.5):
        ax.axhline(yv, color=GRID, lw=1, ls="--", zorder=0)
        ax.text(x0 - 1, yv, f"{yv:.1f}%", ha="right", va="center", fontsize=11.5, color=MUTED)
    # endpoints
    ax.scatter([xs[0]], [ys[0]], s=70, color=LINE, zorder=4)
    ax.text(xs[0] + 2, ys[0] + 0.07, f"{y26[0][1]}%", ha="left", va="bottom", fontsize=14, fontweight="bold", color=INK)
    ax.scatter([xs[-1]], [ys[-1]], s=110, color="white", edgecolor=LINE, lw=3, zorder=5)
    ax.text(xs[-1] + 5, ys[-1] - 0.03, f"{last_v}%", ha="left", va="top", fontsize=15, fontweight="bold", color=LINE)
    ax.text(xs[-1] + 5, ys[-1] - 0.13, f"Freddie Mac, {last_d.strftime('%b.')} {last_d.day}", ha="left", va="top",
            fontsize=10.5, color=MUTED)
    mx = m_date.toordinal()
    ax.scatter([mx], [float(m_rate)], s=150, marker="D", color=RED, zorder=6)
    ax.text(mx + 5, float(m_rate) + 0.03, f"{m_rate}%", ha="left", va="bottom", fontsize=15, fontweight="bold", color=RED)
    ax.text(mx + 5, float(m_rate) + 0.16, f"Mortgage News Daily, {m_date.strftime('%b.')} {m_date.day}", ha="left",
            va="bottom", fontsize=10.5, color=MUTED)
    for m in range(1, 13):
        d = dt.date(2026, m, 15).toordinal()
        ax.text(d, 5.71, dt.date(2026, m, 1).strftime("%b"), ha="center", va="top", fontsize=12.5, color=INK)
    ax.set_xlim(x0, x1 + 40)
    ax.set_ylim(5.75, 7.7)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    # local callout, top left (rates were low there, so it is empty)
    bx = fig.add_axes([0.105, 0.568, 0.36, 0.212])
    bx.set_xlim(0, 1); bx.set_ylim(0, 1); bx.axis("off")
    bx.add_patch(patches.FancyBboxPatch((0.0, 0.0), 1, 1, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc="white", ec="#e4d6bd", lw=1.5, transform=bx.transAxes))
    bx.text(0.05, 0.86, "Fremont's unlucky 7", fontsize=15, fontweight="bold", color=INK, va="center")
    bx.text(0.05, 0.66, f"Median list price ${fremont:,}, 20% down,", fontsize=12, color=MUTED, va="center")
    bx.text(0.05, 0.53, "principal and interest per month:", fontsize=12, color=MUTED, va="center")
    bx.text(0.05, 0.27, f"${round(p_now):,}", fontsize=25, fontweight="bold", color=RED, va="center")
    bx.text(0.05, 0.10, f"at {m_rate}% today", fontsize=11, color=MUTED, va="center")
    bx.text(0.43, 0.27, f"${round(p_then):,}", fontsize=25, fontweight="bold", color=INK, va="center")
    bx.text(0.43, 0.10, f"at {m_yago}% a year ago", fontsize=11, color=MUTED, va="center")
    bx.text(0.96, 0.27, f"+${diff:,}", fontsize=21, fontweight="bold", color=ORANGE, va="center", ha="right")
    bx.text(0.96, 0.10, "a month", fontsize=11, color=MUTED, va="center", ha="right")

    fig.text(0.05, 0.955, "Unlucky Number 7: Mortgage Rates Won't Quit", fontsize=28, fontweight="bold",
             color=INK, ha="left", va="top")
    fig.text(0.05, 0.893, f"The average 30-year rate has been above 7% for {streak} straight weeks. "
             f"A year ago it was {yago}%.", fontsize=14.5, color=MUTED, ha="left", va="top")
    fig.text(0.07, 0.805, "Average 30-year fixed mortgage rate, weekly, 2026", fontsize=13.5, color=INK,
             fontweight="bold", ha="left", va="bottom")
    fig.text(0.05, 0.025, "Line: Freddie Mac weekly averages. Diamond and Fremont payments: Mortgage News Daily's daily "
             "30-year rate (a year ago = today less its one year change).\n"
             "Sources: Freddie Mac Primary Mortgage Market Survey (December 10, 2026); Mortgage News Daily; "
             f"Bay East MLS export ({dt.date.today().strftime('%B')} {dt.date.today().day}, 2026).",
             fontsize=10.5, color=MUTED, ha="left", va="bottom", linespacing=1.45)
    return fig


if __name__ == "__main__":
    fig = build()
    out = os.path.join(OUTDIR, f"mortgage-unlucky7-{STAMP}.png")
    save_pair(fig, out, facecolor=CREAM)
    plt.close(fig)
