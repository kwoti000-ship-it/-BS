"""경기장 바닥 3D 렌더 (Blender, 바로 위에서 내려다봄). python tools/render_floors.py [이름 ...] → game/assets/bg/f_<이름>.jpg (1980x1080)
캐릭터와 탄이 잘 보여야 하므로 일부러 어둡고 대비를 낮게 맞춤"""
import bpy, math, os, random, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_pins import lin, link, ball
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("HOUT") or os.path.join(ROOT, "game", "assets", "bg")
W, HH = 44.0, 24.0                                    # 한 칸 = 1


def M(col, rough=.7, e=0.0, metal=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = e
    return m


def noise_mat(a, b, scale=3.0, rough=.9, bump=.3, detail=6.0):
    """얼룩 무늬 + 요철"""
    m = bpy.data.materials.new("n"); m.use_nodes = True
    T = m.node_tree; N = T.nodes; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = rough
    c = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .68
    r.color_ramp.elements[0].color = lin(a); r.color_ramp.elements[1].color = lin(b)
    u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump
    T.links.new(c.outputs["Object"], n.inputs["Vector"]); T.links.new(n.outputs[0], r.inputs["Fac"]); T.links.new(r.outputs["Color"], p.inputs["Base Color"])
    T.links.new(n.outputs[0], u.inputs["Height"]); T.links.new(u.outputs["Normal"], p.inputs["Normal"])
    return m


def ground(m, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z)); o = bpy.context.object; o.scale = (W + 6, HH + 6, 1)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); return o


def slab(x, y, w, h, m, z=0.0, th=.3, bev=.07, rot=0.0):
    a, b = w / 2, h / 2
    v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, th), (a, -b, th), (a, b, th), (-a, b, th)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new("s"); me.from_pydata(v, [], f)
    o = link(bpy.data.objects.new("s", me)); o.location = (x, y, z); o.rotation_euler.z = rot
    me.materials.append(m)
    md = o.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 2
    return o


def bricks(R, cols, w=2.0, h=2.0, shift=False, dz=.10, gap=.10, rough=.75, split=.25, metal=0.0):
    ms = [M(c, rough, 0, metal) for c in cols]
    y, j = -HH / 2 - h, 0
    while y < HH / 2 + h:
        x = -W / 2 - w * (1.5 if shift and j % 2 else 1)
        while x < W / 2 + w:
            k = R.random()
            if k < split:
                for q in (-1, 1):
                    slab(x + w / 2 + q * w / 4, y + h / 2, w / 2 - gap, h - gap, R.choice(ms), R.uniform(-dz, 0))
            else:
                slab(x + w / 2, y + h / 2, w - gap, h - gap, R.choice(ms), R.uniform(-dz, 0), rot=R.uniform(-.008, .008))
            x += w
        y += h; j += 1


def scatter(R, n, fn, pad=0):
    for _ in range(n):
        fn(R.uniform(-W / 2 + pad, W / 2 - pad), R.uniform(-HH / 2 + pad, HH / 2 - pad))


def pebble(R, m):
    def f(x, y):
        s = R.uniform(.06, .2); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=s, location=(x, y, s * .4 + .2)); o = bpy.context.object
        o.scale = (R.uniform(.8, 1.4), R.uniform(.8, 1.2), .6); o.rotation_euler.z = R.uniform(0, 6); o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
    return f


