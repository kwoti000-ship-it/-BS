"""레이드 보스 · 서바이벌 괴물 3D 렌더 (Blender). python tools/render_bosses.py [이름 ...]
→ game/assets/hero/zb_<보스>_<단계>.png (440x460) · zb_<괴물>.png (240 안쪽). 모두 정면을 봄"""
import bpy, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_heroes as H
from render_heroes import ball, cyl, box, link, lin
from render_pins import mat, tube
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("HOUT") or os.path.join(ROOT, "game", "assets", "hero")
GOLD, INK, WHITE = (255, 190, 50), (26, 18, 36), (250, 248, 252)


def glow(o, col, e=2.5):
    e = min(1.15, 0.35 + e * 0.16)                                  # 너무 밝으면 하얗게 날아감
    """마지막 물체를 빛나는 재질로"""
    o = o or bpy.context.object
    m = bpy.data.materials.new("g"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col); b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = e
    o.data.materials.clear(); o.data.materials.append(m)
    return o


def rock(x, y, z, s, col, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(x, y, z), rotation=rot)
    o = bpy.context.object; o.scale = s
    o.data.materials.append(mat(col, 0.75, 0.05))
    md = o.modifiers.new("b", "BEVEL"); md.width = 0.05; md.segments = 2
    return o


def chain(P, r0, r1, col, rough=0.3):
    """점들을 부드럽게 잇는, 굵기가 줄어드는 관"""
    n, V = len(P), [Vector(p) for p in P]
    m = max(1, int(sum((q - p).length for p, q in zip(V, V[1:])) / max(.03, min(r0, r1 + .05) * .45) / (n - 1)) + 1)
    for i in range(n - 1):
        p0, p1, p2, p3 = V[max(0, i - 1)], V[i], V[i + 1], V[min(n - 1, i + 2)]
        for j in range(m + (i == n - 2)):
            t = j / m
            q = 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
            ball(q.x, q.y, q.z, r0 + (r1 - r0) * (i + t) / (n - 1), col, rough=rough)


def cone(a, b, r, col):
    H.cone(a, b, r, col)
    for f in bpy.context.object.data.polygons:
        f.use_smooth = len(f.vertices) < 5


def golem(ph):
    st, dk, lv = ((112, 88, 82), (112, 74, 66), (86, 52, 56))[ph], ((78, 60, 60), (74, 48, 48), (54, 30, 38))[ph], ((255, 150, 40), (255, 110, 30), (255, 60, 40))[ph]
    rock(0, 0, 2.0, (1.5, 1.0, 1.35), st, (0, 0, .3)); rock(0, -0.1, 0.95, (1.05, .8, .7), dk, (.2, 0, .5))
    rock(0, -0.35, 3.45, (.78, .72, .66), st, (0, .2, .2))
    for sx in (-1, 1):
        rock(sx * 1.75, 0, 2.75, (.8, .72, .72), dk, (.3, .2 * sx, .4)); rock(sx * 2.15, -.3, 1.75, (.5, .5, .62), st, (0, .3, sx)); rock(sx * 2.25, -.65, .75, (.82, .8, .78), dk, (.4, sx, .1))
        rock(sx * .68, -.05, .25, (.52, .6, .45), st, (.1, 0, sx))
        cone((sx * .5, -.3, 3.85), (sx * 1.0, -.35, 4.75), .27, (236, 214, 180))
        glow(ball(sx * .3, -1.0, 3.5, .15, lv, (1.35, .5, .75)), lv, 5)
        for j in range(3):
            glow(ball(sx * (2.0 + j * .24), -1.42, .85 - j * .05, .1, lv, (1, .5, 1.9)), lv, 3)
    glow(ball(0, -1.02, 2.05, .4, lv, (1, .45, 1.15)), lv, 5)
    for a, b in (((.25, -.98, 2.4), (.85, -.72, 2.95)), ((-.25, -.98, 2.4), (-.7, -.8, 3.0)), ((.3, -1.0, 1.75), (.75, -.78, 1.25)), ((-.3, -1.0, 1.75), (-.9, -.7, 1.4)), ((-.7, -.8, 3.0), (-1.05, -.6, 2.7)), ((.85, -.72, 2.95), (1.1, -.55, 2.5))):
        glow(cyl(a, b, .065 + .02 * ph, lv), lv, 4)
    box((0, -.98, 3.12), (.55, .12, .13), INK)
    if ph == 2:
        for x in (-.75, 0, .75):
            glow(None or (cone((x, .35, 3.0), (x * 1.3, .5, 4.3 + .4 * (x == 0)), .3, lv), bpy.context.object)[1], lv, 2.5)


