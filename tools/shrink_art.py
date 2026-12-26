"""캐릭터 그림을 256색 PNG 로 줄임 (눈에 띄는 차이 없이 용량 1/3). render_heroes.py 뒤에 실행: python tools/shrink_art.py"""
import os, glob
import imagequant
from PIL import Image
d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "assets", "hero")
a = b = 0
for f in sorted(glob.glob(os.path.join(d, "*.png"))):
    n = os.path.getsize(f); a += n
    im = Image.open(f)
    if im.mode != "P":
        q = imagequant.quantize_pil_image(im.convert("RGBA"), dithering_level=1.0, max_colors=256, min_quality=0, max_quality=100)
        q.save(f + ".tmp", "PNG", optimize=True)
        if os.path.getsize(f + ".tmp") < n:
            os.replace(f + ".tmp", f)
        else:
            os.remove(f + ".tmp")
    b += os.path.getsize(f)
print("hero art %.1f MB -> %.1f MB" % (a / 1e6, b / 1e6))