def grass(R, ms, n, hmin=.25, hmax=.6):
    """풀잎: 삼각형을 한 덩어리 메시로"""
    for m in ms:
        v, f = [], []
        for _ in range(n // len(ms)):
            x, y, a, h = R.uniform(-W / 2 - 1, W / 2 + 1), R.uniform(-HH / 2 - 1, HH / 2 + 1), R.uniform(0, 6.28), R.uniform(hmin, hmax)
            w = .045; dx, dy = math.cos(a), math.sin(a); i = len(v)
            v += [(x - dy * w, y + dx * w, .0), (x + dy * w, y - dx * w, .0), (x + dx * h * .7, y + dy * h * .7, h * .6)]; f.append((i, i + 1, i + 2))
        me = bpy.data.meshes.new("g"); me.from_pydata(v, [], f); me.materials.append(m); link(bpy.data.objects.new("g", me))


def crack(R, x, y, m, n=9, w=.16, step=.75, z=.31):
    """빛나는 금"""
    a = R.uniform(0, 6.28); P = [(x, y)]
    for _ in range(n):
        a += R.uniform(-.75, .75); x += math.cos(a) * step; y += math.sin(a) * step; P.append((x, y))
    v, f = [], []
    for i, (px, py) in enumerate(P):
        q = P[min(i + 1, n)], P[max(0, i - 1)]; d = Vector((q[0][0] - q[1][0], q[0][1] - q[1][1])).normalized(); ww = w * (1 - i / (n + 1)) * R.uniform(.6, 1.3)
        v += [(px - d.y * ww, py + d.x * ww, z), (px + d.y * ww, py - d.x * ww, z)]
        if i: f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new("c"); me.from_pydata(v, [], f); me.materials.append(m); link(bpy.data.objects.new("c", me))


def ring(x, y, r, w, m, z=.3, n=72):
    v, f = [], []
    for i in range(n):
        a = 6.28318 * i / n
        v += [(x + (r - w) * math.cos(a), y + (r - w) * math.sin(a), z), (x + (r + w) * math.cos(a), y + (r + w) * math.sin(a), z)]
        j = (i + 1) % n; f.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    me = bpy.data.meshes.new("r"); me.from_pydata(v, [], f); me.materials.append(m); return link(bpy.data.objects.new("r", me))


def gear(x, y, r, n, m, z=.05, th=.22):
    v = []
    for i in range(n * 4):
        a = 6.28318 * i / (n * 4); q = r if i % 4 in (0, 1) else r * .84; v.append((x + q * math.cos(a), y + q * math.sin(a)))
    k = len(v); V = [(a, b, z) for a, b in v] + [(a, b, z + th) for a, b in v]
    me = bpy.data.meshes.new("g"); me.from_pydata(V, [], [[i + k for i in range(k)]] + [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)]); me.materials.append(m)
    o = link(bpy.data.objects.new("g", me)); md = o.modifiers.new("b", "BEVEL"); md.width = .05; md.segments = 2


def plaza(R):          # 녹아웃 · 1대1: 밤의 돌 광장
    ground(M((22, 26, 40))); bricks(R, ((74, 84, 116), (82, 92, 124), (68, 76, 106), (88, 96, 126)), shift=True)
    m = M((112, 128, 176), .5); ring(0, 0, 4.2, .12, m, .315); ring(0, 0, 3.7, .05, m, .315)
    scatter(R, 26, lambda x, y: crack(R, x, y, M((26, 30, 46)), 4, .05, .5, .312)); grass(R, [M((56, 104, 84))], 260, .1, .3)


def mine(R):           # 젬 그랩: 보랏빛 수정 광산
    ground(M((30, 20, 48))); bricks(R, ((84, 66, 118), (92, 72, 128), (74, 58, 106), (98, 80, 130)), 2.0, 2.0, split=.4, dz=.16, rough=.65)
    g = [M(c, .1, .55) for c in ((190, 110, 255), (110, 160, 255), (255, 120, 220))]
    def cr(x, y):
        for _ in range(R.randint(1, 4)):
            r = R.uniform(.07, .17); bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, depth=r * 3.4, location=(x + R.uniform(-.3, .3), y + R.uniform(-.3, .3), .3 + r), rotation=(R.uniform(-.6, .6), R.uniform(-.6, .6), 0)); bpy.context.object.data.materials.append(R.choice(g))
    scatter(R, 34, cr); scatter(R, 60, pebble(R, M((70, 54, 100))))