def queen(ph):
    dr, dk, gl = ((130, 60, 210), (180, 50, 190), (200, 40, 90))[ph], ((78, 34, 140), (110, 26, 120), (116, 18, 54))[ph], ((255, 130, 240), (255, 110, 200), (255, 90, 120))[ph]
    cone((0, 0, 0), (0, 0, 2.9), 1.65, dr); ball(0, 0, .12, 1.6, dk, (1, .95, .16))
    for i in range(7):
        a = math.pi * (1.08 + i * .14); ball(1.5 * math.cos(a), 1.42 * math.sin(a), .22, .28, gl if i % 2 else WHITE, rough=.2)
    ball(0, 0, 2.1, .72, dr, (1.05, .85, .95)); ball(0, -.05, 3.25, .8, (255, 226, 214), rough=.45)
    ball(0, .16, 3.42, .92, dk, (1.02, .95, .95), rough=.35)
    for sx in (-1, 1):
        ball(sx * .3, -.79, 3.24, .13, INK, (1, .5, 1.5), rough=.1); ball(sx * .3 - .04, -.88, 3.33, .045, WHITE)
        ball(sx * .52, -.62, 3.0, .12, (255, 140, 160), (1.2, .4, .7)); box((sx * .3, -.82, 3.5), (.26, .06, .06), INK)
        chain([(sx * .78, .1, 3.3), (sx * .98, .1, 2.8), (sx * 1.02, .12, 2.3), (sx * .92, .1, 1.85), (sx * 1.1, .05, 1.5)], .38, .16, dk)
        chain([(sx * .7, -.1, 2.35), (sx * 1.15, -.35, 2.1), (sx * 1.4, -.7, 2.35)], .22, .16, dr); ball(sx * 1.48, -.82, 2.5, .19, (255, 226, 214))
        cone((sx * .75, .3, 2.5), (sx * 1.35, .5, 3.5), .42, dk)
        glow(ball(sx * 1.55, -.9, 3.05, .3, gl), gl, 3.2)
    box((0, -.84, 2.96), (.18, .05, .05), (200, 40, 80))
    cyl((0, .02, 4.08), (0, .02, 4.3), .58, GOLD)
    for i in range(7):
        a = i * 2 * math.pi / 7 - math.pi / 2; cone((.52 * math.cos(a), .52 * math.sin(a), 4.25), (.62 * math.cos(a), .62 * math.sin(a), 4.85), .16, GOLD); glow(ball(.62 * math.cos(a), .62 * math.sin(a), 4.88, .08, gl), gl, 3)
    glow(ball(0, -.72, 2.35, .17, gl, (1, .5, 1.2)), gl, 3.5)


def lord(ph):
    ck, in_, gl = ((44, 44, 84), (40, 30, 80), (60, 18, 40))[ph], ((22, 20, 44), (20, 14, 40), (30, 8, 20))[ph], ((110, 170, 255), (170, 110, 255), (255, 70, 80))[ph]
    cone((0, 0, 0), (0, 0, 3.4), 1.5, ck)
    for i in range(9):
        a = math.pi * (.95 + i * .1375); r = 1.45; cone((r * math.cos(a), r * math.sin(a), .5), (r * 1.12 * math.cos(a), r * 1.12 * math.sin(a), -.25), .32, ck)
    for sx in (-1, 1):
        ball(sx * .95, 0, 2.55, .52, ck, (1.1, .9, .8)); cone((sx * 1.05, 0, 2.7), (sx * 1.75, .05, 3.3), .34, in_)
        chain([(sx * 1.0, -.1, 2.4), (sx * 1.3, -.5, 2.0), (sx * 1.38, -.9, 1.95)], .32, .24, ck); ball(sx * 1.4, -1.05, 1.95, .2, (214, 220, 240))
    ball(0, .1, 3.35, .95, ck, (1, .95, 1.02), rough=.6); cone((0, .25, 3.9), (.12, .75, 4.75), .55, ck); ball(0, -.32, 3.25, .7, in_, (.95, .85, 1.0), rough=.8)
    for sx in (-1, 1):
        o = ball(sx * .27, -.92, 3.3, .13, gl, (1.5, .5, .7), rot=0); o.rotation_euler.y = -sx * .45; glow(o, gl, 6)
    for x in (-.16, 0, .16):
        glow(ball(x, -.95, 2.92, .035, gl, (1, .5, 1.8)), gl, 3)
    glow(ball(0, -1.0, 2.15, .19, gl, (1, .5, 1.2)), gl, 4)
    cyl((1.42, -1.1, .15), (1.42, -1.1, 4.5), .08, (120, 92, 70)); cyl((1.42, -1.1, 4.3), (1.42, -1.1, 4.55), .14, GOLD)
    P = [(1.42 - t * 2.3, -1.12, 4.45 + .38 * math.sin(t * 3.0) - .9 * t * t) for t in [i / 16 for i in range(17)]]
    for i, p in enumerate(P):
        ball(*p, .3 * (1 - i / 17) + .03, (206, 216, 240), (1, .25, .8), rough=.12)
    for i in range(5):
        a = i * 1.256; glow(ball(1.75 * math.cos(a), .4 + .5 * math.sin(a), .6 + i * .55, .1, gl), gl, 4)


