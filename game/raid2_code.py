# ======================= V120: 새 레이드 보스 둘 — 심해 크라켄 · 시간의 지배자 =======================
_RD_BOSS["kraken"] = ("심해 크라켄", "촉수가 솟고 소용돌이가 끌어당겨요. 가운데로 끌려가지 마세요", (40, 180, 190))
_RD_BOSS["clock"] = ("시간의 지배자", "시곗바늘이 돌고 네 칸이 차례로 터져요. 안전한 칸의 순서를 외우세요", (236, 190, 80))
_rd_art_prev = _rd_art


def _rd_art(kind, ph=0):
    if kind not in ("kraken", "clock") or (kind, ph) in _RD_ART:
        return _rd_art_prev(kind, ph)
    S, W, H = 4, 220, 230
    s = pygame.Surface((W * S, H * S), pygame.SRCALPHA)
    C = lambda c, x, y, r, w=0: pygame.draw.circle(s, c, (x * S, y * S), r * S, int(w * S))
    PO = lambda c, *q: pygame.draw.polygon(s, c, [(x * S, y * S) for x, y in q])
    EL = lambda c, x, y, w, h: pygame.draw.ellipse(s, c, ((x - w / 2) * S, (y - h / 2) * S, w * S, h * S))
    LN = lambda c, a, b, w: (pygame.draw.line(s, c, (a[0] * S, a[1] * S), (b[0] * S, b[1] * S), int(w * S)), C(c, a[0], a[1], w / 2), C(c, b[0], b[1], w / 2))
    if kind == "kraken":
        c1, c2, c3 = ((36, 150, 160), (60, 110, 190), (190, 60, 90))[ph], ((20, 88, 104), (34, 62, 126), (112, 28, 58))[ph], ((130, 232, 224), (160, 200, 255), (255, 170, 160))[ph]
        for i in (0, 7, 1, 6, 2, 5, 3, 4):                                         # 다리 여덟: 굵은 데서 가는 데로
            sg = -1 if i < 4 else 1
            j = i if i < 4 else 7 - i
            x, y, a = 110 + sg * (46 - j * 11), 138, 90 - sg * (52 - j * 15)
            for q in range(26):
                r = 13.5 * (1 - q / 27.0) + 1.5
                C(c2, x, y, r + 1.6)
                C(c1, x, y, r)
                if q % 4 == 1 and r > 4:
                    C(c3, x - sg * r * 0.45, y + r * 0.3, r * 0.30)
                x += math.cos(math.radians(a)) * 4.1
                y += math.sin(math.radians(a)) * 4.1
                a += sg * (-(3.0 + j) if q < 12 else 11 + j * 2)
        EL(c2, 110, 78, 136, 150)
        EL(c1, 110, 75, 126, 140)
        EL(tuple(int(v * 0.6 + w_ * 0.4) for v, w_ in zip(c1, c3)), 88, 44, 44, 40)
        for x, y, r in ((142, 34, 9), (156, 58, 6), (126, 22, 5), (72, 84, 5)):
            C(c2, x, y, r); C(c3, x, y, r * 0.5)
        for sg in (-1, 1):                                                          # 눈
            C(c2, 110 + sg * 30, 92, 21)
            C((255, 246, 200), 110 + sg * 30, 92, 17)
            C((255, 190, 50) if ph < 2 else (255, 80, 50), 110 + sg * 28, 94, 11)
            EL((14, 18, 34), 110 + sg * 28, 94, 5, 17)
            C((255, 255, 255), 110 + sg * 30 - 5, 86, 3.4)
            PO(c2, (110 + sg * 8, 80), (110 + sg * 52, 64), (110 + sg * 52, 76), (110 + sg * 10, 90))
        PO((30, 24, 40), (98, 122), (122, 122), (110, 142))
        PO((236, 200, 120), (100, 122), (120, 122), (110, 134))
    else:
        c1, c2 = ((255, 214, 96), (120, 210, 255), (255, 104, 90))[ph], ((150, 104, 30), (40, 92, 150), (140, 34, 40))[ph]
        dk, md = (30, 26, 58), (58, 50, 106)
        PO(dk, (110, 90), (170, 124), (196, 214), (166, 202), (144, 224), (110, 206), (76, 224), (54, 202), (24, 214), (50, 124))
        PO(md, (110, 96), (158, 128), (174, 194), (146, 190), (110, 200), (74, 190), (46, 194), (62, 128))
        PO(c2, (100, 140), (120, 140), (126, 204), (110, 210), (94, 204))
        for sg in (-1, 1):                                                          # 톱니 어깨와 손
            for i in range(8):
                a = math.radians(i * 45)
                C(c2, 110 + sg * 66 + math.cos(a) * 19, 122 + math.sin(a) * 19, 6)
            C(c2, 110 + sg * 66, 122, 19); C(c1, 110 + sg * 66, 122, 13); C(dk, 110 + sg * 66, 122, 5)
            C((236, 226, 246), 110 + sg * 84, 166, 11)
        for i in range(12):                                                         # 왕관처럼 두른 톱니
            a = math.radians(i * 30)
            q = (110 + math.cos(a) * 66, 70 + math.sin(a) * 66)
            C(c2, q[0], q[1], 8)
        C(c2, 110, 70, 65); C(c1, 110, 70, 60); C((250, 246, 232) if ph < 2 else (62, 18, 32), 110, 70, 50)
        ink = (52, 40, 80) if ph < 2 else (255, 170, 140)
        for i in range(12):
            a = math.radians(i * 30)
            u = 40 if i % 3 else 36
            LN(ink, (110 + math.cos(a) * u, 70 + math.sin(a) * u), (110 + math.cos(a) * 45, 70 + math.sin(a) * 45), 3 if i % 3 else 5)
        for sg in (-1, 1):                                                          # 문자판 위의 눈
            PO(ink, (110 + sg * 8, 64), (110 + sg * 32, 54), (110 + sg * 30, 70), (110 + sg * 14, 74))
            C(c1, 110 + sg * 21, 65, 4)
        PO(ink, (92, 90), (128, 90), (122, 98), (98, 98))
        LN(c2, (110, 78), (110, 38), 5); LN(c2, (110, 78), (138, 84), 4); C(c1, 110, 78, 6)
        PO(c1, (88, 12), (84, -2 + 4), (98, 8), (110, 0), (122, 8), (136, 2), (132, 12))
    im = pygame.transform.smoothscale(s, (W, H))
    _RD_ART[(kind, ph)] = im
    h = im.copy()
    h.fill((90, 90, 90, 0), special_flags=pygame.BLEND_RGBA_ADD)
    _RD_ART[(kind, ph, "hit")] = h
    return im


