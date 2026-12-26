"""캐릭터 그림을 256색 PNG 로 줄이고, 움직임 그림(_i _w _a)은 60% 크기로 저장. render_heroes.py 뒤에 실행: python tools/shrink_art.py
게임은 움직임 그림을 기본 그림 크기에 맞춰 그리므로(anim_code._anim_load) 크기가 달라도 된다. 여러 번 실행해도 안전."""
import os, glob, re
import imagequant
from PIL import Image
d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "assets", "hero")
K = 0.6
a = b = 0
for f in sorted(glob.glob(os.path.join(d, "*.png"))):
    n = os.path.getsize(f); a += n
    im = Image.open(f)
    m = re.match(r"(.*)_[iwa]\d\.png$", f)
    small = False
    if m and os.path.exists(m.group(1) + ".png"):
        w, h = Image.open(m.group(1) + ".png").size
        if im.size == (w, h):
            im = im.convert("RGBA").convert("RGBa").resize((max(1, round(w * K)), max(1, round(h * K))), Image.LANCZOS).convert("RGBA")
            small = True
    if im.mode != "P":
        q = imagequant.quantize_pil_image(im.convert("RGBA"), dithering_level=1.0, max_colors=192 if m else 256, min_quality=0, max_quality=100)
        q.save(f + ".tmp", "PNG", optimize=True)
        if small or os.path.getsize(f + ".tmp") < n:
            os.replace(f + ".tmp", f)
        else:
            os.remove(f + ".tmp")
    b += os.path.getsize(f)
print("hero art %.1f MB -> %.1f MB" % (a / 1e6, b / 1e6))