def kraken(ph):
    c1, c2, c3 = ((30, 160, 168), (56, 112, 206), (206, 56, 92))[ph], ((18, 104, 122), (34, 66, 144), (134, 26, 60))[ph], ((170, 244, 236), (190, 216, 255), (255, 190, 170))[ph]
    for i, (sx, a0, y) in enumerate(((-1, .1, -.2), (1, .1, -.2), (-1, .55, -.7), (1, .55, -.7), (-1, -.35, .4), (1, -.35, .4), (-1, 1.05, -1.0), (1, 1.05, -1.0))):
        x, z, a = sx * .6, 1.25, a0
        Q = []
        for q in range(24):
            Q.append((x, y - q * .012, z))
            a += .085 if q < 9 else -.30 - .02 * (i % 3)
            x += sx * math.cos(a) * .165; z -= math.sin(a) * .165
        chain(Q, .36, .07, c1 if i % 4 < 2 else c2)
        for q in range(3, 22, 3):
            u = q / 23; ball(Q[q][0], Q[q][1] - .30 * (1 - u) - .04, Q[q][2] - .08, .12 * (1 - u) + .03, c3, (1, .5, 1))
    ball(0, 0, 2.75, 1.55, c1, (1.02, .95, 1.12), rough=.16); ball(0, -.1, 1.65, 1.2, c1, (1, .9, .7), rough=.16)
    for x, y, z, r in ((.75, -1.15, 3.75, .2), (1.1, -.85, 3.25, .14), (.35, -1.2, 4.05, .12), (-.95, -1.0, 3.55, .15), (-.6, -1.12, 3.95, .1)):
        ball(x, y, z, r, c2, (1, .5, 1))
    for sx in (-1, 1):
        ball(sx * .62, -1.22, 2.45, .47, WHITE, (1, .6, 1.05), rough=.1)
        glow(ball(sx * .58, -1.5, 2.43, .29, (255, 190, 40) if ph < 2 else (255, 70, 40), (1, .4, 1.05)), (255, 180, 40) if ph < 2 else (255, 60, 40), .8)
        ball(sx * .58, -1.61, 2.43, .13, INK, (.55, .4, 1.7)); ball(sx * .58 - .1, -1.68, 2.57, .06, WHITE)
        o = box((sx * .62, -1.42, 2.95), (.95, .3, .24), c2); o.rotation_euler.y = -sx * .38
    cone((0, -1.15, 1.75), (0, -1.45, 1.35), .3, (246, 206, 110))


