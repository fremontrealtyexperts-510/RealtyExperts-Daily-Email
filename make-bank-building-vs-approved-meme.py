#!/usr/bin/env python3
"""
make-bank-building-vs-approved-meme.py  TOWER_JPG  PLAYHOUSE_JPG  LIVE_INVENTORY_JSON  OUT.jpg

12/14/26 daily (Real Estate section). Recreates a newsletter meme ("What corporations are building:"
JPMorgan's planned pyramid tower / "What people are buying:" a plastic playhouse listed at $299,900)
with our own pictures and lettering, and a local punchline.

Pictures: both generated in Harv's Gemini (Nano Banana, Carbon), 12/14/26, inspected clean (no text,
no marks). Prompts: ~/Downloads/gemini-photo/prompts/meme-pyramid-tower-121426.json and
meme-plastic-playhouse-121426-v2.json. Neither is a real building or a real listing.

Facts on the image:
  JPMorgan's planned London headquarters: glass pyramid, up to 12,000 staff (bank's own figure,
  reported Dec. 11, 2026).
  The playhouse "listing" is a joke: $299,900 for about 16 sq ft = $18,744 a square foot.
  Fremont's median on market list price per square foot is read from live-inventory.json (MLS ledger).

Rendered as HTML through Playwright Chromium (Google Fonts); refuses to save if a font fails or text
overflows. Emits OUT.jpg (ghosted HB monogram, RE email + Agent Hub) and OUT-hb.jpg (HarvRealtor.com
lockup, harvrealtor.com / .net / app).
"""
import base64
import io
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

from PIL import Image

TOWER, HOUSE, LIVE, OUT = sys.argv[1:5]
W, H = 1400, 960
INK = "#1f2933"
MUTED = "#6f675a"
PRICE = Decimal("299900")
SQFT = Decimal("16")


def b64(path, size):
    im = Image.open(path).convert("RGB")
    im.thumbnail((size, size))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    live = json.load(open(LIVE))
    assert live["date"] == "12/14/26", live["date"]
    fre = live["cities"]["Fremont"]["market"]["medianPpsf"]
    assert isinstance(fre, int) and 500 < fre < 1200, fre
    ppsf = (PRICE / SQFT).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    assert ppsf == 18744, ppsf
    times = (ppsf / fre).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    print(f"playhouse ${ppsf:,}/sq ft vs Fremont ${fre}/sq ft = {times}x")
    html = build_html(b64(TOWER, 1100), b64(HOUSE, 1100), fre, ppsf, times)
    base, ext = os.path.splitext(OUT)
    render(html, OUT, branded=False)
    render(html, f"{base}-hb{ext}", branded=True)
    print(f"wrote {OUT} (plain, Agent Hub) + {base}-hb{ext} (branded, harvrealtor.com)")


