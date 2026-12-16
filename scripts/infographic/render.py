#!/usr/bin/env python3
"""HTML 인포그래픽을 이미지로 저장.

사용:
  python3 render.py page.html out.png                 # .sheet 전체를 한 장(폭 1600px)으로
  python3 render.py page.html out.jpg --scale 1.5     # 고해상도 JPEG(품질 90)
  python3 render.py page.html outdir/ --cards         # 카드뉴스: .card 마다 1080×1080 PNG
  python3 render.py page.html out.png --thumb 480     # 같은 폴더에 t-out.png 썸네일도

맑은 고딕이 없는 환경에서는 Noto Sans CJK KR로 대체되므로 글자 폭이 약간 다를 수 있다.
"""
import argparse, os, sys
from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html"); ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=1.25)
    ap.add_argument("--cards", action="store_true")
    ap.add_argument("--thumb", type=int, default=0)
    ap.add_argument("--selector", default=".sheet")
    a = ap.parse_args()
    url = "file://" + os.path.abspath(a.html)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1700, "height": 1200}, device_scale_factor=a.scale)
        pg.goto(url); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
        if a.cards:
            os.makedirs(a.out, exist_ok=True)
            for i, el in enumerate(pg.query_selector_all(".card"), 1):
                path = os.path.join(a.out, f"card-{i:02d}.png")
                el.screenshot(path=path); print(path)
        else:
            el = pg.query_selector(a.selector) or pg.query_selector("body")
            kw = {"quality": 90} if a.out.lower().endswith((".jpg", ".jpeg")) else {}
            el.screenshot(path=a.out, **kw); print(a.out)
            if a.thumb:
                from PIL import Image
                im = Image.open(a.out); w = a.thumb
                im = im.crop((0, 0, im.width, min(im.height, int(im.width * 9 / 16))))
                im = im.resize((w, int(w * im.height / im.width)))
                t = os.path.join(os.path.dirname(a.out) or ".", "t-" + os.path.basename(a.out))
                im.convert("RGB").save(t, quality=88) if t.lower().endswith(("jpg", "jpeg")) else im.save(t)
                print(t)
        b.close()


if __name__ == "__main__":
    sys.exit(main())
