"""티어 카드 배경 3D 렌더러 (Blender/Cycles).  python tools/render_cards.py [티어 ...]
결과: game/assets/card/c<번호>.jpg (600x500). 카드 아래 22% 는 이름판이 덮고, 가운데에 캐릭터가 선다."""
import bpy, math, os, sys, random
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_emblems as R
from render_emblems import mat, tube, cone, ball, plate, crystal, mesh_obj, lin, PI

OUT = os.path.join(R.ROOT, "game", "assets", "card")
W, H, SPP = 600, 500, int(os.environ.get("SPP", 40))
FOG = [(0, 0, 0)]        # 거리 안개 색 (카드마다)


def hazy(m, near=14.0, far=75.0, amount=0.93):
    """멀수록 안개 색에 잠기게"""
    if m.get("hazy"):
        return m
    m["hazy"] = 1
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    out = N["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    cd = N.new("ShaderNodeCameraData")
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = near, far
    mr.inputs["To Max"].default_value = amount
    L.new(cd.outputs["View Z Depth"], mr.inputs["Value"])
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin(FOG[0])
    mx = N.new("ShaderNodeMixShader")
    L.new(mr.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def stone(col, name, rough=0.85, scale=1.4, bump=0.9):
    return mat(name, col, 0.0, rough, 0.85, bump, scale)


def fire(col, s=3.0):
    s = 0.45 + s * 0.3                      # 하얗게 타지 않게
    return mat("fire%02x%02x%02x_%d" % (*col, int(s * 10)), col, 0, 1, emit=col, strength=s)


def rock(c, r, m, s=(1, 1, 1), rough=0.35, seed=0, sub=4):
    o = ball((0, 0, 0), r, m, sub=sub)
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    for v in o.data.vertices:
        k = 1 + noise.fractal(v.co / r * 1.3 + off, 0.8, 2.0, 5) * rough
        v.co = Vector((v.co.x * s[0] * k, v.co.y * s[1] * k, v.co.z * s[2] * k))
    o.location = c
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def terrain(m, z=-3.0, amp=1.0, seed=0, flat=4.0, rise=0.0, x=(-45, 45), y=(-6, 70), n=150):
    vs, fs = [], []
    for j in range(n + 1):
        yy = y[0] + (y[1] - y[0]) * j / n
        for i in range(n + 1):
            xx = x[0] + (x[1] - x[0]) * i / n
            side = min(1.0, max(0.0, (abs(xx) - flat) / 8.0))
            h = noise.fractal(Vector((xx * 0.13 + seed, yy * 0.13, seed * 2.1)), 0.9, 2.1, 6)
            vs.append((xx, yy, z + h * amp * (0.35 + side * 1.6) + side * rise))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append([a, a + 1, a + n + 2, a + n + 1])
    return mesh_obj("terrain", vs, fs, m, False)


def peak(cx, cy, z, h, r, m, seed, sharp=1.6, crater=0.0, lava=None):
    n, k = 90, 130
    vs, fs = [], []
    for j in range(n + 1):
        t = j / n
        for i in range(k):
            a = i * 2 * PI / k
            rr = r * (1 - t * (1 - crater))
            nz = noise.fractal(Vector((math.cos(a) * 2.2 + seed, math.sin(a) * 2.2, t * 3.0)), 0.8, 2.1, 6)
            rr *= 1 + nz * 0.55
            vs.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + h * (t ** sharp) + nz * h * 0.07))
    for j in range(n):
        for i in range(k):
            a, b = j * k + i, j * k + (i + 1) % k
            fs.append([a, b, b + k, a + k])
    mesh_obj("peak", vs, fs, m, False)


def box(c, s, m, bev=0.05):
    x, y, z = c
    sx, sy, sz = (v / 2 for v in s)
    o = plate([(x - sx, y - sy), (x + sx, y - sy), (x + sx, y + sy), (x - sx, y + sy)], m, z=z, th=sz * 2, bev=bev, seg=2)
    return o


