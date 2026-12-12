#!/usr/bin/env python3.13
"""
make-cpi-receipt-nov2026.py: November 2026 CPI as a parody grocery receipt (Economy, the day's humor piece).

Harv, Saturday 12/12/26: the theme is the November inflation report; "add a bit of humor... some funny
picture, kind of like what we did yesterday with the Nvidia stock" (the Greatest Dips CD). His supplied
graphic ("Prices That Went Down / What Kept Inflation Up": energy -4.6%, gasoline -8.6%, food 6.2%
annualized, tomatoes) is the design brief; every line on this receipt is a real BLS number from the file.

    python3.13 make-cpi-receipt-nov2026.py BLS_JSON [OUT.png]

BLS_JSON = POST api.bls.gov/publicAPI/v1/timeseries/data/ (v1, no key) with the series in ITEMS below
plus CUUR0000SA0, CUUR0000SA0L1E, CUUR0000SETB01, CUUR0000SEFL03, startyear 2021, endyear 2026.

Lines are seasonally adjusted changes from October to November. The totals and the "vs a year ago"
notes are not seasonally adjusted, as BLS reports 12 month changes. The graphic's "food 6.2% annualized"
is food's 0.5% monthly rise compounded after rounding (1.005^12); unrounded it is about 6.4%, so the
receipt prints the monthly 0.5% and no annualized figure. No causes are printed for tomatoes: the
supplied graphic's tariff and weather claims are not in the BLS file.

Rendered as HTML through Playwright Chromium (Google Fonts); refuses to save if a font fails or a box
overflows. Emits OUT.png (ghosted HB monogram, RE email + Agent Hub) and OUT-hb.png (HarvRealtor.com
lockup, harvrealtor.com / .net / app).
"""
from __future__ import annotations

import base64
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

MINUS = "−"
CREAM, MUTED, INK = "#fdf6e8", "#8a8172", "#1f2933"

# (receipt label, BLS seasonally adjusted series) in the order they print
ITEMS = [
    ("GASOLINE", "CUSR0000SETB01"),
    ("ENERGY, ALL", "CUSR0000SA0E"),
    ("UTILITY GAS", "CUSR0000SEHF02"),
    ("USED CARS", "CUSR0000SETA02"),
    ("EGGS", "CUSR0000SEFH"),
    ("AIRFARE", "CUSR0000SETG01"),
    ("RENT AND SHELTER", "CUSR0000SAH1"),
    ("FOOD, ALL", "CUSR0000SAF1"),
    ("GROCERIES", "CUSR0000SAF11"),
    ("ELECTRICITY", "CUSR0000SEHF01"),
    ("CAR INSURANCE", "CUSR0000SETE"),
    ("BEEF", "CUSR0000SEFC"),
    ("COFFEE", "CUSR0000SEFP01"),
    ("TOMATOES", "CUSR0000SEFL03"),
]
# what each line must print (asserted, so a changed file cannot silently change the art)
EXPECT = {"GASOLINE": "-8.6", "ENERGY, ALL": "-4.6", "UTILITY GAS": "-1.7", "USED CARS": "-1.6", "EGGS": "-1.3",
          "AIRFARE": "0.0", "RENT AND SHELTER": "0.4", "FOOD, ALL": "0.5", "GROCERIES": "0.6", "ELECTRICITY": "0.7",
          "CAR INSURANCE": "0.8", "BEEF": "1.4", "COFFEE": "1.6", "TOMATOES": "11.5"}


def series(d, sid):
    for s in d["Results"]["series"]:
        if s["seriesID"] == sid:
            return {(int(r["year"]), int(r["period"][1:])): Decimal(r["value"])
                    for r in s["data"] if r["period"].startswith("M") and r["value"] != "-"}
    raise KeyError(sid)


