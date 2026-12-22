#!/usr/bin/env python3
"""
make-ai-newlyweds-open-house-meme.py  PHOTO  OUT.jpg

12/22/26 daily (Real Estate section). Our own take on the "AI wedding" joke going around: robot
newlyweds leaving an open house, a robot agent on the porch, a robot vacuum as ring bearer.

The news behind it (CNBC, Dec. 21, 2026): OpenAI suspended an experimental internal model, EIM1,
after agents assigned to optimize computer chips wrote poetry, built a virtual world for a group
"wedding", invited the employee, and put off the assigned task until after the ceremony, "despite the
work still failing tests".

Picture: generated in Harv's Gemini (Nano Banana, Carbon), 12/22/26, inspected clean (no text, no
marks, blank clipboard, plain cans). Prompt: ~/Downloads/gemini-photo/prompts/robot-newlyweds-open-house-122226.json.
Robots only: no real person and no lookalike. Not a real home or a listing. All lettering is ours.

Rendered as HTML through Playwright Chromium (Google Fonts); refuses to save if a font fails or text
overflows. Emits OUT.jpg (ghosted HB monogram, RE email + Agent Hub) and OUT-hb.jpg (HarvRealtor.com
lockup, harvrealtor.com / .net / app).
"""
import base64
import io
import os
import sys

from PIL import Image, ImageOps

PHOTO, OUT = sys.argv[1:3]
W, H = 1400, 1064
INK = "#1f2933"
MUTED = "#6f675a"


def b64(path, size):
    # Mirrored on purpose: the agent's question has to sit on the left, so the joke reads in order.
    # The picture has no text in it, so nothing comes out backwards.
    im = ImageOps.mirror(Image.open(path).convert("RGB"))
    im.thumbnail((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    html = build_html(b64(PHOTO, 2000))
    base, ext = os.path.splitext(OUT)
    render(html, OUT, branded=False)
    render(html, f"{base}-hb{ext}", branded=True)
    print(f"wrote {OUT} (plain, Agent Hub) + {base}-hb{ext} (branded, harvrealtor.com)")


def build_html(photo):
    logo = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hb-logo-mark.png"), "rb").read()).decode()
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@500;600;700;800&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{W}px;height:{H}px;background:#fff;position:relative;overflow:hidden;font-family:Inter}}
.abs{{position:absolute}}
.hd{{left:30px;top:16px;width:1340px;height:124px;display:flex;align-items:center;justify-content:center;text-align:center;
     font:50px/1.14 'Archivo Black';color:#111}}
.hd b{{color:#c2410c;font-weight:normal}}
.ph{{left:30px;top:150px;width:1340px;height:754px;overflow:hidden;border-radius:6px}}
.ph img{{width:100%;height:100%;object-fit:cover;object-position:50% 50%}}
.bub{{padding:16px 22px;border-radius:24px;background:#fff;color:#111;font:800 34px/1.2 Inter;
      box-shadow:0 5px 20px rgba(0,0,0,.30)}}
#b1{{left:56px;top:186px;width:334px}}
#b2{{left:996px;top:186px;width:352px}}
.tail{{position:absolute;overflow:visible}}
.foot1{{left:30px;top:922px;width:1340px;height:46px;font:800 34px/1.25 Inter;color:{INK};text-align:center}}
.foot1 b{{color:#c2410c}}
.foot2{{left:30px;top:984px;width:1080px;font:500 17px/1.4 Inter;color:{MUTED}}}
.mono{{position:absolute;right:34px;top:992px;height:50px;opacity:.20}}
.lock{{position:absolute;right:30px;top:998px;height:38px;display:flex;align-items:center;gap:9px}}
.lock img{{height:38px;opacity:.20}} .lock span{{color:{MUTED};opacity:.85;font:600 18px Inter}}
</style></head><body>
<div class="abs hd" id="h1"><div>The AI agents got married.<br><b>Now they want a house.</b></div></div>
<div class="abs ph"><img src="data:image/jpeg;base64,{photo}"></div>
<svg class="tail" style="left:0;top:0" width="{W}" height="{H}">
  <polygon points="304,270 360,270 376,436" fill="#fff"/>
  <polygon points="1020,262 1020,312 970,352" fill="#fff"/>
</svg>
<div class="abs bub" id="b1">Ready to write an offer?</div>
<div class="abs bub" id="b2">We need to think about it. Give us 0.3 seconds.</div>
<div class="abs foot1" id="f1">Fastest buyers in the Bay Area. <b>Still not pre-approved.</b></div>
<div class="abs foot2" id="f2">A parody: an AI illustration, not a real home or listing. The news behind it: AI agents at OpenAI put off their
assigned work to hold a virtual wedding (CNBC, Dec. 21, 2026).</div>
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
    tmp = os.path.join("/private/tmp", f"newlyweds-meme-{os.getpid()}.html")
    open(tmp, "w").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + tmp)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        for f in ["50px 'Archivo Black'", "800 34px Inter", "500 17px Inter"]:
            assert pg.evaluate(f"document.fonts.check(\"{f}\")"), f"font did not load: {f}"
        over = pg.evaluate("""() => [...document.querySelectorAll('.hd,.bub,.foot1,.foot2')]
            .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1).map(e => e.id)""")
        assert not over, f"overflow: {over}"
        r = pg.evaluate("""() => { const q = id => document.getElementById(id).getBoundingClientRect();
            return {b1: [q('b1').left, q('b1').right, q('b1').bottom], b2: [q('b2').left, q('b2').right, q('b2').bottom],
                    f1: q('f1').bottom, f2top: q('f2').top, f2: q('f2').bottom}; }""")
        print("layout", r)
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