# ---------------- 크라켄 ----------------
def _pt_tent(w, B, ph):
    for k in range(2 + ph):
        _rd_later(w, 1.0 * k, "tent")
    return 1.0 * (2 + ph) + 0.6


@_rd_step
def _st_tent(w, B, ph):
    """가장 가까운 벽에서 촉수가 솟아 선수를 내리침"""
    for p in _rd_team(w):
        q = p.pos + p.vel * 0.2
        s = min((vec2(q.x, 50), vec2(q.x, HEIGHT - 50), vec2(50, q.y), vec2(WIDTH - 50, q.y)), key=lambda v: (v - q).length_squared()) + vec2(random.uniform(-130, 130), random.uniform(-130, 130))
        d = q - s
        d = d.normalize() if d.length_squared() > 1 else vec2(0, 1)
        _rd_tele(w, "line", s, 0.95, 0.24, d=d, len=640.0, w=104, art="tent")


def _pt_pool(w, B, ph):
    c = vec2(WIDTH / 2 + random.uniform(-260, 260), HEIGHT / 2 + random.uniform(-90, 90))
    T = 3.0
    w._rd["pull"] = [c, w.time, w.time + T, 105.0 + 18.0 * ph]
    w._rd["msg"] = ("끌려가지 마세요!", w.time)
    _rd_tele(w, "circle", c, T, 0.50, r=250, art="pool")
    for k in range(1 + ph):
        _rd_later(w, 0.7 + 0.75 * k, "tent")
    _sfx("dash", 0.9)
    return T + 0.4