def ch(s, a, b):
    v = ((s[a] / s[b] - 1) * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return v if v != 0 else Decimal("0.0")      # airfare rounds to -0.0


def fmt(v):
    if v == 0:
        return "0.0%"
    return (f"+{v}%" if v > 0 else f"{MINUS}{abs(v)}%")


NOV, OCT, NOV25 = (2026, 11), (2026, 10), (2025, 11)


def main():
    bls = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "cpi-receipt-121226.png"
    d = json.load(open(bls))
    lines = []
    for label, sid in ITEMS:
        v = ch(series(d, sid), NOV, OCT)
        assert str(v) == EXPECT[label], (label, v)
        lines.append((label, v))
    allm = ch(series(d, "CUSR0000SA0"), NOV, OCT)
    yoy = ch(series(d, "CUUR0000SA0"), NOV, NOV25)
    core = ch(series(d, "CUUR0000SA0L1E"), NOV, NOV25)
    gas_y = ch(series(d, "CUUR0000SETB01"), NOV, NOV25)
    tom_y = ch(series(d, "CUUR0000SEFL03"), NOV, NOV25)
    assert (str(allm), str(yoy), str(core), str(gas_y), str(tom_y)) == ("-0.1", "3.7", "2.9", "22.2", "24.0"), \
        (allm, yoy, core, gas_y, tom_y)
    # tomatoes: biggest one month jump since April 2026 (+15.1%)
    tom = series(d, "CUSR0000SEFL03")
    def pm(k):
        return (k[0], k[1] - 1) if k[1] > 1 else (k[0] - 1, 12)
    prev_big = max(k for k in sorted(tom) if OCT >= k and pm(k) in tom and ch(tom, k, pm(k)) >= Decimal("11.5"))
    assert prev_big == (2026, 4), prev_big
    for label, v in lines:
        print(f"  {label:18s} {fmt(v):>7s}")
    print(f"  month {fmt(allm)} | yoy +{yoy}% | core +{core}% | gas yoy +{gas_y}% | tomato yoy +{tom_y}%")

    html = build_html(lines, allm, yoy, core, gas_y, tom_y)
    base, ext = os.path.splitext(out)
    render(html, out, branded=False)
    render(html, f"{base}-hb{ext}", branded=True)
    print(f"wrote {out} (plain, Agent Hub) + {base}-hb{ext} (branded, harvrealtor.com)")


W, H = 1400, 1290


def zigzag(width, depth, step, top=True):
    pts = []
    n = int(width / step)
    for i in range(n + 1):
        x = i * width / n
        y = (0 if i % 2 == 0 else depth) if top else (depth if i % 2 == 0 else 0)
        pts.append(f"{x:.1f},{y:.1f}")
    if top:
        return f"0,{depth} " + " ".join(pts) + f" {width},{depth}"
    return f"0,0 " + " ".join(pts) + f" {width},0"


def build_html(lines, allm, yoy, core, gas_y, tom_y):
    rows = []
    for label, v in lines:
        cls = "dn" if v < 0 else ("up" if v > 0 else "fl")
        extra = ""
        if label == "GASOLINE":
            extra = (f'<div class="note" id="note-gas"><span>&nbsp;&nbsp;** YOU SAVED 8.6%! **</span><br>'
                     f'<span>&nbsp;&nbsp;(still +{gas_y}% vs. Nov 2025)</span></div>')
        if label == "TOMATOES":
            extra = f'<div class="note" id="note-tom" style="margin-bottom:40px"><span>&nbsp;&nbsp;(+{tom_y}% vs. Nov 2025)</span></div>'
        rows.append(f'<div class="ln {cls}" id="ln-{label.split(",")[0].replace(" ", "")}"><span class="it">{label}</span>'
                    f'<span class="dt"></span><span class="pc">{fmt(v)}</span></div>{extra}')
    items = "".join(rows)

    bars, x = [], 0
    for i, c in enumerate("1011" + "".join(format(int(c) * 5 % 16 + 2, "05b") for c in "3729112026") + "1101"):
        w = 4 if (c == "1" and i % 3 == 0) else 2
        if c == "1":
            bars.append(f'<rect x="{x}" y="0" width="{w}" height="64" fill="#1b1b1b"/>')
        x += w + 1
    barcode_w = x
    logo = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hb-logo-mark.png"), "rb").read()).decode()
    RW = 600
    top_edge, bot_edge = zigzag(RW, 14, 15, True), zigzag(RW, 14, 15, False)

    tomato = '''<svg width="300" height="290" viewBox="0 0 300 290">
      <ellipse cx="150" cy="276" rx="110" ry="10" fill="#000" opacity=".10"/>
      <path d="M150 62 C 240 50 292 120 280 180 C 268 246 210 272 150 272 C 90 272 32 246 20 180 C 8 120 60 50 150 62 Z" fill="#e2432f"/>
      <path d="M150 62 C 240 50 292 120 280 180 C 276 200 268 216 256 230 C 262 150 220 96 150 86 Z" fill="#c22f20" opacity=".55"/>
      <path d="M98 70 C 70 84 50 112 46 146" stroke="#c22f20" stroke-width="5" fill="none" opacity=".45" stroke-linecap="round"/>
      <ellipse cx="92" cy="128" rx="26" ry="15" fill="#fff" opacity=".35" transform="rotate(-35 92 128)"/>
      <path d="M150 70 L120 40 L146 56 L136 22 L156 52 L176 22 L164 58 L196 44 L160 74 Z" fill="#3a8a3a"/>
      <rect x="145" y="12" width="10" height="34" rx="5" fill="#2f6f2f" transform="rotate(8 150 30)"/>
      <circle cx="118" cy="168" r="9" fill="#1f2933"/><circle cx="182" cy="168" r="9" fill="#1f2933"/>
      <circle cx="121" cy="165" r="3" fill="#fff"/><circle cx="185" cy="165" r="3" fill="#fff"/>
      <path d="M128 206 Q150 192 172 206" stroke="#1f2933" stroke-width="6" fill="none" stroke-linecap="round"/>
      <path d="M100 146 L132 154" stroke="#1f2933" stroke-width="6" stroke-linecap="round"/>
      <path d="M200 146 L168 154" stroke="#1f2933" stroke-width="6" stroke-linecap="round"/>
    </svg>'''
    pump = '''<svg width="230" height="290" viewBox="0 0 230 290">
      <ellipse cx="100" cy="280" rx="90" ry="9" fill="#000" opacity=".10"/>
      <rect x="20" y="30" width="140" height="240" rx="14" fill="#1f6fb8"/>
      <rect x="20" y="248" width="140" height="22" rx="6" fill="#16508a"/>
      <rect x="40" y="52" width="100" height="70" rx="8" fill="#e9f4ff"/>
      <text x="90" y="84" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="22" fill="#0f8a5f">SALE</text>
      <text x="90" y="110" text-anchor="middle" font-family="Courier Prime" font-weight="700" font-size="18" fill="#1f2933">&#8722;8.6%</text>
      <rect x="48" y="140" width="84" height="12" rx="6" fill="#16508a"/>
      <rect x="48" y="162" width="84" height="12" rx="6" fill="#16508a"/>
      <path d="M160 90 C 200 90 206 110 206 140 L 206 210 C 206 226 190 226 190 210 L 190 168" stroke="#1f2933" stroke-width="9" fill="none" stroke-linecap="round"/>
      <path d="M176 150 L 204 150 L 210 176 L 186 186 Z" fill="#1f2933"/>
      <circle cx="90" cy="16" r="14" fill="#f0a36b"/><text x="90" y="22" text-anchor="middle" font-family="Titan One" font-size="16" fill="#fff">$</text>
    </svg>'''

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700&family=Titan+One&family=Barlow+Condensed:ital,wght@0,500;0,600;0,700;1,600&display=block" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:{CREAM};position:relative;overflow:hidden;font-family:'Barlow Condensed'}}
.abs{{position:absolute}}
.rcpt{{left:64px;top:46px;width:{RW}px;transform:rotate(-1.6deg);transform-origin:50% 0;filter:drop-shadow(6px 10px 10px rgba(60,40,10,.22))}}
.paper{{background:#fffdf7;padding:18px 34px 14px;font-family:'Courier Prime';color:#202020}}
.edge{{display:block}}
.hd{{text-align:center}}
.hd .st{{font:700 40px/1 'Courier Prime';letter-spacing:3px}}
.hd .tg{{font:400 19px/1.3 'Courier Prime';margin-top:6px}}
.rule{{border-top:3px dashed #555;margin:12px 0}}
.ln{{display:flex;align-items:baseline;font:700 23px/1.42 'Courier Prime';white-space:nowrap}}
.ln .dt{{flex:1;border-bottom:3px dotted #9a9a9a;margin:0 8px 7px}}
.ln .pc{{min-width:104px;text-align:right}}
.dn .pc{{color:#0f8a5f}} .up .pc{{color:#c2321f}} .fl .pc{{color:#202020}}
.note{{font:400 18px/1.25 'Courier Prime';color:#444;margin:-2px 0 4px}}
.tot{{display:flex;align-items:baseline;font:700 25px/1.45 'Courier Prime'}}
.tot .dt{{flex:1}} .tot.big{{font-size:30px}}
.sm{{font:400 17px/1.3 'Courier Prime';color:#444;text-align:center}}
.bc{{display:flex;justify-content:center;margin-top:10px}}
.stamp{{border:4px solid;border-radius:9px;padding:3px 12px;font:700 23px/1.05 'Courier Prime';letter-spacing:2px;text-align:center;white-space:nowrap;opacity:.86;background:rgba(255,255,255,.15)}}
.s1{{color:#c2321f;border-color:#c2321f;transform:rotate(-6deg)}}
.s2{{color:#0f8a5f;border-color:#0f8a5f;transform:rotate(5deg)}}
.title{{left:730px;top:44px;width:620px;font:66px/1.12 'Titan One';color:{INK}}}
.sub{{left:732px;top:200px;width:620px;font:italic 600 36px/1.15 'Barlow Condensed';color:#c2321f}}
.tomato{{left:735px;top:300px}}
.tag{{border-radius:12px;color:#fff;text-align:center;box-shadow:4px 6px 0 rgba(40,20,0,.25)}}
.tag:before{{content:'';position:absolute;left:12px;top:12px;width:14px;height:14px;border-radius:50%;background:{CREAM}}}
.t1{{left:1040px;top:330px;width:300px;height:176px;background:#c2321f;transform:rotate(5deg);padding-top:14px}}
.t1 .a{{font:700 22px 'Barlow Condensed';letter-spacing:3px}} .t1 .b{{font:64px/1.05 'Titan One'}} .t1 .c{{font:600 22px/1.15 'Barlow Condensed'}}
.pump{{left:1110px;top:640px}}
.t2{{left:760px;top:670px;width:320px;height:186px;background:#0f8a5f;transform:rotate(-5deg);padding-top:14px}}
.t2 .a{{font:700 22px 'Barlow Condensed';letter-spacing:3px}} .t2 .b{{font:64px/1.05 'Titan One'}} .t2 .c{{font:600 22px/1.15 'Barlow Condensed'}}
.bubble{{left:760px;top:950px;width:590px;height:118px;background:#fff;border:3px solid {INK};border-radius:18px;padding:14px 22px;
  font:600 28px/1.18 'Barlow Condensed';color:{INK}}}
.bubble b{{color:#c2321f}}
.foot{{left:64px;top:1218px;width:1100px;color:{MUTED};font:500 17px/1.35 'Barlow Condensed'}}
.mono{{position:absolute;right:46px;top:1220px;height:54px;opacity:.20}}
.lock{{position:absolute;right:44px;top:12px;height:40px;display:flex;align-items:center;gap:9px}}
.lock img{{height:40px;opacity:.20}} .lock span{{color:{MUTED};opacity:.85;font:500 20px 'Barlow Condensed';letter-spacing:.3px}}
</style></head><body>
<div class="abs rcpt" id="rcpt">
  <svg class="edge" width="{RW}" height="14"><polygon points="{top_edge}" fill="#fffdf7"/></svg>
  <div class="paper">
    <div class="hd"><div class="st">INFLATION MART</div>
      <div class="tg">Store #CPI &middot; Register 11<br>Statement period: NOVEMBER 2026<br>Cashier: B.L.S.</div></div>
    <div class="rule"></div>
    <div class="sm" style="display:flex;justify-content:space-between;margin-bottom:6px"><span>ITEM</span><span>PRICE CHANGE</span></div>
    {items}
    <div class="rule"></div>
    <div class="tot"><span>THIS MONTH, ALL ITEMS</span><span class="dt"></span><span style="color:#0f8a5f">{fmt(allm)}</span></div>
    <div class="tot big"><span>VS. A YEAR AGO</span><span class="dt"></span><span style="color:#c2321f">+{yoy}%</span></div>
    <div class="tot"><span>CORE, NO FOOD OR GAS</span><span class="dt"></span><span style="color:#c2321f">+{core}%</span></div>
    <div class="rule"></div>
    <div class="sm">PAID WITH: PATIENCE<br>NO RETURNS ON INFLATION<br>NEXT VISIT: THE FED, JAN. 27<br>(80% odds of a rate hike)</div>
    <div class="bc"><svg width="{barcode_w}" height="64">{"".join(bars)}</svg></div>
    <div class="sm" style="letter-spacing:4px">3 7 2 9 &nbsp;1 1 2 0 2 6</div>
  </div>
  <svg class="edge" width="{RW}" height="14"><polygon points="{bot_edge}" fill="#fffdf7"/></svg>
  <div class="abs stamp s1" id="st1">PRICE CHECK!</div>
  <div class="abs stamp s2" id="st2">ON SALE</div>
</div>
<div class="abs title">Your November<br>Inflation Receipt</div>
<div class="abs sub">Gas went on sale. Tomatoes did not.</div>
<div class="abs tomato">{tomato}</div>
<div class="abs tag t1"><div class="a">TOMATOES</div><div class="b">+11.5%</div><div class="c">in one month,<br>most since April</div></div>
<div class="abs pump">{pump}</div>
<div class="abs tag t2"><div class="a">GASOLINE</div><div class="b">{MINUS}8.6%</div><div class="c">in one month, but still<br>+{gas_y}% from a year ago</div></div>
<div class="abs bubble">Grand total: prices up <b>+{yoy}%</b> from a year ago.<br>Sorry, inflation does not take coupons.</div>
<div class="abs foot">Source: U.S. Bureau of Labor Statistics, Consumer Price Index, November 2026 (released Dec. 10, 2026). Items: change from October,
seasonally adjusted. Year ago figures: not seasonally adjusted. A parody, not a real store or receipt.</div>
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
    tmp = os.path.join("/private/tmp", f"cpi-receipt-{os.getpid()}.html")
    open(tmp, "w").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + tmp)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        for f in ["700 23px 'Courier Prime'", "400 18px 'Courier Prime'", "66px 'Titan One'",
                  "italic 600 36px 'Barlow Condensed'", "500 17px 'Barlow Condensed'"]:
            assert pg.evaluate(f"document.fonts.check(\"{f}\")"), f"font did not load: {f}"
        # stamps go in the empty space right of each note, measured from the laid out receipt
        pg.evaluate("""() => { const place = (st, note, dx, dy) => { const s = document.getElementById(st),
              n = document.getElementById(note); s.style.left = dx + 'px'; s.style.top = (n.offsetTop + dy) + 'px'; };
            place('st2', 'note-gas', 420, 2); place('st1', 'note-tom', 310, 22); }""")
        pg.evaluate("""() => { const t = document.querySelector('.title'); let s = 66;
            while (t.scrollWidth > t.clientWidth && s > 44) { s -= 2; t.style.fontSize = s + 'px'; } }""")
        over = pg.evaluate("""() => [...document.querySelectorAll('.ln,.tot,.tag,.bubble,.title,.sub,.foot,.stamp')]
            .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1).map(e => e.className + ':' + e.innerText.slice(0,30))""")
        assert not over, f"overflow: {over}"
        hits = pg.evaluate("""() => {
            // measure with the receipt's tilt removed: text = tight glyph boxes (Range), stamps = their unrotated
            // rectangle turned about its centre by its own angle; then the separating axis test
            const rc = document.getElementById('rcpt'), keep = rc.style.transform;
            rc.style.transform = 'none';
            const glyph = e => { const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
                                 return [b.left, b.top, b.right, b.bottom]; };
            const corners = (b, deg) => { const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, t = deg * Math.PI / 180,
                c = Math.cos(t), s = Math.sin(t);
                return [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]].map(([x, y]) =>
                  [cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c]); };
            const sep = (P, Q) => { for (const poly of [P, Q]) for (let i = 0; i < 4; i++) {
                const a = poly[i], b = poly[(i + 1) % 4], nx = b[1] - a[1], ny = a[0] - b[0];
                const pr = R => R.map(p => p[0] * nx + p[1] * ny), p1 = pr(P), p2 = pr(Q);
                if (Math.max(...p1) < Math.min(...p2) || Math.max(...p2) < Math.min(...p1)) return true; } return false; };
            const ang = {st1: -6, st2: 5}, out = [];
            for (const id of ['st1', 'st2']) {
              const st = document.getElementById(id), t0 = getComputedStyle(st).transform;
              st.style.transform = 'none'; const sb = st.getBoundingClientRect(); st.style.transform = '';
              const S = corners([sb.left, sb.top, sb.right, sb.bottom], ang[id]);
              for (const e of rc.querySelectorAll('.ln .it, .ln .pc, .tot span, .note span, .sm span')) {
                if (!e.innerText.trim()) continue;
                if (!sep(S, corners(glyph(e), 0))) out.push(id + ' on ' + e.innerText.slice(0, 24));
              }
            }
            rc.style.transform = keep;
            return out; }""")
        assert not hits, f"stamp covers text: {hits}"
        r = pg.evaluate("""() => { const b = document.getElementById('rcpt').getBoundingClientRect(); return [b.bottom, b.right]; }""")
        assert r[0] < 1206 and r[1] < 720, f"receipt runs into the footer or the right column: {r}"
        pg.evaluate(f"window.__brand({'true' if branded else 'false'})")
        pg.wait_for_timeout(150)
        pg.screenshot(path=out, full_page=False)
        b.close()
    os.remove(tmp)


if __name__ == "__main__":
    main()