def clock(ph):
    c1, c2, fc = ((255, 200, 70), (110, 200, 255), (255, 96, 80))[ph], ((168, 110, 30), (44, 100, 170), (150, 34, 40))[ph], ((255, 250, 234), (240, 248, 255), (60, 16, 30))[ph]
    ink = (60, 44, 90) if ph < 2 else (255, 170, 140)
    cone((0, .2, 0), (0, .2, 2.7), 1.6, (52, 44, 100)); cone((0, -.12, 0), (0, -.12, 2.2), 1.15, (74, 62, 136)); box((0, -1.0, .75), (.36, .1, 1.3), c2)

    def disc(x, y, z, r, d, col):
        return cyl((x, y + d / 2, z), (x, y - d / 2, z), r, col)

    def gear(x, y, z, r, n, col, d=.3):
        disc(x, y, z, r, d, col)
        for i in range(n):
            a = i * 2 * math.pi / n; o = box((x + r * 1.08 * math.cos(a), y, z + r * 1.08 * math.sin(a)), (r * .34, d, r * .3), col); o.rotation_euler.y = -a
    gear(0, 0, 3.0, 1.45, 14, c2, .55); disc(0, -.18, 3.0, 1.42, .5, c1); disc(0, -.4, 3.0, 1.18, .2, fc)
    for i in range(12):
        a = i * math.pi / 6; o = box((.98 * math.cos(a), -.53, 3.0 + .98 * math.sin(a)), (.24 if i % 3 == 0 else .13, .06, .09 if i % 3 == 0 else .055), ink); o.rotation_euler.y = -a
    for sx in (-1, 1):
        gear(sx * 1.62, -.1, 1.85, .5, 9, c1); disc(sx * 1.62, -.3, 1.85, .22, .1, (40, 34, 76)); ball(sx * 1.75, -.7, 1.0, .25, WHITE)
        chain([(sx * 1.65, -.25, 1.6), (sx * 1.8, -.5, 1.2)], .2, .17, (74, 62, 136))
        glow(ball(sx * .42, -.6, 3.18, .17, (255, 120, 40) if ph < 2 else (255, 230, 120), (1.1, .4, 1.1)), (255, 110, 30) if ph < 2 else (255, 230, 120), 2.2)
        o = box((sx * .42, -.64, 3.44), (.48, .1, .11), ink); o.rotation_euler.y = -sx * .35
    chain([(-.34, -.6, 2.36), (0, -.6, 2.5), (.34, -.6, 2.36)], .05, .05, ink)
    for a, l, w in ((1.571, .92, .09), (-.9, .62, .12)):
        glow(cyl((0, -.62, 2.92), (l * math.cos(a), -.64, 2.92 + l * math.sin(a)), w * .6, c2), c2, .6)
    ball(0, -.66, 2.92, .13, c1)
    for x, h in ((-.62, .5), (0, .85), (.62, .5)):
        cone((x, -.05, 4.3 - abs(x) * .22), (x * 1.2, -.05, 4.4 + h), .26, c1); glow(ball(x * 1.2, -.05, 4.45 + h, .11, (120, 230, 255)), (120, 230, 255), 2)


def yeti(ph):
    f, d, k, ic = ((204, 214, 234), (184, 204, 238), (170, 180, 222))[ph], ((160, 180, 216), (160, 184, 232), (130, 142, 206))[ph], ((96, 140, 200), (80, 112, 200), (96, 70, 150))[ph], ((120, 220, 255), (90, 170, 255), (255, 80, 110))[ph]
    ball(0, 0, 1.85, 1.45, f, (1.05, .85, 1.05), rough=.9); ball(0, -.55, 1.7, 1.0, d, (1, .75, 1.05), rough=.9); ball(0, -.2, 3.25, 1.0, f, (1.05, .92, .95), rough=.9)
    for i in range(22):                                        # 털 뭉치
        a = i * 2.4; z = .75 + (i % 11) * .24; r = 1.38 - abs(z - 1.9) * .32
        ball(r * math.cos(a), r * .8 * math.sin(a), z, .36, f if i % 3 else d, (1, .9, 1.25), rough=.95)
    for i in range(7):
        a = -1.2 + i * .4; cone((math.sin(a) * .75, -.1, 3.95 + math.cos(a) * .1), (math.sin(a) * 1.2, -.15, 4.25 + math.cos(a) * .35), .27, f)
    ball(0, -.85, 3.15, .72, k, (1.05, .5, .8), rough=.5)
    for sx in (-1, 1):
        glow(ball(sx * .3, -1.2, 3.3, .13, ic, (1.2, .5, .9)), ic, 5); o = box((sx * .32, -1.2, 3.52), (.48, .16, .14), f); o.rotation_euler.y = sx * -.45
        cone((sx * .7, -.1, 3.85), (sx * 1.25, -.2, 4.3), .24, (110, 120, 150)); cone((sx * 1.22, -.2, 4.25), (sx * 1.15, -.25, 4.85), .17, (110, 120, 150))
        chain([(sx * 1.25, -.05, 2.7), (sx * 1.95, -.25, 2.2), (sx * 2.1, -.6, 1.35)], .55, .48, f, .95); ball(sx * 2.1, -.75, 1.0, .58, k, (1, .9, .95), rough=.5)
        for j in range(3):
            cone((sx * 2.1 + (j - 1) * .28, -1.15, .8), (sx * 2.1 + (j - 1) * .32, -1.45, .45), .1, (240, 246, 255))
        ball(sx * .7, -.3, .35, .55, f, (1, 1.25, .75), rough=.95); ball(sx * .7, -.85, .22, .3, k, (1.2, .7, .7))
        cone((sx * .2, -1.22, 2.84), (sx * .2, -1.28, 3.05), .07, WHITE)
    ball(0, -1.16, 2.82, .3, INK, (1.2, .35, .45))
    n = 3 + 2 * ph
    for i in range(n):                                         # 등에 돋은 얼음
        a = (i - (n - 1) / 2) * .42; x = math.sin(a) * 1.5
        glow((cone((x, .6, 2.3 + math.cos(a) * .5), (x * 1.75, .75, 3.6 + math.cos(a) * (.9 + .2 * ph)), .3, ic), bpy.context.object)[1], ic, 1.2 + ph * .6)