def tech(R):           # 핫 존: 청록 금속판
    ground(M((10, 40, 44))); bricks(R, ((44, 84, 92), (50, 92, 100), (40, 76, 84)), 4.0, 4.0, dz=.03, gap=.14, rough=.4, metal=.35, split=.5)
    e = M((60, 230, 210), .4, .9); r_ = M((92, 140, 146), .3, 0, .6)
    for i in range(-5, 6):
        for j in range(-3, 4):
            for a, b in ((-1.75, -1.75), (1.75, 1.75)):
                bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.09, depth=.08, location=(i * 4 + a, j * 4 + b, .32)); bpy.context.object.data.materials.append(r_)
            if (i + j) % 3 == 0:
                slab(i * 4 + .0, j * 4 + 1.0, .7, .07, e, .02, .32, .01)


def grassy(R):         # 유준볼 · 서바이벌이 같이 씀 (밝기만 다름)
    pass


def forest(R):         # 서바이벌: 밤 숲 풀밭
    ground(noise_mat((30, 58, 44), (48, 84, 54), .35, bump=.1)); grass(R, [M((44, 96, 60)), M((58, 118, 68)), M((36, 80, 58)), M((78, 134, 76))], 30000)
    fl = [M(c, .5, .25) for c in ((255, 210, 240), (255, 236, 150), (170, 210, 255))]
    def fw(x, y):
        m = R.choice(fl)
        for i in range(5):
            a = i * 1.2566; ball(x + .1 * math.cos(a), y + .1 * math.sin(a), .5, .075, (255, 255, 255)).data.materials[0] = m
        ball(x, y, .53, .055, (255, 190, 60))
    scatter(R, 46, fw); scatter(R, 40, pebble(R, M((90, 100, 108))))


def pitch(R):          # 유준볼: 잔디 구장 (줄무늬는 게임이 그림)
    ground(noise_mat((34, 78, 48), (44, 92, 54), .5, bump=.1)); grass(R, [M((46, 104, 58)), M((54, 116, 62)), M((40, 92, 54))], 34000, .14, .3)


def vault(R):          # 금고: 어두운 강철 바닥
    ground(M((36, 30, 26))); bricks(R, ((96, 84, 74), (104, 92, 80), (88, 78, 70)), 3.0, 3.0, dz=.04, gap=.12, rough=.35, metal=.55, split=.2)
    b = M((190, 150, 80), .3, 0, .7)
    for i in range(-8, 9):
        for j in range(-5, 5):
            bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=.11, depth=.1, location=(i * 3 - 1.2, j * 3 + 1.2, .3)); bpy.context.object.data.materials.append(b)


def ruins(R):          # 섬멸전: 모래 유적
    ground(noise_mat((104, 82, 58), (128, 102, 72), .6, bump=.25)); ms = [M(c, .9) for c in ((132, 110, 84), (122, 100, 76), (142, 120, 92))]
    for i in range(-11, 12):
        for j in range(-6, 7):
            if R.random() < .62:
                slab(i * 2 + 1, j * 2 + 1, 1.86, 1.86, R.choice(ms), R.uniform(-.26, -.12), rot=R.uniform(-.05, .05), bev=.09)
    scatter(R, 120, pebble(R, M((120, 98, 74)))); grass(R, [M((120, 124, 70))], 400, .15, .35)


def lava(R):           # 용암 거인
    ground(noise_mat((44, 30, 32), (72, 48, 44), .8, bump=.6))
    ms = [M(c, .85) for c in ((74, 54, 54), (66, 46, 48), (84, 62, 58))]
    def rk(x, y):
        s = R.uniform(.5, 1.5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=s, location=(x, y, -.05)); o = bpy.context.object; o.scale = (1.2, 1, .16); o.rotation_euler.z = R.uniform(0, 6); o.data.materials.append(R.choice(ms))
    scatter(R, 130, rk); e = M((255, 110, 30), .5, 1.3); scatter(R, 30, lambda x, y: crack(R, x, y, e, 9, .1, .7, .26))


