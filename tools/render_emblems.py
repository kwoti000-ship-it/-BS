"""티어 문장 3D 렌더러 (Blender/Cycles).  pip install bpy  →  python tools/render_emblems.py [티어번호 ...]
결과: game/assets/tier/t<번호>.png (배치 전 = t-1.png).  좌표 단위는 tierart 의 r, 화면 반폭 2.05."""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "assets", "tier")
RES = int(os.environ.get("RES", 452))
SPP = int(os.environ.get("SPP", 56))
PI = math.pi


def lin(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


# ------------------------------------------------------------------ 재질
def mat(name, col, metal=1.0, rough=0.32, grime=0.75, bump=0.25, scale=7.0, emit=None, strength=0.0, trans=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = lin(emit)
        b.inputs["Emission Strength"].default_value = strength
        return m
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 12
    nz.inputs["Roughness"].default_value = 0.68
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")                      # 얼룩 · 녹 · 때
    r = ramp.color_ramp
    r.elements[0].position, r.elements[1].position = 0.36, 0.66
    c = lin(col)
    r.elements[0].color = (c[0] * (1 - grime * 0.72), c[1] * (1 - grime * 0.75), c[2] * (1 - grime * 0.75), 1)
    r.elements[1].color = c
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    ao = N.new("ShaderNodeAmbientOcclusion")                # 파인 곳은 검게
    ao.inputs["Distance"].default_value = 0.22
    ao.samples = 6
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    L.new(ao.outputs["AO"], pw.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.92
    L.new(ramp.outputs["Color"], mx.inputs[6])
    L.new(pw.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value, rr.inputs["From Max"].default_value = 0.35, 0.68
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = min(1, rough + 0.3), rough
    L.new(nz.outputs["Fac"], rr.inputs["Value"])
    L.new(rr.outputs[0], b.inputs["Roughness"])
    n2 = N.new("ShaderNodeTexNoise")                        # 긁힘 · 단조 자국
    n2.inputs["Scale"].default_value = scale * 4
    n2.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], n2.inputs["Vector"])
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = scale * 0.55
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    cr = N.new("ShaderNodeMapRange")
    cr.inputs["From Max"].default_value = 0.035
    L.new(vo.outputs["Distance"], cr.inputs["Value"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.5
    L.new(cr.outputs[0], ad.inputs[0])
    L.new(n2.outputs["Fac"], ad.inputs[2])
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.09
    L.new(ad.outputs[0], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = 1.9
    return m


def steel(): return mat("steel", (150, 156, 170), 1, 0.27, 0.7)
def iron(): return mat("iron", (74, 70, 78), 1, 0.42, 0.8, 0.45)
def black(): return mat("black", (30, 26, 34), 0.9, 0.3, 0.6, 0.35)
def gold(): return mat("gold", (212, 160, 60), 1, 0.26, 0.82, 0.28)
def bronze(): return mat("bronze", (170, 104, 62), 1, 0.33, 0.85, 0.35)
def bone(): return mat("bone", (188, 170, 134), 0.0, 0.55, 0.85, 0.55, 5.0)
def horn(): return mat("horn", (92, 72, 56), 0.15, 0.36, 0.85, 0.6, 9.0)
def void(): return mat("void", (6, 3, 8), 0.0, 0.9, 0.2, 0.0)
def glowm(col, s=9.0):
    s = 0.55 + s * 0.085                                      # AgX 에서 하얗게 타지 않고 색이 남는 세기
    return mat("glow%02x%02x%02x_%d" % (*col, int(s * 10)), col, 0, 1, emit=col, strength=s)


# ------------------------------------------------------------------ 모형
def add(obj, m=None, smooth=True):
    bpy.context.collection.objects.link(obj)
    if m:
        obj.data.materials.clear()
        obj.data.materials.append(m)
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)


def mesh_obj(name, verts, faces, m=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return add(bpy.data.objects.new(name, me), m, smooth)


def plate(pts, m, z=0.0, th=0.16, bev=0.06, dome=0.0, seg=3):
    """2D 윤곽(x, y)을 두께·둥근 모서리가 있는 판으로. dome>0 이면 가운데가 부풀어 오름"""
    n = len(pts)
    v = [(x, y, z - th / 2) for x, y in pts] + [(x, y, z + th / 2) for x, y in pts]
    f = [list(range(n))[::-1], [i + n for i in range(n)]]
    f += [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    if dome:
        cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
        v.append((cx, cy, z + th / 2 + dome))
        f = [f[0]] + [[n + i, n + (i + 1) % n, len(v) - 1] for i in range(n)] + f[2:]
    o = mesh_obj("plate", v, f, m, False)
    if bev:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = bev, seg, "ANGLE", math.radians(24)
        apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(38))
    return o


def mirror(pts):
    return [(-x, y) for x, y in pts][::-1]


def both(pts, m, **k):
    plate(pts, m, **k)
    plate(mirror(pts), m, **k)


def rim(pts, m, z, r=0.07, closed=True):
    return tube([(x, y, z) for x, y in pts], [r] * len(pts), m, closed=closed, smooth_path=False)


def tube(path, radii, m, closed=False, ridges=0.0, nr=22, smooth_path=True, sides=16):
    """굵기가 변하는 관 (뿔 · 뱀 · 덩굴 · 테두리). ridges>0 이면 마디 주름"""
    P = [Vector(p) for p in path]
    R = list(radii)
    if smooth_path and len(P) > 2:                           # Catmull-Rom
        Q, S = [], []
        ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1:i + 3]
            for k in range(nr):
                t = k / nr
                Q.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
                S.append(R[i - 1] * (1 - t) + R[i] * t)
        Q.append(P[-1]); S.append(R[-1])
        P, R = Q, S
    n = len(P)
    if ridges:
        R = [r * (1 + ridges * (abs(math.sin(i * PI / 7)) - 0.6)) for i, r in enumerate(R)]
    verts, faces = [], []
    up = Vector((0, 0, 1))
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(n - 1, i + 1)] - P[max(0, i - 1)])
        t.normalize()
        a = t.cross(up)
        if a.length < 1e-4:
            a = t.cross(Vector((1, 0, 0)))
        a.normalize()
        b = t.cross(a)
        for k in range(sides):
            an = k * 2 * PI / sides
            verts.append(tuple(P[i] + (a * math.cos(an) + b * math.sin(an)) * R[i]))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(sides):
            l = (k + 1) % sides
            faces.append([i * sides + k, i * sides + l, j * sides + l, j * sides + k])
    if not closed:
        faces.append(list(range(sides))[::-1])
        faces.append([(n - 1) * sides + k for k in range(sides)])
    return mesh_obj("tube", verts, faces, m)


def cone(base, tip, r, m, bend=0.0, ridges=0.0):
    b, t = Vector(base), Vector(tip)
    d = t - b
    side = d.cross(Vector((0, 0, 1))).normalized() * bend
    return tube([b, b + d * 0.35 + side, b + d * 0.7 + side * 0.8, t], [r, r * 0.74, r * 0.4, r * 0.015], m, ridges=ridges)


def ball(c, r, m=None, s=(1, 1, 1), sub=4):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + Vector(c)
    me = bpy.data.meshes.new("ball"); bm.to_mesh(me); bm.free()
    return add(bpy.data.objects.new("ball", me), m)


def fuse(objs, m, voxel=0.028, cut=(), rough=0.012, freq=5.0):
    """여러 덩어리를 한 몸으로 녹여 붙이고(조각한 느낌), cut 모양을 파낸 뒤 표면에 요철"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    md = o.modifiers.new("r", "REMESH"); md.mode, md.voxel_size = "VOXEL", voxel
    sm = o.modifiers.new("s", "SMOOTH"); sm.iterations, sm.factor = 4, 0.6
    apply_mods(o)
    for c in cut:
        md = o.modifiers.new("c", "BOOLEAN"); md.operation, md.object, md.solver = "DIFFERENCE", c, "EXACT"
        apply_mods(o)
        bpy.data.objects.remove(c)
    md = o.modifiers.new("r2", "REMESH"); md.mode, md.voxel_size = "VOXEL", voxel * 0.8
    apply_mods(o)
    o.data.update()
    if rough:
        nrm = [v.normal.copy() for v in o.data.vertices]
        for v, nv in zip(o.data.vertices, nrm):
            v.co += nv * (noise.fractal(v.co * freq, 0.7, 2.1, 5) * rough)
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def prism(pts, z0, z1):
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    f = [list(range(n))[::-1], [i + n for i in range(n)]] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return mesh_obj("cut", v, f, None, False)


# ------------------------------------------------------------------ 부품
def eye(x, y, z, w, h, col, sg, s=14.0):
    """바깥으로 치켜 올라간 빛나는 눈"""
    pts = [(x - sg * w, y - h * 0.55), (x - sg * w * 0.2, y + h * 0.05), (x + sg * w, y + h), (x + sg * w * 0.45, y - h * 0.5)]
    plate(pts if sg > 0 else pts[::-1], glowm(col, s), z=z, th=0.06, bev=0.02)


def skull(cy, s, m, ecol, z=0.3, jaw=True, fangs=True):
    def P(x, y, dz=0.0):
        return (x * s, cy + y * s, z + dz * s)
    parts = [ball(P(0, 0.3, -0.1), s, s=(0.8, 0.72, 0.62)),
             ball(P(0, -0.2, 0.02), s, s=(0.56, 0.46, 0.46)),
             ball(P(0, -0.54, 0.1), s, s=(0.36, 0.3, 0.3))]
    for sg in (-1, 1):
        parts.append(tube([P(sg * 0.04, 0.04, 0.46), P(sg * 0.32, 0.14, 0.53), P(sg * 0.62, 0.34, 0.38), P(sg * 0.72, 0.42, 0.14)],
                          [0.13 * s, 0.17 * s, 0.14 * s, 0.07 * s], None))       # 성난 눈썹뼈
        parts.append(tube([P(sg * 0.7, 0.28, 0.14), P(sg * 0.68, -0.14, 0.34), P(sg * 0.4, -0.3, 0.42), P(sg * 0.18, -0.42, 0.34)],
                          [0.1 * s, 0.17 * s, 0.11 * s, 0.09 * s], None))        # 광대뼈
    cuts = []
    for sg in (-1, 1):
        q = [P(sg * a, b)[:2] for a, b in ((0.08, -0.14), (0.14, 0.0), (0.66, 0.29), (0.62, -0.08), (0.36, -0.24))]
        cuts.append(prism(q if sg > 0 else q[::-1], z + 0.08 * s, z + 1.3 * s))
    cuts.append(prism([P(0, -0.2)[:2], P(-0.13, -0.46)[:2], P(0, -0.4)[:2], P(0.13, -0.46)[:2]], z + 0.12 * s, z + 1.3 * s))
    fuse(parts, m, voxel=0.024 * max(0.7, s), cut=cuts, rough=0.016)
    for sg in (-1, 1):
        ball(P(sg * 0.34, -0.02, 0.2), 0.3 * s, void(), s=(1, 0.66, 0.3))
        eye(sg * 0.34 * s, cy - 0.02 * s, z + 0.33 * s, 0.19 * s, 0.11 * s, ecol, sg)
    ball(P(0, -0.66, 0.08), 0.3 * s, void(), s=(1, 0.5, 0.8))
    teeth = m
    for k in range(-3, 4):                                    # 윗니 · 송곳니
        x = k * 0.095
        big = fangs and abs(k) == 2
        cone(P(x, -0.62, 0.34 - abs(k) * 0.04), P(x * 1.05, -0.97 if big else -0.79, 0.36 - abs(k) * 0.04), (0.062 if big else 0.048) * s, teeth)
    if jaw:
        tube([P(-0.56, -0.5, 0.0), P(-0.42, -0.9, 0.2), P(-0.17, -1.12, 0.36), P(0, -1.16, 0.38), P(0.17, -1.12, 0.36), P(0.42, -0.9, 0.2), P(0.56, -0.5, 0.0)],
             [0.08 * s, 0.12 * s, 0.13 * s, 0.14 * s, 0.13 * s, 0.12 * s, 0.08 * s], m)
        for k in range(-2, 3):
            x = k * 0.1
            big = fangs and abs(k) == 2
            cone(P(x, -1.08, 0.42 - abs(k) * 0.04), P(x * 1.05, -0.77 if big else -0.9, 0.42 - abs(k) * 0.04), (0.055 if big else 0.042) * s, teeth)


def horns(base, pts, r, m, z=0.1):
    for sg in (-1, 1):
        path = [(sg * x, y, z + dz) for x, y, dz in [base] + pts]
        rad = [r * (1 - (i / len(pts)) ** 1.2) + r * 0.015 for i in range(len(pts) + 1)]
        tube(path, rad, m, ridges=0.22, nr=30)


def sword(sg, z=-0.35):
    a, b = Vector((-sg * 1.5, 1.68, z)), Vector((sg * 0.85, -0.95, z))
    d = (b - a).normalized(); n = Vector((-d.y, d.x, 0))
    hilt = b
    pts = [a, a + d * 0.45 + n * 0.17, hilt + n * 0.17, hilt - n * 0.17, a + d * 0.45 - n * 0.17]
    plate([(p.x, p.y) for p in pts], steel(), z=z, th=0.07, bev=0.05, dome=0.05)
    tube([a + d * 0.3, hilt], [0.03, 0.03], iron())
    tube([hilt + n * 0.55 - d * 0.12, hilt + d * 0.05, hilt - n * 0.55 - d * 0.12], [0.06, 0.1, 0.06], gold())
    tube([hilt, hilt + d * 0.62], [0.09, 0.08], black(), ridges=0.5)
    ball(tuple(hilt + d * 0.74), 0.14, gold())


def feather(x0, y0, ang, ln, wd, m, z):
    u = Vector((math.cos(ang), math.sin(ang))); v = Vector((-u.y, u.x))
    q = [(0, -0.5), (0.45, -0.62), (0.82, -0.36), (1.0, 0.06), (0.68, 0.3), (0.34, 0.5), (0, 0.45)]
    pts = [(x0 + u.x * a * ln + v.x * b * wd, y0 + u.y * a * ln + v.y * b * wd) for a, b in q]
    plate(pts, m, z=z, th=0.055, bev=0.025, dome=0.045)
    tube([(x0, y0, z + 0.07), (x0 + u.x * ln * 0.55, y0 + u.y * ln * 0.55, z + 0.09), (x0 + u.x * ln * 0.94, y0 + u.y * ln * 0.94, z + 0.04)], [0.035, 0.024, 0.006], m)


def wings(m, n=8, a0=68, a1=-28, ln=1.75, root=(0.55, 0.05), z=-0.55, wd=0.3):
    """칼날 깃털 날개 (위가 가장 길게)"""
    for layer, (lk, zk) in enumerate(((1.0, 0.0), (0.58, 0.16))):
        for i in range(n):
            f = i / (n - 1)
            a = math.radians(a0 + (a1 - a0) * f)
            L_ = ln * lk * (1.0 - 0.42 * f)
            feather(root[0], root[1] - f * 0.45, a, L_, wd * (1 - 0.25 * f), m, z + zk - i * 0.014)
            feather_m = (-root[0], root[1] - f * 0.45, PI - a)
            u = Vector((math.cos(feather_m[2]), math.sin(feather_m[2])))
            feather(feather_m[0], feather_m[1], feather_m[2], L_, -wd * (1 - 0.25 * f), m, z + zk - i * 0.014)


def batwing(m_bone, m_skin, z=-0.55):
    """박쥐 · 용의 막 날개"""
    for sg in (-1, 1):
        S = lambda x, y: (sg * x, y)
        skin = [S(0.4, 0.3), S(1.05, 1.15), S(1.62, 1.72), S(1.98, 0.92), S(1.66, 0.82), S(1.9, 0.02), S(1.46, 0.2), S(1.5, -0.62), S(1.05, -0.3), S(0.82, -1.0), S(0.35, -0.5)]
        plate(skin if sg > 0 else skin[::-1], m_skin, z=z, th=0.035, bev=0.01)
        T = lambda x, y, dz=0.06: (sg * x, y, z + dz)
        tube([T(0.35, 0.1), T(1.05, 1.15, 0.14), T(1.62, 1.72)], [0.14, 0.11, 0.04], m_bone)
        for tx, ty in ((1.98, 0.92), (1.9, 0.02), (1.5, -0.62), (0.82, -1.0)):
            tube([T(1.05, 1.15, 0.12), T((1.05 + tx) / 2 + 0.1, (1.15 + ty) / 2 + 0.06), T(tx, ty, 0.03)], [0.075, 0.045, 0.012], m_bone)
        cone(T(1.62, 1.72), T(1.72, 2.0), 0.07, m_bone)


def crystal(c, d, ln, r, m, sides=6):
    c, d = Vector(c), Vector(d).normalized()
    a = d.orthogonal().normalized(); b = d.cross(a)
    ring = lambda t, rr: [tuple(c + d * t + (a * math.cos(k * 2 * PI / sides) + b * math.sin(k * 2 * PI / sides)) * rr) for k in range(sides)]
    v = ring(0, r * 0.7) + ring(ln * 0.68, r) + [tuple(c + d * ln), tuple(c - d * r * 0.3)]
    f = [[k, (k + 1) % sides, (k + 1) % sides + sides, k + sides] for k in range(sides)]
    f += [[sides + k, sides + (k + 1) % sides, 2 * sides] for k in range(sides)]
    f += [[(k + 1) % sides, k, 2 * sides + 1] for k in range(sides)]
    o = mesh_obj("crystal", v, f, m, False)
    md = o.modifiers.new("b", "BEVEL"); md.width, md.segments = 0.014, 2
    apply_mods(o)


def gem(c, r, col, s=2.6):
    crystal((c[0], c[1], c[2] - r * 0.2), (0.001, 0.0, 1), r * 1.2, r, mat("gem%02x%02x%02x" % col, col, 0.25, 0.08, 0.3, 0.05, emit=None, trans=0.6), 8)
    ball((c[0], c[1], c[2] + r * 0.1), r * 0.3, glowm(col, s))


def shieldpts(k=1.0, dy=0.0):
    base = [(-1.02, 0.95), (-0.5, 1.02), (0, 1.22), (0.5, 1.02), (1.02, 0.95), (0.98, 0.2), (0.86, -0.42), (0.52, -0.96), (0, -1.45), (-0.52, -0.96), (-0.86, -0.42), (-0.98, 0.2)]
    return [(x * k, y * k + dy) for x, y in base]


def ringpts(rx, ry, n=64, cx=0.0, cy=0.0):
    return [(cx + math.cos(k * 2 * PI / n) * rx, cy + math.sin(k * 2 * PI / n) * ry) for k in range(n)]


def studs(pts, z, r, m):
    for x, y in pts:
        ball((x, y, z), r, m, s=(1, 1, 0.8), sub=2)


def shield(m_face, m_rim, z=-0.2, k=1.0):
    plate(shieldpts(k), m_face, z=z, th=0.18, bev=0.07, dome=0.16)
    rim(shieldpts(k * 0.98), m_rim, z + 0.13, 0.085 * k)
    rim(shieldpts(k * 0.8), m_rim, z + 0.17, 0.028)
    studs(shieldpts(k * 0.89), z + 0.16, 0.05, m_rim)


# ------------------------------------------------------------------ 티어별
def t_unranked():
    shield(black(), iron(), k=1.0)
    for sg in (-1, 1):                                        # 사슬
        for k in range(12):
            t = k / 11.0
            x, y = sg * (-1.35 + 2.7 * t), 1.12 - 2.3 * t
            ax = Vector((sg * 2.7, -2.3, 0)).normalized()
            n = Vector((-ax.y, ax.x, 0))
            flat = k % 2 == 0
            pts = [Vector((x, y, 0.25 + 0.05 * (sg > 0))) + ax * math.cos(a) * 0.19 + (n if flat else Vector((0, 0, 1))) * math.sin(a) * 0.1 for a in [i * PI / 8 for i in range(16)]]
            tube(pts, [0.038] * 16, steel(), closed=True, smooth_path=False, sides=10)
    g = glowm((150, 170, 255), 6)
    tube([(-0.36, 0.36, 0.45), (-0.2, 0.66, 0.45), (0.2, 0.68, 0.45), (0.4, 0.42, 0.45), (0.3, 0.14, 0.45), (0.02, -0.06, 0.45), (0.0, -0.34, 0.45)], [0.09] * 7, g)
    ball((0, -0.68, 0.45), 0.12, g)


def t_bronze():                                               # 전쟁군주의 뿔투구
    for sg in (-1, 1):
        tube([(sg * -1.15, 1.2, -0.45), (sg * 1.05, -1.6, -0.45)], [0.1, 0.1], horn(), ridges=0.2)
        blade = [(-0.86, 1.38), (-1.18, 1.72), (-1.62, 1.66), (-1.88, 1.22), (-1.84, 0.62), (-1.56, 0.3), (-1.34, 0.72), (-1.02, 0.86), (-0.78, 0.82)]
        plate([(sg * -x if False else sg * x, y) for x, y in (blade if sg > 0 else blade[::-1])] if False else (blade if sg > 0 else mirror(blade)), steel(), z=-0.36, th=0.1, bev=0.05, dome=0.04)
    shield(bronze(), iron(), z=-0.25, k=0.98)
    parts = [ball((0, 0.2, 0.15), 1.0, s=(0.66, 0.72, 0.55)), ball((0, -0.28, 0.2), 1.0, s=(0.6, 0.56, 0.46)), ball((0, -0.68, 0.2), 1.0, s=(0.4, 0.34, 0.36))]
    cuts = [prism([(-0.54, 0.14), (-0.09, -0.04), (-0.09, -0.9), (0, -1.1), (0.09, -0.9), (0.09, -0.04), (0.54, 0.14), (0.5, -0.12), (0.2, -0.2), (-0.2, -0.2), (-0.5, -0.12)], 0.3, 2)]
    fuse(parts, iron(), cut=cuts, rough=0.02)
    ball((0, -0.3, 0.24), 0.48, void(), s=(0.9, 1.3, 0.5))
    for sg in (-1, 1):
        eye(sg * 0.26, -0.04, 0.55, 0.16, 0.075, (255, 110, 20), sg)
    tube([(0, 0.95, 0.45), (0, 0.55, 0.72), (0, 0.06, 0.74)], [0.06, 0.09, 0.05], bronze())
    tube([(-0.62, 0.22, 0.45), (-0.25, 0.12, 0.72), (0, 0.06, 0.76), (0.25, 0.12, 0.72), (0.62, 0.22, 0.45)], [0.06, 0.08, 0.09, 0.08, 0.06], bronze())
    studs([(-0.45, 0.2), (0.45, 0.2), (0, 0.45), (0, 0.72)], 0.76, 0.045, bronze())
    horns((0.5, 0.3, 0.1), [(1.08, 0.42, 0.2), (1.46, 0.92, 0.25), (1.42, 1.52, 0.3), (1.14, 1.92, 0.3)], 0.25, bone(), z=0.0)


def t_silver():                                               # 늑대의 해골 기사단
    for sg in (-1, 1):
        sword(sg)
    shield(mat("navy", (40, 52, 92), 0.8, 0.3, 0.6), steel(), z=-0.2)
    s = bone() if False else mat("silverskull", (168, 176, 196), 1, 0.3, 0.75, 0.4)
    parts = [ball((0, 0.28, 0.16), 1.0, s=(0.52, 0.46, 0.4)), ball((0, -0.12, 0.24), 1.0, s=(0.33, 0.4, 0.34)),
             tube([(0, -0.1, 0.34), (0, -0.55, 0.44), (0, -0.9, 0.44)], [0.3, 0.22, 0.17], None)]
    for sg in (-1, 1):
        parts.append(tube([(sg * 0.04, 0.12, 0.6), (sg * 0.28, 0.28, 0.6), (sg * 0.55, 0.52, 0.36)], [0.09, 0.14, 0.08], None))
        parts.append(tube([(sg * 0.46, 0.22, 0.2), (sg * 0.56, -0.08, 0.3), (sg * 0.2, -0.36, 0.42)], [0.11, 0.12, 0.08], None))
    cuts = []
    for sg in (-1, 1):
        q = [(sg * a, b) for a, b in ((0.08, 0.03), (0.46, 0.34), (0.44, 0.08), (0.24, -0.03))]
        cuts.append(prism(q if sg > 0 else q[::-1], 0.3, 2))
        cuts.append(prism([(sg * 0.03, -0.86), (sg * 0.11, -0.9), (sg * 0.06, -0.8)][::sg], 0.3, 2))
    fuse(parts, s, voxel=0.02, cut=cuts, rough=0.014)
    for sg in (-1, 1):
        ball((sg * 0.25, 0.14, 0.34), 0.19, void(), s=(1, 0.66, 0.4))
        eye(sg * 0.25, 0.15, 0.47, 0.15, 0.085, (90, 190, 255), sg)
        cone((sg * 0.14, -0.9, 0.5), (sg * 0.12, -1.34, 0.5), 0.07, bone(), bend=sg * 0.04)
        for k in range(3):
            cone((sg * (0.2 + k * 0.02), -0.76 + k * 0.15, 0.48), (sg * (0.16 + k * 0.02), -0.96 + k * 0.15, 0.52), 0.045, bone())
        ear = [(sg * 0.22, 0.56), (sg * 0.82, 1.45), (sg * 0.66, 0.34)]
        plate(ear if sg < 0 else ear[::-1], s, z=0.12, th=0.14, bev=0.06)
        plate([(sg * 0.34, 0.62), (sg * 0.72, 1.18), (sg * 0.62, 0.52)][::-sg], void(), z=0.21, th=0.03, bev=0.01)
    for x, h_ in ((-0.16, 0.42), (0, 0.62), (0.16, 0.42)):
        cone((x, 0.62, 0.3), (x * 1.6, 0.62 + h_, 0.3), 0.07, steel())


def t_gold():                                                 # 황금 해골 왕
    for k in range(20):
        a = k * PI / 10 + PI / 2
        ln = 1.95 if k % 2 == 0 else 1.5
        u = Vector((math.cos(a), math.sin(a)))
        v = Vector((-u.y, u.x))
        pts = [tuple(u * 1.1 - v * 0.15), tuple(u * ln), tuple(u * 1.1 + v * 0.15)]
        plate(pts, gold(), z=-0.4, th=0.08, bev=0.03, dome=0.07)
    plate(ringpts(1.3, 1.3), gold(), z=-0.3, th=0.2, bev=0.06)
    plate(ringpts(1.08, 1.08), mat("dk_gold", (60, 30, 12), 0.9, 0.4, 0.8), z=-0.18, th=0.1, bev=0.02)
    rim(ringpts(1.3, 1.3), gold(), -0.16, 0.07)
    rim(ringpts(1.1, 1.1), gold(), -0.1, 0.055)
    studs(ringpts(1.2, 1.2, 20), -0.17, 0.05, gold())
    skull(0.12, 1.02, gold(), (255, 70, 20), z=0.16)
    plate([(-0.66, 0.72), (-0.92, 1.72), (-0.46, 1.24), (-0.3, 1.66), (-0.14, 1.28), (0, 1.98), (0.14, 1.28), (0.3, 1.66), (0.46, 1.24), (0.92, 1.72), (0.66, 0.72), (0, 0.92)], gold(), z=0.32, th=0.14, bev=0.04)
    rim([(-0.68, 0.74), (-0.35, 0.9), (0, 0.95), (0.35, 0.9), (0.68, 0.74)], gold(), 0.42, 0.075, closed=False)
    gem((0, 1.14, 0.5), 0.13, (230, 20, 40))
    gem((-0.44, 1.0, 0.48), 0.08, (230, 20, 40)); gem((0.44, 1.0, 0.48), 0.08, (230, 20, 40))


def t_platinum():                                             # 강철의 감시자
    pm = mat("plat", (70, 190, 182), 1, 0.25, 0.75, 0.3)
    wings(pm, n=7, a0=54, a1=-18, ln=1.6, root=(0.8, 0.15), wd=0.3)
    for k in range(14):
        a = k * PI / 7
        u = Vector((math.cos(a), math.sin(a))); v = Vector((-u.y, u.x))
        plate([tuple(u * 0.95 - v * 0.2), tuple(u * 1.32 - v * 0.11), tuple(u * 1.32 + v * 0.11), tuple(u * 0.95 + v * 0.2)], iron(), z=-0.3, th=0.2, bev=0.04)
    plate(ringpts(1.1, 1.1), iron(), z=-0.2, th=0.24, bev=0.08)
    rim(ringpts(0.98, 0.98), pm, -0.04, 0.11)
    rim(ringpts(0.72, 0.72), steel(), 0.0, 0.05)
    studs(ringpts(0.85, 0.85, 12), -0.05, 0.055, steel())
    ball((0, 0, -0.22), 0.66, void(), s=(1, 1, 0.55))
    ball((0, 0, 0.02), 0.4, glowm((40, 230, 210), 2.4), s=(1, 1, 0.5))
    plate([(0, 0.34), (0.075, 0), (0, -0.34), (-0.075, 0)], void(), z=0.25, th=0.05, bev=0.02)
    for sg in (1, -1):                                        # 눈꺼풀 갑주
        lid = [(-0.82, 0), (-0.45, sg * 0.3), (0, sg * 0.36), (0.45, sg * 0.3), (0.82, 0), (0.72, sg * 0.7), (0, sg * 0.92), (-0.72, sg * 0.7)]
        plate(lid if sg > 0 else lid[::-1], iron(), z=0.2, th=0.14, bev=0.05, dome=0.1)
        rim([(-0.82, 0), (-0.45, sg * 0.3), (0, sg * 0.36), (0.45, sg * 0.3), (0.82, 0)], pm, 0.33, 0.06, closed=False)
        for x in (-0.3, 0, 0.3):
            cone((x, sg * 0.82, 0.2), (x * 1.3, sg * (1.55 - abs(x)), 0.1), 0.085, steel())


def t_diamond():                                              # 서리 마왕
    ice = mat("ice", (110, 180, 255), 0.35, 0.12, 0.45, 0.12, 3.0, trans=0.45)
    ice2 = mat("ice2", (30, 70, 160), 0.6, 0.18, 0.6, 0.2, 3.0)
    random.seed(4)
    for a, ln, r in ((90, 1.75, 0.22), (62, 1.6, 0.18), (118, 1.6, 0.18), (36, 1.85, 0.2), (144, 1.85, 0.2), (8, 1.5, 0.17), (172, 1.5, 0.17),
                     (-22, 1.45, 0.16), (202, 1.45, 0.16), (-52, 1.25, 0.14), (232, 1.25, 0.14), (-90, 1.5, 0.17)):
        a_ = math.radians(a)
        crystal((math.cos(a_) * 0.45, math.sin(a_) * 0.45, -0.4), (math.cos(a_), math.sin(a_), random.uniform(-0.05, 0.1)), ln * 0.95, r, ice)
    parts = [ball((0, 0.22, -0.05), 1.0, s=(0.66, 0.6, 0.45)), ball((0, -0.3, 0.02), 1.0, s=(0.46, 0.5, 0.38)), ball((0, -0.72, 0.08), 1.0, s=(0.24, 0.3, 0.24))]
    for sg in (-1, 1):
        parts.append(tube([(sg * 0.03, 0.02, 0.46), (sg * 0.36, 0.2, 0.45), (sg * 0.68, 0.5, 0.2)], [0.1, 0.15, 0.07], None))
    cuts = []
    for sg in (-1, 1):
        q = [(sg * a, b) for a, b in ((0.08, -0.14), (0.58, 0.24), (0.52, -0.08), (0.24, -0.2))]
        cuts.append(prism(q if sg > 0 else q[::-1], 0.14, 2))
    cuts.append(prism([(-0.26, -0.55), (0, -0.62), (0.26, -0.55), (0.14, -0.74), (0, -0.7), (-0.14, -0.74)], 0.12, 2))
    fuse(parts, ice2, voxel=0.024, cut=cuts, rough=0.03, freq=2.4)
    for sg in (-1, 1):
        ball((sg * 0.3, -0.04, 0.16), 0.22, void(), s=(1, 0.66, 0.4))
        eye(sg * 0.3, -0.03, 0.32, 0.19, 0.095, (150, 235, 255), sg, 16)
        cone((sg * 0.13, -0.54, 0.36), (sg * 0.11, -0.86, 0.42), 0.05, ice)
    horns((0.34, 0.5, 0.1), [(0.82, 0.86, 0.15), (0.96, 1.4, 0.15), (0.78, 1.92, 0.12)], 0.19, ice, z=0.05)
    gem((0, 0.46, 0.4), 0.15, (120, 210, 255), 5)


def claws(m, rad=1.38):
    for a in (38, 142, 218, 322):
        a_ = math.radians(a)
        p = lambda r, da, z: (math.cos(a_ + da) * r, math.sin(a_ + da) * r, z)
        sg = 1 if a in (38, 218) else -1
        tube([p(rad + 0.55, 0, -0.3), p(rad + 0.22, 0.08 * sg, 0.15), p(rad - 0.16, 0.0, 0.32), p(rad - 0.45, -0.1 * sg, 0.2)], [0.17, 0.15, 0.09, 0.008], m, ridges=0.18)


def t_master():                                               # 심연을 보는 용의 눈
    pm = mat("amethyst", (150, 70, 215), 1, 0.27, 0.75, 0.35)
    for k in range(8):
        a = k * PI / 4 + PI / 2
        u = Vector((math.cos(a), math.sin(a))); v = Vector((-u.y, u.x))
        ln = 2.02 if k % 2 == 0 else 1.66
        plate([tuple(u * 1.2 - v * 0.2), tuple(u * ln), tuple(u * 1.2 + v * 0.2)], iron(), z=-0.45, th=0.08, bev=0.03, dome=0.08)
    plate(ringpts(1.34, 1.34), black(), z=-0.3, th=0.22, bev=0.07)
    rim(ringpts(1.34, 1.34), pm, -0.14, 0.09); rim(ringpts(1.08, 1.08), pm, -0.12, 0.05)
    for k in range(20):
        a = k * PI / 10
        rr = random.Random(k)
        pts = [(math.cos(a + rr.uniform(-.07, .07)) * r, math.sin(a + rr.uniform(-.07, .07)) * r, -0.14) for r in (1.15, 1.2, 1.26)]
        tube(pts, [0.016] * 3, glowm((200, 110, 255), 7), smooth_path=False, sides=8)
    ball((0, 0, -0.24), 0.9, mat("sclera", (90, 24, 120), 0.2, 0.18, 0.8, 0.5, 6), s=(1, 0.68, 0.5))
    ball((0, 0, 0.12), 0.44, glowm((235, 130, 255), 2.2), s=(1, 1.05, 0.4))
    plate([(0, 0.46), (0.1, 0), (0, -0.46), (-0.1, 0)], void(), z=0.31, th=0.04, bev=0.02)
    for sg in (1, -1):
        lidp = [(-0.98, 0, 0.1), (-0.5, sg * 0.45, 0.3), (0.05, sg * 0.55, 0.34), (0.55, sg * 0.42, 0.3), (0.98, 0.02, 0.1)]
        tube(lidp, [0.04, 0.14, 0.17, 0.13, 0.03], horn(), ridges=0.25)
        for x in (-0.5, -0.17, 0.17, 0.5):
            cone((x, sg * 0.56, 0.3), (x * 1.55, sg * (1.06 - abs(x) * 0.3), 0.28), 0.075, horn(), bend=x * 0.12)
    claws(mat("claw", (110, 84, 110), 0.3, 0.3, 0.85, 0.6, 9))


def demon_head(skin, ecol, z=0.1):
    parts = [ball((0, 0.2, z - 0.1), 1.0, s=(0.76, 0.66, 0.5)), ball((0, -0.3, z), 1.0, s=(0.62, 0.55, 0.45)), ball((0, -0.86, z + 0.06), 1.0, s=(0.36, 0.32, 0.3))]
    for sg in (-1, 1):
        parts.append(tube([(sg * 0.02, 0.0, z + 0.5), (sg * 0.34, 0.2, z + 0.56), (sg * 0.74, 0.54, z + 0.26)], [0.11, 0.2, 0.08], None))
        parts.append(ball((sg * 0.52, -0.28, z + 0.24), 0.24, s=(1, 0.8, 0.9)))
        parts.append(tube([(sg * 0.08, -0.38, z + 0.54), (sg * 0.34, -0.56, z + 0.46), (sg * 0.56, -0.44, z + 0.24)], [0.11, 0.1, 0.05], None))
    parts.append(tube([(0, 0.05, z + 0.48), (0, -0.2, z + 0.62), (0, -0.34, z + 0.6)], [0.09, 0.14, 0.17], None))
    cuts = []
    for sg in (-1, 1):
        q = [(sg * a, b) for a, b in ((0.1, -0.13), (0.62, 0.25), (0.58, -0.08), (0.3, -0.22))]
        cuts.append(prism(q if sg > 0 else q[::-1], z + 0.2, 3))
    cuts.append(prism([(-0.56, -0.56), (-0.24, -0.66), (0, -0.56), (0.24, -0.66), (0.56, -0.56), (0.34, -0.96), (0, -1.04), (-0.34, -0.96)], z + 0.14, 3))
    fuse(parts, skin, voxel=0.024, cut=cuts, rough=0.028, freq=4.0)
    ball((0, -0.78, z + 0.14), 0.42, mat("maw", (80, 6, 10), 0, 0.4, 0.8), s=(1.1, 0.55, 0.5))
    for sg in (-1, 1):
        ball((sg * 0.33, -0.05, z + 0.24), 0.24, void(), s=(1, 0.65, 0.4))
        eye(sg * 0.34, -0.03, z + 0.4, 0.2, 0.1, ecol, sg, 15)
        cone((sg * 0.34, -0.55, z + 0.48), (sg * 0.3, -0.99, z + 0.56), 0.09, bone(), bend=-sg * 0.04)
        cone((sg * 0.2, -1.02, z + 0.45), (sg * 0.26, -0.63, z + 0.58), 0.075, bone())
    for k in (-1, 0, 1):
        cone((k * 0.09, -0.6, z + 0.5), (k * 0.09, -0.76, z + 0.54), 0.038, bone())
        cone((k * 0.09, -1.02, z + 0.46), (k * 0.09, -0.86, z + 0.52), 0.035, bone())


def t_grand():                                                # 핏빛 악귀
    red = mat("blood", (150, 14, 22), 0.35, 0.3, 0.8, 0.6, 5.0)
    batwing(horn(), mat("membrane", (84, 6, 22), 0.2, 0.45, 0.8, 0.5, 4), z=-0.6)
    demon_head(red, (255, 186, 20))
    horns((0.42, 0.45, 0.1), [(0.98, 0.82, 0.3), (1.04, 1.44, 0.3), (0.68, 1.9, 0.3), (0.3, 1.98, 0.3)], 0.27, horn(), z=0.0)
    horns((0.6, 0.05, 0.1), [(1.1, 0.02, 0.2), (1.42, 0.34, 0.25)], 0.13, horn(), z=0.0)
    for x, h_ in ((-0.22, 0.34), (0, 0.52), (0.22, 0.34)):
        cone((x, 0.72, 0.25), (x * 1.3, 0.72 + h_, 0.3), 0.07, gold())
    gem((0, 0.46, 0.64), 0.13, (255, 150, 20), 4)


def t_challenger():                                           # 화염룡
    fm = mat("ember_metal", (196, 82, 22), 1, 0.3, 0.85, 0.5)
    wings(fm, n=9, a0=72, a1=-42, ln=2.05, root=(0.45, 0.2), wd=0.3, z=-0.62)
    dm = mat("dragon", (112, 40, 16), 0.55, 0.3, 0.85, 0.7, 6)
    parts = [ball((0, 0.26, 0.05), 1.0, s=(0.58, 0.48, 0.42)), tube([(0, 0.1, 0.16), (0, -0.42, 0.34), (0, -0.94, 0.4)], [0.42, 0.29, 0.21], None)]
    for sg in (-1, 1):
        parts.append(tube([(sg * 0.04, 0.02, 0.52), (sg * 0.32, 0.24, 0.55), (sg * 0.68, 0.6, 0.2)], [0.09, 0.17, 0.06], None))
        parts.append(tube([(sg * 0.5, 0.2, 0.1), (sg * 0.58, -0.12, 0.2), (sg * 0.24, -0.42, 0.36)], [0.14, 0.15, 0.08], None))
        parts.append(ball((sg * 0.12, -0.92, 0.52), 0.11))
    cuts = []
    for sg in (-1, 1):
        q = [(sg * a, b) for a, b in ((0.1, -0.08), (0.52, 0.32), (0.5, 0.0), (0.26, -0.12))]
        cuts.append(prism(q if sg > 0 else q[::-1], 0.24, 2))
        cuts.append(ball((sg * 0.12, -0.93, 0.66), 0.055, s=(0.8, 1.3, 1)))
    fuse(parts, dm, voxel=0.022, cut=cuts, rough=0.03, freq=5)
    for row in range(5):
        for k in range(-(row % 2), 2):
            x = k * 0.15 + (0.075 if row % 2 else 0)
            plate([(x - 0.08, 0.02 - row * 0.15), (x + 0.08, 0.02 - row * 0.15), (x, -0.2 - row * 0.15)], fm, z=0.58 + row * 0.012, th=0.04, bev=0.015)
    for sg in (-1, 1):
        ball((sg * 0.28, 0.06, 0.25), 0.2, void(), s=(1, 0.7, 0.4))
        eye(sg * 0.29, 0.08, 0.41, 0.17, 0.095, (255, 225, 40), sg, 15)
        for k in range(4):
            cone((sg * (0.22 + k * 0.035), -0.88 + k * 0.16, 0.45), (sg * (0.21 + k * 0.035), -1.14 + k * 0.16, 0.52), 0.048, bone())
    horns((0.34, 0.5, 0.1), [(0.62, 1.05, 0.2), (0.62, 1.6, 0.2), (0.42, 2.0, 0.15)], 0.19, horn(), z=0.05)
    horns((0.5, 0.3, 0.1), [(0.96, 0.6, 0.1), (1.34, 1.06, 0.1)], 0.13, horn(), z=0.0)
    for k, h_ in enumerate((0.6, 0.42, 0.3)):
        cone((0, 0.62 - k * 0.2, 0.42), (0, 0.62 - k * 0.2 + h_, 0.66), 0.07, fm)
    for x in (-0.3, -0.15, 0, 0.15, 0.3):
        feather(x, -0.95, math.radians(-90 + x * 90), 1.0 - abs(x), 0.2, fm, -0.35)


def t_legend():                                               # 가시관의 해골
    vine = mat("thorn", (46, 30, 30), 0.3, 0.45, 0.8, 0.8, 9)
    crim = mat("crimson_metal", (165, 20, 80), 1, 0.28, 0.8, 0.4)
    wings(crim, n=7, a0=40, a1=-55, ln=1.7, root=(0.6, -0.1), wd=0.34)
    for off, rr in ((0.0, 1.36), (1.7, 1.46)):
        path = [(math.cos(a) * (rr + 0.09 * math.sin(a * 7 + off)), math.sin(a) * (rr + 0.09 * math.sin(a * 7 + off)), -0.2 + 0.14 * math.cos(a * 7 + off)) for a in [k * 2 * PI / 40 for k in range(40)]]
        tube(path, [0.075] * 40, vine, closed=True, smooth_path=False, ridges=0.15)
        for k in range(1, 40, 3):
            x, y, z_ = path[k]
            a = math.atan2(y, x) + (0.55 if k % 2 else -0.55)
            cone((x, y, z_), (x + math.cos(a) * 0.34, y + math.sin(a) * 0.34, z_ + 0.1), 0.06, bone())
    skull(0.1, 1.08, bone(), (255, 30, 90), z=0.14)
    horns((0.56, 0.52, 0.1), [(1.12, 0.9, 0.25), (1.18, 1.5, 0.25), (0.82, 1.92, 0.25)], 0.22, horn(), z=0.05)
    for k in range(5):                                        # 핏빛 수정 관
        a = math.radians(90 + (k - 2) * 24)
        crystal((math.cos(a) * 0.62, 0.3 + math.sin(a) * 0.62, 0.2), (math.cos(a), math.sin(a), 0.1), 0.95 - abs(k - 2) * 0.2, 0.14,
                mat("ruby", (220, 10, 60), 0.3, 0.1, 0.4, 0.08, 3, trans=0.5))
    gem((0, 0.62, 0.82), 0.14, (255, 30, 90), 5)


def t_mythic():                                               # 심해의 뱀
    pm = mat("abyss", (30, 150, 120), 0.85, 0.27, 0.85, 0.6, 7)
    tube([(0, -1.95, -0.25), (0, 1.2, -0.25)], [0.1, 0.11], gold(), ridges=0.2)
    plate([(0, 2.02), (0.26, 1.42), (0.11, 1.38), (0.11, 0.9), (-0.11, 0.9), (-0.11, 1.38), (-0.26, 1.42)], gold(), z=-0.25, th=0.14, bev=0.05, dome=0.08)
    side = [(0.95, 1.9), (1.06, 1.24), (0.9, 0.68), (0.08, 0.48), (0.08, 0.8), (0.64, 0.96), (0.74, 1.36), (0.6, 1.42)]
    both(side, gold(), z=-0.3, th=0.12, bev=0.05, dome=0.06)
    for sg in (-1, 1):
        zz = 0.1 * sg
        path = [(sg * 0.1, -1.92, zz), (-sg * 0.55, -1.5, 0.15 + zz), (-sg * 0.72, -0.98, zz), (-sg * 0.05, -0.62, -0.05 + zz), (sg * 0.98, -0.62, zz),
                (sg * 1.46, -0.02, 0.1), (sg * 1.32, 0.62, 0.2), (sg * 0.86, 0.72, 0.34), (sg * 0.66, 0.42, 0.42)]
        tube(path, [0.02, 0.09, 0.15, 0.2, 0.22, 0.23, 0.22, 0.2, 0.19], pm, ridges=0.3, nr=40)
        for k in range(2, 7):
            x, y, z_ = path[k]
            d = Vector((x, y + 0.2, 0)).normalized()
            cone((x + d.x * 0.1, y + d.y * 0.1, z_), (x + d.x * 0.56, y + d.y * 0.56 + 0.12, z_), 0.09, pm)
        hx, hy = sg * 0.62, 0.34
        parts = [ball((hx, hy + 0.04, 0.45), 0.26, s=(1, 0.9, 0.8)), tube([(hx, hy, 0.5), (hx - sg * 0.3, hy - 0.2, 0.62), (hx - sg * 0.5, hy - 0.34, 0.66)], [0.24, 0.15, 0.09], None)]
        fuse(parts, pm, voxel=0.018, rough=0.015)
        eye(hx - sg * 0.02, hy + 0.11, 0.72, 0.13, 0.08, (255, 90, 30), sg, 16)
        for k in range(3):
            bx, by = hx - sg * (0.18 + k * 0.13), hy - 0.24 - k * 0.07
            cone((bx, by, 0.72), (bx + sg * 0.02, by - 0.24 + k * 0.03, 0.72), 0.042, bone())
        for a in (60, 25, -8):
            a_ = math.radians(a)
            cone((hx + sg * 0.1, hy + 0.1, 0.45), (hx + sg * (0.1 + math.cos(a_) * 0.62), hy + 0.1 + math.sin(a_) * 0.62, 0.4), 0.075, gold(), bend=-sg * 0.08)
    rim(ringpts(0.3, 0.3, 40, 0, -0.62), gold(), 0.35, 0.085)
    gem((0, -0.62, 0.35), 0.2, (40, 255, 190), 5)


def t_transcend():                                            # 공허의 사신
    vm = mat("voidmetal", (112, 88, 176), 1, 0.22, 0.8, 0.35)
    wings(mat("palebone", (176, 170, 200), 0.6, 0.3, 0.8, 0.5), n=9, a0=66, a1=-38, ln=2.0, root=(0.55, 0.1), wd=0.24, z=-0.65)
    pts = ringpts(1.16, 1.16, 64)
    plate(pts, void(), z=-0.5, th=0.05, bev=0.0)
    rim(pts, glowm((190, 120, 255), 3.0), -0.42, 0.055)
    hood = [(0, 1.5), (0.62, 1.1), (0.98, 0.3), (0.94, -0.55), (1.18, -1.35), (0.5, -1.0), (0.28, -1.62), (0, -1.18), (-0.28, -1.62), (-0.5, -1.0), (-1.18, -1.35), (-0.94, -0.55), (-0.98, 0.3), (-0.62, 1.1)]
    cm = mat("cowl", (40, 24, 66), 0.5, 0.45, 0.85, 0.6, 5)
    plate(hood, cm, z=-0.2, th=0.2, bev=0.09, dome=0.2)
    ball((0, 0.05, 0.02), 1.0, void(), s=(0.6, 0.85, 0.3))
    edge = [(0, 1.04, 0.32), (0.46, 0.74, 0.3), (0.68, 0.1, 0.34), (0.56, -0.56, 0.32), (0.2, -0.98, 0.3), (0, -1.04, 0.3)]
    for sg in (-1, 1):
        tube([(sg * x, y, z_) for x, y, z_ in edge], [0.1, 0.12, 0.13, 0.11, 0.09, 0.08], cm, ridges=0.12)
        tube([(sg * x * 1.13, y * 1.1, z_ - 0.02) for x, y, z_ in edge], [0.035] * 6, vm)
    skull(0.2, 0.68, mat("shadowbone", (96, 84, 120), 0.5, 0.35, 0.85, 0.5), (190, 120, 255), z=0.05, jaw=False)
    horns((0.4, 1.0, 0.2), [(0.92, 1.36, 0.2), (0.98, 1.86, 0.2)], 0.14, vm, z=0.0)
    cone((0, 1.34, 0.2), (0, 2.02, 0.2), 0.12, vm)
    gem((0, 1.02, 0.55), 0.13, (200, 130, 255), 6)


def t_star():                                                 # 일식의 황제
    g2 = mat("dk_wing", (54, 36, 24), 1, 0.25, 0.7, 0.35)
    wings(g2, n=8, a0=66, a1=-46, ln=2.05, root=(0.6, 0.05), wd=0.34, z=-0.68)
    wings(gold(), n=6, a0=48, a1=-30, ln=1.35, root=(0.6, -0.05), wd=0.22, z=-0.45)
    for k in range(24):
        a = k * PI / 12 + PI / 2
        u = Vector((math.cos(a), math.sin(a))); v = Vector((-u.y, u.x))
        ln = 1.72 if k % 2 == 0 else 1.45
        plate([tuple(u * 1.1 - v * 0.085), tuple(u * ln), tuple(u * 1.1 + v * 0.085)], gold(), z=-0.34, th=0.06, bev=0.02, dome=0.04)
    plate(ringpts(1.14, 1.14), gold(), z=-0.3, th=0.2, bev=0.07)
    plate(ringpts(0.96, 0.96), void(), z=-0.18, th=0.08, bev=0.02)
    rim(ringpts(0.99, 0.99), glowm((255, 140, 30), 3.0), -0.1, 0.035)
    rim(ringpts(1.14, 1.14), gold(), -0.14, 0.085)
    skull(0.06, 0.94, mat("obsidian", (96, 70, 72), 0.95, 0.2, 0.55, 0.35), (255, 150, 20), z=0.16)
    rim([(-0.72, 0.62), (-0.4, 0.82), (0, 0.9), (0.4, 0.82), (0.72, 0.62)], gold(), 0.45, 0.09, closed=False)
    for x, tip, r in ((0, 2.02, 0.14), (0.32, 1.74, 0.11), (-0.32, 1.74, 0.11), (0.62, 1.56, 0.1), (-0.62, 1.56, 0.1)):
        cone((x, 0.82 - abs(x) * 0.25, 0.42), (x * 1.42, tip, 0.42), r, gold(), bend=x * 0.16)
    gem((0, 0.96, 0.62), 0.15, (255, 30, 50), 4)
    horns((0.62, 0.35, 0.1), [(1.14, 0.55, 0.3), (1.36, 1.1, 0.3), (1.16, 1.62, 0.3)], 0.17, gold(), z=0.05)


BUILD = {-1: (t_unranked, (130, 150, 255)), 0: (t_bronze, (255, 110, 30)), 1: (t_silver, (90, 160, 255)), 2: (t_gold, (255, 80, 20)),
         3: (t_platinum, (30, 235, 210)), 4: (t_diamond, (90, 190, 255)), 5: (t_master, (190, 60, 255)), 6: (t_grand, (255, 20, 30)),
         7: (t_challenger, (255, 100, 10)), 8: (t_legend, (255, 20, 110)), 9: (t_mythic, (30, 255, 180)), 10: (t_transcend, (150, 90, 255)),
         11: (t_star, (255, 170, 40))}


def area(loc, energy, col, size):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.color, l.size = energy, col, size
    o = bpy.data.objects.new("a", l)
    o.location = loc
    o.rotation_euler = Vector(loc).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


def render(ti):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    fn, key = BUILD[ti]
    fn()
    kc = lin(key)[:3]
    area((-3.2, 2.8, 4.2), 260, (1.0, 0.93, 0.84), 2.2)          # 주광 (왼쪽 위)
    area((3.8, 0.6, 2.6), 45, (0.62, 0.72, 1.0), 4.0)            # 보조광
    area((-3.0, -1.6, -0.1), 190, kc, 1.2)                       # 티어 색 테두리광
    area((3.0, -1.2, -0.1), 190, kc, 1.2)
    area((0, -3.4, 1.4), 40, kc, 2.0)                            # 아래에서 올라오는 불길한 빛
    area((0, 3.6, 0.3), 90, (1, 0.95, 0.9), 1.0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; nz.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.4, (0.006, 0.006, 0.012, 1)
    e[1].position, e[1].color = 0.72, (0.55, 0.55, 0.66, 1)      # 금속에 비치는 가상의 환경
    L.new(nz.outputs["Fac"], rp.inputs["Fac"])
    L.new(rp.outputs["Color"], N["Background"].inputs["Color"])
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 4.1
    co = bpy.data.objects.new("c", cam); co.location = (0, 0, 12); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SPP
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.12
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(OUT, "t%d.png" % ti)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for t in ([int(a) for a in sys.argv[1:]] or sorted(BUILD)):
        render(t)
        print("rendered", t, flush=True)