def slime(king=False):
    c, d = ((244, 190, 50), (190, 130, 20)) if king else ((86, 210, 112), (40, 140, 70))
    ball(0, 0, .95, 1.35, c, (1.1, 1, .82), rough=.08); ball(0, 0, .2, 1.42, d, (1.08, 1, .2), rough=.15); ball(-.55, -.85, 1.55, .2, WHITE, (1.5, .5, .8), rough=.05)
    for sx in (-1, 1):
        ball(sx * .42, -1.2, 1.08, .24, WHITE, (1, .5, 1.15), rough=.1); ball(sx * .4, -1.34, 1.05, .13, INK, (1, .5, 1.2), rough=.1); ball(sx * .4 - .05, -1.42, 1.13, .04, WHITE)
    chain([(-.3, -1.27, .74), (-.12, -1.32, .62), (.12, -1.32, .62), (.3, -1.27, .74)], .05, .05, INK)
    if king:
        cyl((0, 0, 1.92), (0, 0, 2.2), .74, (255, 214, 80))
        for i in range(7):
            a = i * 2 * math.pi / 7 - math.pi / 2; cone((.66 * math.cos(a), .66 * math.sin(a), 2.12), (.8 * math.cos(a), .8 * math.sin(a), 2.85), .22, (255, 214, 80)); glow(ball(.8 * math.cos(a), .8 * math.sin(a), 2.88, .1, (255, 70, 90)), (255, 70, 90), 1.5)
        for sx in (-1, 1):
            o = box((sx * .42, -1.32, 1.5), (.55, .15, .14), d); o.rotation_euler.y = -sx * .4


def king():
    slime(True)


def bat():
    c, d = (150, 104, 240), (84, 50, 160)
    ball(0, 0, 1.4, .85, c, rough=.35)
    for sx in (-1, 1):
        cone((sx * .45, 0, 1.95), (sx * .75, 0, 2.9), .33, c); cone((sx * .47, -.14, 2.0), (sx * .7, -.16, 2.65), .19, (255, 170, 220))
        ball(sx * .33, -.72, 1.5, .24, (255, 240, 120), (1, .5, 1.1), rough=.1); ball(sx * .3, -.85, 1.48, .11, INK, (.8, .5, 1.4)); cone((sx * .2, -.74, 1.05), (sx * .2, -.82, .72), .09, WHITE)
        chain([(sx * .75, .1, 1.6), (sx * 1.4, .1, 2.2), (sx * 2.1, .1, 2.05)], .13, .09, d)
        for i, (x, z, r) in enumerate(((1.1, 1.55, .5), (1.6, 1.55, .5), (2.05, 1.6, .36))):
            ball(sx * x, .12, z, r, d, (1, .16, 1.15), rough=.5)


def eye():
    ball(0, 0, 1.3, 1.15, (252, 244, 240), rough=.08); ball(0, -.42, 1.3, .84, (236, 70, 84), (1, .92, 1), rough=.08); ball(0, -.86, 1.3, .48, INK, (.9, .9, 1), rough=.05); ball(-.3, -1.24, 1.68, .13, WHITE)
    for i in range(9):
        a = i * .7; chain([(1.05 * math.cos(a) * s, -.35 + .1 * s, 1.3 + 1.05 * math.sin(a) * s) for s in (.95, .86, .8)], .05, .03, (236, 80, 90))
    for sx in (-1, 0, 1):
        chain([(sx * .5, .3, .3), (sx * .75, .35, -.1), (sx * .6, .3, -.5)], .2, .07, (200, 60, 80))


