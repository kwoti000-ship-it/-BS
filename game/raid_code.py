# ======================= V114: 레이드 (나 + AI 팀원 둘 vs 거대 보스 · 예고를 보고 피하는 기믹) =======================
# 보스가 주는 피해는 맞은 사람 최대 체력의 비율이라 어떤 캐릭터로도 공평함. 온라인/랭킹전과 상관없음 (_rd 가 있는 월드에서만 동작)
_RD_BOSS = {
    "golem": ("용암 거인", "땅을 내리치고 돌진해요. 바닥의 빨간 표시에서 벗어나세요", (240, 110, 50)),
    "queen": ("탄막 여왕", "탄을 쏟아내고 광선을 그어요. 탄 사이로 움직이세요", (200, 90, 240)),
    "lord": ("그림자 군주", "순간이동하며 베어요. 안전한 원이 보이면 그 안으로", (90, 110, 230)),
}
_RD_LV = {"easy": ("쉬움", 0.55, 0.85, 20, 8), "norm": ("보통", 1.0, 1.15, 45, 6), "hard": ("어려움", 1.7, 1.5, 90, 4)}      # 이름, 체력, 피해, 별가루, 팀 목숨
_RD_ART = {}


def _rd_art(kind, ph=0):
    """보스 그림 (4배로 그려서 줄임 · 한 번만)"""
    k = (kind, ph)
    if k in _RD_ART:
        return _RD_ART[k]
    S = 4
    W, H = 220, 230
    s = pygame.Surface((W * S, H * S), pygame.SRCALPHA)
    P = lambda *q: [(x * S, y * S) for x, y in q]
    C = lambda c, x, y, r, w=0: pygame.draw.circle(s, c, (x * S, y * S), r * S, w * S)
    PO = lambda c, *q: pygame.draw.polygon(s, c, P(*q))
    EL = lambda c, x, y, w, h: pygame.draw.ellipse(s, c, ((x - w / 2) * S, (y - h / 2) * S, w * S, h * S))
    LN = lambda c, a, b, w: (pygame.draw.line(s, c, (a[0] * S, a[1] * S), (b[0] * S, b[1] * S), int(w * S)), C(c, a[0], a[1], w / 2), C(c, b[0], b[1], w / 2))
    if kind == "golem":
        hot = ((255, 150, 50), (255, 110, 30), (255, 60, 30))[ph]
        R1, R2, R3 = (92, 74, 78), (68, 54, 60), (122, 100, 100)
        for sg in (-1, 1):
            LN(R2, (110 + sg * 30, 160), (110 + sg * 34, 210), 34)                 # 다리
            C(R1, 110 + sg * 36, 212, 20)
            LN(R2, (110 + sg * 62, 96), (110 + sg * 84, 150), 34)                  # 팔
            C(R1, 110 + sg * 66, 88, 27); C(R3, 110 + sg * 70, 80, 14)
            C(R1, 110 + sg * 86, 164, 29); C(R3, 110 + sg * 91, 154, 13)
            for i in range(3):
                LN(hot, (110 + sg * (74 + i * 9), 170), (110 + sg * (74 + i * 9), 178), 4)
        PO(R2, (52, 74), (168, 74), (180, 120), (150, 178), (70, 178), (40, 120))
        PO(R1, (60, 72), (160, 72), (168, 116), (146, 164), (74, 164), (52, 116))
        PO(R3, (66, 76), (128, 76), (108, 100), (62, 106))
        for a in ((110, 96, 92, 122), (92, 122, 108, 140), (108, 140, 96, 162), (110, 96, 134, 118), (134, 118, 128, 146), (74, 112, 92, 122), (134, 118, 154, 108)):
            LN(hot, a[:2], a[2:], 5); LN((255, 224, 130), a[:2], a[2:], 2)
        C(hot, 110, 98, 15); C((255, 236, 160), 110, 98, 8)
        PO(R2, (78, 28), (142, 28), (152, 58), (132, 78), (88, 78), (68, 58))       # 머리
        PO(R1, (82, 26), (138, 26), (146, 54), (128, 70), (92, 70), (74, 54))
        for sg in (-1, 1):
            PO(R3, (110 + sg * 30, 30), (110 + sg * 58, 2), (110 + sg * 42, 40))     # 뿔
            PO(hot, (110 + sg * 8, 50), (110 + sg * 28, 42), (110 + sg * 26, 54))
            C((255, 246, 200), 110 + sg * 19, 49, 3)
        LN(hot, (96, 63), (124, 63), 4)
    elif kind == "queen":
        c1, c2, c3 = ((150, 70, 210), (180, 60, 200), (220, 50, 150))[ph], (92, 40, 150), (236, 190, 255)
        for i in range(7):                                                         # 뒤 날개 결정
            a = math.radians(-160 + i * 23.3)
            x, y = 110 + math.cos(a) * 92, 104 + math.sin(a) * 92
            n = vec2(math.cos(a), math.sin(a))
            m = vec2(-n.y, n.x)
            q = vec2(110, 104) + n * 44
            PO(c2, (q.x + m.x * 11, q.y + m.y * 11), (x, y), (q.x - m.x * 11, q.y - m.y * 11))
            PO(c1, (q.x + m.x * 6, q.y + m.y * 6), (110 + n.x * 84, 104 + n.y * 84), (q.x - m.x * 2, q.y - m.y * 2))
        PO(c2, (110, 92), (172, 208), (150, 200), (132, 214), (110, 202), (88, 214), (70, 200), (48, 208))
        PO(c1, (110, 90), (156, 198), (132, 196), (110, 190), (88, 196), (64, 198))
        PO(c3, (110, 96), (120, 188), (110, 182), (100, 188))
        for sg in (-1, 1):
            LN((245, 214, 214), (110 + sg * 20, 110), (110 + sg * 52, 134), 10)
            C(c3, 110 + sg * 58, 138, 13); C((255, 255, 255), 110 + sg * 58, 138, 7)
        EL((60, 26, 100), 110, 66, 78, 84)                                        # 머리카락
        for sg in (-1, 1):
            LN((60, 26, 100), (110 + sg * 34, 70), (110 + sg * 40, 128), 14)
        EL((252, 226, 220), 110, 70, 54, 56)
        PO((60, 26, 100), (82, 66), (92, 38), (128, 38), (138, 66), (122, 52), (110, 60), (98, 52))
        for sg in (-1, 1):
            EL((90, 20, 120), 110 + sg * 12, 73, 9, 14); C((255, 200, 255), 110 + sg * 12 + 1, 70, 2)
        LN((190, 60, 100), (105, 88), (115, 88), 3)
        PO((255, 206, 80), (84, 38), (78, 8), (95, 24), (110, 0), (125, 24), (142, 8), (136, 38))
        PO((255, 236, 150), (90, 34), (110, 30), (130, 34), (128, 38), (92, 38))
        for x, y in ((78, 9), (110, 2), (142, 9)):
            C((255, 90, 140), x, y, 5)
    else:
        c1 = ((110, 130, 255), (90, 200, 255), (255, 80, 120))[ph]
        PO((16, 16, 34), (110, 24), (176, 96), (198, 210), (170, 196), (150, 222), (128, 200), (110, 224), (92, 200), (70, 222), (50, 196), (22, 210), (44, 96))
        PO((30, 30, 62), (110, 30), (164, 100), (176, 188), (150, 190), (132, 184), (110, 206), (88, 184), (70, 190), (44, 188), (56, 100))
        PO((44, 46, 92), (110, 92), (134, 172), (110, 196), (86, 172))
        for sg in (-1, 1):
            PO((60, 64, 120), (110 + sg * 40, 84), (110 + sg * 92, 66), (110 + sg * 78, 98), (110 + sg * 50, 112))       # 어깨 갑옷
            LN(c1, (110 + sg * 52, 92), (110 + sg * 84, 74), 3)
            C((40, 42, 86), 110 + sg * 72, 142, 14)
        PO((14, 14, 28), (110, 14), (148, 46), (142, 86), (110, 100), (78, 86), (72, 46))
        EL((4, 4, 12), 110, 64, 50, 52)
        for sg in (-1, 1):
            PO(c1, (110 + sg * 5, 66), (110 + sg * 22, 56), (110 + sg * 20, 69))
            C((255, 255, 255), 110 + sg * 14, 64, 2.4)
            PO((70, 74, 134), (110 + sg * 24, 30), (110 + sg * 46, -2 + 6), (110 + sg * 36, 44))
        LN((120, 128, 170), (186, 214), (186, 58), 6)                              # 낫
        PO((206, 214, 244), (186, 56), (150, 34), (96 + 14, 40), (152, 48), (186, 74))
        PO(c1, (186, 58), (152, 40), (120, 41), (154, 45), (186, 66))
        C(c1, 110, 122, 9); C((255, 255, 255), 110, 122, 4)
    im = pygame.transform.smoothscale(s, (W, H))
    _RD_ART[k] = im
    _RD_ART[(kind, ph, "hit")] = h = im.copy()
    h.fill((90, 90, 90, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return im


def _rd_inside(g, q, pad=0.0):
    """예고 도형 g 안에 점 q 가 있는지"""
    v = q - g["p"]
    k = g["k"]
    if k == "circle":
        return v.length() < g["r"] + pad
    if k == "ring":
        return g["r0"] - pad < v.length() < g["r"] + pad
    if k == "line":
        a = v.dot(g["d"])
        return -pad < a < g["len"] + pad and abs(v.x * g["d"].y - v.y * g["d"].x) < g["w"] / 2 + pad
    if k == "cone":
        L = v.length()
        return L < g["r"] + pad and (L < 30 or v.dot(g["d"]) / L > math.cos(g["a"]))
    return False


def _rd_tele(wd, k, p, delay, dmg, t=None, **kw):
    """예고: delay 초 뒤에 dmg(최대 체력 비율) 만큼 때림"""
    t0 = wd.time if t is None else t
    g = dict(k=k, p=vec2(p), t0=t0, t1=t0 + delay, dmg=dmg)
    g.update(kw)
    wd._rd["tg"].append(g)
    return g


def _rd_base(p):
    """비율 피해의 기준 체력. 샌즈는 최대 체력이 0~1 이라 그대로 곱하면 절대 안 쓰러짐 → 보통 캐릭터처럼 계산 (회피는 그대로)"""
    return max(p.max_hp, 1000.0) if p.archetype == "sans" else p.max_hp


def _rd_hurt(w, p, frac, kb=None):
    """비율 피해 (보호막·무적은 그대로 적용)"""
    p.take_damage(_rd_base(p) * frac * w._rd["dm"], w._rd["boss"])
    if kb is not None and kb.length_squared() > 0 and p.alive:
        p.knockback_dir = kb.normalize()
        p.knockback_speed = 520.0
        p.knockback_until = w.time + 0.14


def _rd_team(w):
    return [p for p in w.players if p.team == 0 and p.alive and _tw_main(p)]


_RD_ST = {}                 # 예약된 공격 한 걸음: 이름 → 함수(w, 보스, 단계, ...). 예약 목록이 자료뿐이라 온라인 재동기 때 그대로 보낼 수 있음


def _rd_later(w, dt, name, *a):
    w._rd["ev"].append([w.time + dt, name, a])


def _rd_step(f):
    _RD_ST[f.__name__[4:]] = f
    return f


def _rd_me(w):
    """화면을 보는 사람의 선수 (쓰러져 있어도)"""
    c = getattr(w, "cam_control", None) or "wasd"
    return next((p for p in w._rd_party if getattr(p, "control", None) == c), None) or w.human


def _rd_shot(w, d, sp, frac, r=11, pos=None, life=4.0, col=None):
    B = w._rd["boss"]
    b = Bullet(B, vec2(pos if pos is not None else B.pos + d * 70), d * sp, 1.0, radius=r, life=life, max_dist=2400)
    b._rd = frac * w._rd["dm"]
    b.color_override = col or _RD_BOSS[w._rd["kind"]][2]
    b.bypass_terrain = True
    w.bullets.append(b)
    return b


_rd_dmg_prev = _v74_dmg


def _v74_dmg(b, p, dmg):
    f = getattr(b, "_rd", None)
    if f is not None:
        return _rd_base(p) * f
    return _rd_dmg_prev(b, p, dmg)


# ---------------- 공격 기믹: 각각 걸리는 시간(초)을 돌려줌 ----------------
def _rd_target(w):
    L = _rd_team(w)
    return random.choice(L) if L else None


def _pt_slam(w, B, ph):
    _rd_tele(w, "circle", B.pos, 1.05, 0.34, r=230 + 20 * ph)
    for p in _rd_team(w):
        for j in range(1 + ph):
            _rd_later(w, 0.45 + 0.5 * j, "rock", w.players.index(p))
    return 1.9 + 0.4 * ph


@_rd_step
def _st_rock(w, B, ph, i):
    p = w.players[i] if i < len(w.players) else None
    if p is not None and p.alive and p.team == 0:
        _rd_tele(w, "circle", p.pos + p.vel * 0.35, 0.95, 0.22, r=95)


def _pt_charge(w, B, ph):
    n = 1 + ph
    for i in range(n):
        _rd_later(w, 1.35 * i, "charge")
    return 1.35 * n + 0.3


@_rd_step
def _st_charge(w, B, ph):
    t = _rd_target(w)
    if t is None:
        return
    d = t.pos - B.pos
    d = d.normalize() if d.length_squared() > 1 else vec2(1, 0)
    _rd_tele(w, "line", B.pos, 0.85, 0.30, d=d, len=780.0, w=140, kb=True)
    b = B.pos + d * 780.0
    b.x, b.y = max(130, min(WIDTH - 130, b.x)), max(150, min(HEIGHT - 150, b.y))
    _rd_later(w, 0.85, "go", vec2(b))


@_rd_step
def _st_go(w, B, ph, b):
    w._rd["mv"] = (vec2(B.pos), vec2(b), w.time, 0.28)


def _pt_rings(w, B, ph):
    seq = [(0, 210), (210, 390), (390, 570)]
    if ph >= 2 and random.random() < 0.5:
        seq.reverse()
    for i, (a, b) in enumerate(seq):
        _rd_later(w, 0.5 * i, "ring", vec2(B.pos), a, b)
    return 2.4


@_rd_step
def _st_ring(w, B, ph, c, a, b):
    _rd_tele(w, "ring", c, 1.0, 0.26, r0=a, r=b)


def _pt_stripes(w, B, ph):
    v = random.random() < 0.5
    for k in range(2 + (ph >= 2)):
        _rd_later(w, 1.25 * k, "stripe", v, k)
    return 1.25 * (2 + (ph >= 2)) + 0.5


@_rd_step
def _st_stripe(w, B, ph, v, k):
    n = 8
    for i in range(k % 2, n, 2):
        if v:
            _rd_tele(w, "line", vec2((i + 0.5) * WIDTH / n, 60), 1.15, 0.28, d=vec2(0, 1), len=HEIGHT - 120, w=WIDTH / n * 0.94)
        else:
            _rd_tele(w, "line", vec2(60, 80 + (i + 0.5) * (HEIGHT - 160) / n), 1.15, 0.28, d=vec2(1, 0), len=WIDTH - 120, w=(HEIGHT - 160) / n * 0.94)


def _pt_spiral(w, B, ph):
    n = 26
    a0, sg = random.uniform(0, 360), random.choice((-1, 1))
    for i in range(n):
        _rd_later(w, 0.1 * i, "spin", a0, sg, i)
    return 0.1 * n + 0.5


@_rd_step
def _st_spin(w, B, ph, a0, sg, i):
    arms = 3 + ph
    for k in range(arms):
        _rd_shot(w, vec2(1, 0).rotate(a0 + sg * i * 11 + k * 360.0 / arms), 300 + 30 * ph, 0.10)


def _pt_fan(w, B, ph):
    for i in range(3 + ph):
        _rd_later(w, 0.55 * i, "fan")
    return 0.55 * (3 + ph) + 0.4


@_rd_step
def _st_fan(w, B, ph):
    t = _rd_target(w)
    if t is not None:
        d = t.pos - B.pos
        a = math.degrees(math.atan2(d.y, d.x))
        n = 7 + 2 * ph
        for k in range(n):
            _rd_shot(w, vec2(1, 0).rotate(a + (k - (n - 1) / 2.0) * 13), 430, 0.12, r=10)


def _pt_cross(w, B, ph):
    a0 = random.uniform(0, 90)
    for k in range(2 + (ph >= 2)):
        _rd_later(w, 1.1 * k, "cross", vec2(B.pos), a0, k)
    return 1.1 * (2 + (ph >= 2)) + 0.4


@_rd_step
def _st_cross(w, B, ph, c, a0, k):
    n = 4 + 2 * (ph >= 1)
    for i in range(n):
        _rd_tele(w, "line", c, 1.0, 0.28, d=vec2(1, 0).rotate(a0 + k * 180.0 / n + i * 360.0 / n), len=1500, w=84, beam=True)


def _pt_wall(w, B, ph):
    for k in range(3 + ph):
        _rd_later(w, 0.95 * k, "wall")
    return 0.95 * (3 + ph) + 0.6


@_rd_step
def _st_wall(w, B, ph):
    """구멍 하나 뚫린 탄 고리"""
    g = random.uniform(0, 360)
    for i in range(34):
        a = i * 360.0 / 34
        if abs((a - g + 180) % 360 - 180) > 26 - 3 * ph:
            _rd_shot(w, vec2(1, 0).rotate(a), 250 + 20 * ph, 0.13, r=12, life=6.0)


def _pt_blink(w, B, ph):
    for i in range(2 + ph):
        _rd_later(w, 1.15 * i, "blink")
    return 1.15 * (2 + ph) + 0.3


@_rd_step
def _st_blink(w, B, ph):
    t = _rd_target(w)
    if t is None:
        return
    q = t.pos + vec2(150, 0).rotate(random.uniform(0, 360))
    q.x, q.y = max(120, min(WIDTH - 120, q.x)), max(140, min(HEIGHT - 140, q.y))
    _nfx(w, "ring", vec2(B.pos), 0.4, r0=90, r1=10, c=(110, 130, 255))
    w._rd["pos"] = vec2(q)
    B.pos = vec2(q)
    _nfx(w, "ring", vec2(q), 0.4, r0=10, r1=110, c=(150, 170, 255))
    d = t.pos - q
    d = d.normalize() if d.length_squared() > 1 else vec2(1, 0)
    _rd_tele(w, "cone", q, 0.72 - 0.06 * ph, 0.30, d=d, r=330, a=0.85)
    _sfx("dash", 0.8)


def _pt_scythe(w, B, ph):
    for k in range(2 + ph):
        _rd_later(w, 0.7 * k, "scythe")
    return 0.7 * (2 + ph) + 0.8


@_rd_step
def _st_scythe(w, B, ph):
    for p in _rd_team(w):
        d = vec2(1, 0).rotate(random.uniform(0, 180))
        _rd_tele(w, "line", p.pos - d * 1000, 0.95, 0.24, d=d, len=2000, w=74, beam=True)


def _pt_safe(w, B, ph):
    """안전한 원 하나만 빼고 전부"""
    c = vec2(random.uniform(330, WIDTH - 330), random.uniform(270, HEIGHT - 270))
    _rd_tele(w, "ring", c, 2.3 - 0.2 * ph, 0.55, r0=165, r=3000, safe=True)
    w._rd["msg"] = ("원 안으로!", w.time)
    return 2.7


def _pt_minion(w, B, ph):
    if sum(1 for p in w.players if p.team == 1 and p.alive and p is not B) >= 3:
        return 0.1
    for i in range(1 + ph):
        a = random.choice(("assassin", "ranger", "slasher", "toxic"))
        q = w.create_player("그림자 병사", 1, B.pos + vec2(130, 0).rotate(random.uniform(0, 360)), a, is_human=False)
        q.pos.x, q.pos.y = max(90, min(WIDTH - 90, q.pos.x)), max(90, min(HEIGHT - 90, q.pos.y))
        q.lane, q.control = 0, None
        q.max_hp = q.hp = q.max_hp * 0.35
        q._tw, q._tw_dm = {}, 0.4 * w._rd["dm"]
        q._rd_min = True
        w.players.append(q)
        _nfx(w, "ring", vec2(q.pos), 0.5, r0=10, r1=90, c=(120, 130, 255))
    return 1.0


_RD_SET = {
    "golem": ((_pt_slam, _pt_charge), (_pt_slam, _pt_charge, _pt_rings), (_pt_slam, _pt_charge, _pt_rings, _pt_stripes)),
    "queen": ((_pt_spiral, _pt_fan), (_pt_spiral, _pt_fan, _pt_cross), (_pt_spiral, _pt_fan, _pt_cross, _pt_wall)),
    "lord": ((_pt_blink, _pt_scythe), (_pt_blink, _pt_scythe, _pt_minion, _pt_safe), (_pt_blink, _pt_scythe, _pt_safe, _pt_minion, _pt_stripes)),
}


def _rd_world(screen, font, kc, me, kind, lv, sim=False, mate=None):
    """mate: 온라인 협동에서 둘째 사람의 캐릭터 (없으면 AI 팀원 둘). 난수는 전부 random 전역 → 온라인은 부르기 전에 방 시드로 맞춰 둠"""
    _BS_OFF[0] = mate is None and not sim                                     # 온라인은 두 기기가 같은 값이어야 함
    globals()["_BOSS_NEXT"] = False
    pool = [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random", me, mate)]
    al = random.sample(pool, 2)
    if mate is not None:
        al[0] = mate
    w = World(screen, font, mode="knockout", two_players=sim or mate is not None, practice_pair=None, competitive_lineups=([me], ["tank" if me != "tank" else "ranger"]),
              competitive_loadouts={0: [random_loadout_for_brawler(me)], 1: [default_loadout_for_brawler("tank" if me != "tank" else "ranger")]}, key_config=kc,
              is_3p=False, is_training=False, training_brawler=None)
    w.grid = GridMap(mode="knockout", map_data=generate_empty_map())
    _bs_relocate(w)
    h = next(p for p in w.players if p.team == 0)
    B = next(p for p in w.players if p.team == 1)
    h.pos = vec2(WIDTH * 0.24, HEIGHT / 2)
    L = [h]
    for i, a in enumerate(al):
        q = w.create_player(_tl_name(a), 0, vec2(WIDTH * 0.20, HEIGHT / 2 + (-170, 170)[i]), a, is_human=mate is not None and i == 0, loadout=random_loadout_for_brawler(a))
        q.lane, q.control = 0, "arrows" if mate is not None and i == 0 else None
        L.append(q)
    w.players[:] = L + [B]
    _nm, hm, dm, _d, lives = _RD_LV[lv]
    w._rd = {"kind": kind, "boss": B, "tg": [], "ev": [], "ph": 0, "next": 2.2, "pos": vec2(WIDTH * 0.72, HEIGHT / 2), "dm": dm, "lives": lives, "msg": None, "mv": None, "last": None,
             "hit": -9.0, "back": [], "t0": w.time, "lv": lv, "say": None, "bk": {}, "end": None}
    w._rd_party = list(L)
    w._stats_recorded_for_this_match = True                                   # 통계에는 안 넣음
    B.pos = vec2(w._rd["pos"])
    B.name = B._rd_nm = _RD_BOSS[kind][0]
    B.radius = 62
    B.is_human = False
    B.control = None
    B.max_hp = B.hp = 80000.0 * hm
    B.update_ai = lambda dt: None
    B.draw = lambda surf: _rd_draw_boss(w, surf)

    def take(dmg, attacker):                                                      # 즉사기 · 비율 피해가 보스를 한 번에 못 잡게
        hp0 = B.hp
        bk = w._rd["bk"]
        k = w.players.index(attacker) if attacker in w.players else -1                                                          # 한 사람이 1초에 줄 수 있는 피해에 천장 (비율 피해로 순식간에 끝나지 않게)
        cp = w._rd.get("cap", 1.0)
        have, at = bk.get(k, (1500.0 * cp, w.time))
        have = min(1500.0 * cp, have + (w.time - at) * 750.0 * cp)
        use = min(float(dmg or 0.0), have, 900.0 * cp)
        if use < 1.0:
            return 0.0
        r = Player.take_damage(B, use, attacker)
        bk[k] = (have - max(0.0, hp0 - B.hp), w.time)
        if B.hp < hp0:
            w._rd["hit"] = w.time
        return r
    B.take_damage = take
    B.move = lambda *a, **k: None
    B.fire = lambda *a, **k: None
    w.humans = [p for p in L if p.is_human]
    w.human = h
    w.is_duel_mode = False
    w.gas_start = 1e9
    w.check_round_end = lambda: None
    w._tw_on = True
    return w, h, B


def _rd_tick(w, dt):
    r, t = w._rd, w.time
    B = r["boss"]
    if w.__dict__.get("_rd_net"):
        if r["end"] is None:
            if not B.alive:
                r["end"] = (0, t, t - r["t0"])
            elif r["lives"] <= 0 and not any(p.alive for p in w._rd_party):
                r["end"] = (1, t, t - r["t0"])
        elif t - r["end"][1] > 1.6:
            w.match_winner = r["end"][0]
            w.state = "match_over"
            return
    if not B.alive:
        return
    for a in ("frozen_until", "slow_until", "knockback_until", "skill_silence_until", "mp_root_until", "mp_glitch_until"):      # 보스는 기절·둔화·밀림이 안 걸림
        setattr(B, a, 0.0)
    if w.__dict__.get("_rd_net") and r["mv"] is None and (B.pos - r["pos"]).length() < 30:      # 방장 기준 위치 보정을 받아들임
        r["pos"] = vec2(B.pos)
    B.vel = vec2()
    B.shield_until = 0.0
    B.hyper_charge = 0.0
    B.hyper_charge_active = False
    f = B.hp / B.max_hp
    ph = 0 if f > 0.66 else 1 if f > 0.33 else 2
    if ph > r["ph"]:
        r["ph"] = ph
        r["ev"], r["tg"] = [], []
        r["next"] = t + 1.8
        r["mv"] = None
        r["msg"] = ("%s의 분노!" % B.name if ph == 1 else "마지막 단계!", t)
        for q in range(4):
            _nfx(w, "ring", vec2(B.pos), 0.7 + q * 0.1, r0=30, r1=220 + q * 90, c=_RD_BOSS[r["kind"]][2])
        for b in w.bullets:
            if b.owner is B:
                b.alive = False
        w.trigger_shake(18, 0.5)
        _sfx("hyper", 1.0)
        for p in _rd_team(w):                                                     # 단계가 바뀔 때마다 숨 돌릴 회복
            p.hp = min(p.max_hp, p.hp + p.max_hp * 0.25)
    due = [e for e in r["ev"] if t >= e[0]]
    r["ev"] = [e for e in r["ev"] if t < e[0]]
    for e in due:
        _RD_ST[e[1]](w, B, r["ph"], *e[2])
    if r["mv"] is not None:
        a, b, m0, d = r["mv"]
        k = min(1.0, (t - m0) / d)
        r["pos"] = a + (b - a) * k
        if k >= 1.0:
            r["mv"] = None
    elif not w.__dict__.get("_im") and (t < r["next"] or not r["ev"]):                                           # 천천히 다가감
        L = _rd_team(w)
        if L:
            q = min(L, key=lambda p: (p.pos - r["pos"]).length_squared()).pos - r["pos"]
            if q.length() > 210:
                r["pos"] = r["pos"] + q.normalize() * (62 if r["kind"] != "queen" else 40) * dt
    r["pos"].x, r["pos"].y = max(110, min(WIDTH - 110, r["pos"].x)), max(130, min(HEIGHT - 130, r["pos"].y))
    B.pos = vec2(r["pos"])
    if t >= r["next"]:
        p = random.choice([p for p in _RD_SET[r["kind"]][r["ph"]] if p.__name__ != r["last"]])
        r["last"] = p.__name__
        rush = 0.65 if t - r.get("t1", r["t0"]) > 150 else 1.0                                 # 오래 끌면 더 빨리 공격
        r["next"] = t + (p(w, B, r["ph"]) + 1.0 - 0.2 * r["ph"]) * rush
    for g in list(r["tg"]):
        if t >= g["t1"]:
            r["tg"].remove(g)
            for p in list(w.players):
                if p.team == 0 and p.alive and _rd_inside(g, p.pos):
                    _rd_hurt(w, p, g["dmg"], g.get("d") if g.get("kb") else p.pos - g["p"] if g["k"] == "circle" else None)
            g["done"] = t
            w.__dict__.setdefault("_rd_done", []).append(g)
            _sfx("boom" if g["k"] != "cone" else "ske", 0.7, g["p"] if g["k"] in ("circle", "cone") else None, w)
            if g["k"] == "circle" and g["r"] > 200 or g.get("safe"):
                w.trigger_shake(10, 0.2)
    for p in _rd_team(w):                                                         # AI 팀원: 예고에서 빠져나옴
        if p.is_human and not getattr(p, "net_ai", False):
            continue
        for g in r["tg"]:
            if g["t1"] - t < 0.55 and _rd_inside(g, p.pos, 14):
                if g.get("safe"):
                    d = g["p"] - p.pos
                elif g["k"] == "line":
                    n = vec2(-g["d"].y, g["d"].x)
                    d = n if (p.pos - g["p"]).dot(n) >= 0 else -n
                elif g["k"] == "ring":
                    v = p.pos - g["p"]
                    d = -v if v.length() - g["r0"] < g["r"] - v.length() and g["r0"] > 0 else v
                elif g["k"] == "cone":
                    n = vec2(-g["d"].y, g["d"].x)
                    d = n if (p.pos - g["p"]).dot(n) >= 0 else -n
                else:
                    d = p.pos - g["p"]
                if d.length_squared() > 0.01:
                    q = p.pos + d.normalize() * (p.speed * 1.0 * dt)
                    if not w.grid.blocked(int(q.x // TILE), int(q.y // TILE)):
                        p.pos = q
                break
    for p in w.players:                                                           # 쓰러진 팀원은 6초 뒤 목숨 하나를 쓰고 돌아옴
        if p.team == 0 and not p.alive and _tw_main(p) and p in w._rd_party:
            if p.__dict__.get("_rd_at") is None:
                p._rd_at = t + 5.0
            elif t >= p._rd_at and r["lives"] > 0:
                r["lives"] -= 1
                p._rd_at = None
                p.alive = True
                p.hp = p.max_hp
                p.pos = vec2(WIDTH * 0.15, HEIGHT / 2) if B.pos.x > WIDTH / 2 else vec2(WIDTH * 0.85, HEIGHT / 2)
                p.shield_until = t + 2.0
                p.frozen_until = 0.0
                _nfx(w, "ring", vec2(p.pos), 0.6, r0=10, r1=140, c=(130, 230, 255))


_rd_up_prev = World.update


def _rd_update(self, dt):
    r = _rd_up_prev(self, dt)
    if self.__dict__.get("_rd") is not None and self.state == "playing":
        _rd_tick(self, dt)
    return r


World.update = _rd_update


# ---------------- 그리기 ----------------
def _rd_poly(g):
    p, d = g["p"], g.get("d")
    if g["k"] == "line":
        n = vec2(-d.y, d.x) * (g["w"] / 2)
        q = p + d * g["len"]
        return [p + n, q + n, q - n, p - n]
    a0 = math.atan2(d.y, d.x)
    return [p] + [p + vec2(math.cos(a0 + g["a"] * (i / 7.0 - 1)), math.sin(a0 + g["a"] * (i / 7.0 - 1))) * g["r"] for i in range(15)]


def _rd_floor(w):
    """바닥 예고 (선수들 아래)"""
    sc, t = w.screen, w.time
    ov = w.__dict__.get("_rd_ov")
    if ov is None or ov.get_size() != (WIDTH, HEIGHT):
        ov = w._rd_ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    clip = sc.get_clip()
    L = [(g, 0) for g in w._rd["tg"]] + [(g, 1) for g in w.__dict__.get("_rd_done", []) if t - g["done"] < 0.28]
    w._rd_done = [g for g, q in L if q]
    if not L:
        return
    full = clip if clip.w else ov.get_rect()
    BX = [_rd_bbox(g).clip(full) for g, _ in L]                                    # 예고가 있는 곳만 겹쳐 그림 (화면 전체를 겹치면 폰에서 느림)
    un = BX[0].unionall(BX[1:]) if BX else full
    if sum(b.w * b.h for b in BX) < un.w * un.h:
        for q, b in zip(L, BX):
            if b.w and b.h:
                _rd_floor_part(sc, ov, [q], b, t)
    elif un.w and un.h:
        _rd_floor_part(sc, ov, L, un, t)


def _rd_bbox(g):
    if g["k"] == "ring" and g.get("safe"):
        return pygame.Rect(0, 0, WIDTH, HEIGHT)
    if g["k"] in ("circle", "ring"):
        r = int(g["r"]) + 4
        return pygame.Rect(int(g["p"].x) - r, int(g["p"].y) - r, r * 2, r * 2)
    P = _rd_poly(g)
    x0, y0 = min(q.x for q in P), min(q.y for q in P)
    return pygame.Rect(int(x0) - 4, int(y0) - 4, int(max(q.x for q in P) - x0) + 9, int(max(q.y for q in P) - y0) + 9)


def _rd_floor_part(sc, ov, L, area, t):
    ov.fill((0, 0, 0, 0), area)
    ov.set_clip(area)
    for g, dn in L:
        u = max(0.0, min(1.0, (t - g["t0"]) / max(0.01, g["t1"] - g["t0"])))
        e = (1.0 - (t - g["done"]) / 0.28) if dn else 0.0
        safe = g.get("safe")
        c0 = (255, 60, 50, int(46 + 60 * u)) if not dn else (255, 170 if not g.get("beam") else 220, 90, int(210 * e))
        ed = (255, 120, 100, 235)
        x, y = int(g["p"].x), int(g["p"].y)
        if g["k"] == "circle":
            pygame.draw.circle(ov, c0, (x, y), int(g["r"]))
            if not dn:
                pygame.draw.circle(ov, (255, 90, 70, 120), (x, y), int(g["r"] * u))
                pygame.draw.circle(ov, ed, (x, y), int(g["r"]), 4)
        elif g["k"] == "ring":
            if safe:
                ov.fill((255, 50, 60, int(40 + 70 * u)) if not dn else (190, 170, 255, int(200 * e)), area)
                pygame.draw.circle(ov, (0, 0, 0, 0), (x, y), int(g["r0"]))
                pygame.draw.circle(ov, (120, 255, 170, 255), (x, y), int(g["r0"]), 6)
                pygame.draw.circle(ov, (120, 255, 170, 160), (x, y), int(g["r0"] + (1 - u) * 260), 4)
            else:
                pygame.draw.circle(ov, c0, (x, y), int(g["r"]), int(g["r"] - g["r0"]))
                if not dn:
                    pygame.draw.circle(ov, ed, (x, y), int(g["r"]), 4)
                    if g["r0"] > 0:
                        pygame.draw.circle(ov, ed, (x, y), int(g["r0"]), 4)
        else:
            P = _rd_poly(g)
            pygame.draw.polygon(ov, c0, P)
            if not dn:
                if g["k"] == "line":
                    h = dict(g, w=g["w"] * u)
                    pygame.draw.polygon(ov, (255, 90, 70, 110), _rd_poly(h))
                else:
                    pygame.draw.polygon(ov, (255, 90, 70, 110), _rd_poly(dict(g, r=g["r"] * u)))
                pygame.draw.polygon(ov, ed, P, 4)
    ov.set_clip(None)
    sc.blit(ov, area.topleft, area)


def _rd_draw_boss(w, surf):
    r, t = w._rd, w.time
    B = r["boss"]
    if not B.alive:
        return
    im = _rd_art(r["kind"], r["ph"])
    if t - r["hit"] < 0.06:
        im = _RD_ART[(r["kind"], r["ph"], "hit")]
    by = math.sin(t * (2.0 + r["ph"])) * (7 if r["kind"] != "golem" else 3)
    x, y = int(B.pos.x), int(B.pos.y)
    sh = _RD_ART.get("sh")
    if sh is None:
        sh = _RD_ART["sh"] = pygame.Surface((190, 60), pygame.SRCALPHA)
        for i in range(5):
            pygame.draw.ellipse(sh, (0, 0, 0, 30), (i * 9, i * 4, 190 - i * 18, 60 - i * 8))
    surf.blit(sh, (x - 95, y + 44))
    surf.blit(im, (x - im.get_width() // 2, int(y + 84 - im.get_height() + by)))


_rd_nfx_prev = _nfx_draw


def _nfx_draw(w):
    if w.__dict__.get("_rd") is not None:
        _rd_floor(w)
    _rd_nfx_prev(w)


_RD_HC = {}


def _rd_hud(sc, w, now, t0):
    ui = _ui_for_screen()
    r = w._rd
    B = r["boss"]
    k = 1.0
    rc = pygame.Rect(WIDTH // 2 - 430, 132, 860, 34)
    ui.text(sc, B.name + ("  ·  보스 러시 %d/5" % r["rush"] if r.get("rush") else ""), (rc.x, rc.y - 44), 32, (255, 255, 255))
    ui.text(sc, "%d%%" % max(0, math.ceil(B.hp * 100.0 / B.max_hp)), (rc.right - 70, rc.y - 44), 32, (255, 226, 140))
    GLASSUI.bar(sc, rc, max(0.0, B.hp / B.max_hp), _RD_BOSS[r["kind"]][2])
    for f in (0.33, 0.66):
        x = rc.x + int(rc.w * f)
        pygame.draw.line(sc, (255, 255, 255), (x, rc.y + 3), (x, rc.bottom - 4), 3)
    ui.text(sc, "팀 목숨 %d" % r["lives"], (rc.right + 22, rc.y), 28, (150, 255, 190) if r["lives"] > 1 else (255, 150, 140))
    m = r["msg"]
    if m is not None and w.time - m[1] < 1.8:
        u = w.time - m[1]
        ui.text(sc, m[0], (WIDTH // 2, int(HEIGHT * 0.27 - 16 * max(0.0, 1 - u / 0.15))), 78, (255, 226, 120), center=True)
    me = _rd_me(w)
    if not me.alive and me.__dict__.get("_rd_at") is not None:
        ui.text(sc, "%d초 뒤 돌아와요" % max(1, math.ceil(me._rd_at - w.time)) if r["lives"] > 0 else "팀 목숨이 없어요. 팀원을 응원하세요!", (WIDTH // 2, int(HEIGHT * 0.62)), 46, (255, 255, 255), center=True)
    if now - t0 < 3.4:
        ui.text(sc, _RD_BOSS[r["kind"]][1], (WIDTH // 2, int(HEIGHT * 0.74)), 34, (236, 240, 255), center=True)


def _rd_rec():
    d = _pg_load().setdefault("raid", {})
    return d if isinstance(d, dict) else _pg_load().__setitem__("raid", {}) or _pg_load()["raid"]


def _rd_fight(screen, font, kc, me, kind, lv, run=None):
    """반환: ('win'/'lose'/'quit', 걸린 시간, 표)"""
    w, h, B = _rd_world(screen, font, kc, me, kind, lv)
    if run is not None:                                                       # 보스 러시: 단계별 세기 · 가진 능력
        _rs_fight_mod(run)(w, h, B)
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    clk = pygame.time.Clock()
    _bs_music("clutch")
    _sfx("vs", 1.0)
    t0 = _bs_time.time()
    end = None
    try:
        while True:
            dt = min(0.05, clk.tick(FPS) / 1000.0)
            w.fps = 1.0 / dt if dt > 0 else 0.0
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if (ev.type in _UX_BG and end is None) or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)):
                    if end is None and _pause_menu(screen, font, w, False) == "quit":
                        return "quit", 0.0, []
                    clk.tick()
                    break
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_r, -1):
                    continue
                w.handle_event(ev)
            n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1
            for _ in range(n):
                w.update(dt / n * (0.35 if end is not None else 1.0))
            if w.state in ("round_over", "match_over"):
                w.state = "playing"
            w.remaining = max(w.remaining, 60.0)
            w.time_in_round = min(w.time_in_round, 100.0)
            if end is None:
                if not B.alive:
                    end = ("win", _bs_time.time())
                    _sfx("win", 1.0)
                    for p in w.players:
                        if p.team == 1 and p.alive:
                            p.alive = False
                elif not any(p.alive for p in w._rd_party) and w._rd["lives"] <= 0:
                    end = ("lose", _bs_time.time())
                    _sfx("lose", 1.0)
            screen.fill((0, 0, 0))
            w.draw()
            now = _bs_time.time()
            _rd_hud(screen, w, now, t0)
            if end is not None:
                _ui_for_screen().text(screen, "레이드 성공!" if end[0] == "win" else "레이드 실패", (WIDTH // 2, int(HEIGHT * 0.40)), 120, (255, 228, 120) if end[0] == "win" else (255, 140, 140), center=True)
            pygame.display.flip()
            if run is not None and not h.alive:
                run["died"] = True
            if end is not None and now - end[1] > 1.8:
                if run is not None:
                    run["left"] = w._rd["lives"]
                return end[0], w.time - w._rd["t0"], [(p.archetype, int(getattr(p, "damage_dealt", 0)), getattr(p, "deaths", 0), p is h) for p in w._rd_party] + [B.hp / B.max_hp]
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()


def _rd_result(screen, res, tm, tb, me, kind, lv, best, dust):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    _bs_music("menu")
    a = pygame.Rect(WIDTH // 2 - 430, 900, 410, 110)
    b = pygame.Rect(WIDTH // 2 + 20, 900, 410, 110)
    pan = pygame.Rect(WIDTH // 2 - 640, 190, 1280, 670)
    left = tb.pop()
    t0 = _bs_time.time()
    mx = max([1] + [r[1] for r in tb])
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return False
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_r:
                return True
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and _bs_time.time() - t0 > 0.4:
                if a.collidepoint(ev.pos):
                    return True
                if b.collidepoint(ev.pos):
                    return False
        ui.update_mouse()
        ui.background(screen)
        win = res == "win"
        ui.text(screen, "레이드 성공!" if win else "아쉬워요", (WIDTH // 2, 60), 84, (255, 226, 120) if win else (255, 255, 255), center=True)
        ui.panel(screen, pan)
        im = _rd_art(kind, 2 if win else 0)
        big = _RD_ART.get((kind, "res"))
        if big is None:
            big = _RD_ART[(kind, "res")] = pygame.transform.smoothscale(im, (330, 345))
        screen.blit(big, big.get_rect(center=(pan.x + 220, pan.y + 270)))
        ui.text(screen, "%s · %s" % (_RD_BOSS[kind][0], _RD_LV[lv][0]), (pan.x + 220, pan.y + 480), 34, (255, 255, 255), center=True)
        x = pan.x + 460
        ui.text(screen, "%d분 %02d초" % (int(tm) // 60, int(tm) % 60) if win else "보스 체력 %d%% 남음" % max(1, math.ceil(left * 100)), (x, pan.y + 44), 72, (255, 255, 255))
        if win:
            ui.text(screen, ("최고 기록!  " if best else "") + "별가루 +%d" % dust, (x + 2, pan.y + 142), 32, (255, 232, 150))
        else:
            ui.text(screen, "예고가 빨갛게 다 차기 전에 벗어나 보세요", (x + 2, pan.y + 142), 28, (200, 208, 236), bold=False)
        for i, (ar, dm, de, mine) in enumerate(sorted(tb, key=lambda r: -r[1])):
            r = pygame.Rect(x, pan.y + 214 + i * 142, 780, 126)
            GLASSUI.rect(screen, (62, 78, 150) if mine else (34, 44, 88), r, border_radius=22, lip=5)
            try:
                f = _hero(ar, 108) or _v100_face(ar, 84, False)
                screen.blit(f, f.get_rect(midbottom=(r.x + 70, r.bottom - 8)))
            except Exception:
                pass
            t = _ui_font_big(30).render(_tl_name(ar) + ("  (나)" if mine else ""), True, (255, 255, 255))
            if t.get_width() > 330:
                t = pygame.transform.smoothscale(t, (330, t.get_height() * 330 // t.get_width()))
            screen.blit(t, (r.x + 146, r.y + 20))
            GLASSUI.bar(screen, pygame.Rect(r.x + 146, r.y + 76, 400, 22), dm / float(mx), (110, 190, 255) if mine else (130, 140, 190))
            ui.text(screen, "{:,}".format(dm), (r.right - 120, r.y + 22), 34, (255, 255, 255), center=True)
            ui.text(screen, "쓰러짐 %d" % de, (r.right - 120, r.y + 74), 24, (190, 200, 226), center=True, bold=False)
        ui.button(screen, a, "다시 도전", "rd_again", (49, 130, 246), size=40)
        ui.button(screen, b, "보스 고르기", "rd_menu", (52, 54, 66), size=40)
        pygame.display.flip()


def _rd_home(screen, lv0="norm"):
    """보스와 난이도 고르기. 반환: (보스, 난이도) / None"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    ks = list(_RD_BOSS)
    R = [pygame.Rect(WIDTH // 2 - 936 + i * 313, 300, 305, 620) for i in range(len(ks))]
    lv = lv0
    ru = pygame.Rect(WIDTH - 474, 46, 420, 108)
    im_ = pygame.Rect(262, 46, 400, 108)
    LR = [(k, pygame.Rect(WIDTH // 2 - 390 + i * 265, 176, 250, 84)) for i, k in enumerate(_RD_LV)]
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if pygame.K_1 <= ev.key < pygame.K_1 + len(ks):
                    return ks[ev.key - pygame.K_1], lv
                if ev.key == pygame.K_r:
                    return "rush", lv
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                if ru.collidepoint(ev.pos):
                    return "rush", lv
                if im_.collidepoint(ev.pos):
                    return "im", lv
                for k, r in LR:
                    if r.collidepoint(ev.pos):
                        lv = k
                        _sfx("tick", 0.8)
                for i, r in enumerate(R):
                    if r.collidepoint(ev.pos):
                        return ks[i], lv
        ui.update_mouse()
        ui.background(screen)
        now = _bs_time.time()
        ui.button(screen, back, "← 뒤로", "rd_back", (52, 54, 66), size=30)
        ui.text(screen, "레이드", (WIDTH // 2, 44), 76, (255, 255, 255), center=True)
        for k, r in LR:
            ui.button(screen, r, _RD_LV[k][0], "rd_l" + k, (240, 130, 60) if k == lv else (52, 56, 90), size=36)
        rec = _rd_rec()
        ui.button(screen, ru, "", "rd_rush", (200, 60, 90))
        ui.button(screen, im_, "", "rd_im", (120, 70, 220))
        ui.text(screen, "내가 보스", (im_.centerx, im_.y + 14), 40, (255, 255, 255), center=True)
        n_ = max([int(_im_rec().get(k, 0) or 0) for k in ks])
        ui.text(screen, "최고 %d팀 막음" % n_ if n_ else "보스가 되어 도전자를 막기", (im_.centerx, im_.y + 66), 24, (232, 218, 255), center=True, bold=False)
        ui.text(screen, "보스 러시", (ru.centerx, ru.y + 14), 40, (255, 255, 255), center=True)
        ui.text(screen, "최고 %d:%02d" % (rec["rst"] // 60, rec["rst"] % 60) if rec.get("rst") else "최고 %d마리" % rec["rs"] if rec.get("rs") else "다섯 보스와 잇달아", (ru.centerx, ru.y + 66), 24, (255, 232, 200), center=True, bold=False)
        for i, k in enumerate(ks):
            nm, ds, col = _RD_BOSS[k]
            r = R[i]
            hv = ui._h("rdb" + k, r)
            q = r.move(0, int(-8 * hv))
            screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(c * 0.42) for c in col), 226, 44, 8, glow=col if hv > 0.5 else None), q.topleft)
            im = _RD_ART.get((k, "big"))
            if im is None:
                im = _RD_ART[(k, "big")] = pygame.transform.smoothscale(_rd_art(k, 0), (292, 305))
            screen.blit(im, im.get_rect(center=(q.centerx, q.y + 210 + int(math.sin(now * 1.8 + i) * 8))))
            ui.text(screen, nm, (q.centerx, q.y + 394), 39, (255, 255, 255), center=True)
            f_ = _ui_font_big(21)
            ln = [""]
            for wd in ds.split(" "):
                if f_.size((ln[-1] + " " + wd).strip())[0] > q.w - 46:
                    ln.append("")
                ln[-1] = (ln[-1] + " " + wd).strip()
            for j, s_ in enumerate(ln[:4]):
                ui.text(screen, s_, (q.centerx, q.y + 452 + j * 28), 21, (228, 232, 250), center=True, bold=False)
            bt = rec.get(k + ":" + lv)
            ui.text(screen, "최고 %d:%02d" % (bt // 60, bt % 60) if bt else "아직 못 이김", (q.centerx, q.y + 566), 27, (255, 230, 140) if bt else (170, 180, 214), center=True)
        ui.text(screen, "나와 AI 팀원 둘이 함께 싸워요  ·  이기면 별가루 %d" % _RD_LV[lv][3], (WIDTH // 2, 958), 30, (206, 212, 240), center=True, bold=False)
        pygame.display.flip()


def run_raid(screen, font, key_config=None):
    kc = key_config or load_key_config()
    lv = "norm"
    while True:
        q = _rd_home(screen, lv)
        if q is None:
            return
        kind, lv = q
        if kind == "rush":
            run_rush(screen, font, kc)
            continue
        if kind == "im":
            run_im(screen, font, kc)
            continue
        me = _bs_pick(screen, "레이드 · " + _RD_BOSS[kind][0], "내가 쓸 브롤러를 골라요 · 팀원 둘은 랜덤", random_token=True)
        if me is None:
            continue
        while True:
            a = random.choice([x for x in BRAWLER_TYPES if x not in ("heist_safe", "sandbag", "random")]) if me == "random" else me
            _ux_recent(a)
            res, tm, tb = _rd_fight(screen, font, kc, a, kind, lv)
            if res == "quit":
                _bs_music("menu")
                break
            rec = _rd_rec()
            best, dust = False, 0
            _ml_gain(a, 70 if res == "win" else 25)
            _mi_add("chars", arch=a)
            _mi_add("play")
            if res == "win":
                key = kind + ":" + lv
                best = not rec.get(key) or tm < rec[key]
                if best:
                    rec[key] = int(tm)
                rec["n"] = int(rec.get("n", 0)) + 1
                dust = _RD_LV[lv][3]
                _mi_data()["dust"] += dust
                _mi_add("win")
            _pg_save()
            if not _rd_result(screen, res, tm, tb, a, kind, lv, best, dust):
                break


_rd_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _rd_pgclean_prev(s)
    r = s.get("raid") if isinstance(s.get("raid"), dict) else {}
    out["raid"] = {k: _bk_int(r.get(k), 1, 9999, 1) for k in [a + ":" + b for a in _RD_BOSS for b in _RD_LV] + ["n"] if r.get(k)}
    return out


# ---------------- 온라인 협동 (방 모드 8번째 = comp 7): 친구 + 나 + AI 한 명 ----------------
_rd_draw_prev = World.draw


def _rd_draw(self, *a, **k):
    r = _rd_draw_prev(self, *a, **k)
    if self.__dict__.get("_rd_net") and self.state != "match_over":
        try:
            sc = getattr(self, "_real_screen", None) or self.screen
            _rd_hud(sc, self, self.time, self._rd["t0"])
            e = self._rd["end"]
            if e is not None:
                _ui_for_screen().text(sc, _vs_title(self, e[0]) if self.__dict__.get("_im") else "모두 쓰러졌어요" if self.__dict__.get("_sv") else "레이드 성공!" if e[0] == 0 else "레이드 실패", (WIDTH // 2, int(HEIGHT * 0.40)), 120, (255, 228, 120) if e[0] == 0 else (255, 140, 140), center=True)
        except Exception:
            pass
    return r


World.draw = _rd_draw
_rd_over_prev = _ui95_match_over


def _ui95_match_over(self):
    if self.__dict__.get("_rd") is None:
        return _rd_over_prev(self)
    sc, ui = self.screen, _ui_for_screen()
    c = self.__dict__.get("_mo_surf")
    if c is None:
        c = self._mo_surf = GLASSUI.blurred(sc, None, 16, 0.42)
    sc.blit(c, (0, 0))
    r = self._rd
    win = self.match_winner == 0
    tm = (r["end"] or (0, 0, 0))[2]
    sv = self.__dict__.get("_sv")
    ui.text(sc, "물결 %d번 막음" % (r["sv"]["n"] - 1) if sv else _vs_title(self, self.match_winner) if self.__dict__.get("_im") else "레이드 성공!" if win else "아쉬워요", (WIDTH // 2, 70), 96, (255, 228, 120) if win else (255, 170, 160), center=True)
    ui.text(sc, "처치 %d   ·   둘이서 최고 %d" % (r["sv"]["kill"], max(int(_sv_rec().get("duo", 0) or 0), r["sv"]["n"] - 1)) if sv else "%s · %s  ·  %s" % (_RD_BOSS[r["kind"]][0], "보스 러시 %d/5" % r["rush"] if r.get("rn") else "보스 대결" if self.__dict__.get("_im") else _RD_LV[r["lv"]][0], "%d분 %02d초" % (tm // 60, tm % 60) if win else "보스 체력 %d%% 남음" % max(1, math.ceil(100 * r["boss"].hp / r["boss"].max_hp))),
            (WIDTH // 2, 206), 36, (226, 232, 250), center=True)
    me = _rd_me(self)
    mx = max([1.0] + [p.damage_dealt for p in self._rd_party])
    for i, p in enumerate(sorted(self._rd_party, key=lambda q: -q.damage_dealt)):
        q = pygame.Rect(WIDTH // 2 - 480, 300 + i * 170, 960, 150)
        GLASSUI.rect(sc, (62, 78, 150) if p is me else (34, 44, 88), q, border_radius=26, lip=5)
        f = _hero(p.archetype, 126) or _v100_face(p.archetype, 96, False)
        sc.blit(f, f.get_rect(midbottom=(q.x + 84, q.bottom - 10)))
        ui.text(sc, _tl_name(p.archetype) + ("  (나)" if p is me else "  (친구)" if p.is_human else "  (AI)"), (q.x + 176, q.y + 26), 34, (255, 255, 255))
        GLASSUI.bar(sc, pygame.Rect(q.x + 176, q.y + 92, 500, 24), p.damage_dealt / mx, (110, 190, 255) if p is me else (130, 140, 190))
        ui.text(sc, "{:,}".format(int(p.damage_dealt)), (q.right - 130, q.y + 28), 38, (255, 255, 255), center=True)
        ui.text(sc, "쓰러짐 %d" % p.deaths, (q.right - 130, q.y + 92), 26, (190, 200, 226), center=True, bold=False)
    ui.text(sc, "잠시 뒤 같은 방으로 돌아가요", (WIDTH // 2, HEIGHT - 120), 30, (200, 208, 236), center=True, bold=False)


_rd_team_prev = _mi_team


def _mi_team(w):
    return 0 if w.__dict__.get("_rd") is not None else _rd_team_prev(w)


def _rd_setup(screen, sess, what="raid"):
    """둘이 같이 보는 준비 화면: 방장은 보스·난이도, 각자 캐릭터. 반환 (내 캐릭터, 친구 캐릭터, 보스, 난이도) / None"""
    C = NETPLAY.COMP
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    host = bool(sess.host)
    R0 = random.Random()                                                          # 카드 섞기는 기기마다 달라도 됨 (고른 결과만 주고받음)
    ids = [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random")]
    first = [a for a in list(_ux_fav() or []) + list(_ux_recent() or []) if a in ids]

    def deal():
        L = list(dict.fromkeys(first))[:6]
        rest = [a for a in ids if a not in L]
        R0.shuffle(rest)
        return (L + rest)[:12]
    cards = deal()
    raid = what == "raid"
    OPT = {k: (v[0], v[2]) for k, v in _RD_BOSS.items()} if raid else _CO_MODE            # 윗줄: 보스 또는 모드
    LVS = dict(_RD_LV, rush=_RN_LV, surv=("서바이벌",), vs=("보스 대결",)) if raid else _CO_LV
    st = {"a": None, "k": R0.choice(list(OPT)), "l": "norm" if raid else "plain", "ok": False, "r": int(sess.epoch)}
    ot = {}
    t0 = _bs_time.time()
    sent = 0.0
    fin = None
    G = [pygame.Rect(70 + (i % 6) * 308, 470 + (i // 6) * 200, 292, 184) for i in range(12)]
    BR = [(k, pygame.Rect(70 + i * (162 if raid else 262), 180, 155 if raid else 250, 150)) for i, k in enumerate(OPT)]
    LR = [(k, pygame.Rect((1050 if raid else 1150) + (i * 146 if raid and i < 3 else (i - 3) * 219 if raid else i * 266), (180 + i // 3 * 80) if raid else 210, (138 if i < 3 else 211) if raid else 250, 70 if raid else 90)) for i, k in enumerate(LVS)]
    mix = pygame.Rect(70, 890, 330, 100)
    go = pygame.Rect(1370, 890, 540, 100)
    while True:
        clk.tick(60)
        now = _bs_time.time()
        left = 45.0 - (now - t0)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                return None
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and not st["ok"]:
                for a, r in zip(cards, G):
                    if r.collidepoint(ev.pos):
                        st["a"] = a
                        _sfx("pick", 0.8)
                if host:
                    for k, r in BR:
                        if r.collidepoint(ev.pos):
                            st["k"] = k
                    for k, r in LR:
                        if r.collidepoint(ev.pos):
                            st["l"] = k
                if mix.collidepoint(ev.pos):
                    first = [st["a"]] if st["a"] else []
                    cards = deal()
                if go.collidepoint(ev.pos) and st["a"]:
                    st["ok"] = True
                    _sfx("step_ok", 1.0)
        if left <= 0 and not st["ok"]:
            st["a"] = st["a"] or cards[0]
            st["ok"] = True
        if now - sent > 0.3:
            sent = now
            sess._tx(b"L", _sj.dumps(st).encode("utf-8"), True)
        C.keepalive()
        C._drain()
        if isinstance(C.lo, dict):
            o = C.lo
            if o.get("r") == st["r"] and (o.get("a") in ids or o.get("a") is None):      # 지난 판에서 늦게 온 것은 버림
                ot = o
        if sess.closed_reason:
            NETPLAY.notice(screen, _ui_font_big(28), sess.closed_reason)
            return None
        if st["ok"] and ot.get("ok") and ot.get("a") in ids and fin is None:
            fin = now
        if fin is not None and now - fin > 0.9:                                    # 내 마지막 상태가 확실히 갔을 때
            for _ in range(3):
                sess._tx(b"L", _sj.dumps(st).encode("utf-8"), True)
                _bs_time.sleep(0.02)
            h = st if host else ot
            k, l = h.get("k"), h.get("l")
            return st["a"], ot["a"], k if k in OPT else list(OPT)[0], l if l in LVS else ("norm" if raid else "plain")
        view = st if host else {**st, "k": ot.get("k") if ot.get("k") in OPT else st["k"], "l": ot.get("l") if ot.get("l") in LVS else st["l"]}
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "협동 레이드" if raid else "협동 3대3", (WIDTH // 2, 30), 68, (255, 255, 255), center=True)
        ui.text(screen, ("보스" if raid else "모드") + ("" if host else " (방장이 골라요)"), (70, 130), 28, (196, 204, 230), bold=False)
        for k, r in BR:
            on = view["k"] == k
            nm, col = OPT[k]
            screen.blit(GLASSUI.slab(r.w, r.h, tuple(int(c * (0.7 if on else 0.32)) for c in col), 235, 30, 6, glow=col if on else None), r.topleft)
            if raid:
                im = _RD_ART.get((k, "sm"))
                if im is None:
                    im = _RD_ART[(k, "sm")] = pygame.transform.smoothscale(_rd_art(k, 0), (102, 107))
                screen.blit(im, im.get_rect(midtop=(r.centerx, r.y + 4)))
                ui.text(screen, nm, (r.centerx, r.y + 114), 21, (255, 255, 255), center=True)
            else:
                import dynui as _dy
                b = pygame.Rect(0, 0, 66, 66)
                b.center = (r.centerx, r.y + 54)
                _dy._ic(screen, "m_" + ("knockout" if k == "default" else k), b, now)
                ui.text(screen, nm, (r.centerx, r.y + 96), 30, (255, 255, 255), center=True)
        for k, r in LR:
            ui.button(screen, r, LVS[k][0], "rs_l" + k, (240, 130, 60) if view["l"] == k else (52, 56, 90), size=30)
        ui.text(screen, "보스 다섯과 잇달아 싸워요. 사이마다 발판을 밟아 팀 능력을 골라요 (보스 순서는 랜덤)" if raid and view["l"] == "rush" else "둘이서 괴물 떼를 막아요. 쓰러져도 이번 물결을 막으면 돌아와요" if raid and view["l"] == "surv" else "친구끼리 대결! 이번 보스는 %s. 보스가 고른 브롤러는 AI로 도전자 편에 서요 (판마다 번갈아 보스)" % ("나" if (sess.epoch % 2 == 0) == host else "친구") if raid and view["l"] == "vs" else _RD_BOSS[view["k"]][1] if raid else "친구와 한 팀! AI 한 명을 더해 AI 셋과 싸워요 · 2번 먼저 이기면 승리" + (" · 규칙 카드 2장은 시작할 때 나와요" if view["l"] == "rule" else ""), (70, 346), 26, (222, 228, 250), bold=False)
        ui.text(screen, "내 브롤러" + (" · " + _tl_name(st["a"]) if st["a"] else " · 하나를 고르세요"), (70, 414), 32, (255, 232, 150))
        fr = ot.get("a")
        ui.text(screen, "친구: " + ((_tl_name(fr) if fr else "고르는 중") + ("  (준비 완료)" if ot.get("ok") else "")), (1370, 414), 32, (150, 255, 190) if ot.get("ok") else (200, 208, 236))
        for i, (a, r) in enumerate(zip(cards, G)):
            on = st["a"] == a
            screen.blit(GLASSUI.slab(r.w, r.h, (90, 110, 230) if on else (38, 36, 100), 235 if on else 180, 28, 0, glow=(255, 236, 160) if on else None), r.topleft)
            f = _hero(a, 124) or _v100_face(a, 92, False)
            screen.blit(f, f.get_rect(midbottom=(r.centerx, r.y + 134)))
            t = _ui_font_big(26).render(_tl_name(a), True, (255, 255, 255))
            if t.get_width() > r.w - 20:
                t = pygame.transform.smoothscale(t, (r.w - 20, t.get_height() * (r.w - 20) // t.get_width()))
            screen.blit(t, t.get_rect(midtop=(r.centerx, r.y + 140)))
        ui.button(screen, mix, "카드 섞기", "rs_mix", (74, 78, 104), enabled=not st["ok"], size=34)
        ui.button(screen, go, "친구를 기다리는 중" if st["ok"] else "준비 (%d초)" % max(0, math.ceil(left)), "rs_go", (49, 130, 246), enabled=bool(st["a"]) and not st["ok"], size=42)
        q = _SK_DESC.get(st["a"]) if st["a"] else None
        if q:
            _dm_line(ui, screen, 430, 894, "Q", q[0], 26, 900)
            _dm_line(ui, screen, 430, 944, "E", q[1], 26, 900)
        ui.draw_toasts(screen)
        pygame.display.flip()


def run_raid_online(screen, font, kc, sess):
    """방에서 시작한 협동 레이드 한 판. 끝나면 같은 방으로"""
    random.seed(sess.seed)
    NETPLAY.COMP = NETPLAY.CompNet(sess)
    q = _rd_setup(screen, sess)
    NETPLAY.COMP = None
    if q is None:
        sess.close()
        return
    mine, his, kind, lv = q
    a, b = (mine, his) if sess.host else (his, mine)
    random.seed(sess.seed ^ 0x7A1D)
    if a == b:                                                                    # 같은 캐릭터면 둘째는 능력이 헷갈리지 않게 그대로 둠 (이름표로 구분)
        pass
    if lv == "surv":
        return _run_surv_duo(screen, font, kc, sess, a, b, mine)
    if lv == "vs":
        return _run_vs(screen, font, kc, sess, a, b, mine, kind)
    rush = lv == "rush"
    if rush:
        lv = "norm"
        od = list(_RD_BOSS)
        random.shuffle(od)
        kind = od[0]
    w, h, B = _rd_world(screen, font, kc, a, kind, lv, mate=b)
    w._rd_net = True
    if rush:
        _rn_start(w, od[:_RS_STAGES], sess.seed & 0xFFFFF)
    sess.intro_until = 0                                                      # VS 화면 없이 바로 시작 (두 기기 모두 첫 틱 전)
    clk = pygame.time.Clock()
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    _bs_music("clutch")
    try:
        while NETPLAY.run_frame(sess, w, screen, font, clk) == "run":
            pass
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()
    e = w._rd["end"]
    if e is not None and rush:
        n = _RS_STAGES if e[0] == 0 else w._rd["rush"] - 1
        rec = _rd_rec()
        if n > int(rec.get("rs", 0) or 0):
            rec["rs"] = n
        d = 12 * n + (80 if e[0] == 0 else 0)
        _mi_data()["dust"] += d
        _ml_gain(mine, 25 + 25 * n)
        _mi_say("보스 %d마리  ·  별가루 +%d" % (n, d))
        if e[0] == 0:
            _ac_add("coop5")
        _ac_check()
        _pg_save()
    elif e is not None:
        _ml_gain(mine, 70 if e[0] == 0 else 25)
        if e[0] == 0:
            rec = _rd_rec()
            key = kind + ":" + lv
            if not rec.get(key) or e[2] < rec[key]:
                rec[key] = int(e[2])
            rec["n"] = int(rec.get("n", 0) or 0) + 1
            _mi_data()["dust"] += _RD_LV[lv][3]
            _mi_say("레이드 성공!  ·  별가루 +%d" % _RD_LV[lv][3])
            _ac_add("coop5")
            _ac_check()
        _pg_save()
    if getattr(sess, "rematch_ok", False):
        sess.rematch_ok = False
        _REMATCH[0] = sess


def _rd_menu_card(ui, sc, r, lab, k, now):
    """메인 화면 오른쪽 위의 반쪽 카드 둘 (탑 · 레이드)"""
    import dynui as _dy
    tint = (240, 150, 50) if lab == "도전의 탑" else (225, 70, 90)
    hv = ui._h(str(k), r)
    sc.blit(GLASSUI.slab(r.w, r.h, tint, 236, 42, 6, glow=(255, 236, 255) if hv > 0.5 else None), r.topleft)
    d = 84
    o = GLASSUI.orb(d, tint)
    c = (r.x + 24 + d // 2, r.y + 24 + d // 2)
    sc.blit(o, o.get_rect(center=c))
    b = pygame.Rect(0, 0, 62, 62)
    b.center = c
    _dy._ic(sc, "tower" if lab == "도전의 탑" else "m_boss", b, now)
    ui.text(sc, lab, (r.x + 24, r.y + 116), 38, (255, 255, 255))
    if lab == "도전의 탑":
        n = _tw_rec()["best"]
        s = "최고 %d층" % n if n else "새 모드"
    else:
        n = int(_rd_rec().get("n", 0) or 0)
        s = "%d번 성공" % n if n else "새 모드"
    ui.text(sc, s, (r.x + 122, r.y + 50), 25, (255, 244, 226), bold=False)


def _safe_run(fn, screen, font, *a):
    """새 모드에서 오류가 나도 게임이 꺼지지 않고 메뉴로 돌아오게"""
    try:
        return fn(screen, font, *a)
    except Exception:
        import traceback
        tb = traceback.format_exc()
        TOUCHUI.in_match = False
        TOUCHUI.release_all()
        try:
            sv = save_crash_log(tb)
        except Exception:
            sv = ""
        try:
            show_crash_warning(screen, font, tb, auto_saved_path=sv)
        except Exception:
            print(tb)
        _bs_music("menu")