def _pt_bubble(w, B, ph):
    n = 6 + ph
    a0 = random.uniform(0, 360)
    for k in range(2):
        for i in range(n):
            d = vec2(1, 0).rotate(a0 + (i + 0.5 * k) * 360.0 / n)
            _rd_later(w, 0.9 * k, "bub", d)
    return 3.0


@_rd_step
def _st_bub(w, B, ph, d):
    p0 = B.pos + d * 70
    sp, T = 210.0, 1.5
    _rd_shot(w, d, sp, 0.16, r=25, pos=p0, life=T, col=(150, 236, 240))
    _rd_later(w, T, "pop", p0 + d * sp * T)


@_rd_step
def _st_pop(w, B, ph, q):
    if not (40 < q.x < WIDTH - 40 and 40 < q.y < HEIGHT - 40):
        return
    n = 5 + ph
    for i in range(n):
        _rd_shot(w, vec2(1, 0).rotate(i * 360.0 / n + q.x), 260, 0.09, r=9, pos=q, life=1.6, col=(190, 250, 255))


def _pt_wave(w, B, ph):
    """큰 물결: 한쪽에서 밀려오고 틈으로만 지나갈 수 있음"""
    for k in range(1 + (ph >= 2)):
        g = random.uniform(230, HEIGHT - 230)
        rev = random.random() < 0.5
        for i in range(11):
            _rd_later(w, 2.0 * k + 0.13 * i, "wave", 10 - i if rev else i, g)
    w._rd["msg"] = ("틈으로!", w.time)
    return 2.0 * (1 + (ph >= 2)) + 1.6


@_rd_step
def _st_wave(w, B, ph, i, g):
    cw = WIDTH / 11.0
    x = (i + 0.5) * cw
    hf = 118 - 8 * ph
    for a, b in ((50, g - hf), (g + hf, HEIGHT - 50)):
        if b - a > 20:
            _rd_tele(w, "line", vec2(x, a), 1.35, 0.26, d=vec2(0, 1), len=b - a, w=cw * 0.98, art="wave")


# ---------------- 시간의 지배자 ----------------
def _pt_hand(w, B, ph):
    """시곗바늘: 한 방향으로 도는 막대"""
    a0, sg = random.uniform(0, 360), random.choice((-1, 1))
    c = vec2(B.pos)
    n = 16
    for i in range(n):
        _rd_later(w, 0.24 * i, "hand", c, a0 + sg * 11.0 * i)
    w._rd["hold"] = w.time + 0.24 * n + 0.7
    return 0.24 * n + 0.8


@_rd_step
def _st_hand(w, B, ph, c, a):
    for k in range(2 if ph < 2 else 3):
        _rd_tele(w, "line", c, 0.75, 0.17, d=vec2(1, 0).rotate(a + k * 360.0 / (2 if ph < 2 else 3)), len=1500 if k == 0 else 620, w=62, beam=True)


def _pt_echo(w, B, ph):
    n = 7 + ph
    for i in range(n):
        _rd_later(w, 0.42 * i, "echo", 0)
    w._rd["trail"] = []
    if ph >= 1:                                                                   # 되감기: 찍힌 자리가 거꾸로 한 번 더
        _rd_later(w, 0.42 * n + 0.8, "rew")
    w._rd["msg"] = ("멈추지 마세요!", w.time)
    return 0.42 * n + (3.0 if ph >= 1 else 0.9)


@_rd_step
def _st_echo(w, B, ph, _z):
    for p in _rd_team(w):
        _rd_tele(w, "circle", p.pos, 0.85, 0.17, r=88)
        w._rd.setdefault("trail", []).append(vec2(p.pos))


@_rd_step
def _st_rew(w, B, ph):
    L = list(reversed(w._rd.get("trail") or []))[:27]
    w._rd["trail"] = []
    w._rd["msg"] = ("되감기!", w.time)
    for i, q in enumerate(L):
        _rd_later(w, 0.055 * i, "rew1", q)