def bull():
    c, d = (236, 150, 60), (150, 80, 30)
    ball(0, 0, 1.3, 1.2, c, (1.05, .95, .95), rough=.4); ball(0, -.95, .9, .62, (255, 210, 160), (1.1, .6, .75), rough=.4)
    for sx in (-1, 1):
        chain([(sx * .85, -.1, 1.95), (sx * 1.45, -.2, 2.15), (sx * 1.75, -.3, 2.65), (sx * 1.65, -.35, 3.15)], .3, .05, (255, 244, 220))
        ball(sx * .45, -1.0, 1.6, .22, WHITE, (1, .5, 1), rough=.1); ball(sx * .42, -1.13, 1.55, .11, INK); ball(sx * .22, -1.36, .98, .09, INK)
        o = box((sx * .45, -1.1, 1.92), (.6, .16, .16), d); o.rotation_euler.y = -sx * .5
        ball(sx * .6, -.3, .1, .33, d)
    glow(bpy.ops.mesh.primitive_torus_add(major_radius=.24, minor_radius=.05, location=(0, -1.42, .72), rotation=(1.5, 0, 0)) and None, (255, 210, 80), .4)


def bomb():
    ball(0, 0, 1.1, 1.1, (58, 62, 86), rough=.12); ball(-.42, -.82, 1.65, .16, WHITE, (1.4, .5, .8))
    cyl((.25, 0, 2.05), (.38, 0, 2.35), .34, (110, 116, 140)); chain([(.4, 0, 2.35), (.6, -.05, 2.75), (1.0, -.05, 2.9)], .09, .07, (214, 180, 120)); glow(ball(1.1, -.08, 2.95, .25, (255, 180, 50)), (255, 170, 40), 5)
    for sx in (-1, 1):
        ball(sx * .38, -.98, 1.15, .23, WHITE, (1, .5, 1.15), rough=.1); ball(sx * .35, -1.1, 1.12, .12, INK); o = box((sx * .38, -1.05, 1.5), (.48, .13, .12), (30, 30, 46)); o.rotation_euler.y = -sx * .45
        ball(sx * .5, -.2, .05, .28, (255, 150, 60))


def shroom():
    ball(0, 0, .75, .8, (255, 236, 206), (1, .95, 1.0), rough=.5); ball(0, 0, 1.75, 1.35, (52, 160, 150), (1.08, 1.05, .72), rough=.18); ball(0, 0, 1.42, 1.28, (255, 226, 196), (1.02, 1, .28), rough=.5)
    for x, y, z, r in ((0, -1.12, 2.2, .3), (-.85, -.8, 2.05, .22), (.85, -.8, 2.1, .24), (-.35, -.65, 2.62, .2), (.5, -.55, 2.6, .17)):
        ball(x, y, z, r, WHITE, (1, .7, .9))
    for sx in (-1, 1):
        ball(sx * .3, -.76, .92, .14, INK, (1, .5, 1.5), rough=.1); ball(sx * .3 - .04, -.84, 1.02, .045, WHITE); o = box((sx * .32, -.8, 1.2), (.34, .1, .09), (120, 40, 40)); o.rotation_euler.y = -sx * .4; ball(sx * .42, -.1, .05, .26, (214, 170, 120))
    chain([(-.16, -.8, .62), (0, -.82, .68), (.16, -.8, .62)], .04, .04, INK)


def crab():
    c, d = (240, 96, 60), (180, 50, 36)
    ball(0, 0, 1.0, 1.15, c, (1.25, .9, .72), rough=.2); ball(0, -.1, 1.32, .95, d, (1.15, .85, .55), rough=.25)
    for sx in (-1, 1):
        cyl((sx * .4, -.45, 1.5), (sx * .45, -.6, 2.15), .09, c); ball(sx * .45, -.62, 2.25, .26, WHITE, rough=.1); ball(sx * .43, -.84, 2.25, .13, INK, (1, .5, 1.2))
        chain([(sx * 1.3, -.1, 1.1), (sx * 1.8, -.4, 1.35), (sx * 1.95, -.6, 1.9)], .2, .16, c); ball(sx * 2.0, -.7, 2.2, .42, c, (.9, .7, 1.1), rough=.2)
        cone((sx * 1.82, -.75, 2.4), (sx * 1.72, -.8, 3.0), .22, c); cone((sx * 2.18, -.75, 2.4), (sx * 2.28, -.8, 3.0), .22, c)
        for j in range(3): chain([(sx * 1.0, .1 - j * .3, .75), (sx * (1.55 + j * .08), -j * .3, .65), (sx * (1.7 + j * .08), -j * .35, .1)], .12, .06, d)
    chain([(-.3, -1.02, .92), (0, -1.05, .82), (.3, -1.02, .92)], .05, .05, INK)


