"""모든 브롤러의 평타를 빈 경기장에서 실제로 쏴서 탄 하나하나의 길(분열 포함)을 잼 → game/attack_path.py
python tools/measure_attacks.py   (brawl.py 를 만든 뒤 실행)"""
import os, sys, random, math
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(ROOT, "game")); sys.path.insert(0, ".")
import pygame
pygame.init(); screen = pygame.display.set_mode((1980, 1080)); font = pygame.font.Font(None, 20)
import brawl as B
V = B.vec2
O = V(700, 540)
WALL = False


def run(arch, deg=0.0, dummy=None, ticks=110):
    """(탄 길 목록, 첫 발사에 탄이 있었는지). 길 = (태어난 틱, [(x,y)...] 조준 방향 기준, 굵기)"""
    random.seed(5)
    w = B.World(screen, font, mode="knockout", two_players=True)
    gx = w.grid.world_to_grid(V(O) + V(160, 0))[0]
    w.grid.blocked = (lambda x, y: x == gx) if WALL else (lambda *a: False)
    w.grid.los = lambda *a: True
    me = w.create_player(arch, 0, V(O), arch, is_human=True)
    far = V(dummy).rotate(deg) if dummy else V(-900, -430)
    foe = w.create_player("tank", 1, V(O) + far, "tank", is_human=True)
    me.control = foe.control = None
    foe.hp = foe.max_hp = 10 ** 7
    foe.frozen_until = 1e9
    w.players = [me, foe]; w.humans = [me, foe]; w.gas_radius = 1e6
    w.bullets[:] = []
    me.next_fire = 0
    me.fire(w.time, V(100, 0).rotate(deg))
    paths = {}
    for i in range(ticks):
        for b in w.bullets:
            if b.owner is not me:
                continue
            p = paths.get(id(b))
            if p is None:
                p = paths[id(b)] = [i, [], float(b.radius), b]
            q = (V(b.pos) - O).rotate(-deg)
            p[1].append((q.x, q.y))
        w.update(1 / 60)
    return [(p[0], p[1], p[2]) for p in paths.values() if p[1]]


def simplify(pts, tol=5.0):
    """꺾이는 점만 남김"""
    if len(pts) <= 2:
        return pts
    a, b = V(pts[0]), V(pts[-1])
    ab = b - a
    best, bi = 0.0, 0
    for i in range(1, len(pts) - 1):
        ap = V(pts[i]) - a
        d = ap.length() if ab.length_squared() < 1 else abs(ap.cross(ab)) / ab.length()
        if d > best:
            best, bi = d, i
    if best <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:bi + 1], tol)[:-1] + simplify(pts[bi:], tol)


def pack(paths):
    out, seen = [], []
    for born, pts, r in sorted(paths, key=lambda p: p[0]):
        s = simplify(pts)
        s = [(int(round(x)), int(round(y))) for x, y in s]
        if len(s) < 2 or (V(s[-1]) - V(s[0])).length() < 6 and len(s) == 2:
            continue
        a, b = V(s[0]), V(s[-1])
        if any((a - c).length() < 14 and (b - d).length() < 18 and len(s) == n for c, d, n in seen):
            continue                                        # 같은 길로 연달아 쏘는 탄은 한 줄로
        seen.append((a, b, len(s)))
        out.append((tuple(s), max(3, int(r)), 1 if born > 3 and V(s[0]).length() > 60 else 0))
    return out[:60]


def over_wall(arch):
    """앞에 긴 벽을 세워도 탄이 넘어가는지"""
    global WALL
    WALL = True
    try:
        return any(x > 260 for _, pts, _ in run(arch) for x, _ in pts)
    finally:
        WALL = False


def measure(arch):
    base = pack(run(arch))
    ends = [V(p[0][-1]).x for p in base]
    reach = max(ends) if ends else 0
    # 맞았을 때 갈라지는 탄: 앞에 적을 세워 두고 새로 생긴 탄만
    onhit = []
    if base:
        d = max(90.0, min(350.0, reach * 0.55))
        for born, s, r, kid in [(0,) + p for p in pack(run(arch, dummy=(d, 0)))]:
            if kid and all((V(s[0]) - V(q[0][0])).length() > 25 or abs((V(s[-1]) - V(s[0])).angle_to(V(q[0][-1]) - V(q[0][0]))) % 360 > 8 for q in base):
                onhit.append((s, r))
    return base, onhit[:24], int(d) if base else 0, 1 if base and over_wall(arch) else 0


def aim_error(arch):
    """다른 방향으로 쐈을 때 0도에서 잰 것과 얼마나 다른지 (첫 탄들의 방향, 도)"""
    bad = 0.0
    for deg in (90.0, 215.0):
        ps = run(arch, deg, dummy=(-300, 260), ticks=20)
        for born, pts, r in ps:
            if born > 1 or len(pts) < 4:
                continue
            v = V(pts[3]) - V(pts[0])
            if v.length() > 3:
                bad = max(bad, abs((V(1, 0).angle_to(v) + 180) % 360 - 180))
    return bad


if __name__ == "__main__":
    out = {}
    for n, a in enumerate(B.ARCHETYPE_ROLE):
        try:
            out[a] = measure(a)
            e = aim_error(a)
            rng = B.vec2(0, 0)
            print(n, a, "탄", len(out[a][0]), "맞으면", len(out[a][1]), "방향오차", int(e), file=sys.stderr, flush=True)
        except Exception as ex:
            print("skip", a, type(ex).__name__, ex, file=sys.stderr)
            out[a] = ([], [], 0, 0)
    with open("attack_path.py", "w", encoding="utf-8") as f:
        f.write("# tools/measure_attacks.py 가 잰 평타 탄 길 (조준 방향이 +x): (점들, 굵기, 분열 여부)들, 맞았을 때 갈라지는 탄, 그때 적 거리, 벽 넘기\n_ATK_PATH = {\n")
        for a, v in out.items():
            f.write("    %r: %r,\n" % (a, v))
        f.write("}\n")
