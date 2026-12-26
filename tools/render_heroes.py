"""캐릭터 3D 치비 렌더 (Blender). python tools/render_heroes.py [이름 ...]  → game/assets/hero/<id>.png (오른쪽을 봄)"""
import bpy, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_pins as P
from render_pins import ball, tube, slab, mat, link, lin, mesh, star

ROOT = P.ROOT
OUT = os.path.join(ROOT, "game", "assets", "hero")
SKIN, INK, WHITE = (255, 206, 170), (40, 24, 44), (250, 248, 252)
STEEL, DARK, GOLD, WOOD = (170, 180, 200), (52, 50, 66), (255, 196, 50), (140, 90, 55)


def cyl(a, b, r, col, rough=0.35):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat(col, rough, 0.08))
    md = o.modifiers.new("b", "BEVEL"); md.width = r * 0.35; md.segments = 3
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def cone(a, b, r, col):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat(col, 0.35, 0.1))


def box(c, s, col, rough=0.35):
    bpy.ops.mesh.primitive_cube_add(location=c)
    o = bpy.context.object; o.scale = (s[0] / 2, s[1] / 2, s[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat(col, rough, 0.08))
    md = o.modifiers.new("b", "BEVEL"); md.width = min(s) * 0.22; md.segments = 3
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# 좌표: x 오른쪽, z 위, -y 가 카메라. 캐릭터는 +x 를 바라봄
RIG = {}


def body(coat, legs=DARK, skin=SKIN, eyes=INK):
    RIG.update(coat=coat, legs=legs, hands=[])
    ball(0, 0, 0.95, 0.62, coat, (1.05, 0.85, 1.05))
    ball(0.06, -0.02, 2.05, 0.82, skin, rough=0.45)
    for x, y in ((0.1, -0.84), (0.55, -0.74)):
        ball(x, y, 2.0, 0.11, eyes, (1, 0.6, 1.45), rough=0.12)
        ball(x - 0.03, y - 0.08, 2.09, 0.038, WHITE)
    for x in (-0.14, 0.76):
        ball(x, -0.68, 1.8, 0.11, (255, 130, 130), (1.2, 0.4, 0.7))


def hand(x, y, z, col=SKIN):
    ball(x, y, z, 0.2, col)
    RIG["hands"].append((x, y, z))


def helmet(col, z=2.38, r=0.9, brim=True):
    ball(0.0, 0.02, z, r, col, (1.0, 1.0, 0.68))
    if brim:
        cyl((0.04, 0.0, z - 0.12), (0.04, 0.0, z - 0.02), r * 1.06, col)


def ranger():          # 저격수
    body((70, 120, 80))
    ball(-0.05, 0.06, 2.42, 0.86, (46, 92, 60), (1, 1, 0.62)); cone((-0.45, 0, 2.65), (-1.15, 0, 3.15), 0.42, (46, 92, 60))
    cyl((-0.5, -0.7, 0.9), (1.75, -0.7, 1.15), 0.1, DARK); cyl((-0.75, -0.7, 0.82), (0.1, -0.7, 0.95), 0.17, WOOD)
    cyl((0.25, -0.7, 1.33), (0.85, -0.7, 1.39), 0.13, STEEL); ball(0.87, -0.7, 1.39, 0.12, (90, 220, 255))
    hand(0.2, -0.82, 0.92); hand(0.95, -0.8, 1.0)


def tank():            # 탱커
    body((90, 110, 170)); ball(0, 0, 1.05, 0.78, (120, 140, 200), (1.15, 0.9, 0.95))
    helmet((120, 140, 200)); cone((0, 0, 2.9), (0, 0, 3.45), 0.16, (240, 80, 90))
    for s in (-1, 1):
        ball(s * 0.82, 0, 1.42, 0.36, GOLD)
    slab_shield((0.98, -0.75, 0.95))


def slab_shield(c):
    box(c, (0.95, 0.2, 1.35), (80, 100, 180)); box((c[0], c[1] - 0.11, c[2]), (0.72, 0.08, 1.1), (150, 170, 230))
    ball(c[0], c[1] - 0.18, c[2], 0.2, GOLD, (1, 0.6, 1)); hand(c[0] - 0.45, c[1] - 0.12, c[2])


def assassin():        # 암살자
    body((54, 40, 80), eyes=(210, 30, 90))
    ball(-0.08, 0.1, 2.2, 0.93, (62, 46, 96), (1, 0.95, 1.0))
    ball(0.12, -0.12, 2.04, 0.79, SKIN, rough=0.45)
    for x in (0.14, 0.6):
        ball(x, -0.87, 2.05, 0.1, (230, 40, 100), (1, 0.5, 1.2))
    ball(0.2, -0.45, 1.68, 0.56, (90, 30, 70), (1.1, 1, 0.62))
    cone((-0.7, 0.2, 1.6), (-1.6, 0.2, 1.15), 0.3, (190, 40, 90))
    for s, z in ((-1, 0.85), (1, 1.05)):
        hand(s * 0.78, -0.55, z); cone((s * 0.78 + 0.1, -0.7, z), (s * 0.78 + 0.85, -0.7, z + 0.55), 0.13, (215, 225, 245))


def medic():           # 의무병
    body(WHITE)
    helmet(WHITE, 2.45, 0.86, False)
    for s in ((0.44, 0.13), (0.13, 0.44)):
        box((0.2, -0.76, 2.72), (s[0], 0.12, s[1]), (240, 60, 76))
        box((0.0, -0.57, 0.98), (s[0], 0.1, s[1]), (240, 60, 76))
    box((-0.78, -0.3, 0.9), (0.55, 0.45, 0.55), (240, 70, 90))
    cyl((0.55, -0.72, 1.0), (1.4, -0.72, 1.12), 0.14, (120, 230, 190)); cyl((1.4, -0.72, 1.12), (1.75, -0.72, 1.17), 0.04, STEEL)
    hand(0.62, -0.84, 0.98)


def grenadier():       # 폭파병
    body((150, 110, 60))
    helmet((110, 130, 60))
    for x in (0.1, 0.55):
        cyl((x, -0.72, 2.56), (x, -0.9, 2.56), 0.19, DARK); ball(x, -0.91, 2.56, 0.13, (255, 190, 60))
    for i, x in enumerate((-0.35, 0.0, 0.35)):
        ball(x, -0.55, 0.82 + i * 0.13, 0.15, (80, 100, 60))
    ball(1.05, -0.7, 1.25, 0.42, (58, 62, 80), rough=0.2); cyl((1.05, -0.7, 1.6), (1.05, -0.7, 1.78), 0.13, STEEL)
    cyl((1.05, -0.72, 1.76), (1.3, -0.75, 2.0), 0.035, (230, 200, 150)); ball(1.34, -0.75, 2.03, 0.12, (255, 150, 40))
    hand(0.82, -0.9, 0.98)


def guardian():        # 수호자
    body((240, 236, 250), legs=(120, 110, 170))
    helmet((244, 214, 110), 2.42, 0.89)
    for s in (-1, 1):
        for i in range(3):
            ball(-0.1 + s * (0.95 + i * 0.16), 0.2, 2.55 + i * 0.22, 0.3 - i * 0.05, WHITE, (1.3, 0.4, 0.55), -s * 0.4)
    cyl((-0.85, -0.55, 0.3), (-0.85, -0.55, 2.0), 0.08, WOOD); box((-0.85, -0.55, 2.15), (0.6, 0.45, 0.45), GOLD, 0.25); hand(-0.85, -0.66, 1.05)
    ball(0.98, -0.72, 0.98, 0.62, (90, 170, 255), (1, 0.28, 1.1)); ball(0.98, -0.92, 0.98, 0.24, GOLD, (1, 0.5, 1)); hand(0.5, -0.86, 0.9)


def artillery():       # 포병
    body((96, 110, 96))
    helmet((80, 96, 84))
    for x in (-0.55, 0.75):
        ball(x, -0.2, 2.05, 0.26, (220, 90, 60), (0.7, 1, 1.1))
    cyl((-0.85, -0.72, 1.05), (1.35, -0.72, 1.55), 0.34, (70, 80, 100)); cyl((1.3, -0.72, 1.54), (1.65, -0.72, 1.62), 0.42, DARK)
    cyl((-0.2, -0.72, 1.2), (0.0, -0.72, 1.245), 0.38, GOLD)
    hand(-0.2, -1.05, 0.9); hand(0.6, -1.05, 1.1)


def vanguard():        # 돌격병
    body((200, 80, 60))
    helmet((180, 60, 50), 2.45, 0.86, False)
    for i in range(5):
        cone((0.35 - i * 0.25, 0, 2.9 - i * i * 0.02), (0.2 - i * 0.33, 0, 3.4 - i * 0.07), 0.19, (255, 190, 50))
    cyl((0.2, -0.75, 0.55), (1.0, -0.75, 1.5), 0.08, WOOD)
    slab([(0.0, 0.0), (0.55, 0.35), (0.62, -0.35), (0.15, -0.55)], 0, 0.1, STEEL, 0.04).rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.collection.objects[-1].location = (0.95, -0.7, 1.55)
    hand(0.42, -0.86, 0.85); hand(-0.75, -0.4, 0.85)


def trapper():         # 함정병
    body((100, 130, 70), legs=(90, 70, 50))
    cyl((0.02, 0, 2.55), (0.02, 0, 2.68), 1.18, (170, 130, 70)); ball(0, 0, 2.7, 0.68, (170, 130, 70), (1, 1, 0.72))
    cyl((0.02, 0, 2.7), (0.02, 0, 2.86), 0.69, (110, 70, 40))
    cyl((0.75, -0.75, 0.85), (1.45, -0.75, 0.85), 0.07, STEEL)
    for i in range(7):
        a = math.pi * i / 6
        cone((1.1 + math.cos(a) * 0.55, -0.75, 0.85 + math.sin(a) * 0.42), (1.1 + math.cos(a) * 0.45, -0.75, 0.85 + math.sin(a) * 0.82), 0.1, STEEL)
    for a_, b_ in (((0.58, 0.85), (0.8, 1.28)), ((0.8, 1.28), (1.1, 1.42)), ((1.1, 1.42), (1.4, 1.28)), ((1.4, 1.28), (1.62, 0.85))):
        cyl((a_[0], -0.75, a_[1]), (b_[0], -0.75, b_[1]), 0.06, STEEL)
    hand(0.75, -0.9, 0.9)


def storm():           # 폭풍병
    body((70, 90, 200), eyes=(30, 110, 255))
    for i, (x, z, h) in enumerate(((-0.55, 2.55, 0.75), (-0.15, 2.72, 0.95), (0.3, 2.74, 0.8), (0.68, 2.55, 0.55), (-0.82, 2.2, 0.6))):
        cone((x, 0.05, z), (x - 0.35, 0.05, z + h), 0.3, (240, 244, 255))
    ball(-0.03, 0.08, 2.35, 0.83, (240, 244, 255), (1, 0.95, 0.75))
    for x, y in ((0.1, -0.86), (0.55, -0.77)):
        ball(x, y, 1.99, 0.11, (40, 130, 255), (1, 0.5, 1.4))
    bolt = [(0.2, 0.95), (-0.28, 0.05), (0.02, 0.05), (-0.2, -0.9), (0.42, 0.15), (0.1, 0.15), (0.45, 0.95)]
    o = slab(bolt, 0, 0.16, (255, 222, 60), 0.05); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (1.28, -0.72, 1.25)
    hand(0.9, -0.8, 1.0); hand(-0.75, -0.4, 0.95)


def scout():           # 정찰병
    body((210, 170, 80))
    ball(0, 0.03, 2.4, 0.86, (230, 120, 50), (1, 1, 0.62)); box((0.75, -0.2, 2.42), (0.6, 0.9, 0.12), (230, 120, 50))
    for x in (0.95, 1.42):
        cyl((x, -0.8, 1.2), (x + 0.3, -0.8, 1.24), 0.24, DARK); ball(x + 0.34, -0.8, 1.245, 0.18, (90, 220, 255))
    hand(0.85, -0.95, 1.0); hand(-0.75, -0.4, 0.95)
    cyl((-0.5, 0, 2.9), (-0.75, 0, 3.35), 0.045, STEEL); ball(-0.75, 0, 3.4, 0.13, (255, 70, 80))


def bruiser():         # 난전병
    body((150, 50, 50))
    ball(-0.03, 0.05, 2.45, 0.83, (80, 45, 30), (1, 1, 0.6))
    box((0.08, -0.55, 2.42), (1.3, 0.6, 0.18), (235, 60, 60)); cone((-0.6, 0.1, 2.4), (-1.35, 0.1, 2.0), 0.2, (235, 60, 60))
    for x, z, r in ((1.05, 1.0, 0.46), (-0.85, 1.05, 0.4)):
        RIG["hands"].append((x, -0.7, z)); ball(x, -0.7, z, r, (240, 70, 60)); cyl((x - r * 0.9, -0.7, z), (x - r * 0.5, -0.7, z), r * 0.62, WHITE)


def toxic():           # 독병
    body((90, 70, 130))
    ball(-0.05, 0.06, 2.4, 0.88, (70, 110, 60), (1, 1, 0.66))
    ball(0.42, -0.72, 1.72, 0.38, (60, 66, 76), (1.1, 0.8, 0.9))
    for x in (0.2, 0.68):
        cyl((x, -1.0, 1.66), (x, -1.12, 1.66), 0.13, (130, 230, 80))
    ball(1.12, -0.75, 1.05, 0.38, (120, 240, 90), rough=0.08); cyl((1.12, -0.75, 1.38), (1.12, -0.75, 1.66), 0.13, (200, 240, 220)); ball(1.12, -0.75, 1.72, 0.14, WOOD)
    for x, z, r in ((1.45, 1.9, 0.11), (1.2, 2.15, 0.07)):
        ball(x, -0.75, z, r, (150, 255, 100))
    hand(0.85, -0.95, 0.9)


def frost():           # 빙결병
    body((110, 190, 240), legs=(60, 80, 130))
    ball(-0.08, 0.1, 2.25, 0.93, (225, 245, 255), (1, 0.95, 1.0))
    ball(0.12, -0.14, 2.03, 0.79, SKIN, rough=0.45)
    for x, y in ((0.16, -0.9), (0.6, -0.82)):
        ball(x, y, 2.02, 0.11, (40, 100, 190), (1, 0.6, 1.4))
    for a, b in (((-0.2, 0, 3.05), (-0.45, 0, 3.6)), ((0.2, 0, 3.0), (0.3, 0, 3.45))):
        cone(a, b, 0.2, (150, 225, 255))
    cyl((1.0, -0.75, 0.25), (1.0, -0.75, 2.1), 0.07, (200, 210, 230))
    cone((1.0, -0.75, 2.15), (1.0, -0.75, 2.8), 0.27, (130, 220, 255)); cone((1.0, -0.75, 2.15), (1.0, -0.75, 1.85), 0.27, (130, 220, 255))
    hand(1.0, -0.86, 1.1); hand(-0.75, -0.4, 0.95)


def warden():          # 철갑병
    body((120, 126, 140)); ball(0, 0, 1.02, 0.8, (135, 142, 158), (1.15, 0.9, 0.95), rough=0.2)
    ball(0.04, -0.02, 2.12, 0.93, (150, 158, 176), rough=0.18)
    box((0.42, -0.88, 2.06), (0.95, 0.14, 0.2), DARK)
    for x in (0.22, 0.66):
        ball(x, -0.97, 2.06, 0.075, (255, 190, 60))
    box((0.03, -0.05, 3.05), (0.14, 0.9, 0.4), (210, 60, 60))
    for s in (-1, 1):
        ball(s * 0.85, 0, 1.45, 0.4, (90, 96, 112), rough=0.2)
        cone((s * 0.95, 0, 1.65), (s * 1.3, 0, 2.05), 0.14, (220, 225, 235))
    RIG["hands"] += [(1.05, -0.78, 0.9), (-0.95, -0.4, 0.9)]
    ball(1.05, -0.78, 0.9, 0.42, (100, 108, 126), rough=0.2); ball(-0.95, -0.4, 0.9, 0.34, (100, 108, 126), rough=0.2)


def ember():           # 불꽃병
    body((90, 40, 40), eyes=(150, 40, 20))
    for x, z, h, c in ((-0.6, 2.5, 0.8, (255, 90, 40)), (-0.2, 2.7, 1.05, (255, 150, 40)), (0.25, 2.72, 0.85, (255, 90, 40)), (0.65, 2.5, 0.55, (255, 190, 60))):
        cone((x, 0.05, z), (x - 0.3, 0.05, z + h), 0.33, c)
    ball(-0.03, 0.08, 2.36, 0.83, (255, 110, 40), (1, 0.95, 0.73))
    cyl((0.0, -0.75, 1.0), (1.3, -0.75, 1.12), 0.2, DARK); cyl((1.25, -0.75, 1.115), (1.5, -0.75, 1.14), 0.28, STEEL)
    for dx, r, c in ((0.28, 0.24, (255, 100, 30)), (0.45, 0.14, (255, 200, 60))):
        ball(1.5 + dx, -0.75, 1.16 + dx * 0.15, r, c)
    cyl((-0.85, -0.1, 0.65), (-0.85, -0.1, 1.55), 0.3, (220, 60, 50))
    hand(0.2, -1.0, 0.9); hand(0.95, -0.95, 0.98)


def zeropang():        # 제로팽
    body((30, 40, 60), eyes=(0, 190, 200))
    ball(-0.03, 0.06, 2.42, 0.86, (35, 45, 66), (1, 0.98, 0.7))
    for s in (-1, 1):
        cone((s * 0.45, 0, 2.75), (s * 0.85, 0, 3.55), 0.3, (35, 45, 66)); cone((s * 0.48, -0.12, 2.82), (s * 0.78, -0.12, 3.35), 0.15, (60, 240, 230))
    for x, z in ((1.0, 1.0), (-0.85, 1.1)):
        RIG["hands"].append((x, -0.7, z)); ball(x, -0.7, z, 0.27, (40, 50, 70))
        for i in range(3):
            cone((x + 0.1, -0.75, z + 0.18 - i * 0.18), (x + 0.75, -0.75, z + 0.32 - i * 0.24), 0.08, (90, 250, 240))


def voltrix():         # 볼트릭스
    body((250, 205, 50), legs=(40, 50, 90))
    helmet((50, 60, 110), 2.42, 0.89, False)
    box((0.34, -0.8, 2.02), (1.15, 0.2, 0.36), (60, 230, 255), 0.08)
    for s in (-1, 1):
        cyl((s * 0.55, 0, 2.8), (s * 0.85, 0, 3.35), 0.06, STEEL); ball(s * 0.87, 0, 3.4, 0.15, (90, 240, 255))
    for x in (1.05, -0.85):
        RIG["hands"].append((x, -0.7, 1.05)); ball(x, -0.7, 1.05, 0.33, (60, 66, 110)); ball(x + 0.18, -0.95, 1.05, 0.15, (90, 240, 255))
    for i in range(3):
        cyl((-0.28, -0.6, 0.82 + i * 0.17), (0.36, -0.6, 0.82 + i * 0.17), 0.045, (60, 230, 255))


def mocobomb():        # 모코밤
    body((240, 130, 170))
    for x, z, r in ((-0.55, 2.55, 0.42), (-0.05, 2.8, 0.5), (0.48, 2.62, 0.42), (-0.82, 2.12, 0.36), (-0.15, 3.25, 0.26)):
        ball(x, 0.08, z, r, (255, 190, 215), rough=0.7)
    ball(1.08, -0.72, 1.2, 0.52, (255, 240, 225), rough=0.6); ball(0.9, -1.2, 1.28, 0.07, INK); ball(1.24, -1.18, 1.28, 0.07, INK)
    cyl((1.08, -0.72, 1.65), (1.08, -0.72, 1.86), 0.14, DARK); ball(1.14, -0.75, 1.95, 0.14, (255, 190, 40))
    hand(0.72, -1.0, 0.85)


def crashno():         # 크래시노
    body((110, 80, 160), legs=(60, 45, 70)); ball(0, 0, 1.08, 0.76, (130, 96, 186), (1.18, 0.9, 0.95))
    ball(-0.04, 0.05, 2.4, 0.86, (60, 46, 80), (1, 1, 0.66))
    for s in (-1, 1):
        cone((s * 0.55, 0, 2.65), (s * 1.35, 0, 3.05), 0.26, (240, 225, 190))
    cyl((0.55, -0.8, 0.5), (1.2, -0.8, 1.7), 0.1, WOOD)
    o = box((1.3, -0.8, 1.9), (1.0, 0.6, 0.62), (130, 120, 130), 0.5); o.rotation_euler = (0, -0.5, 0)
    for dx in (-0.55, 0.55):
        cone((1.3 + dx * 0.8, -0.8, 1.9 + dx * 0.45), (1.3 + dx * 1.35, -0.8, 1.9 + dx * 0.75), 0.2, GOLD)
    hand(0.7, -0.94, 0.8); hand(-0.9, -0.4, 0.95)


HEROES = ["ranger", "tank", "assassin", "medic", "grenadier", "guardian", "artillery", "vanguard", "trapper", "storm",
          "scout", "bruiser", "toxic", "frost", "warden", "ember", "zeropang", "voltrix", "mocobomb", "crashno"]


POSES = ["", "_i1", "_i2", "_i3", "_w0", "_w1", "_w2", "_w3", "_w4", "_w5", "_a0", "_a1", "_a2"]

# 동작 값 = (x이동, z이동, 기울기). T 몸통, H 머리, R 앞손(무기), L 뒷손
Z = (0.0, 0.0, 0.0)


def K(T=Z, H=Z, R=Z, L=Z):
    return dict(T=T, H=H, R=R, L=L)


# 캐릭터마다 다른 공격 (준비 → 타격 → 마무리)
ATTACK = {
    "ranger":    [K(T=(.04, -.08, .10), H=(.08, -.04, .12), R=(.1, .1, 0)), K(T=(-.14, -.05, -.14), H=(-.06, 0, -.08), R=(-.3, .12, -.22)), K(T=(-.05, -.03, -.05), R=(-.12, .06, -.08))],
    "tank":      [K(T=(-.16, -.05, -.14), R=(-.45, .1, -.2), L=(.1, .1, .2)), K(T=(.3, -.1, .24), H=(.05, 0, .1), R=(.55, .15, .1), L=(-.3, 0, -.3)), K(T=(.12, -.04, .1), R=(.2, .05, .05))],
    "assassin":  [K(T=(-.1, -.1, .15), R=(-.55, .55, -.9), L=(-.2, .5, -.7)), K(T=(.3, -.2, .3), R=(.45, -.15, 1.15), L=(.55, .1, .9)), K(T=(.14, -.1, .12), R=(.2, -.2, 1.5), L=(.4, -.1, .5))],
    "medic":     [K(T=(-.08, 0, -.08), R=(-.45, .15, .05)), K(T=(.18, -.06, .16), H=(.03, 0, .08), R=(.5, .12, 0), L=(-.2, .2, 0)), K(T=(.05, 0, .04), R=(.15, .25, -.35))],
    "grenadier": [K(T=(-.18, 0, -.24), H=(-.05, 0, -.12), R=(-1.3, 1.25, -1.2), L=(.5, .5, 0)), K(T=(.22, -.04, .24), R=(.3, .8, .8), L=(-.35, -.1, 0)), K(T=(.16, -.1, .2), R=(.35, -.25, 1.3))],
    "guardian":  [K(T=(-.12, .08, -.16), L=(-.15, .95, -.7), R=(-.1, .1, 0)), K(T=(.24, -.18, .24), L=(1.0, -.15, 1.7), R=(-.35, .05, 0)), K(T=(.14, -.14, .14), L=(.75, -.4, 2.0))],
    "artillery": [K(T=(.08, -.12, .08), R=(.05, -.05, .05)), K(T=(-.34, -.16, -.26), H=(-.1, -.02, -.14), R=(-.5, .2, -.3)), K(T=(-.14, -.08, -.1), R=(-.2, .05, -.1))],
    "vanguard":  [K(T=(-.16, .06, -.2), R=(-.7, 1.0, -1.1), L=(.3, .2, 0)), K(T=(.3, -.2, .3), R=(.35, .1, .95), L=(-.4, .1, 0)), K(T=(.18, -.14, .2), R=(.3, -.02, 1.15))],
    "trapper":   [K(T=(-.12, -.04, -.12), R=(-.75, .4, -.6), L=(.25, .2, 0)), K(T=(.2, -.06, .18), R=(.55, .35, .35), L=(-.3, 0, 0)), K(T=(.08, -.02, .08), R=(.25, -.05, .6))],
    "storm":     [K(T=(-.06, -.14, -.06), R=(-.35, .2, -.5), L=(.3, .1, 0)), K(T=(.02, .2, -.14), H=(0, .03, -.18), R=(-.05, 1.35, -.15), L=(-.25, .9, 0)), K(T=(.16, -.08, .16), R=(.45, .35, .9))],
    "scout":     [K(T=(.06, -.06, .1), R=(-.15, .45, -.1), L=(.35, .35, 0)), K(T=(-.1, 0, -.1), R=(.2, .5, -.25), L=(.3, .3, 0)), K(T=(0, 0, -.03), R=(.05, .3, -.1))],
    "bruiser":   [K(T=(-.14, -.08, -.16), R=(-.6, .2, 0), L=(.2, .1, 0)), K(T=(.3, -.08, .26), R=(.65, .35, 0), L=(-.35, .1, 0)), K(T=(.14, -.06, .12), R=(-.35, .05, 0), L=(1.05, .3, 0))],
    "toxic":     [K(T=(-.16, -.02, -.2), R=(-1.5, .9, -.9), L=(.4, .3, 0)), K(T=(.2, -.04, .2), R=(.25, .9, .6)), K(T=(.14, -.08, .16), R=(.3, -.1, 1.1))],
    "frost":     [K(T=(-.1, .04, -.12), R=(-.45, .35, -.4), L=(.2, .3, 0)), K(T=(.22, -.08, .2), H=(.02, 0, .08), R=(.4, .1, .8), L=(.55, .2, 0)), K(T=(.08, -.02, .08), R=(.2, .05, .4))],
    "warden":    [K(T=(-.08, .16, -.18), R=(-.35, 1.25, 0), L=(.2, 1.3, 0)), K(T=(.22, -.3, .28), H=(.05, -.05, .14), R=(.3, -.35, 0), L=(1.0, -.3, 0)), K(T=(.14, -.22, .18), R=(.2, -.3, 0), L=(.7, -.25, 0))],
    "ember":     [K(T=(-.06, -.08, -.08), R=(-.25, 0, -.1)), K(T=(.14, -.1, .14), R=(.3, .1, -.12), L=(0, 0, 0)), K(T=(.1, -.1, .1), R=(.22, -.02, .18))],
    "zeropang":  [K(T=(-.2, -.2, .2), H=(.05, 0, .1), R=(-.7, .1, -.5), L=(-.2, .5, -.5)), K(T=(.4, -.18, .34), R=(.55, .55, -.55), L=(.75, .05, .6)), K(T=(.2, -.1, .18), R=(.3, -.2, .8), L=(.9, .3, -.4))],
    "voltrix":   [K(T=(-.12, -.1, -.1), R=(-.55, .15, 0), L=(.15, .15, 0)), K(T=(.18, -.04, .16), R=(.55, .3, 0), L=(1.05, .3, 0)), K(T=(.06, -.02, .06), R=(.2, .15, 0), L=(.8, .15, 0))],
    "mocobomb":  [K(T=(0, -.22, -.08), H=(0, -.06, -.1), R=(-.45, -.2, -.2)), K(T=(.06, .24, .1), H=(0, .05, -.12), R=(.45, 1.15, .7), L=(-.2, .8, 0)), K(T=(.04, -.08, .1), R=(.2, .1, .5))],
    "crashno":   [K(T=(-.22, .12, -.28), H=(-.05, 0, -.14), R=(-1.0, .95, -1.3), L=(.5, .9, 0)), K(T=(.34, -.32, .36), H=(.08, -.06, .18), R=(.25, .15, .95), L=(.3, -.2, 0)), K(T=(.26, -.22, .28), R=(.2, .02, 1.1))],
}
# 캐릭터마다 다른 대기 동작 (가운데 장면의 버릇)
IDLE = {
    "ranger": K(H=(.06, -.03, .14), R=(0, .22, -.12)), "tank": K(R=(-.08, .28, 0), H=(0, 0, -.08)),
    "assassin": K(T=(0, -.1, .06), R=(-.1, .1, -1.4), L=(0, .1, 1.2)), "medic": K(H=(0, 0, -.1), R=(-.15, .5, -.9)),
    "grenadier": K(H=(.03, .02, .12), R=(0, .6, .5)), "guardian": K(H=(0, .03, -.12), L=(0, .3, -.2), R=(0, .2, 0)),
    "artillery": K(T=(0, -.04, -.04), R=(0, .25, -.3)), "vanguard": K(R=(-.3, .5, -.8), H=(.02, 0, .08)),
    "trapper": K(H=(.05, -.05, .2), R=(.05, .3, -.2)), "storm": K(R=(0, .4, .5), H=(0, .03, -.1)),
    "scout": K(H=(.04, 0, .1), R=(-.25, .75, 0), L=(.45, .6, 0)), "bruiser": K(R=(-.3, .45, 0), L=(.55, .45, 0), H=(0, 0, .1)),
    "toxic": K(H=(.04, -.02, .15), R=(-.1, .45, -.4)), "frost": K(R=(0, .3, .15), H=(0, .02, -.1)),
    "warden": K(R=(-.25, .35, 0), L=(.55, .35, 0)), "ember": K(R=(0, .2, -.35), H=(0, 0, -.1)),
    "zeropang": K(R=(-.2, .55, -1.0), H=(.04, 0, .12)), "voltrix": K(R=(-.25, .4, 0), L=(.55, .4, 0), H=(0, 0, -.1)),
    "mocobomb": K(H=(.03, -.04, .18), R=(-.2, .35, -.3)), "crashno": K(R=(-.5, .5, -.9), H=(0, 0, -.08)),
}


def keyframe(name, pose):
    """동작 이름 → (몸 부위별 값, 발 위치 둘)"""
    feet = {-1: (-.3, 0.0), 1: (.3, 0.0)}
    k = K()
    if pose.startswith("_i"):
        i = int(pose[2])
        br = (0, .06, .1, .05)[i] if i else 0
        br = (0.0, .045, .07, .045)[i]
        flo = IDLE[name]
        w = (0.0, .5, 1.0, .5)[i]
        k = {p: tuple(v * w for v in flo[p]) for p in flo}
        k["T"] = (k["T"][0], k["T"][1] + br, k["T"][2])
    elif pose.startswith("_w"):
        ph = int(pose[2]) * math.pi / 3
        for leg in (-1, 1):
            p = ph + (0 if leg > 0 else math.pi)
            feet[leg] = (leg * .12 + math.cos(p) * .46, max(0.0, -math.sin(p)) * .36)
        bob = abs(math.sin(ph)) * .11
        swing = math.cos(ph)
        heavy = name in ("tank", "warden", "crashno", "artillery")
        k = K(T=(0, bob - (.1 if heavy else .02), .06 if heavy else .13), H=(0, abs(math.cos(ph)) * .03, -.04 + .05 * math.sin(ph * 2)),
              R=(-swing * .2, abs(swing) * .06, swing * .1), L=(swing * .34, abs(swing) * .08, -swing * .2))
    elif pose.startswith("_a"):
        k = ATTACK[name][int(pose[2])]
        lunge = (-.12, .42, .24)[int(pose[2])]
        feet = {-1: (-.3 - lunge * .5, 0.0), 1: (.3 + lunge, 0.0)}
    return k, feet


def limb(a, b, l1, l2, bend, r, col, col2=None):
    """두 마디 관절(어깨-팔꿈치-손 / 골반-무릎-발). bend 쪽으로 꺾임"""
    a, b = Vector(a), Vector(b)
    d = b - a
    n = max(0.05, d.length)
    u = d / n
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    side = Vector(bend) - u * Vector(bend).dot(u)
    side = side.normalized() if side.length > 1e-4 else Vector((0, -1, 0))
    mid = a + u * x + side * h if n < l1 + l2 else a + d * (l1 / (l1 + l2))
    cyl(a, mid, r, col); cyl(mid, b, r * 0.86, col2 or col)
    ball(mid.x, mid.y, mid.z, r * 1.08, col)


DUAL = ("assassin", "bruiser", "warden", "zeropang", "voltrix")


def pose_apply(name, pose):
    from mathutils import Matrix
    k, feet = keyframe(name, pose)
    bpy.context.view_layer.update()
    objs = [o for o in bpy.context.scene.collection.all_objects if o.type == "MESH"]
    hands = list(RIG["hands"])

    def group(o):
        ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
        c = sum(ws, Vector()) / 8
        face = -0.2 <= c.x <= 0.85 and c.z > 1.55
        if name in DUAL and c.y <= -0.68 and not face:        # 양손 무기: 가까운 손을 따라감
            def dist(h):
                q = Vector(h)
                return (Vector([min(max(q[i], min(w[i] for w in ws)), max(w[i] for w in ws)) for i in range(3)]) - q).length
            return "R" if dist(fh) <= dist(bh) else "L"
        if c.y <= -0.4 and c.x < -0.6 and c.z < 2.3:
            return "L"
        if c.y <= -0.68 and not face and (c.z < 1.65 or c.x > 0.95):
            return "R"
        return "H" if c.z > 1.55 else "T"

    def tf(v, piv):
        p = Matrix.Translation(piv)
        return Matrix.Translation((v[0], 0, v[1])) @ p @ Matrix.Rotation(v[2], 4, "Y") @ p.inverted()

    front = sorted(hands, key=lambda h: h[0])
    fh = front[-1] if front else (.7, -.8, 1.0)
    bh = front[0] if len(front) > 1 else (-.72, -.3, .85)
    grp = [(o, group(o)) for o in objs]
    T = tf(k["T"], (0, 0, .7))
    M = {"T": T, "H": T @ tf(k["H"], (0, 0, 1.6)), "R": T @ tf(k["R"], fh), "L": T @ tf(k["L"], bh)}
    for o, g in grp:
        o.matrix_world = M[g] @ o.matrix_world
    coat, legs = RIG["coat"], RIG["legs"]
    for leg in (-1, 1):                                   # 무릎이 꺾이는 다리 + 발
        fx, fz = feet[leg]
        y = -0.02 if leg > 0 else 0.12
        hip = T @ Vector((leg * .28, y, .72))
        ankle = Vector((fx, y, fz + .08))
        limb(hip, ankle, .38, .4, (1, 0, 0), .19, legs)
        ball(ankle.x + .1, y - .05, ankle.z - .05, .25, DARK, (1.25, 1, .7))
    sleeve = tuple(int(c * .82) for c in coat)

    def moved(h):
        if name in DUAL:
            g = "R" if h == fh else "L"
        else:
            g = "L" if (h[0] < -0.6 and h[1] <= -0.4) else ("R" if h[1] <= -0.68 else "L")
        return M[g] @ Vector(h)

    for sh, h in (((.42, -.5, 1.28), fh), ((-.52, -.25, 1.28), bh)):      # 팔꿈치가 꺾이는 팔
        s_ = T @ Vector(sh)
        e = moved(h) if h in hands else M["L"] @ Vector(h)
        length = (e - s_).length
        l = max(.42, length * .56)
        limb(s_, e, l, l, (-.6, -.5, -.6), .13, sleeve, sleeve)
        ball(s_.x, s_.y, s_.z, .17, sleeve)
        if h not in hands:
            ball(e.x, e.y, e.z, .2, SKIN)


def render(name, pose=""):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    globals()[name]()
    pose_apply(name, pose)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin((150, 135, 220)); bg.inputs["Strength"].default_value = 0.5
    for loc, e, col in (((-4, -5, 6), 480, (255, 244, 230)), ((5, -1, 3), 200, (130, 170, 255)), ((-2, 4, 4), 420, (255, 130, 210))):
        l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = e, lin(col)[:3], 3
        o = link(bpy.data.objects.new("a", l)); o.location = loc
        o.rotation_euler = (Vector(loc) - Vector((0, 0, 1.5))).to_track_quat("Z", "Y").to_euler()
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 5.8
    co = link(bpy.data.objects.new("c", cam)); aim = Vector((0.15, 0, 1.95)); co.location = aim + Vector((0, -10, 3.2)); sc.camera = co
    co.rotation_euler = (co.location - aim).to_track_quat("Z", "Y").to_euler()
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", 12)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 384
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(OUT, name + pose + ".png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    from PIL import Image
    for n in (sys.argv[1:] or HEROES):
        for p in POSES:
            render(n, p)
        fs = [os.path.join(OUT, n + p + ".png") for p in POSES]        # 동작끼리 같은 틀로 잘라야 흔들리지 않음
        ims = [Image.open(f).convert("RGBA") for f in fs]
        bs = [i.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox() for i in ims]
        x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
        x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
        i0 = bs[0]
        cx = (i0[0] + i0[2]) // 2                                       # 서 있는 몸 가운데가 그림 가운데에 오게
        half = max(cx - x0, x1 - cx)
        for f, i in zip(fs, ims):
            i.crop((cx - half, y0, cx + half, y1)).save(f)
        print("done", n, (i0[3] - i0[1]) / (y1 - y0), flush=True)