def ghost():
    c = (206, 220, 255)
    ball(0, 0, 1.75, 1.05, c, rough=.3); cyl((0, 0, .75), (0, 0, 1.75), 1.05, c)
    for i in range(8):
        a = i * .7854; ball(.72 * math.cos(a), .72 * math.sin(a), .66, .34, c, rough=.3)
    for sx in (-1, 1):
        ball(sx * .36, -.98, 1.88, .2, INK, (1, .5, 1.6), rough=.1); glow(ball(sx * .36, -1.1, 1.86, .08, (120, 170, 255), (1, .4, 1.5)), (120, 170, 255), 4); ball(sx * 1.12, -.35, 1.35, .27, c, (1.2, .9, .8)); ball(sx * .62, -.84, 1.5, .13, (255, 150, 190), (1.2, .4, .7))
    ball(0, -1.02, 1.3, .17, INK, (1, .5, 1.3))


def crystal():
    c, d = (180, 110, 255), (120, 60, 210)
    ball(0, 0, .85, .95, d, (1.1, .95, .8), rough=.15)
    for x, y, z, a, b, r in ((0, .1, 1.3, 0, 1.0, .42), (-.55, 0, 1.2, -.5, .7, .3), (.55, 0, 1.2, .5, .75, .32), (-.25, .45, 1.2, -.2, .8, .3), (.3, .45, 1.2, .3, .6, .28)):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=r * .75, depth=b, location=(x + a * .3, y, z + b * .3), rotation=(0, a, 0)); glow(None, c, 1.5)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r * .75, depth=r * 1.1, location=(x + a * .3 + math.sin(a) * (b * .5 + r * .5), y, z + b * .3 + math.cos(a) * (b * .5 + r * .5)), rotation=(0, a, 0)); glow(None, (230, 190, 255), 2)
    for sx in (-1, 1):
        ball(sx * .33, -.84, .98, .19, WHITE, (1, .5, 1.2), rough=.1); ball(sx * .31, -.95, .96, .1, INK, (1, .5, 1.2)); ball(sx * .75, -.35, .15, .24, d)
        o = box((sx * .34, -.9, 1.28), (.42, .1, .1), (70, 30, 140)); o.rotation_euler.y = -sx * .45


def cog():
    g, d = (206, 154, 74), (110, 78, 44)
    cyl((0, 0, .5), (0, 0, 1.7), .82, g); ball(0, 0, 1.72, .82, (120, 200, 214), (1, 1, .75), rough=.08); cyl((0, 0, 1.6), (0, 0, 1.78), .88, d); cyl((0, 0, .45), (0, 0, .62), .9, d)
    for i in range(8):
        a = i * .7854; o = box((.98 * math.cos(a), 0, 1.1 + .98 * math.sin(a)), (.3, .3, .26), d); o.location.y = .55; o.rotation_euler.y = -a
    cyl((0, .4, 1.1), (0, .72, 1.1), .95, d)
    glow(ball(0, -.74, 1.18, .3, (255, 90, 60), (1, .45, 1)), (255, 80, 50), 3); ball(-.08, -.88, 1.28, .07, WHITE)
    for sx in (-1, 1):
        chain([(sx * .8, 0, 1.2), (sx * 1.2, -.2, 1.0), (sx * 1.3, -.55, 1.1)], .15, .13, d); cyl((sx * 1.3, -.5, 1.1), (sx * 1.3, -.95, 1.1), .2, (150, 160, 180)); ball(sx * .42, -.1, .16, .3, d, (1, 1.2, .8))
    cyl((0, 0, 2.3), (0, 0, 2.6), .06, d); glow(ball(0, 0, 2.7, .13, (255, 210, 80)), (255, 210, 80), 3)