def column(x, y, z0, h, r, m, broken=False, seed=0):
    n = 40
    vs, fs = [], []
    rows = 30
    for j in range(rows + 1):
        t = j / rows
        for i in range(n):
            a = i * 2 * PI / n
            rr = r * (1 - 0.14 * t) * (1 - 0.09 * (i % 2))
            zz = z0 + h * t
            if broken and j == rows:
                zz += noise.noise(Vector((i * 0.35, seed, 0))) * r * 2.5
            vs.append((x + math.cos(a) * rr, y + math.sin(a) * rr, zz))
    for j in range(rows):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            fs.append([a, b, b + n, a + n])
    fs.append([rows * n + i for i in range(n)])
    mesh_obj("col", vs, fs, m, False)
    box((x, y, z0 + 0.15), (r * 2.8, r * 2.8, 0.3), m)
    if not broken:
        box((x, y, z0 + h + 0.2), (r * 2.9, r * 2.9, 0.4), m)


def motes(n, col, s, seed, zr=(-2.5, 5), yr=(-3, 9), size=0.02):
    rr = random.Random(seed)
    m = fire(col, s)
    for _ in range(n):
        y = rr.uniform(*yr)
        ball((rr.uniform(-6, 6) * (1 + y / 14), y, rr.uniform(*zr)), size * rr.uniform(0.35, 1.3), m, sub=1)


def disc(x, y, z, r, m, rim=False):
    pts = [(math.cos(i * PI / 48) * r, math.sin(i * PI / 48) * r) for i in range(96)]
    if rim:
        return tube([(x + a, y, z + b) for a, b in pts], [rim] * 96, m, closed=True, smooth_path=False, sides=10)
    return mesh_obj("disc", [(x + a, y, z + b) for a, b in pts], [list(range(96))], m, False)


