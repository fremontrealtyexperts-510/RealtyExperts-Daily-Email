#!/usr/bin/env python3
"""
make-ghost-open-house-meme.py  GHOST_JPG  OUT.jpg

12/15/26 daily (Real Estate section). A lighthearted picture for the Market Briefs story on Taiwan's
haunted homes (NPR, Nov. 28, 2026: in Kaohsiung, where prices are up about 73% in 10 years, agent
Guo Xinhong says such a home "may be reduced by around 30% or even half").

Picture: generated in Harv's Gemini (Nano Banana, Carbon), 12/15/26, inspected clean (no text, no
marks, blank flyers and clipboard). Prompt: ~/Downloads/gemini-photo/prompts/daily-121526-ghost-open-house-v2.json.
Not a real home or a listing. All lettering is ours.

Rendered as HTML through Playwright Chromium (Google Fonts); refuses to save if a font fails or text
overflows. Emits OUT.jpg (ghosted HB monogram, RE email + Agent Hub) and OUT-hb.jpg (HarvRealtor.com
lockup, harvrealtor.com / .net / app).
"""
import base64
import io
import os
import sys

from PIL import Image

GHOST, OUT = sys.argv[1:3]
W, H = 1400, 960
INK = "#1f2933"
MUTED = "#6f675a"


def b64(path, size):
    im = Image.open(path).convert("RGB")
    im.thumbnail((size, size))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    html = build_html(b64(GHOST, 2000))
    base, ext = os.path.splitext(OUT)
    render(html, OUT, branded=False)
    render(html, f"{base}-hb{ext}", branded=True)
    print(f"wrote {OUT} (plain, Agent Hub) + {base}-hb{ext} (branded, harvrealtor.com)")


def build_html(ghost):
    logo = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hb-logo-mark.png"), "rb").read()).decode()
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@500;600;700;800&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{W}px;height:{H}px;background:#fff;position:relative;overflow:hidden;font-family:Inter}}
.abs{{position:absolute}}
.hd{{left:30px;top:18px;width:1340px;height:124px;display:flex;align-items:center;justify-content:center;text-align:center;
     font:44px/1.12 'Archivo Black';color:#111}}
.hd b{{color:#c2410c;font-weight:normal}}
.ph{{left:30px;top:152px;width:1340px;height:640px;overflow:hidden;border-radius:6px}}
.ph img{{width:100%;height:100%;object-fit:cover;object-position:50% 40%}}
.bub{{left:905px;top:178px;width:400px;padding:16px 22px;border-radius:22px;background:#fff;color:#111;
      font:800 28px/1.2 Inter;box-shadow:0 4px 18px rgba(0,0,0,.28)}}
.bub:before{{content:"";position:absolute;left:-26px;top:40px;border-width:14px 28px 14px 0;border-style:solid;
      border-color:transparent #fff transparent transparent}}
.foot1{{left:30px;top:808px;width:1340px;height:44px;font:800 32px/1.25 Inter;color:{INK};text-align:center}}
.foot1 b{{color:#c2410c}}
.foot2{{left:30px;top:874px;width:1080px;font:500 16px/1.4 Inter;color:{MUTED}}}
.mono{{position:absolute;right:34px;top:884px;height:50px;opacity:.20}}
.lock{{position:absolute;right:30px;top:892px;height:38px;display:flex;align-items:center;gap:9px}}
.lock img{{height:38px;opacity:.20}} .lock span{{color:{MUTED};opacity:.85;font:600 18px Inter}}
</style></head><body>
<div class="abs hd" id="h1"><div>Taiwan&#8217;s hottest bargain: haunted homes at<br><b>around 30% off, or even half</b></div></div>
<div class="abs ph"><img src="data:image/jpeg;base64,{ghost}"></div>
<div class="abs bub" id="bub">Welcome! Please sign in. I&#8217;m the previous owner.</div>
<div class="abs foot1" id="f1">Motivated seller. <b>Very attached to the property.</b></div>
<div class="abs foot2" id="f2">A parody: an AI illustration, not a real home or listing. Discount: a Kaohsiung real estate agent,
quoted by NPR, Nov. 28, 2026.</div>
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
    tmp = os.path.join("/private/tmp", f"ghost-meme-{os.getpid()}.html")
    open(tmp, "w").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + tmp)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        for f in ["44px 'Archivo Black'", "800 32px Inter", "800 28px Inter", "500 16px Inter"]:
            assert pg.evaluate(f"document.fonts.check(\"{f}\")"), f"font did not load: {f}"
        over = pg.evaluate("""() => [...document.querySelectorAll('.hd,.bub,.foot1,.foot2')]
            .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1).map(e => e.id)""")
        assert not over, f"overflow: {over}"
        r = pg.evaluate("""() => { const q = id => document.getElementById(id).getBoundingClientRect();
            return {bub: q('bub').bottom, bubr: q('bub').right, f1: q('f1').bottom, f2top: q('f2').top, f2: q('f2').bottom}; }""")
        assert r["bub"] <= 420 and r["bubr"] <= 1360, r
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