def build_html(tower, house, fre, ppsf, times):
    logo = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hb-logo-mark.png"), "rb").read()).decode()
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@500;600;700;800&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{W}px;height:{H}px;background:#fff;position:relative;overflow:hidden;font-family:Inter}}
.abs{{position:absolute}}
.hd{{top:22px;width:650px;height:150px;display:flex;align-items:center;justify-content:center;text-align:center;
     font:46px/1.12 'Archivo Black';color:#111}}
.h1{{left:30px}} .h2{{left:720px}}
.ph{{top:186px;width:650px;height:590px;overflow:hidden;border-radius:6px}}
.ph img{{width:100%;height:100%;object-fit:cover}}
.p1{{left:30px}} .p1 img{{object-position:50% 20%}}
.p2{{left:720px}} .p2 img{{object-position:50% 40%}}
.div{{left:698px;top:22px;width:4px;height:754px;background:#111}}
.cap{{left:46px;top:700px;padding:8px 14px;border-radius:6px;background:rgba(10,18,30,.62);color:#fff;
      font:600 19px/1.25 Inter;max-width:600px}}
.ban{{left:742px;top:600px;width:606px;border-radius:8px;overflow:hidden;box-shadow:0 4px 18px rgba(0,0,0,.35)}}
.ban .g{{background:#1d4a37;color:#fff;padding:12px 18px 12px 18px;display:flex;align-items:center;gap:14px}}
.ban .chev{{font:40px/1 'Archivo Black'}}
.ban .t{{font:30px/1.05 'Archivo Black';letter-spacing:.3px}}
.ban .s{{font:600 17px/1.3 Inter;opacity:.92;margin-top:4px}}
.ban .w{{background:#fff;color:#111;padding:10px 18px;font:800 34px/1.1 Inter}}
.foot1{{left:30px;top:798px;width:1340px;font:800 29px/1.25 Inter;color:{INK}}}
.foot1 b{{color:#c2410c}}
.foot2{{left:30px;top:880px;width:1100px;font:500 16px/1.4 Inter;color:{MUTED}}}
.mono{{position:absolute;right:34px;top:884px;height:50px;opacity:.20}}
.lock{{position:absolute;right:30px;top:892px;height:38px;display:flex;align-items:center;gap:9px}}
.lock img{{height:38px;opacity:.20}} .lock span{{color:{MUTED};opacity:.85;font:600 18px Inter}}
</style></head><body>
<div class="abs hd h1" id="h1">What the bank<br>is building:</div>
<div class="abs hd h2" id="h2">What the bank<br>approved me for:</div>
<div class="abs div"></div>
<div class="abs ph p1"><img src="data:image/jpeg;base64,{tower}"></div>
<div class="abs ph p2"><img src="data:image/jpeg;base64,{house}"></div>
<div class="abs cap" id="cap">A glass pyramid for up to 12,000 staff (JPMorgan&#8217;s planned London tower)</div>
<div class="abs ban" id="ban">
  <div class="g"><div class="chev">&#8250;</div><div><div class="t">NEW LISTING: COMING SOON!</div>
  <div class="s">Cozy 1 room cottage. About 16 sq ft. Mulch landscaping.</div></div></div>
  <div class="w">List Price: $299,900</div>
</div>
<div class="abs foot1" id="f1">That works out to <b>${ppsf:,} a square foot</b>. The median Fremont listing asks ${fre}.<br>Suddenly Fremont looks like a bargain.</div>
<div class="abs foot2" id="f2">A parody: both pictures are AI illustrations, not real buildings or listings. Tower size: JPMorgan&#8217;s own figure.
Fremont: median list price per square foot of homes on the market, Bay East MLS export, Dec. 14, 2026.</div>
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
    tmp = os.path.join("/private/tmp", f"bank-meme-{os.getpid()}.html")
    open(tmp, "w").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + tmp)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        for f in ["46px 'Archivo Black'", "800 29px Inter", "600 19px Inter", "500 16px Inter"]:
            assert pg.evaluate(f"document.fonts.check(\"{f}\")"), f"font did not load: {f}"
        over = pg.evaluate("""() => [...document.querySelectorAll('.hd,.cap,.ban,.foot1,.foot2')]
            .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1).map(e => e.id)""")
        assert not over, f"overflow: {over}"
        r = pg.evaluate("""() => { const q = id => document.getElementById(id).getBoundingClientRect();
            return {f1: q('f1').bottom, f2top: q('f2').top, f2: q('f2').bottom, ban: q('ban').bottom, cap: q('cap').bottom,
                    capr: q('cap').right, h1: q('h1').bottom}; }""")
        assert r["ban"] <= 776 and r["cap"] <= 776 and r["capr"] <= 680, r
        assert r["f1"] <= r["f2top"] - 4 and r["f2"] <= H - 8, r
        pg.evaluate(f"window.__brand({'true' if branded else 'false'})")
        pg.wait_for_timeout(150)
        lock = pg.evaluate("""() => { const e = document.querySelector('.lock,.mono'); const b = e.getBoundingClientRect();
            const f = document.getElementById('f2').getBoundingClientRect(); return [b.left, f.right]; }""")
        assert lock[0] > lock[1] + 8, f"brand overlaps the footnote: {lock}"
        pg.screenshot(path=out, full_page=False, type="jpeg", quality=88)
        b.close()
    os.remove(tmp)


if __name__ == "__main__":
    main()