def light(kind, loc, energy, col, size=1.0, to=(0, 6, 0)):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = energy, lin(col)[:3]
    if kind == "AREA":
        l.size = size
    elif kind == "POINT":
        l.shadow_soft_size = size
    o = bpy.data.objects.new("l", l)
    o.location = loc
    o.rotation_euler = (Vector(loc) - Vector(to)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


# ------------------------------------------------------------------ 풍경
def s0():                                   # 지옥 대장간
    w = stone((92, 66, 54), "brick", scale=2.5)
    rr = random.Random(1)
    for row in range(14):
        for i in range(-9, 10):
            box((i * 1.25 + (row % 2) * 0.62, 12 + rr.uniform(-0.12, 0.12), -3 + row * 0.66), (1.18, 1.0, 0.6), w, 0.08)
    terrain(stone((60, 46, 42), "floor"), z=-3, amp=0.3, y=(-6, 12))
    for sg in (-1, 1):
        x = sg * 4.3
        disc(x, 11.35, -0.9, 1.5, fire((255, 96, 8), 2.6))
        box((x, 11.3, -2.1), (3.0, 0.2, 2.4), fire((255, 80, 0), 1.6))
        for k in range(15):
            a = k * PI / 14
            rock((x + math.cos(a) * 1.75, 11.0, -0.9 + math.sin(a) * 1.75), 0.42, w, seed=k)
        for k in range(14):
            rock((x + rr.uniform(-1.5, 1.5), 10.6 + rr.uniform(-.4, .4), -2.8 + rr.uniform(0, .5)), 0.3, stone((40, 24, 20), "coal"), seed=k + 3)
            ball((x + rr.uniform(-1.2, 1.2), 10.4, -2.55 + rr.uniform(-.1, .4)), 0.09, fire((255, 140, 20), 6), sub=2)
        light("POINT", (x, 9.8, -0.8), 900, (255, 110, 30), 0.8)
    for x, z in ((-2.3, 3.0), (0.6, 4.2), (2.6, 2.6)):
        for k in range(16):
            cz = 6 - k * 0.27
            if cz < z: break
            pts = [(x + math.cos(i * PI / 6) * (0.14 if k % 2 else 0.02), 9 + math.cos(i * PI / 6) * (0.02 if k % 2 else 0.14), cz + math.sin(i * PI / 6) * 0.19) for i in range(12)]
            tube(pts, [0.04] * 12, R.iron(), closed=True, smooth_path=False, sides=8)
    motes(70, (255, 130, 20), 5, 3, size=0.028)
    return ((44, 16, 8), (20, 6, 4), (90, 34, 12))


def s1():                                   # 달밤의 설산
    disc(9, 80, 17, 4.2, fire((214, 226, 255), 1.5))
    light("SUN", (14, 20, 16), 2.4, (150, 180, 255), to=(0, 0, 0))
    snow = stone((150, 164, 196), "snow", 0.7, 1.0, 0.6)
    terrain(snow, amp=1.6, seed=2, rise=0.8)
    rk = stone((86, 96, 128), "mrock", scale=0.35)
    for x, y, h, r, sd in ((-22, 60, 20, 16, 1), (-4, 75, 17, 17, 5), (20, 62, 19, 15, 9), (36, 70, 15, 14, 3)):
        peak(x, y, -4, h, r, rk, sd, 1.5)
        peak(x, y - 0.5, -4 + h * 0.62, h * 0.4, r * 0.34, snow, sd, 1.1)
    pine = stone((20, 30, 40), "pine", scale=4)
    rr = random.Random(5)
    for _ in range(90):
        x = rr.choice((-1, 1)) * rr.uniform(4.2, 20); y = rr.uniform(8, 32); h = rr.uniform(1.6, 4.2)
        tube([(x, y, -3), (x, y, -3 + h)], [0.1, 0.03], pine, sides=6)
        for k in range(7):
            z = -3 + h * (0.22 + k * 0.11)
            cone((x, y, z), (x, y, z + h * 0.2), h * 0.2 * (1 - k * 0.11), pine)
    rock((-4.6, 8, -2.4), 1.8, rk, (1, 0.8, 1.1), 0.5, 4)
    motes(130, (220, 232, 255), 1.4, 7, zr=(-2, 6), size=0.022)
    return ((44, 62, 112), (4, 6, 20), (60, 82, 140))


def s2():                                   # 황혼의 신전
    g = stone((168, 124, 64), "sand", 0.65, 2.0, 0.6)
    terrain(stone((110, 80, 44), "sfloor"), amp=0.12, y=(-6, 40))
    for k in range(6):
        for sg in (-1, 1):
            column(sg * 4.6, 5 + k * 4.4, -3, 8, 0.62, g)
    for k in range(7):
        box((0, 24 + k * 0.7, -3 + k * 0.3), (9 - k * 0.5, 0.7, 0.3 + 0.02), g)
    disc(0, 48, 3.2, 4.6, fire((255, 190, 80), 2.2))
    disc(0, 40, 3.2, 6.2, R.gold(), rim=0.45)
    for k in range(24):
        a = k * PI / 12
        cone((math.cos(a) * 6.6, 40, 3.2 + math.sin(a) * 6.6), (math.cos(a) * (9.5 if k % 2 else 8), 40, 3.2 + math.sin(a) * (9.5 if k % 2 else 8)), 0.5, R.gold())
    light("AREA", (0, 34, 5), 9000, (255, 180, 70), 8, to=(0, 0, 0))
    light("AREA", (-5, -1, 6), 260, (255, 214, 150), 3)
    motes(60, (255, 214, 120), 3, 9, size=0.018)
    return ((150, 96, 32), (34, 14, 4), (200, 130, 40))


def s3():                                   # 강철의 도시
    st = mat("citysteel", (60, 90, 96), 0.8, 0.4, 0.8, 0.6, 1.2)
    lamp = fire((40, 240, 214), 3.2)
    terrain(st, amp=0.15, y=(-6, 60))
    rr = random.Random(11)
    for i in range(70):
        x = rr.choice((-1, 1)) * rr.uniform(3.6, 24); y = rr.uniform(12, 50); h = rr.uniform(3, 11); w = rr.uniform(0.8, 2.0)
        box((x, y, -3 + h / 2), (w, w, h), st, 0.08)
        cone((x, y, -3 + h), (x, y, -3 + h + rr.uniform(0.6, 2.4)), w * 0.5, st)
        for k in range(int(h * 1.6)):
            if rr.random() > 0.55:
                box((x + rr.uniform(-.3, .3) * w, y - w / 2 - 0.03, -3 + 0.5 + k * 0.55), (0.14, 0.05, 0.2), lamp, 0)
    disc(0, 30, 4.5, 6.4, st, rim=0.55)
    disc(0, 29.6, 4.5, 6.4, lamp, rim=0.09)
    disc(0, 30, 4.5, 4.8, lamp, rim=0.07)
    for k in range(12):
        a = k * PI / 6
        tube([(math.cos(a) * 4.8, 30, 4.5 + math.sin(a) * 4.8), (math.cos(a) * 6.4, 30, 4.5 + math.sin(a) * 6.4)], [0.2, 0.2], st)
    for sg in (-1, 1):
        box((sg * 5.2, 9, 0.5), (1.3, 1.3, 9), st, 0.12)
        box((sg * 4.52, 8.34, 0.8), (0.08, 0.05, 6), lamp, 0)
    light("AREA", (0, 26, 5), 2600, (40, 220, 200), 6, to=(0, 0, 0))
    light("AREA", (-6, -1, 6), 320, (150, 200, 230), 3)
    motes(40, (120, 255, 235), 3, 13, size=0.016)
    return ((10, 74, 80), (2, 10, 16), (16, 110, 112))


def s4():                                   # 얼음 심연
    ice = mat("cave_ice", (120, 186, 255), 0.45, 0.14, 0.55, 0.5, 1.2)
    rk = stone((40, 70, 120), "icerock", 0.45, 0.6, 1.0)
    terrain(rk, amp=1.1, seed=4, rise=0.6, y=(-6, 45))
    rr = random.Random(17)
    for i in range(70):
        x = rr.uniform(-16, 16); y = rr.uniform(7, 30); ln = rr.uniform(1.2, 4.6) * (1 + abs(x) / 20)
        crystal((x, y, 5.4 + y * 0.12), (rr.uniform(-.06, .06), 0, -1), ln, ln * 0.09, ice)
    for sg in (-1, 1):
        for i in range(22):
            y = rr.uniform(7, 24); x = sg * rr.uniform(3.6, 8.5); ln = rr.uniform(1.0, 5.2)
            crystal((x, y, -3), (-sg * rr.uniform(-.1, .4), rr.uniform(-.2, .2), 1), ln, ln * 0.11, ice)
        for i in range(7):
            rock((sg * (8 + rr.random() * 3), 8 + i * 4, rr.uniform(-1, 4)), 3.0, rk, seed=i + sg * 9, rough=0.5)
    for i in range(14):
        rock((rr.uniform(-14, 14), 34, rr.uniform(-2, 9)), 3.4, rk, seed=i + 40)
    disc(0, 31, 1.4, 3.0, fire((120, 200, 255), 1.6))
    light("POINT", (0, 25, 2), 6000, (90, 180, 255), 2)
    light("AREA", (-6, 0, 7), 420, (190, 220, 255), 3)
    for sg in (-1, 1):
        light("POINT", (sg * 4, 12, -1.5), 350, (60, 150, 255), 0.6)
    motes(100, (210, 240, 255), 2, 19, size=0.02)
    return ((20, 62, 120), (3, 8, 26), (40, 100, 180))


def s5():                                   # 금단의 제단
    ob = mat("obsid", (80, 50, 120), 0.6, 0.25, 0.8, 0.5, 1.4)
    rk = stone((64, 44, 92), "vrock", scale=0.8)
    g = fire((190, 90, 255), 3.0)
    terrain(rk, amp=0.7, seed=5, y=(-6, 50))
    rr = random.Random(23)
    for sg in (-1, 1):
        for k in range(4):
            x, y, h = sg * (4.6 + k * 1.7), 9 + k * 3.6, 6.5 - k * 0.4
            tube([(x, y, -3), (x, y, -3 + h * 0.86), (x, y, -3 + h)], [0.55, 0.36, 0.01], ob, smooth_path=False, sides=4)
            for j in range(5):
                box((x, y - 0.5 + j * 0.02, -2 + j * 0.8), (0.12 + (j % 2) * 0.22, 0.04, 0.09), g, 0)
    for r, t in ((5.2, 0.09), (4.6, 0.04), (2.9, 0.05)):
        disc(0, 24, 3, r, g, rim=t)
    for off in (0, PI):
        pts = [(math.cos(PI / 2 + off + k * 2 * PI / 3) * 4.6, 24, 3 + math.sin(PI / 2 + off + k * 2 * PI / 3) * 4.6) for k in range(3)]
        tube(pts, [0.045] * 3, g, closed=True, smooth_path=False, sides=8)
    for k in range(36):
        a = k * PI / 18
        x, z = math.cos(a) * 4.9, 3 + math.sin(a) * 4.9
        tube([(x + rr.uniform(-.14, .14), 24, z + rr.uniform(-.14, .14)) for _ in range(3)], [0.025] * 3, g, smooth_path=False, sides=6)
    for i in range(18):
        x = rr.choice((-1, 1)) * rr.uniform(3, 12)
        rock((x, rr.uniform(10, 28), rr.uniform(-0.5, 6)), rr.uniform(0.2, 0.8), rk, rough=0.6, seed=i)
    light("POINT", (0, 21, 3), 3200, (170, 80, 255), 1.5)
    light("AREA", (-6, -1, 6), 260, (180, 150, 255), 3)
    motes(80, (210, 140, 255), 4, 29, size=0.022)
    return ((40, 10, 74), (6, 0, 16), (70, 20, 122))


def s6():                                   # 붉은 달의 마성
    disc(0, 70, 12, 12, mat("bloodmoon", (255, 40, 26), 0, 1, emit=(230, 34, 22), strength=1.25))
    rk = stone((50, 18, 20), "redrock", scale=0.5)
    terrain(rk, amp=2.0, seed=6, rise=1.4, flat=3.5)
    wd = stone((34, 14, 14), "wood", 0.6, 3)
    win = fire((255, 130, 30), 2.6)
    for sg in (-1, 1):
        x, y, z = sg * 6.2, 17, -2.4
        for k in range(5):
            w = 3.0 - k * 0.42
            box((x, y, z + 0.6), (w * 0.66, w * 0.66, 1.2), wd)
            for dx in (-0.2, 0.2):
                box((x + dx * w, y - w * 0.34, z + 0.6), (0.2, 0.05, 0.42), win, 0)
            zz = z + 1.2
            for cs in (-1, 1):
                tube([(x, y, zz + 0.5), (x + cs * w * 0.42, y - 0.3, zz + 0.14), (x + cs * w * 0.82, y - 0.4, zz + 0.34)], [0.2, 0.13, 0.04], wd)
            cone((x, y, zz), (x, y, zz + 0.6), w * 0.46, wd)
            z += 1.55
        cone((x, y, z - 0.3), (x, y, z + 1.6), 0.18, wd)
    for x, y, h, r, sd in ((-17, 50, 13, 9, 2), (15, 55, 15, 10, 8), (-6, 60, 7, 10, 4), (26, 45, 12, 9, 6)):
        peak(x, y, -4, h, r, rk, sd, 1.9)
    rr = random.Random(31)
    for i in range(16):
        x, y, z, s = rr.uniform(-9, 9), rr.uniform(30, 45), rr.uniform(4, 11), rr.uniform(0.35, 0.8)
        for sg in (-1, 1):
            pts = [(x, z), (x + sg * s, z + s * 0.6), (x + sg * s * 2.1, z + s * 0.15), (x + sg * s * 1.3, z + s * 0.1), (x + sg * s * 0.9, z - s * 0.3), (x + sg * s * 0.4, z)]
            mesh_obj("bat", [(a, y, b) for a, b in pts], [list(range(6))], mat("batblack", (8, 0, 2), 0, 1, 0, 0), False)
    light("SUN", (6, 30, 14), 2.2, (255, 60, 40), to=(0, 0, 0))
    light("AREA", (-6, -1, 6), 200, (255, 140, 110), 3)
    motes(50, (255, 80, 40), 4, 37, size=0.02)
    return ((120, 12, 18), (16, 0, 4), (150, 20, 22))


def s7():                                   # 분화하는 화산
    rk = stone((62, 36, 30), "basalt", 0.75, 0.7, 1.0)
    lava = fire((255, 74, 0), 2.6)
    terrain(rk, amp=1.3, seed=7, rise=0.8)
    peak(0, 46, -4, 13, 19, stone((70, 34, 24), "vol", 0.8, 0.3, 1.0), 3, 1.7, crater=0.16)
    rr = random.Random(41)
    for k, x1 in enumerate((-9, -2.5, 3.5, 10)):
        pts = []
        for j in range(9):
            t = j / 8
            z = -4 + 13 * (1 - t) ** 1.7 + 0.25
            r = 19 * (1 - (1 - t) * 0.84)
            a = -PI / 2 + math.asin(max(-.9, min(.9, x1 * t / 19))) + rr.uniform(-.05, .05)
            pts.append((math.cos(a) * r * 1.02, 46 + math.sin(a) * r * 1.06, z))
        tube(pts, [0.12 + 0.3 * j / 8 for j in range(9)], lava)
    for i in range(46):                      # 화염 기둥과 연기
        t = i / 46
        ball((rr.uniform(-1, 1) * (0.8 + t * 1.6), 46, 9 + t * 7), 0.9 * (1 - t * 0.6), fire((255, int(150 - t * 100), 6), 3.4 * (1 - t * 0.7)), sub=2)
    smoke = stone((40, 22, 20), "smoke", 1.0, 0.5, 1.0)
    for i in range(40):
        rock((rr.uniform(-13, 13), 55 + rr.uniform(-3, 3), rr.uniform(14, 22)), rr.uniform(1.6, 3.2), smoke, seed=i, rough=0.7)
    for sg in (-1, 1):
        for i in range(6):
            x, y = sg * rr.uniform(4.2, 8), rr.uniform(8, 17)
            cone((x, y, -3.3), (x + rr.uniform(-.6, .6), y, -3 + rr.uniform(1.6, 5)), rr.uniform(0.5, 1.0), rk)
        tube([(sg * 2.6, 3, -2.95), (sg * 3.6, 7, -2.9), (sg * 2.9, 12, -2.9), (sg * 4.6, 20, -2.8)], [0.07, 0.16, 0.2, 0.3], lava)
        light("POINT", (sg * 3.6, 9, -2), 420, (255, 100, 10), 0.7)
    light("POINT", (0, 40, 12), 16000, (255, 100, 16), 2)
    light("AREA", (-6, -1, 6), 180, (255, 160, 100), 3)
    motes(150, (255, 140, 16), 6, 43, size=0.025)
    return ((110, 34, 8), (20, 4, 2), (130, 46, 10))


def s8():                                   # 핏빛 가시 성당
    st = stone((100, 50, 74), "gothic", scale=1.6)
    vine = stone((34, 14, 22), "vine", 0.5, 5)
    terrain(stone((54, 24, 36), "gfloor"), amp=0.2, y=(-6, 40))
    for k in range(5):
        y = 9 + k * 4.5
        for sg in (-1, 1):
            column(sg * 4.8, y, -3, 6.2, 0.5, st)
            tube([(sg * 4.8, y, 3.4), (sg * 3.9, y, 5.4), (sg * 2.2, y, 6.9), (0, y, 7.8)], [0.4, 0.34, 0.3, 0.26], st, sides=8)
    glass = fire((230, 14, 100), 1.5)
    for x, h in ((-4.2, 6), (-2.1, 8.4), (0, 10), (2.1, 8.4), (4.2, 6)):
        pts = [(x - 0.7, -2), (x + 0.7, -2), (x + 0.7, -2 + h * 0.75), (x, -2 + h), (x - 0.7, -2 + h * 0.75)]
        mesh_obj("win", [(a, 34, b) for a, b in pts], [list(range(5))], glass, False)
        tube([(a, 33.8, b) for a, b in pts], [0.16] * 5, st, closed=True, smooth_path=False)
        tube([(x, 33.8, -2), (x, 33.8, -2 + h)], [0.07, 0.07], st)
    rr = random.Random(47)
    for sg in (-1, 1):
        for v in range(4):
            path = [(sg * (4.6 - v * 0.35 + 0.6 * math.sin(j * 1.4 + v * 2)), 7.5 + v + 0.4 * math.cos(j + v), -3.2 + j * 0.85) for j in range(11)]
            tube(path, [0.17 - j * 0.012 for j in range(11)], vine, sides=8)
            for j in range(1, 10):
                x, y, z = path[j]
                cone((x, y, z), (x - sg * rr.uniform(.2, .7), y - 0.2, z + rr.uniform(-.3, .5)), 0.08, R.bone())
        for i in range(9):
            R.ball((sg * rr.uniform(3.4, 6), rr.uniform(8, 13), -2.75), rr.uniform(.22, .34), R.bone(), s=(1, 1, 0.85))
    light("AREA", (0, 30, 4), 3200, (255, 30, 120), 7, to=(0, 0, 0))
    light("AREA", (-6, -1, 7), 280, (255, 170, 200), 3)
    motes(60, (255, 50, 110), 3, 53, size=0.028)
    return ((84, 6, 46), (10, 0, 8), (120, 12, 66))


def s9():                                   # 가라앉은 유적과 해룡
    st = stone((52, 112, 104), "ruin", scale=1.8)
    terrain(stone((30, 70, 68), "seabed"), amp=1.0, seed=9, rise=0.6, y=(-6, 45))
    for x, y, h, b, sd in ((-4.8, 9, 6.4, True, 1), (5.0, 10, 4.2, True, 2), (-6.8, 16, 8, False, 3), (6.8, 17, 8.6, False, 4), (-9, 24, 6, True, 5), (8.5, 25, 5, True, 6)):
        column(x, y, -3, h, 0.62, st, b, sd)
    sk = mat("serpent", (16, 70, 66), 0.5, 0.35, 0.8, 1.0, 1.4)
    path = [(-14, 30, -3), (-9, 30, 2.5), (-5, 31, 6.5), (0, 32, 8), (5, 31, 6.5), (7.5, 29, 3), (4.5, 27, 1.5), (2.2, 26, 3.6), (0.6, 24.5, 5.2)]
    tube(path, [0.5, 0.9, 1.1, 1.2, 1.15, 1.05, 0.95, 0.85, 0.8], sk, ridges=0.2, nr=30)
    rock((0, 23.6, 5.3), 1.1, sk, (1.15, 1, 0.8), 0.25, 8)
    for sg in (-1, 1):
        R.eye(sg * 0.5, 0, 0, 0.1, 0.1, (90, 255, 200), sg, 20) if False else ball((sg * 0.5, 22.6, 5.5), 0.2, fire((110, 255, 200), 8), s=(1.5, 0.5, 0.6))
        cone((sg * 0.7, 24, 5.9), (sg * 2.6, 25, 7.6), 0.28, R.bone(), bend=sg * 0.3)
        cone((sg * 0.45, 22.8, 4.7), (sg * 0.4, 22.6, 3.9), 0.12, R.bone())
    rr = random.Random(59)
    for i in range(46):
        x = rr.choice((-1, 1)) * rr.uniform(3.2, 11); y = rr.uniform(7, 24); h = rr.uniform(1, 4)
        tube([(x + 0.3 * math.sin(j * 1.2 + i), y, -3.2 + h * j / 6) for j in range(7)], [0.11 - j * 0.015 for j in range(7)], stone((20, 90, 66), "weed", 0.6, 4), sides=6)
    light("AREA", (-3, 14, 12), 2600, (90, 255, 220), 3, to=(1, 18, -3))
    light("AREA", (6, -1, 5), 240, (120, 210, 230), 3)
    light("POINT", (0, 18, 1), 500, (40, 220, 170), 1.5)
    motes(110, (150, 255, 220), 1.6, 61, size=0.022)
    return ((8, 78, 84), (0, 10, 20), (20, 130, 122))


def s10():                                  # 우주의 심연
    disc(0, 40, 4.4, 4.9, mat("hole", (0, 0, 0), 0, 1, emit=(0, 0, 0), strength=0))
    disc(0, 39.8, 4.4, 5.05, fire((200, 140, 255), 4), rim=0.14)
    for k, (rx, rz, t, col, s) in enumerate(((10.5, 2.3, 0.16, (180, 110, 255), 3), (9.2, 1.85, 0.34, (120, 90, 255), 1.7), (12, 2.8, 0.05, (255, 120, 220), 3), (7.8, 1.5, 0.08, (235, 215, 255), 2.6))):
        pts = [(math.cos(i * PI / 48) * rx, 39 + math.sin(i * PI / 48) * 4, 4.4 + math.sin(i * PI / 48) * rz + math.cos(i * PI / 48) * 1.5) for i in range(96)]
        tube(pts, [t] * 96, fire(col, s), closed=True, smooth_path=False, sides=8)
    rk = stone((86, 68, 130), "asteroid", 0.8, 0.9, 1.0)
    rr = random.Random(67)
    for i in range(60):
        x = rr.choice((-1, 1)) * rr.uniform(2.5, 16); y = rr.uniform(8, 36); z = rr.uniform(-4.5, 1.5) - (abs(x) < 4) * 1.5
        rock((x, y, z), rr.uniform(0.2, 1.1), rk, (1, 1, rr.uniform(0.6, 1.3)), 0.7, i)
    for sg in (-1, 1):
        rock((sg * 6.2, 9.5, -2.6), 2.2, rk, (1, 0.8, 1.2), 0.6, 70 + sg)
    for i in range(420):
        y = rr.uniform(50, 80)
        ball((rr.uniform(-36, 36), y, rr.uniform(-16, 34)), rr.uniform(0.03, 0.11), fire((230, 225, 255), 3), sub=1)
    light("SUN", (-10, 6, 10), 1.8, (180, 140, 255), to=(0, 0, 0))
    light("POINT", (0, 30, 3), 5000, (150, 80, 255), 2)
    light("POINT", (8, 8, -1), 500, (70, 110, 255), 1)
    return ((20, 8, 52), (2, 0, 10), (66, 22, 112))


def s11():                                  # 일식의 옥좌
    disc(0, 60, 10, 8.6, mat("eclipse", (0, 0, 0), 0, 1, emit=(0, 0, 0), strength=0))
    disc(0, 59.7, 10, 8.75, fire((255, 196, 90), 5), rim=0.22)
    rr = random.Random(71)
    for i in range(90):                       # 코로나
        a = i * 2 * PI / 90 + rr.uniform(-.03, .03)
        l = rr.uniform(1.0, 7.5)
        c, s = math.cos(a), math.sin(a)
        cone((c * 8.8, 60.3, 10 + s * 8.8), (c * (8.8 + l), 60.3, 10 + s * (8.8 + l)), rr.uniform(.08, .2), fire((255, rr.randint(120, 180), 20), 2.2))
    st = stone((92, 64, 40), "throne", 0.55, 1.6, 0.8)
    terrain(st, amp=0.15, y=(-6, 60))
    for k in range(11):
        box((0, 18 + k * 1.1, -3 + k * 0.36), (13 - k * 0.75, 1.1, 0.4), st, 0.06)
    for sg in (-1, 1):
        for k in range(3):
            x, y, h = sg * (5.2 + k * 2.3), 11 + k * 5, 7.5 - k * 0.5
            tube([(x, y, -3), (x, y, -3 + h * 0.8), (x, y, -3 + h)], [0.7, 0.44, 0.01], st, smooth_path=False, sides=4)
            box((x - sg * 0.04, y - 0.66, -0.6), (0.1, 0.04, 3.4), fire((255, 150, 30), 3), 0)
            cone((x, y, -3 + h), (x, y, -3 + h + 1.0), 0.12, R.gold())
        light("POINT", (sg * 3.6, 9, -1.8), 300, (255, 150, 40), 0.6)
    light("AREA", (0, 40, 10), 14000, (255, 160, 50), 8, to=(0, 0, 0))
    light("AREA", (-6, -1, 7), 300, (255, 214, 160), 3)
    motes(100, (255, 190, 70), 4, 73, size=0.02)
    return ((80, 38, 8), (6, 2, 4), (112, 56, 10))


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
FOGS = [(58, 22, 10), (44, 62, 112), (164, 108, 40), (10, 74, 80), (26, 78, 140), (46, 14, 84), (112, 14, 18), (112, 34, 8), (90, 8, 50), (8, 78, 84), (30, 12, 70), (96, 46, 8)]


def render(ti):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    FOG[0] = FOGS[ti]
    _, top, hor = SCENES[ti]()
    for m in bpy.data.materials:
        if m.use_nodes and not m.name.startswith(("fire", "gem", "bloodmoon", "eclipse", "hole")):
            hazy(m, 16.0, 85.0 if ti != 10 else 140.0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    tc = N.new("ShaderNodeTexCoord")
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 9
    nz.inputs["Roughness"].default_value = 0.66
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 2.8)
    L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"])
    grad = N.new("ShaderNodeMapRange"); grad.inputs["From Min"].default_value, grad.inputs["From Max"].default_value = -0.02, 0.34
    L.new(sp.outputs["Z"], grad.inputs["Value"])
    a = N.new("ShaderNodeMix"); a.data_type = "RGBA"
    a.inputs[6].default_value, a.inputs[7].default_value = lin(hor), lin(top)
    L.new(grad.outputs[0], a.inputs["Factor"])
    cl = N.new("ShaderNodeMapRange"); cl.inputs["From Min"].default_value, cl.inputs["From Max"].default_value = 0.34, 0.7
    cl.inputs["To Min"].default_value, cl.inputs["To Max"].default_value = 0.35, 2.0
    L.new(nz.outputs["Fac"], cl.inputs["Value"])
    mu = N.new("ShaderNodeVectorMath"); mu.operation = "SCALE"
    L.new(a.outputs[2], mu.inputs[0]); L.new(cl.outputs[0], mu.inputs["Scale"])
    L.new(mu.outputs[0], N["Background"].inputs["Color"])
    cam = bpy.data.cameras.new("c"); cam.lens = 30; cam.shift_y = 0.1
    cam.dof.use_dof = False
    co = bpy.data.objects.new("c", cam); co.location = (0, -6, 0); co.rotation_euler = (PI / 2, 0, 0)
    sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SPP
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.25
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.render.filepath = os.path.join(OUT, "c%d.jpg" % ti)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for t in ([int(a) for a in sys.argv[1:]] or range(12)):
        render(t)
        print("rendered", t, flush=True)
