#!/usr/bin/env python3.13
"""
make-nvidia-greatest-dips-cd.py: NVIDIA's month as a parody CD back cover.

Harv, Friday 12/11/26: a funny "greatest hits" style CD about how far NVIDIA
has fallen in the past month, embedded in the daily report. He supplied a
parody graphic as the IDEA only (unknown origin, a real person's photo), so
this one is our own: no face, a leather jacket on a hanger, and every
"track time" is a real close to close move pulled from the file.

    python3.13 make-nvidia-greatest-dips-cd.py NASDAQ_JSON [YAHOO_JSON] [OUT.png]

NASDAQ_JSON = api.nasdaq.com/api/quote/NVDA/historical?assetclass=stocks&
              fromdate=2026-09-01&todate=2026-12-11&limit=200 (browser UA)
YAHOO_JSON  = query1.finance.yahoo.com/v8/finance/chart/NVDA?interval=1d
              (optional: asserts every close agrees to the cent)

Emits BOTH variants (same rule as chart_brand.save_pair): OUT.png with the
ghosted HB monogram (RE email + Agent Hub) and OUT-hb.png with the
HarvRealtor.com lockup top right (harvrealtor.com / .net / app).

Rendered as HTML + SVG through Playwright Chromium, so the typography can do
the 90s CD look. Fonts come from Google Fonts at render time; the script
REFUSES to save if any of them failed to load.
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import random
import sys
from decimal import Decimal, ROUND_HALF_UP

WIN_START = dt.date(2026, 11, 11)   # close the day Huang resigned (8-K, after the close)
WIN_END = dt.date(2026, 12, 10)     # last settled close (Thursday)
RECORD = (dt.date(2026, 10, 6), Decimal("239.24"))

# (track title, date of the close to close move). Order = chronological.
TRACKS = [
    ("Hanging Up the Jacket", dt.date(2026, 11, 12)),          # first session after the resignation
    ("Doubled the Revenue, Nobody Clapped", dt.date(2026, 11, 18)),  # Q3 rev $115.8B, +103%, reported 11/17 PM
    ("Black Friday Came Early", dt.date(2026, 11, 20)),        # Friday Nov 20, a week before Black Friday
    ("The Jacket Goes Back On", dt.date(2026, 11, 23)),        # reinstated Nov 22 (8-K 11/23)
    ("The Morning After", dt.date(2026, 11, 24)),
    ("Testify (Live at the Senate)", dt.date(2026, 12, 3)),    # Senate Banking hearing 12/03
    ("Running a Little Late (NT 10-Q)", dt.date(2026, 12, 4)), # NT 10-Q filed 12/04 4:45 PM ET
    ("A Case of the Mondays", dt.date(2026, 12, 7)),
    ("Dead Cat Bounce", dt.date(2026, 12, 9)),
    ("Behind Closed Doors", dt.date(2026, 12, 10)),            # closed door Congress meeting 12/10
]

CREAM = "#fdf6e8"
MUTED = "#8a8172"
MINUS = "−"


def d1(x: Decimal) -> str:
    """Percent to one decimal, half up, with a real minus sign."""
    q = x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    s = f"{abs(q)}%"
    return (MINUS + s) if q < 0 else ("+" + s)


def money(x: Decimal) -> str:
    return f"${x:,.2f}"


def md(d: dt.date) -> str:
    return d.strftime("%b ") + str(d.day)


def load_nasdaq(path):
    rows = json.load(open(path))["data"]["tradesTable"]["rows"]
    out = {}
    for r in rows:
        d = dt.datetime.strptime(r["date"], "%m/%d/%Y").date()
        out[d] = Decimal(r["close"].replace("$", "").replace(",", ""))
    return out


def load_yahoo(path):
    from zoneinfo import ZoneInfo
    res = json.load(open(path))["chart"]["result"][0]
    ny = ZoneInfo("America/New_York")
    out = {}
    for t, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]):
        if c is None:
            continue
        out[dt.datetime.fromtimestamp(t, ny).date()] = Decimal(str(round(c, 2)))
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    closes = load_nasdaq(sys.argv[1])
    yahoo = load_yahoo(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].endswith(".json") else None
    out = next((a for a in sys.argv[2:] if a.endswith(".png")), "nvidia-greatest-dips-121126.png")

    days = sorted(d for d in closes if WIN_START <= d <= WIN_END)
    assert days[0] == WIN_START and days[-1] == WIN_END, (days[0], days[-1])
    assert len(days) == 21, len(days)
    if yahoo:
        for d in days:
            assert yahoo.get(d) == closes[d], f"Yahoo {yahoo.get(d)} != Nasdaq {closes[d]} on {d}"
        print(f"Yahoo agrees with Nasdaq to the cent on all {len(days)} closes")

    prev = {d: closes[max(k for k in closes if k < d)] for d in days[1:]}
    chg = {d: (closes[d] / prev[d] - 1) * 100 for d in days[1:]}

    start, end = closes[WIN_START], closes[WIN_END]
    month = (end / start - 1) * 100
    low_day = min(days, key=lambda d: closes[d])
    spike_day = dt.date(2026, 11, 23)
    from_record = (end / RECORD[1] - 1) * 100
    assert max(closes.values()) == RECORD[1] and closes[RECORD[0]] == RECORD[1]

    # The claims the art makes, asserted at printed precision.
    assert d1(month) == f"{MINUS}27.7%", d1(month)
    assert low_day == dt.date(2026, 11, 20) and closes[low_day] == Decimal("125.53")
    assert closes[spike_day] == Decimal("165.05") and d1(chg[spike_day]) == "+31.5%"
    assert end - closes[low_day] == Decimal("0.04")          # the round trip: 4 cents above the low
    assert sorted(days, key=lambda d: closes[d])[1] == WIN_END  # Thursday = 2nd lowest close in the window
    assert d1(from_record) == f"{MINUS}47.5%", d1(from_record)
    for _, d in TRACKS:
        assert d in chg, d

    for t, d in TRACKS:
        print(f"  {t:40s} {md(d):7s} {d1(chg[d]):>7s}  ({chg[d]:+.4f}%)")
    print(f"  month {money(start)} -> {money(end)} = {d1(month)}; vs record {d1(from_record)}")

    html = build_html(days, closes, chg, start, end, month, low_day, spike_day, from_record)

    base, ext = os.path.splitext(out)
    branded = f"{base}-hb{ext}"
    render(html, out, branded=False)
    render(html, branded, branded=True)
    print(f"wrote {out} (plain, Agent Hub) + {branded} (branded, harvrealtor.com)")


# ----------------------------------------------------------------------------
# Art
# ----------------------------------------------------------------------------
W, H = 1200, 1440
CASE = (50, 70, 1100, 1290)          # x, y, w, h of the jewel case
INSET, SPINE = 14, 46
PX = CASE[0] + INSET + SPINE          # panel origin
PY = CASE[1] + INSET
PW = CASE[2] - 2 * (INSET + SPINE)    # 980
PH = CASE[3] - 2 * INSET              # 1262
HORIZON = 1110                        # panel coords
TOP_Y, LOW_Y = 975, 1070              # where the window's max and min closes sit


def starburst(cx, cy, n, r_out, r_in):
    import math
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def price_path(days, closes):
    hi = max(closes[d] for d in days)
    lo = min(closes[d] for d in days)
    x0, x1 = 34, PW - 34
    pts = []
    for i, d in enumerate(days):
        x = x0 + (x1 - x0) * i / (len(days) - 1)
        y = LOW_Y - float(closes[d] - lo) / float(hi - lo) * (LOW_Y - TOP_Y)
        pts.append((x, y, d))
    return pts


def build_html(days, closes, chg, start, end, month, low_day, spike_day, from_record):
    rnd = random.Random(1211)
    stars = "".join(
        f'<circle cx="{rnd.uniform(0, PW):.0f}" cy="{rnd.uniform(0, 700) ** 1.08:.0f}" '
        f'r="{rnd.choice([0.8, 1, 1.2, 1.6, 2.1])}" fill="#fff" opacity="{rnd.uniform(.25, .9):.2f}"/>'
        for _ in range(120))

    pts = price_path(days, closes)
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
    fill = f"M{pts[0][0]:.1f},{HORIZON} L" + line.replace(" ", " L") + f" L{pts[-1][0]:.1f},{HORIZON} Z"
    P = {d: (x, y) for x, y, d in pts}

    # perspective grid floor
    vx = PW / 2
    grid = []
    for k in range(-14, 15):
        xb = vx + k * 120
        grid.append(f'<line x1="{vx:.0f}" y1="{HORIZON}" x2="{xb:.0f}" y2="{PH}" />')
    y, step = HORIZON + 6, 6
    while y < PH:
        grid.append(f'<line x1="0" y1="{y:.0f}" x2="{PW}" y2="{y:.0f}" />')
        step *= 1.45
        y += step
    grid = "".join(grid)

    def lab(d, text, dx, dy, anchor="start"):
        x, y = P[d]
        return (f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}" class="plab">{text}</text>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#fff" filter="url(#glow)"/>')

    labels = (lab(WIN_START, f"Nov 11 &nbsp;{money(start)}", 12, -10)
              + lab(low_day, f"Nov 20 &nbsp;{money(closes[low_day])}", 0, 30, "middle")
              + lab(spike_day, f"Nov 23 &nbsp;{money(closes[spike_day])}", 12, -8)
              + lab(WIN_END, f"Dec 10 &nbsp;{money(end)}", 4, 30, "end"))

    burst = starburst(130, 130, 18, 128, 104)

    rows = []
    for i, (t, d) in enumerate(TRACKS, 1):
        cls = "dn" if chg[d] < 0 else "up"
        rows.append(f'<div class="trk"><span class="n">{i}.</span><span class="t">{t}</span>'
                    f'<span class="dots"></span><span class="dt">{md(d)}</span>'
                    f'<span class="pc {cls}">{d1(chg[d])}</span></div>')
    rt = (end / closes[low_day] - 1) * 100
    rows.append(f'<div class="trk"><span class="n">11.</span><span class="t">Round Trip (Every Penny)</span>'
                f'<span class="dots"></span><span class="dt">Nov 20 to Dec 10</span>'
                f'<span class="pc up">+{rt.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)}%</span></div>'
                f'<div class="sub">{money(closes[low_day])} &rarr; {money(closes[spike_day])} '
                f'&rarr; {money(end)}. The whole rally came back and left again.</div>')
    tracks = "".join(rows)

    bonus = (f'<div class="trk"><span class="n">12.</span><span class="t">Red Is the New Green</span>'
             f'<span class="dots"></span><span class="dt">vs. Oct 6 record</span>'
             f'<span class="pc dn">{d1(from_record)}</span></div>'
             f'<div class="trk"><span class="n">13.</span><span class="t">Not Financial Advice (Spoken Word)</span>'
             f'<span class="dots"></span><span class="dt"></span><span class="pc tm">0:30</span></div>')

    # barcode: bars from the was/now prices, purely decorative
    digits = "017373125574"
    bars, x = [], 0
    for ch in "101" + "".join(format(int(c) * 7 % 16 + 3, "05b") for c in digits) + "101":
        w = 3 if ch == "1" else 2
        if ch == "1":
            bars.append(f'<rect x="{x}" y="0" width="{w}" height="54" fill="#111"/>')
        x += w
    barcode_w = x

    logo = base64.b64encode(open("hb-logo-mark.png", "rb").read()).decode()

    reel = ('<svg width="54" height="54" viewBox="0 0 54 54"><circle cx="27" cy="27" r="25" fill="none" '
            'stroke="#ffd84d" stroke-width="3"/><circle cx="27" cy="27" r="6" fill="#ffd84d"/>'
            + "".join(f'<circle cx="{27 + 13 * __import__("math").cos(a * 1.2566):.1f}" '
                      f'cy="{27 + 13 * __import__("math").sin(a * 1.2566):.1f}" r="5" fill="#ffd84d"/>'
                      for a in range(5))
            + '<path d="M27 52 C40 52 50 50 54 46" stroke="#ffd84d" stroke-width="3" fill="none"/></svg>')

    blades = "".join(f'<path d="M0 -6 C10 -14 20 -18 26 -10 C16 -10 8 -6 0 0 Z" fill="#8c8c99" '
                     f'transform="rotate({k * 51.4})"/>' for k in range(7))
    gpu = f'''<svg width="196" height="96" viewBox="-6 0 206 100">
      <rect x="-6" y="6" width="8" height="70" rx="2" fill="#b9bcc6"/>
      <rect x="0" y="0" width="200" height="84" rx="10" fill="#25252e" stroke="#5a5a68" stroke-width="2"/>
      <path d="M0 18 L30 0 M170 0 L200 18 M0 66 L30 84 M170 84 L200 66" stroke="#43dfff" stroke-width="3"/>
      <g transform="translate(55 42)"><circle r="33" fill="#101014" stroke="#6c6c7a" stroke-width="3"/>{blades}<circle r="8" fill="#3a3a44"/></g>
      <g transform="translate(145 42)"><circle r="33" fill="#101014" stroke="#6c6c7a" stroke-width="3"/>{blades}<circle r="8" fill="#3a3a44"/></g>
      {"".join(f'<rect x="{40 + i * 7}" y="86" width="5" height="10" fill="#d9a21b"/>' for i in range(16))}
    </svg>'''

    jacket = '''<svg width="250" height="440" viewBox="-5 0 250 440">
      <defs>
        <linearGradient id="lea" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#4a4152"/><stop offset=".35" stop-color="#17141c"/>
          <stop offset=".7" stop-color="#211c27"/><stop offset="1" stop-color="#0c0a10"/></linearGradient>
        <linearGradient id="sleeve" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stop-color="#3d3645"/><stop offset=".5" stop-color="#16131a"/><stop offset="1" stop-color="#2b2532"/></linearGradient>
        <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
        <radialGradient id="halo"><stop offset="0" stop-color="#ff4fd8" stop-opacity=".55"/><stop offset="1" stop-color="#ff4fd8" stop-opacity="0"/></radialGradient>
      </defs>
      <ellipse cx="120" cy="250" rx="150" ry="210" fill="url(#halo)"/>
      <path d="M120 66 V46 C120 26 144 22 146 38 C147 48 138 52 131 47" stroke="#d6d8e0" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M120 66 L24 112 L216 112 Z" stroke="#d6d8e0" stroke-width="5" fill="none" stroke-linejoin="round"/>
      <path d="M40 112 C18 122 12 152 10 205 L4 398 Q4 412 16 412 L42 412 L54 222 Z" fill="url(#sleeve)" stroke="#000" stroke-width="2"/>
      <path d="M200 112 C222 122 228 152 230 205 L236 398 Q236 412 224 412 L198 412 L186 222 Z" fill="url(#sleeve)" stroke="#000" stroke-width="2"/>
      <rect x="4" y="392" width="38" height="20" rx="4" fill="#0b090d"/><rect x="198" y="392" width="38" height="20" rx="4" fill="#0b090d"/>
      <path d="M92 97 Q120 84 148 97 Q120 122 92 97 Z" fill="#3a2a24"/>
      <path d="M40 112 L92 96 Q120 122 148 96 L200 112 L208 428 L32 428 Z" fill="url(#lea)" stroke="#000" stroke-width="2"/>
      <path d="M92 96 L120 128 L118 226 L82 164 L68 118 Z" fill="#26212c" stroke="#000" stroke-width="2"/>
      <path d="M148 96 L120 128 L122 226 L158 164 L172 118 Z" fill="#2c2632" stroke="#000" stroke-width="2"/>
      <circle cx="86" cy="150" r="3.5" fill="#cfd2da"/><circle cx="154" cy="150" r="3.5" fill="#cfd2da"/>
      <line x1="120" y1="226" x2="120" y2="410" stroke="#c9ccd6" stroke-width="3" stroke-dasharray="2 3"/>
      <path d="M54 206 L96 194 M186 206 L144 194" stroke="#c9ccd6" stroke-width="3" stroke-linecap="round"/>
      <path d="M50 322 L78 356 M190 322 L162 356" stroke="#c9ccd6" stroke-width="3" stroke-linecap="round"/>
      <rect x="32" y="408" width="176" height="20" fill="#0d0b10" stroke="#000" stroke-width="2"/>
      <path d="M44 116 L88 102 L74 140 L46 170 Z" fill="url(#shine)" opacity=".7"/>
      <path d="M16 140 C14 170 12 230 10 300 L18 300 C20 230 24 170 30 128 Z" fill="url(#shine)" opacity=".55"/>
      <path d="M200 112 L208 428" stroke="#ff4fd8" stroke-width="2.5" opacity=".45"/>
      <path d="M230 205 L236 398" stroke="#ff4fd8" stroke-width="2.5" opacity=".45"/>
    </svg>'''

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,400;0,500;0,600;0,700;1,500;1,600;1,700;1,800&family=Mr+Dafoe&family=Titan+One&display=block" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:{CREAM};position:relative;overflow:hidden;font-family:'Barlow Condensed',sans-serif}}
.case{{position:absolute;left:{CASE[0]}px;top:{CASE[1]}px;width:{CASE[2]}px;height:{CASE[3]}px;border-radius:16px;
  background:linear-gradient(135deg,#e9eaf0,#b8bcc8 40%,#e2e4ec 60%,#9da2b0);box-shadow:0 18px 40px rgba(60,40,20,.35),0 3px 8px rgba(0,0,0,.25)}}
.inlay{{position:absolute;left:{INSET}px;top:{INSET}px;right:{INSET}px;bottom:{INSET}px;background:#1a0b2e;overflow:hidden;border-radius:3px}}
.spine{{position:absolute;top:0;bottom:0;width:{SPINE}px;background:linear-gradient(90deg,#14072a,#2a0f45);display:flex;align-items:center;justify-content:center}}
.spine span{{white-space:nowrap;color:#ffd84d;font:600 19px 'Barlow Condensed';letter-spacing:5px}}
.spine.l{{left:0;border-right:1px solid rgba(255,255,255,.18)}} .spine.l span{{transform:rotate(-90deg)}}
.spine.r{{right:0;border-left:1px solid rgba(255,255,255,.18)}} .spine.r span{{transform:rotate(90deg)}}
.panel{{position:absolute;left:{SPINE}px;top:0;width:{PW}px;height:{PH}px;overflow:hidden}}
.abs{{position:absolute}}
.script{{left:24px;top:16px;font:60px 'Mr Dafoe';word-spacing:14px;color:#ff8bd8;transform:rotate(-4deg);transform-origin:left;
  text-shadow:0 0 12px #ff3fb4,0 0 2px #fff;white-space:nowrap}}
.title{{left:18px;top:70px;font:150px/1 'Titan One';letter-spacing:2px;white-space:nowrap;transform:skewX(-9deg);
  background:linear-gradient(180deg,#fff6a8 0%,#ffd23a 38%,#ff8a1f 72%,#ff4f6d 100%);-webkit-background-clip:text;color:transparent;
  -webkit-text-stroke:3px #3b0d5c;filter:drop-shadow(5px 7px 0 #2a0845) drop-shadow(0 0 18px rgba(255,120,60,.45))}}
.banner{{left:18px;top:250px;width:660px;height:50px;display:flex;align-items:center;justify-content:center;gap:18px;
  border-top:3px solid #ff4fd8;border-bottom:3px solid #ff4fd8;background:linear-gradient(90deg,rgba(40,8,70,.2),rgba(40,8,70,.85),rgba(40,8,70,.2))}}
.banner b{{font:700 40px 'Barlow Condensed';letter-spacing:13px;color:#fff;text-shadow:0 0 10px #ff4fd8}}
.banner i{{color:#ffd84d;font-style:normal;font-size:30px}}
.total{{left:18px;top:308px;width:660px;text-align:center;color:#ffe9a8;font:600 27px 'Barlow Condensed';letter-spacing:1px}}
.total em{{font-style:normal;color:#ff5c7a;font-weight:800;font-size:32px}}
.list{{left:22px;top:356px;width:668px}}
.trk{{display:flex;align-items:baseline;height:40px;color:#fff;font:italic 600 29px 'Barlow Condensed';text-shadow:0 2px 0 rgba(0,0,0,.4)}}
.trk .n{{width:42px;color:#ffd84d;font-weight:800}}
.trk .t{{white-space:nowrap}}
.trk .dots{{flex:1;border-bottom:3px dotted rgba(255,255,255,.45);margin:0 10px;transform:translateY(-6px)}}
.trk .dt{{font:italic 500 24px 'Barlow Condensed';color:#c9b6ff;margin-right:12px;white-space:nowrap}}
.trk .pc{{width:86px;text-align:right;font-weight:800;font-style:italic}}
.dn{{color:#ff5c7a}} .up{{color:#3dff9e}} .tm{{color:#fff}}
.sub{{margin:-4px 0 0 42px;height:30px;color:#c9b6ff;font:italic 500 21px 'Barlow Condensed'}}
.bonushead{{display:flex;align-items:center;gap:14px;margin:8px 0 4px 0;color:#ffd84d;font:700 24px 'Barlow Condensed';letter-spacing:9px}}
.bonushead:before,.bonushead:after{{content:'';flex:1;height:2px;background:#ff4fd8}}
.jacket{{left:708px;top:0px}}
.tag{{left:714px;top:448px;width:248px;height:194px;transform:rotate(6deg);border-radius:14px;
  background:linear-gradient(160deg,#ff7a3d,#ef3d62);border:3px solid #fff;box-shadow:5px 7px 0 rgba(20,0,40,.55);
  color:#fff;text-align:center;padding-top:12px}}
.tag:before{{content:'';position:absolute;left:14px;top:14px;width:16px;height:16px;border-radius:50%;background:#2a0f45;border:2px solid #fff}}
.tag .h{{font:21px/1.1 'Titan One';color:#ffe14d;letter-spacing:.5px;padding:0 10px 0 30px}}
.tag .was{{font:600 25px 'Barlow Condensed';margin-top:4px;text-decoration:line-through;text-decoration-thickness:3px;opacity:.92}}
.tag .now{{font:600 22px/1 'Barlow Condensed';letter-spacing:2px;margin-top:2px}} .tag .now b{{display:block;font:38px/1.05 'Titan One';letter-spacing:0}}
.tag .s{{font:500 16px 'Barlow Condensed';opacity:.95;margin-top:2px}}
.burst{{left:700px;top:656px;width:260px;height:260px}}
.burst .txt{{position:absolute;left:0;top:44px;width:260px;text-align:center;font:31px/1.05 'Titan One';color:#2b0f4c;transform:rotate(-8deg)}}
.burst .gpu{{position:absolute;left:32px;top:132px;transform:rotate(-8deg)}}
.plab{{font:700 21px 'Barlow Condensed';fill:#fff;paint-order:stroke;stroke:#1a0730;stroke-width:5px;letter-spacing:.5px}}
.bottom{{left:0;top:1146px;width:{PW}px;height:110px}}
.label{{left:20px;top:10px;display:flex;align-items:center;gap:10px;color:#ffd84d}}
.label .nm{{font:700 26px/0.95 'Barlow Condensed';letter-spacing:2px}}
.label .nm small{{display:block;font-size:15px;letter-spacing:6px;color:#fff;font-weight:600}}
.fine{{left:250px;top:8px;width:390px;color:#e8dcff;font:500 15.5px/1.32 'Barlow Condensed';border-left:1px solid rgba(255,255,255,.4);padding-left:12px}}
.adv{{left:650px;top:6px;width:118px;height:78px;background:#000;border:2px solid #fff;color:#fff;text-align:center;font:700 12.5px/1.2 'Barlow Condensed';padding-top:5px;letter-spacing:.4px}}
.adv b{{display:block;background:#fff;color:#000;font-size:15px;margin:3px 4px}}
.stereo{{left:650px;top:90px;width:118px;text-align:center;color:#fff;font:600 13px 'Barlow Condensed';letter-spacing:2px}}
.bc{{left:780px;top:4px;background:#fff;padding:6px 8px 3px;border-radius:2px}}
.bc div{{font:600 14px 'Barlow Condensed';color:#111;letter-spacing:3px;text-align:center}}
.cat{{left:782px;top:90px;color:#fff;font:600 14px 'Barlow Condensed';letter-spacing:2px}}
.gloss{{position:absolute;inset:0;border-radius:16px;pointer-events:none;
  background:linear-gradient(118deg,rgba(255,255,255,0) 30%,rgba(255,255,255,.10) 42%,rgba(255,255,255,0) 52%,rgba(255,255,255,0) 70%,rgba(255,255,255,.06) 78%,rgba(255,255,255,0) 86%)}}
.foot{{position:absolute;left:52px;top:1372px;width:1010px;color:{MUTED};font:500 17px/1.35 'Barlow Condensed'}}
.mono{{position:absolute;right:50px;top:1374px;height:56px;opacity:.20}}
.lock{{position:absolute;right:50px;top:14px;height:44px;display:flex;align-items:center;gap:9px}}
.lock img{{height:44px;opacity:.20}} .lock span{{color:{MUTED};opacity:.85;font:500 20px 'Barlow Condensed';letter-spacing:.3px}}
</style></head><body>
<div class="case"><div class="inlay">
  <div class="spine l"><span>NVIDIA &nbsp;&#9733;&nbsp; GREATEST DIPS &nbsp;&#9733;&nbsp; TTR 1211</span></div>
  <div class="spine r"><span>NVIDIA &nbsp;&#9733;&nbsp; GREATEST DIPS &nbsp;&#9733;&nbsp; TTR 1211</span></div>
  <div class="panel">
    <svg class="abs" style="left:0;top:0" width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#12062a"/><stop offset=".45" stop-color="#2c0c4f"/>
          <stop offset=".72" stop-color="#5a1466"/><stop offset=".86" stop-color="#b52f74"/><stop offset=".88" stop-color="#1a0730"/></linearGradient>
        <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe06b"/><stop offset=".55" stop-color="#ff8a3d"/><stop offset="1" stop-color="#ff3f8e"/></linearGradient>
        <linearGradient id="mtn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a1466"/><stop offset="1" stop-color="#12061f"/></linearGradient>
        <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b0a45"/><stop offset="1" stop-color="#07030f"/></linearGradient>
        <mask id="sunmask"><rect x="0" y="0" width="{PW}" height="{PH}" fill="#fff"/>
          {"".join(f'<rect x="0" y="{HORIZON - 70 + i * 16}" width="{PW}" height="{3 + i * 1.6:.1f}" fill="#000"/>' for i in range(5))}</mask>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/>
          <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      </defs>
      <rect width="{PW}" height="{PH}" fill="url(#sky)"/>
      {stars}
      <circle cx="560" cy="{HORIZON}" r="150" fill="url(#sun)" mask="url(#sunmask)" opacity=".95"/>
      <rect x="0" y="{HORIZON}" width="{PW}" height="{PH - HORIZON}" fill="url(#floor)"/>
      <g stroke="#ff3ea5" stroke-width="2" opacity=".55">{grid}</g>
      <path d="{fill}" fill="url(#mtn)"/>
      <polyline points="{line}" fill="none" stroke="#43dfff" stroke-width="4.5" stroke-linejoin="round" filter="url(#glow)"/>
      <line x1="0" y1="{HORIZON}" x2="{PW}" y2="{HORIZON}" stroke="#ff6ad5" stroke-width="3" filter="url(#glow)"/>
      {labels}
    </svg>
    <div class="abs script">The Leather Jacket Sessions</div>
    <div class="abs title" id="title">NVIDIA</div>
    <div class="abs banner"><i>&#9733;</i><b>GREATEST DIPS</b><i>&#9733;</i></div>
    <div class="abs total">Total running time, Nov 11 to Dec 10: &nbsp;<em>{d1(month)}</em></div>
    <div class="abs list">{tracks}<div class="bonushead">BONUS TRACKS</div>{bonus}</div>
    <div class="abs jacket">{jacket}</div>
    <div class="abs tag"><div class="h">PRICE IMPROVEMENT!</div><div class="was">WAS {money(start)}</div>
      <div class="now">NOW<b>{money(end)}</b></div><div class="s">Nov 11 close vs. Dec 10 close</div></div>
    <div class="abs burst"><svg width="260" height="260"><polygon points="{burst}" fill="#ffe14d" stroke="#ff8a1f" stroke-width="4"/></svg>
      <div class="txt">STILL HAS<br>ITS FANS!</div><div class="gpu">{gpu}</div></div>
    <div class="abs bottom">
      <div class="abs label">{reel}<div class="nm">TICKER TAPE<small>RECORDS</small></div></div>
      <div class="abs fine">&#8471; &amp; &#169; 2026 Ticker Tape Records. A parody, not affiliated with or endorsed by NVIDIA.
        Not financial advice. Past performance does not guarantee future hits. Track times are each day&rsquo;s close to close move.</div>
      <div class="abs adv">VOLATILITY<b>ADVISORY</b>EXPLICIT<br>PRICE ACTION</div>
      <div class="abs stereo">&#9664; STEREO &#9654;</div>
      <div class="abs bc"><svg width="{barcode_w}" height="54">{"".join(bars)}</svg><div>0 17373 12557 4</div></div>
      <div class="abs cat">COMPACT DIP &nbsp; TTR 1211</div>
    </div>
  </div>
</div><div class="gloss"></div></div>
<div class="foot">Source: Nasdaq, NVIDIA (NVDA) daily closing prices, Nov 11 to Dec 10, 2026; record close {money(RECORD[1])} on Oct 6, 2026.
Each track is that day&rsquo;s close to close change.</div>
<!--BRAND-->
<script>
  window.__brand = function(b){{
    const s = '<img class="mono" src="data:image/png;base64,{logo}">';
    const l = '<div class="lock"><img src="data:image/png;base64,{logo}"><span>HarvRealtor.com</span></div>';
    document.body.insertAdjacentHTML('beforeend', b ? l : s);
  }};
</script>
</body></html>'''


def render(html, out, branded):
    from playwright.sync_api import sync_playwright
    here = os.path.dirname(os.path.abspath(__file__))
    tmp = os.path.join("/private/tmp", f"nvidia-cd-{os.getpid()}.html")
    open(tmp, "w").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + tmp)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        for f in ["64px 'Mr Dafoe'", "150px 'Titan One'", "italic 600 29px 'Barlow Condensed'",
                  "700 40px 'Barlow Condensed'", "500 17px 'Barlow Condensed'"]:
            assert pg.evaluate(f"document.fonts.check(\"{f}\")"), f"font did not load: {f}"
        # fit NVIDIA into the left column, measured not guessed
        pg.evaluate("""() => { const t = document.getElementById('title'); let s = 150;
            while (t.getBoundingClientRect().width > 650 && s > 90) { s -= 2; t.style.fontSize = s + 'px'; } }""")
        # nothing in the track list may overflow its column
        over = pg.evaluate("""() => [...document.querySelectorAll('.trk')].filter(r => r.scrollWidth > r.clientWidth + 1).map(r => r.innerText)""")
        assert not over, f"track rows overflow: {over}"
        spill = pg.evaluate("""() => [...document.querySelectorAll('.tag,.adv,.fine,.bc,.burst .txt')].filter(e => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).map(e => e.className)""")
        assert not spill, f"boxes overflow: {spill}"
        pg.evaluate(f"window.__brand({'true' if branded else 'false'})")
        pg.wait_for_timeout(150)
        pg.screenshot(path=out, full_page=False)
        b.close()
    os.remove(tmp)


if __name__ == "__main__":
    main()