def palace(R):         # 탄막 여왕: 대리석 궁전
    ground(M((60, 40, 90))); a, b = [M(c, .16) for c in ((128, 100, 168), (134, 106, 174))], [M(c, .16) for c in ((74, 52, 116), (78, 56, 122))]
    for i in range(-12, 12):
        for j in range(-7, 7):
            slab(i * 2 + 1, j * 2 + 1, 1.95, 1.95, R.choice(a if (i + j) % 2 else b), 0, bev=.04)
    g = M((255, 200, 90), .3, .1, .6)
    for r, w in ((6.0, .10), (5.5, .04), (2.2, .08)): ring(0, 0, r, w, g, .31)
    for i in range(8):
        t = i * .7854; ring(3.9 * math.cos(t), 3.9 * math.sin(t), .8, .05, g, .312)


def grave(R):          # 그림자 군주: 달밤 묘지
    ground(noise_mat((36, 42, 58), (54, 62, 80), .5, bump=.4)); grass(R, [M((52, 72, 84)), M((42, 60, 74)), M((64, 84, 92))], 9000, .15, .4)
    st = [M(c, .85) for c in ((96, 104, 124), (86, 94, 114))]
    def tomb(x, y):
        slab(x, y, .8, 1.35, R.choice(st), 0, .22, .1, R.uniform(-.4, .4))
    scatter(R, 16, tomb); scatter(R, 60, pebble(R, st[0]))
    b = M((214, 212, 200), .6)
    def bone(x, y):
        a = R.uniform(0, 3.1); slab(x, y, .55, .1, b, .12, .1, .04, a)
        for q in (-1, 1): ball(x + q * .28 * math.cos(a), y + q * .28 * math.sin(a), .2, .085, (214, 212, 200))
    scatter(R, 16, bone)


def sea(R):            # 크라켄: 바닷속 모래
    ground(noise_mat((42, 92, 108), (62, 116, 128), .35, bump=.5, detail=3)); s = M((84, 140, 150), .9)
    for i in range(46):
        crack(R, R.uniform(-W / 2, W / 2), R.uniform(-HH / 2, HH / 2), s, 10, .05, .6, .02)
    c = [M(q, .4, .12) for q in ((255, 130, 130), (255, 180, 110), (220, 130, 220))]
    def coral(x, y):
        m = R.choice(c)
        for i in range(R.randint(5, 9)):
            a, r = R.uniform(0, 6.3), R.uniform(0, .45); ball(x + r * math.cos(a), y + r * math.sin(a), .15 + R.uniform(0, .25), R.uniform(.1, .2), (255, 130, 130)).data.materials[0] = m
    scatter(R, 22, coral); st = M((255, 200, 110), .6)
    def star5(x, y):
        a0 = R.uniform(0, 1)
        v = [(x + (.38 if i % 2 == 0 else .15) * math.cos(a0 + i * .62832), y + (.38 if i % 2 == 0 else .15) * math.sin(a0 + i * .62832), .12) for i in range(10)] + [(x, y, .24)]
        me = bpy.data.meshes.new("s"); me.from_pydata(v, [], [(i, (i + 1) % 10, 10) for i in range(10)]); me.materials.append(st); link(bpy.data.objects.new("s", me))
    scatter(R, 14, star5); scatter(R, 90, pebble(R, M((110, 150, 156))))


