"""메뉴 배경 3D 렌더 (Blender/Cycles): 몽환적인 밤하늘 · 둥근 산 · 호수 · 빛나는 구슬.
python tools/render_bg.py  →  game/assets/bg/b0.jpg"""
import bpy, math, os, sys, random
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_emblems import mat, tube, cone, ball, mesh_obj, lin, PI, ROOT

OUT = os.path.join(ROOT, "game", "assets", "bg")


def soft(name, col, rough=0.75, emit=None, es=0.0, haze=None, near=20, far=95, amt=0.9):
    """매끈한 점토 질감 + 거리 안개"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = lin(emit)
        b.inputs["Emission Strength"].default_value = es
    if haze:
        cd = N.new("ShaderNodeCameraData")
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = near, far, amt
        L.new(cd.outputs["View Z Depth"], mr.inputs["Value"])
        em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = lin(haze)
        mx = N.new("ShaderNodeMixShader")
        out = N["Material Output"]
        L.new(mr.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def hill(cx, cy, h, r, m, seed, z=-4.0, sharp=1.5):
    n, k = 60, 110
    vs, fs = [], []
    for j in range(n + 1):
        t = j / n
        for i in range(k):
            a = i * 2 * PI / k
            nz = noise.fractal(Vector((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, t * 2.2)), 0.9, 2.0, 3)
            rr = r * (1 - t ** sharp) ** 0.8 * (1 + nz * 0.2) + 0.02
            vs.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + h * t + nz * h * 0.05))
    for j in range(n):
        for i in range(k):
            a, b = j * k + i, j * k + (i + 1) % k
            fs.append([a, b, b + k, a + k])
    mesh_obj("hill", vs, fs, m, True)


def area(loc, e, col, size):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = e, lin(col)[:3], size
    o = bpy.data.objects.new("a", l); o.location = loc
    o.rotation_euler = (Vector(loc) - Vector((0, 20, 0))).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


def render():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    rr = random.Random(5)
    haze = (112, 88, 200)
    far_m = soft("far", (110, 96, 220), haze=haze, near=30, far=130, amt=0.8)
    mid_m = soft("mid", (62, 82, 196), haze=haze, near=22, far=130, amt=0.7)
    near_m = soft("near", (36, 44, 128), haze=haze, near=24, far=150, amt=0.6)
    for x, y, h, r, s in ((-34, 80, 20, 17, 1), (-16, 92, 14, 15, 2), (17, 95, 13, 14, 3), (33, 78, 22, 18, 4), (48, 90, 16, 15, 9)):
        hill(x, y, h, r, far_m, s, sharp=1.2)
    for x, y, h, r, s in ((-30, 48, 13, 13, 5), (-19, 56, 9, 11, 6), (24, 52, 11, 13, 7), (37, 46, 14, 12, 8)):
        hill(x, y, h, r, mid_m, s, sharp=1.3)
    for x, y, h, r, s in ((-19, 24, 6, 9, 11), (-11, 30, 3.2, 7, 12), (19, 25, 6.5, 9, 13), (11, 33, 3, 7, 14)):
        hill(x, y, h, r, near_m, s, sharp=1.7)
    water = soft("water", (20, 26, 96), 0.08, haze=haze, near=40, far=170, amt=0.85)
    water.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    nt = water.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.25, 1.4, 1)
    wz = nt.nodes.new("ShaderNodeTexNoise"); wz.inputs["Scale"].default_value = 0.8
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wz.inputs["Vector"])
    nt.links.new(wz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    mesh_obj("lake", [(-200, -10, -3.6), (200, -10, -3.6), (200, 200, -3.6), (-200, 200, -3.6)], [[0, 1, 2, 3]], water, False)
    pine = soft("pine", (30, 34, 110), haze=haze, near=24, far=150, amt=0.6)
    for side in (-1, 1):
        for _ in range(60):
            x = side * rr.uniform(7.5, 20); y = rr.uniform(15, 30); h = rr.uniform(1.8, 4.2) * (0.6 + abs(x) / 30)
            z = -3.6
            for k in range(3):
                cone((x, y, z + h * 0.24 * k), (x, y, z + h * (0.55 + 0.24 * k)), h * (0.24 - k * 0.05), pine)
    # 큰 해(달)와 떠 있는 구슬들
    sun = soft("sun", (255, 170, 150), emit=(255, 150, 140), es=1.25)
    ball((3.5, 85, 15.5), 6.4, sun, sub=6)
    for x, y, z, r, c, e in ((-15, 40, 9, 1.5, (255, 130, 190), 0.55), (-23, 55, 17, 1.0, (130, 200, 255), 0.8), (16, 38, 12.5, 1.15, (255, 200, 120), 0.8),
                             (24, 60, 8, 1.6, (170, 130, 255), 0.6), (-6, 70, 22, 0.6, (255, 180, 210), 1.2), (13, 66, 23, 0.45, (150, 230, 255), 1.4)):
        ball((x, y, z), r, soft("orb%d%d" % (x, y), c, 0.2, emit=c, es=e), sub=5)
    cloud = soft("cloud", (170, 140, 235), 1.0, emit=(130, 90, 200), es=0.25, haze=haze, near=40, far=170, amt=0.6)
    for cx, cy, cz, s in ((-20, 90, 24, 1.3), (27, 100, 20, 1.5), (-40, 100, 30, 1.0), (10, 110, 30, 0.8)):
        for i in range(9):
            ball((cx + (i - 4) * 1.5 * s, cy + rr.uniform(-1, 1), cz + rr.uniform(-.2, .5) * s), (2.0 - abs(i - 4) * 0.33) * s, cloud, s=(1.3, 1, 0.55), sub=3)
    star = soft("star", (255, 255, 255), emit=(235, 230, 255), es=2.2)
    for _ in range(520):
        y = 190
        ball((rr.uniform(-130, 130), y, rr.uniform(8, 95)), rr.choice((0.07, 0.1, 0.1, 0.14, 0.26)), star, sub=1)
    # 하늘: 지평선 분홍 → 보라 → 짙은 남색
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    rp = N.new("ShaderNodeValToRGB"); cr = rp.color_ramp
    stops = [(0.0, (255, 140, 170)), (0.07, (190, 100, 210)), (0.15, (96, 74, 196)), (0.27, (36, 40, 128)), (0.5, (12, 16, 62))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], lin(stops[0][1])
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], lin(stops[-1][1])
    for p, c in stops[1:-1]:
        cr.elements.new(p).color = lin(c)
    L.new(sp.outputs["Z"], rp.inputs["Fac"]); L.new(rp.outputs[0], N["Background"].inputs["Color"])
    area((-25, 5, 18), 9000, (130, 170, 255), 14)
    area((6, 70, 22), 30000, (255, 150, 170), 12)
    area((28, 8, 6), 3500, (190, 110, 255), 10)
    cam = bpy.data.cameras.new("c"); cam.lens = 28; cam.shift_y = 0.13
    co = bpy.data.objects.new("c", cam); co.location = (0, -8, 1.2); co.rotation_euler = (PI / 2, 0, 0)
    sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = "CYCLES"
    sc.cycles.samples = int(os.environ.get("SPP", 48))
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(OUT, "b0.jpg")
    bpy.ops.render.render(write_still=True)


render()
