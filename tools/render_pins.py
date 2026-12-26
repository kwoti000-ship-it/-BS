"""감정 핀 3D 렌더 (Blender/Cycles): 말랑한 점토 이모지.  python tools/render_pins.py [번호 ...]
결과: game/assets/pin/p<번호>.png (투명 배경 256px). 번호는 netplay.PINS 순서."""
import bpy, math, os, sys
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "assets", "pin")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
PI = math.pi
R = 1.5
YEL, ORA, RED, BLU, PUR, PNK, GRN = (255, 196, 40), (255, 150, 40), (240, 66, 76), (84, 160, 255), (160, 110, 250), (255, 118, 170), (56, 205, 130)
INK, WHITE, TEAR, GOLD, TONGUE, BONE = (50, 22, 46), (255, 252, 250), (90, 190, 255), (255, 200, 36), (255, 100, 130), (236, 232, 240)


def lin(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def mat(col, rough=0.3, glow=0.16):
    n = "m%02x%02x%02x%d%d" % (*col, int(rough * 10), int(glow * 100))
    m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = lin(col)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Emission Color"].default_value = lin(col)
        b.inputs["Emission Strength"].default_value = glow
    return m


def link(o, m=None):
    bpy.context.collection.objects.link(o)
    if m:
        o.data.materials.append(m)
    return o


def mesh(v, f, col, smooth=True, rough=0.3, bevel=0.0):
    me = bpy.data.meshes.new("m"); me.from_pydata(v, [], f)
    o = link(bpy.data.objects.new("m", me), mat(col, rough))
    for p in me.polygons:
        p.use_smooth = smooth
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 4
        for p in me.polygons:
            p.use_smooth = True
    return o


def ball(x, y, z, r, col, s=(1, 1, 1), rot=0.0, rough=0.3):
    n, k = 40, 64
    v = [(math.sin(PI * j / n) * math.cos(2 * PI * i / k), math.sin(PI * j / n) * math.sin(2 * PI * i / k), math.cos(PI * j / n)) for j in range(n + 1) for i in range(k)]
    f = [[j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k] for j in range(n) for i in range(k)]
    o = mesh(v, f, col, True, rough)
    o.location = (x, y, z); o.scale = (r * s[0], r * s[1], r * s[2]); o.rotation_euler.z = rot
    return o


def front(x, y, lift=0.0):
    return math.sqrt(max(0.05, R * R - x * x - y * y)) + lift


def tube(pts, r, col, lift=0.05, on_head=True):
    """얼굴 표면을 따라가는 둥근 선"""
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6
    fine = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for i in range(8):
            fine.append((x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8))
    fine.append(pts[-1])
    sp = cu.splines.new("POLY"); sp.points.add(len(fine) - 1)
    for p, (x, y) in zip(sp.points, fine):
        p.co = (x, y, front(x, y, lift) if on_head else lift, 1)
    link(bpy.data.objects.new("c", cu), mat(col))
    for x, y in (fine[0], fine[-1]):
        ball(x, y, front(x, y, lift) if on_head else lift, r, col)


def bez(a, b, c, n=12):
    return [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in range(2)) for t in (j / n for j in range(n + 1))]


def slab(pts, z, th, col, bev=0.08, rough=0.28):
    n = len(pts)
    v = [(x, y, z) for x, y in pts] + [(x, y, z + th) for x, y in pts]
    f = [list(range(n))[::-1], [i + n for i in range(n)]] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return mesh(v, f, col, False, rough, bev)


def star(x, y, r, z, col, th=0.18):
    return slab([(x + math.cos(PI / 2 + k * PI / 5) * (r if k % 2 == 0 else r * 0.46), y + math.sin(PI / 2 + k * PI / 5) * (r if k % 2 == 0 else r * 0.46)) for k in range(10)], z, th, col, 0.05)