def snowman():
    w, d = (226, 236, 250), (196, 212, 236)
    ball(0, 0, .85, 1.0, w, (1, .95, .88), rough=.8); ball(0, -.05, 2.15, .74, w, rough=.8); cyl((0, 0, 2.72), (0, 0, 2.8), .72, (60, 90, 170)); cyl((0, 0, 2.78), (0, 0, 3.25), .46, (60, 90, 170)); cyl((0, 0, 2.8), (0, 0, 2.95), .49, (240, 90, 90))
    cone((0, -.7, 2.12), (.1, -1.35, 2.05), .14, (255, 150, 50))
    for sx in (-1, 1):
        ball(sx * .27, -.66, 2.32, .1, INK, rough=.1); o = box((sx * .29, -.66, 2.52), (.28, .08, .07), INK); o.rotation_euler.y = sx * -.45
        chain([(sx * .85, -.1, 1.3), (sx * 1.3, -.25, 1.6), (sx * 1.6, -.4, 2.1)], .07, .05, (120, 80, 50)); cyl((sx * 1.42, -.32, 1.8), (sx * 1.72, -.3, 1.95), .04, (120, 80, 50))
    ball(1.65, -.45, 2.35, .32, (240, 246, 255), rough=.8)
    chain([(-.6, -.35, 1.62), (0, -.66, 1.55), (.6, -.35, 1.62)], .13, .13, (240, 90, 90)); chain([(.42, -.56, 1.55), (.5, -.86, 1.2), (.46, -.92, .85)], .12, .1, (240, 90, 90))
    for z in (.7, 1.1): ball(0, -.95 + abs(z - .85) * .2, z, .08, INK)


def penguin():
    k, y = (44, 54, 92), (255, 180, 60)
    ball(0, 0, 1.15, 1.02, k, (1, .92, 1.12), rough=.35); ball(0, -.3, 1.0, .82, (246, 248, 255), (.92, .85, 1.08), rough=.5); ball(0, -.02, 2.2, .78, k, rough=.35)
    for sx in (-1, 1):
        ball(sx * .27, -.42, 2.2, .4, (246, 248, 255), (.9, .75, 1.05), rough=.5); ball(sx * .27, -.76, 2.3, .11, INK, (1, .6, 1.3), rough=.1); ball(sx * .25, -.84, 2.36, .035, WHITE); o = box((sx * .3, -.76, 2.55), (.3, .08, .08), k); o.rotation_euler.y = sx * -.5
        ball(sx * 1.02, -.05, 1.25, .34, k, (.45, .9, 1.7), rough=.35); ball(sx * .42, -.4, .12, .34, y, (1, 1.4, .45), rough=.3)
    cone((0, -.7, 2.08), (0, -1.15, 2.0), .17, y); chain([(-.62, -.2, 1.72), (0, -.6, 1.66), (.62, -.2, 1.72)], .11, .11, (80, 200, 220))


BOSS, MOB = ("golem", "queen", "lord", "kraken", "clock", "yeti"), ("slime", "bat", "eye", "bull", "bomb", "king", "shroom", "crab", "ghost", "crystal", "cog", "snowman", "penguin")


def render(name, ph=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    globals()[name](*(() if ph is None else (ph,)))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin((150, 135, 220)); bg.inputs["Strength"].default_value = 0.55
    for loc, e, col in (((-5, -7, 8), 1100, (255, 244, 230)), ((7, -3, 3), 480, (130, 170, 255)), ((-2, 6, 6), 900, (255, 130, 210))):
        l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = e, lin(col)[:3], 4
        o = link(bpy.data.objects.new("a", l)); o.location = loc
        o.rotation_euler = (Vector(loc) - Vector((0, 0, 2))).to_track_quat("Z", "Y").to_euler()
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 8.4
    co = link(bpy.data.objects.new("c", cam)); aim = Vector((0, 0, 2.2)); co.location = aim + Vector((0, -12, 3.2)); sc.camera = co
    co.rotation_euler = (co.location - aim).to_track_quat("Z", "Y").to_euler()
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 640
    sc.view_settings.view_transform = "Standard"; sc.render.image_settings.color_mode = "RGBA"
    f = os.path.join(OUT, "zb_%s%s.png" % (name, "" if ph is None else "_%d" % ph))
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    return f


if __name__ == "__main__":
    from PIL import Image
    for n in (sys.argv[1:] or BOSS + MOB):
        fs = [render(n, p) for p in range(3)] if n in BOSS else [render(n)]
        ims = [Image.open(f).convert("RGBA") for f in fs]
        bs = [i.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox() for i in ims]
        b = (min(q[0] for q in bs), min(q[1] for q in bs), max(q[2] for q in bs), max(q[3] for q in bs))
        for f, i in zip(fs, ims):
            i = i.crop(b)
            if n in BOSS:                                             # 440x460 칸의 아래 가운데에 맞춤
                k = min(440 / i.width, 460 / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)
                c = Image.new("RGBA", (440, 460)); c.paste(i, ((440 - i.width) // 2, 460 - i.height)); i = c
            else:
                k = 240 / max(i.size); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)
            i.save(f)
        print("done", n, flush=True)