def tower(R):          # 시간의 지배자: 태엽 바닥
    ground(M((40, 34, 66))); bricks(R, ((66, 58, 102), (72, 64, 110), (60, 52, 94)), 3.0, 3.0, dz=.04, rough=.5, split=.1)
    g = [M(c, .35, 0, .6) for c in ((176, 132, 66), (150, 110, 56), (190, 150, 84))]
    for x, y, r, n in ((-13, 5, 3.0, 16), (-9.2, 1.9, 1.9, 11), (14, -5.5, 3.3, 18), (10, -8.3, 1.7, 10), (15, 7, 2.2, 12), (-15, -7, 2.5, 14)):
        gear(x, y, r, n, R.choice(g), .16, .2); ring(x, y, r * .55, .12, M((58, 48, 90)), .37); ring(x, y, r * .2, r * .1, M((58, 48, 90)), .37)
    m = M((214, 170, 90), .3, .08, .5); ring(0, 0, 6.2, .13, m, .31); ring(0, 0, 5.6, .05, m, .31)
    for i in range(12):
        a = i * .5236; slab(5.0 * math.cos(a), 5.0 * math.sin(a), .85 if i % 3 == 0 else .4, .16, m, .03, .3, .02, a)


def snow(R):           # 눈보라 설인: 설산 눈밭과 언 웅덩이
    ground(noise_mat((150, 176, 222), (190, 212, 246), .35, bump=.7, detail=4)); ic = M((120, 180, 226), .12); ed = M((226, 236, 250), .9)
    for x, y, r in ((-12, 5.5, 2.7), (11, -5.5, 3.1), (13.5, 6.5, 1.9), (-9, -7, 2.1), (1, 8, 1.5)):
        cyl = bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=.06, location=(x, y, .06)); bpy.context.object.scale = (1.25, .85, 1); bpy.context.object.data.materials.append(ic)
        for i in range(22):
            a = i * .2856; ball(x + r * 1.27 * math.cos(a), y + r * .87 * math.sin(a), .05, R.uniform(.22, .42), (226, 236, 250)).data.materials[0] = ed
        for i in range(3): crack(R, x, y, ed, 7, .06, .5, .11)
    f = M((140, 158, 196), .95)
    def step(x, y):
        a = R.uniform(0, 3.1)
        for i in range(5): slab(x + i * .55 * math.cos(a) - (i % 2) * .3 * math.sin(a), y + i * .55 * math.sin(a) + (i % 2) * .3 * math.cos(a), .3, .18, f, 0, .03, .01, a)
    scatter(R, 12, step); scatter(R, 60, pebble(R, M((150, 166, 200)))); t = [M(c, .9) for c in ((52, 110, 92), (66, 130, 108))]
    def pine(x, y):
        for j in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=.62 - j * .16, depth=.55, location=(x, y, .3 + j * .32), rotation=(0, 0, R.uniform(0, 1))); bpy.context.object.data.materials.append(t[j % 2])
        ball(x, y, 1.18, .13, (240, 246, 255))
    scatter(R, 12, pine)


LV = {"snow": 82, "plaza": 44, "mine": 44, "tech": 42, "forest": 50, "pitch": 58, "vault": 44, "ruins": 56, "lava": 40, "palace": 48, "grave": 42, "sea": 52, "tower": 42}      # 평균 밝기(0~255)


def render(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; R = random.Random(n); globals()[n](R)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]; b.inputs["Color"].default_value = lin((150, 150, 210)); b.inputs["Strength"].default_value = .55
    l = bpy.data.lights.new("s", "SUN"); l.energy = 3.2; l.angle = .12; o = link(bpy.data.objects.new("s", l)); o.rotation_euler = (.75, -.6, 0)
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = W; o = link(bpy.data.objects.new("c", c)); o.location = (0, 0, 20); sc.camera = o
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", 20)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y = 1980, 1080; sc.view_settings.view_transform = "Standard"
    f = "/tmp/_f_%s.png" % n; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    from PIL import Image, ImageStat, ImageEnhance
    im = Image.open(f).convert("RGB")
    k = LV[n] / (sum(ImageStat.Stat(im.convert("L")).mean))
    im = im.point(lambda v: min(255, int(v * k)))
    im.save(os.path.join(OUT, "f_%s.jpg" % n), quality=80); os.remove(f); print("done", n, round(k, 2), flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or LV:
        render(n)