@_rd_step
def _st_rew1(w, B, ph, q):
    _rd_tele(w, "circle", q, 0.9, 0.17, r=88)


def _rd_qrect(i):
    return vec2((i % 2) * WIDTH / 2, (i // 2) * HEIGHT / 2)


def _pt_quad(w, B, ph):
    """안전한 칸의 순서를 먼저 보여 주고, 그 순서대로 나머지 칸이 터짐"""
    n = 2 + ph
    L = []
    for _ in range(n):
        L.append(random.choice([i for i in range(4) if not L or i != L[-1]]))
    sh = 1.6 + 0.5 * n
    w._rd["quad"] = [L, w.time, w.time + sh, w.time + sh + 1.45 * n]
    w._rd["msg"] = ("안전한 칸 순서를 외우세요!", w.time)
    for k, i in enumerate(L):
        _rd_later(w, sh + 1.45 * k - 0.15, "quad", i)
    w._rd["hold"] = w.time + sh + 1.45 * n
    return sh + 1.45 * n + 0.9


@_rd_step
def _st_quad(w, B, ph, safe):
    for i in range(4):
        if i != safe:
            _rd_tele(w, "line", _rd_qrect(i) + vec2(0, HEIGHT / 4), 1.3, 0.34, d=vec2(1, 0), len=WIDTH / 2, w=HEIGHT / 2, quad=safe)


_RD_SET["kraken"] = ((_pt_tent, _pt_bubble), (_pt_tent, _pt_bubble, _pt_pool), (_pt_tent, _pt_bubble, _pt_pool, _pt_wave))
_RD_SET["clock"] = ((_pt_hand, _pt_echo), (_pt_hand, _pt_echo, _pt_quad), (_pt_hand, _pt_echo, _pt_quad, _pt_wall))
_rd_tick_prev = _rd_tick


def _rd_push(w, p, q):
    if not w.grid.blocked(int(q.x // TILE), int(q.y // TILE)):
        p.pos = vec2(q)


def _rd_tick(w, dt):
    r, t = w._rd, w.time
    ph0 = r["ph"]
    if t < r.get("hold", -1.0) and r["boss"].alive:                              # 바늘·순서 기믹 동안은 보스가 제자리
        keep = vec2(r["pos"])
        _rd_tick_prev(w, dt)
        if r["mv"] is None:
            r["pos"] = keep
            r["boss"].pos = vec2(keep)
    else:
        _rd_tick_prev(w, dt)
    if r["ph"] != ph0 or not r["boss"].alive:                                     # 단계가 바뀌면 걸려 있던 기믹도 끝
        r["pull"] = r["quad"] = None
        r["hold"] = -1.0
        r["trail"] = []
    pl = r.get("pull")
    if pl:
        if t >= pl[2]:
            r["pull"] = None
        else:
            for p in _rd_team(w):
                d = pl[0] - p.pos
                L = d.length()
                if L > 12 and t >= getattr(p, "shield_until", 0.0):
                    _rd_push(w, p, p.pos + d * (pl[3] * min(1.0, 700.0 / max(L, 1.0)) * dt / L))
                if (not p.is_human or getattr(p, "net_ai", False)) and L < 420:     # AI 팀원은 버팀
                    _rd_push(w, p, p.pos - d * (p.speed * 0.95 * dt / max(L, 1.0)))
    qd = r.get("quad")
    if qd:
        if t >= qd[3]:
            r["quad"] = None
        else:
            sf = next((g["quad"] for g in r["tg"] if "quad" in g), None)
            sf = qd[0][0] if sf is None and t > qd[2] - 0.8 else sf
            if sf is not None:
                c = vec2(WIDTH / 2 + (150 if sf % 2 else -150), HEIGHT / 2 + (130 if sf // 2 else -130))
                for p in _rd_team(w):
                    if p.is_human and not getattr(p, "net_ai", False):
                        continue
                    if not ((p.pos.x > WIDTH / 2 + 40) == bool(sf % 2) and (p.pos.y > HEIGHT / 2 + 40) == bool(sf // 2)) or abs(p.pos.x - WIDTH / 2) < 40 or abs(p.pos.y - HEIGHT / 2) < 40:
                        d = c - p.pos
                        if d.length() > 6:
                            _rd_push(w, p, p.pos + d.normalize() * (p.speed * 1.1 * dt))


_RD2_F = {}
_rd2_nfx_prev = _nfx_draw


def _nfx_draw(w):
    _rd2_nfx_prev(w)
    r = w.__dict__.get("_rd")
    if r is None or r["kind"] not in ("kraken", "clock"):
        return
    sc, t = w.screen, w.time
    if r["kind"] == "kraken":
        pl = r.get("pull")
        if pl:
            c = pl[0]
            for k in range(5):                                                      # 빨려 들어가는 물결
                u = ((t * 0.7 + k / 5.0) % 1.0)
                R = 560 * (1 - u) + 30
                a = t * 3.2 + k * 1.9
                for j in range(3):
                    b0 = a + j * 2.094
                    pts = [c + vec2(math.cos(b0 + m * 0.13), math.sin(b0 + m * 0.13)) * (R - m * 5) for m in range(8)]
                    pygame.draw.lines(sc, (110, 226, 236) if k % 2 else (60, 150, 200), False, pts, 3 + int(5 * u))
        for g in w.__dict__.get("_rd_done", []):
            u = (t - g["done"]) / 0.28
            if g.get("art") == "tent" and u < 1:                                     # 내리친 촉수
                n = vec2(-g["d"].y, g["d"].x)
                L = g["len"] * min(1.0, 0.55 + u * 0.9)
                for i in range(26):
                    q = g["p"] + g["d"] * (L * i / 25.0) + n * (math.sin(i * 0.55 + u * 5) * 16)
                    R = int(44 * (1 - i / 30.0)) + 4
                    pygame.draw.circle(sc, (20, 88, 104), q, R + 4)
                    pygame.draw.circle(sc, (40, 160, 168), q, R)
                    if i % 3 == 1:
                        pygame.draw.circle(sc, (140, 236, 226), q - n * R * 0.45, max(3, R // 4))
            elif g.get("art") == "wave" and u < 1:
                a, b = g["p"], g["p"] + g["d"] * g["len"]
                for i in range(int(g["len"] // 60) + 1):
                    y = a.y + i * 60
                    if y < b.y:
                        pygame.draw.circle(sc, (220, 250, 255), (int(a.x + math.sin(i * 2.1 + t * 9) * g["w"] * 0.3), int(y)), int(26 * (1 - u)) + 3)
    else:
        qd = r.get("quad")
        if qd:
            fs = _RD2_F.get("f") or _RD2_F.setdefault("f", {})
            for i in range(4):
                c = _rd_qrect(i) + vec2(WIDTH / 4, HEIGHT / 4)
                ns = [k + 1 for k, q in enumerate(qd[0]) if q == i]
                if t < qd[2]:                                                       # 순서 보여 주기: 차례로 켜짐
                    ns = [k for k in ns if t - qd[1] > 0.35 * (k - 1) + 0.15]
                    if not ns:
                        continue
                    s = " · ".join(str(k) for k in ns)
                    im = fs.get(s)
                    if im is None:
                        im = fs[s] = _ui_font_big(150).render(s, True, (130, 255, 180))
                    pygame.draw.circle(sc, (18, 40, 40), c, 128)
                    pygame.draw.circle(sc, (130, 255, 180), c, 128, 7)
                    if im.get_width() > 210:
                        im = fs[s] = pygame.transform.smoothscale(im, (210, im.get_height() * 210 // im.get_width()))
                    sc.blit(im, im.get_rect(center=c))
        for g in r["tg"]:
            if g.get("beam") and g["k"] == "line" and g["len"] > 500:                # 시곗바늘 끝 화살촉
                q = g["p"] + g["d"] * 190
                n = vec2(-g["d"].y, g["d"].x)
                pygame.draw.polygon(sc, (255, 220, 120), [q + g["d"] * 44, q + n * 20, q - n * 20])