def heart(x, y, r, z, col, th=0.22):
    pts = []
    for i in range(36):
        t = 2 * PI * i / 36
        pts.append((x + r * math.sin(t) ** 3, y + r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    return slab(pts, z, th, col, 0.09)


def text(s, x, y, z, size, col, depth=0.14):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.align_x = cu.align_y = "CENTER"
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT)
    cu.extrude = depth; cu.bevel_depth = 0.035; cu.bevel_resolution = 3
    o = link(bpy.data.objects.new("t", cu), mat(col, 0.25)); o.location = (x, y, z)


def head(col):
    ball(0, 0, 0, R, col, rough=0.34)


def eye(x, y=0.3, r=0.2):
    ball(x, y, front(x, y, -0.03), r, INK, (1, 1.25, 0.6), rough=0.15)
    ball(x - r * 0.3, y + r * 0.55, front(x, y, r * 0.6), r * 0.3, WHITE)


def arc_eye(x, y=0.28, up=True):
    k = 1 if up else -1
    tube(bez((x - 0.28, y - 0.08 * k), (x, y + 0.3 * k), (x + 0.28, y - 0.08 * k)), 0.085, INK)


def smile(y=-0.45, w=0.6, d=0.36):
    tube(bez((-w, y), (0, y - d * 1.6), (w, y)), 0.09, INK)


def mouth(y, w, h, tongue=True):
    pts = [(-w, y)] + [(math.cos(PI + PI * i / 24) * w, y + math.sin(PI + PI * i / 24) * h) for i in range(1, 24)] + [(w, y)]
    z = front(0, y - h * 0.5, -0.16)
    slab(pts, z, 0.27, INK, 0.07)
    if tongue:
        ball(0, y - h * 0.68, z + 0.2, 1, TONGUE, (w * 0.5, h * 0.27, 0.13))
    slab([(-w * 0.75, y - 0.03), (w * 0.75, y - 0.03), (w * 0.68, y - h * 0.2), (-w * 0.68, y - h * 0.2)], z + 0.2, 0.1, WHITE, 0.03)


def blush(y=-0.2, x=0.95):
    for s in (-1, 1):
        ball(s * x, y, front(x, y, -0.07), 0.24, (255, 110, 120), (1.15, 0.75, 0.4), s * 0.2)


def drop(x, y, r, z=None):
    z = front(x, y, 0.1) if z is None else z
    ball(x, y, z, r, TEAR, (0.85, 1, 0.8), rough=0.1)
    n = 40
    v = [(x + math.cos(2 * PI * i / n) * r * 0.74, y + r * 0.5, z + math.sin(2 * PI * i / n) * r * 0.68) for i in range(n)] + [(x, y + r * 1.9, z)]
    mesh(v, [[i, (i + 1) % n, n] for i in range(n)], TEAR, True, 0.1)


def brow(pts, r=0.09):
    tube(pts, r, INK, 0.08)


def thumb(down):
    c = BLU if not down else PUR
    k = -1 if down else 1
    cap = lambda a, b, r: (tube([a, b], r, YEL, 0.0, False))
    cap((-0.35, -0.55 * k), (0.55, -0.55 * k), 0.55)          # 주먹
    cap((-0.3, -0.15 * k), (-0.05, 1.05 * k), 0.34)           # 엄지
    for i, yy in enumerate((-0.05, -0.43, -0.81)):
        ball(0.82, yy * k, 0.28, 0.23, YEL, (1.25, 0.9, 1))
    tube([(-1.12, -0.95 * k), (-1.12, -0.2 * k)], 0.3, c, 0.0, False)


def make(i):
    if i == 0: thumb(False)
    elif i == 1: thumb(True)
    elif i == 2:
        heart(0, 0.1, 1.6, -0.3, RED, 0.6)
        ball(-0.7, 0.75, 0.42, 0.2, WHITE, (1.3, 0.7, 0.3), 0.6)
    elif i == 3:                                   # ㅋㅋ
        head(YEL); arc_eye(-0.52); arc_eye(0.52); mouth(-0.2, 0.9, 0.85)
        for s in (-1, 1): drop(s * 1.22, -0.05, 0.3)
    elif i == 4:                                   # ㅠㅠ
        head(YEL)
        for s in (-1, 1):
            arc_eye(s * 0.55, 0.32, False); tube([(s * 0.55, 0.12), (s * 0.62, -0.5), (s * 0.68, -1.05)], 0.17, TEAR, 0.06)
        tube(bez((-0.35, -0.75), (0, -0.3), (0.35, -0.75)), 0.085, INK)
    elif i in (5, 14):                             # 빡침 · 분노
        head(ORA if i == 5 else RED)
        for s in (-1, 1):
            eye(s * 0.5, 0.08, 0.19); brow([(s * 0.92, 0.72), (s * 0.18, 0.34)], 0.12)
        if i == 5: tube(bez((-0.45, -0.72), (0, -0.28), (0.45, -0.72)), 0.1, INK)
        else: mouth(-0.45, 0.6, 0.55, False)
        for a in range(4):
            an = a * PI / 2 + PI / 4; cx, cy = 0.95, 0.98
            tube(bez((cx + math.cos(an - 0.6) * 0.36, cy + math.sin(an - 0.6) * 0.36), (cx + math.cos(an) * 0.05, cy + math.sin(an) * 0.05),
                     (cx + math.cos(an + 0.6) * 0.36, cy + math.sin(an + 0.6) * 0.36)), 0.06, (190, 10, 40), 1.0, True)
    elif i == 6:                                   # GG
        ball(0, 0, -0.5, 1.6, (70, 120, 240), (1, 1, 0.45))
        text("GG", 0, -0.15, 0.3, 2.5, WHITE, 0.2)
        star(0, 1.05, 0.4, 0.15, GOLD)
    elif i == 7: head(YEL); arc_eye(-0.52); arc_eye(0.52); mouth(-0.25, 0.72, 0.68); blush()
    elif i == 8:
        head(YEL); eye(-0.52, 0.3, 0.23); arc_eye(0.52); smile(); blush(); ball(0.12, -0.92, front(0.12, -0.92, -0.04), 0.24, TONGUE, (1, 1.1, 0.55))
    elif i == 9:                                   # 멘붕
        head(BLU)
        for s in (-1, 1):
            ball(s * 0.55, 0.25, front(0.55, 0.25, -0.16), 0.38, WHITE, (1, 1, 0.6))
            tube([(s * 0.55 + math.cos(k * 0.5) * k * 0.012, 0.25 + math.sin(k * 0.5) * k * 0.012) for k in range(26)], 0.035, INK, 0.12)
        tube([(-0.6 + k * 0.2, -0.65 + (0.11 if k % 2 else -0.11)) for k in range(7)], 0.07, INK)
    elif i == 10:                                  # 쿨
        head(YEL)
        for s in (-1, 1):
            slab([(s * 0.1, 0.55), (s * 1.12, 0.55), (s * 1.0, 0.05), (s * 0.62, -0.1), (s * 0.2, 0.08)][::s], 1.34, 0.2, (36, 30, 66), 0.07, 0.08)
            tube([(s * 0.75 - 0.14, 0.28), (s * 0.75 + 0.06, 0.42)], 0.035, (170, 220, 255), 1.6, False)
        tube([(-1.35, 0.5), (0, 0.48), (1.35, 0.5)], 0.07, INK, 0.22)
        tube(bez((-0.35, -0.6), (0.2, -0.95), (0.6, -0.45)), 0.09, INK)
    elif i == 11:                                  # 졸림
        head(PUR); arc_eye(-0.52, 0.2, False); arc_eye(0.52, 0.2, False); ball(-0.1, -0.6, front(-0.1, -0.6, -0.08), 0.27, INK, (1, 1.1, 0.5))
        ball(0.55, -0.72, front(0.55, -0.72, 0.18), 0.37, (180, 224, 255), rough=0.05)
        text("Z", 0.85, 0.9, 1.5, 1.3, WHITE, 0.07); text("z", 1.4, 1.45, 1.3, 0.85, WHITE, 0.05)
    elif i == 12:                                  # 사랑
        head(YEL)
        for s in (-1, 1): heart(s * 0.56, 0.32, 0.45, 1.28, RED)
        mouth(-0.35, 0.55, 0.5); blush(-0.25, 1.05)
    elif i == 13:                                  # 놀람
        head(YEL)
        for s in (-1, 1):
            ball(s * 0.5, 0.32, front(0.5, 0.32, -0.14), 0.34, WHITE, (1, 1.1, 0.6)); eye(s * 0.5, 0.32, 0.14)
            brow(bez((s * 0.8, 0.88), (s * 0.5, 1.15), (s * 0.22, 0.92)), 0.07)
        ball(0, -0.6, front(0, -0.6, -0.12), 0.38, INK, (1, 1.2, 0.5))
    elif i == 15:                                  # 눈물
        head(YEL)
        for s in (-1, 1):
            eye(s * 0.52, 0.18, 0.28); brow([(s * 0.9, 0.62), (s * 0.3, 0.82)], 0.07); drop(s * 0.82, -0.35, 0.2)
        tube(bez((-0.24, -0.8), (0, -0.52), (0.24, -0.8)), 0.08, INK)
    elif i == 16:                                  # 우쭐
        head(YEL)
        for s in (-1, 1):
            eye(s * 0.52 + 0.1, 0.18, 0.15); tube([(s * 0.52 - 0.28, 0.36), (s * 0.52 + 0.28, 0.36)], 0.09, INK)
        brow([(-0.85, 0.7), (-0.25, 0.62)]); brow(bez((0.22, 0.8), (0.55, 1.05), (0.88, 0.75)))
        tube(bez((-0.4, -0.62), (0.2, -0.82), (0.62, -0.34)), 0.09, INK); blush()
    elif i == 17:                                  # 별눈
        head(YEL); star(-0.56, 0.32, 0.48, 1.26, ORA); star(0.56, 0.32, 0.48, 1.26, ORA); mouth(-0.3, 0.72, 0.65)
    elif i == 18:                                  # 해골
        ball(0, 0.22, 0, 1.38, BONE, (1, 0.95, 0.9)); slab([(-0.72, -0.55), (0.72, -0.55), (0.6, -1.45), (-0.6, -1.45)], -0.1, 0.9, BONE, 0.24)
        for s in (-1, 1):
            ball(s * 0.52, 0.05, 1.1, 0.38, INK, (1, 1.08, 0.4)); ball(s * 0.52, 0.0, 1.3, 0.1, (255, 60, 90))
        ball(0, -0.46, 1.2, 0.14, INK, (0.9, 1.2, 0.5))
        for x in (-0.3, 0, 0.3): tube([(x, -1.02), (x, -1.34)], 0.045, INK, 0.83, False)
    elif i == 19:                                  # 왕관
        head(YEL); arc_eye(-0.5, 0.05); arc_eye(0.5, 0.05); smile(-0.48, 0.55, 0.34); blush(-0.3)
        slab([(-0.95, 0.72), (0.95, 0.72), (1.2, 1.82), (0.52, 1.32), (0, 1.98), (-0.52, 1.32), (-1.2, 1.82)], 0.9, 0.4, GOLD, 0.09, 0.2)
        for x, c in ((0, RED), (-0.55, BLU), (0.55, GRN)): ball(x, 1.0, 1.32, 0.14, c, rough=0.08)
    elif i == 20:                                  # 불타오른다
        def flame(s, dy, z, col):
            p = [(0, 1.75), (0.35, 1.1), (0.55, 0.65), (1.0, 1.05), (1.35, 0.2), (1.38, -0.5), (1.0, -1.15), (0, -1.5), (-1.0, -1.15), (-1.38, -0.5), (-1.3, 0.25), (-0.85, 0.9), (-0.75, 0.35), (-0.45, 0.95)]
            slab([(x * s, y * s + dy) for x, y in p], z, 0.5, col, 0.22)
        flame(1.0, 0, -0.3, (255, 92, 30)); flame(0.7, -0.35, 0.1, ORA); flame(0.44, -0.6, 0.45, (255, 224, 90))
        for s in (-1, 1):
            ball(s * 0.3, -0.45, 1.05, 0.13, INK, (1, 1.3, 0.6)); tube([(s * 0.56, -0.12), (s * 0.14, -0.3)], 0.07, INK, 1.1, False)
        tube(bez((-0.24, -0.82), (0, -1.08), (0.24, -0.82)), 0.06, INK, 1.08, False)
    elif i == 21:                                  # ㅇㅈ
        ball(0, 0, -0.5, 1.6, (236, 62, 108), (1, 1, 0.45)); text("ㅇㅈ", 0, 0, 0.3, 2.4, WHITE, 0.2)
    else:                                          # ㄱㄱ
        slab([(-1.6, 0.72), (0.5, 0.72), (0.5, 1.35), (1.75, 0), (0.5, -1.35), (0.5, -0.72), (-1.6, -0.72)], -0.2, 0.55, GRN, 0.18)
        text("ㄱㄱ", -0.3, 0, 0.55, 1.9, WHITE, 0.14)


def render(i):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    make(i)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin((150, 130, 215)); bg.inputs["Strength"].default_value = 0.55
    for loc, e, col in (((-4, 4, 6), 420, (255, 244, 230)), ((5, -2, 3), 170, (130, 170, 255)), ((1, -5, 1), 220, (255, 130, 210))):
        l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = e, lin(col)[:3], 3
        o = link(bpy.data.objects.new("a", l)); o.location = loc
        o.rotation_euler = Vector(loc).to_track_quat("Z", "Y").to_euler()
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 4.0
    co = link(bpy.data.objects.new("c", cam)); co.location = (0, 0.08, 12); sc.camera = co
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(OUT, "p%d.png" % i)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for i in ([int(a) for a in sys.argv[1:]] or range(23)):
        render(i)
