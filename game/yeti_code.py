# ======================= V137: 여섯째 레이드 보스 — 눈보라 설인 (레이드 · 보스 러시 · 내가 보스 · 온라인 보스 대결에 모두 나옴) =======================
_RD_BOSS["yeti"] = ("눈보라 설인", "눈덩이가 굴러와요. '멈춰!'가 뜨면 움직이지 마세요", (120, 190, 255))
_FL_BOSS["yeti"] = "snow"
_FL_WALL["snow"] = ((40, 50, 74), (46, 56, 82), (150, 172, 206), (82, 98, 132), (230, 242, 255))


def _pt_roll(w, B, ph):
    for k in range(2 + ph):
        _rd_later(w, 0.85 * k, "roll")
    return 0.85 * (2 + ph) + 1.0


@_rd_step
def _st_roll(w, B, ph):
    """벽에서 벽까지 굴러가는 큰 눈덩이"""
    p = _rd_target(w)
    if p is None:
        return
    d = p.pos + p.vel * 0.25 - B.pos
    d = d.normalize() if d.length_squared() > 1 else vec2(1, 0)
    _rd_tele(w, "line", vec2(B.pos), 0.95, 0.27, d=d, len=2100.0, w=150, kb=True, art="roll")


def _pt_icicle(w, B, ph):
    for k in range(3 + ph):
        _rd_later(w, 0.6 * k, "icicle")
    return 0.6 * (3 + ph) + 1.1


@_rd_step
def _st_icicle(w, B, ph):
    """고드름: 떨어진 자리는 6초 동안 얼음판이 되어 느려짐"""
    L = [p.pos + p.vel * 0.3 for p in _rd_team(w)] + [vec2(random.uniform(130, WIDTH - 130), random.uniform(150, HEIGHT - 150)) for _ in range(3 + ph)]
    for q in L:
        _rd_tele(w, "circle", q, 0.95, 0.20, r=84, art="ice")


def _pt_breath(w, B, ph):
    t = _rd_target(w)
    a = 0.0 if t is None else math.degrees(math.atan2(t.pos.y - B.pos.y, t.pos.x - B.pos.x))
    sg = random.choice((-1, 1))
    n = 4 + ph
    for i in range(n):
        _rd_later(w, 0.38 * i, "breath", a + sg * 34 * (i - (n - 1) / 2.0))
    return 0.38 * n + 1.1


@_rd_step
def _st_breath(w, B, ph, a):
    _rd_tele(w, "cone", vec2(B.pos), 0.85, 0.19, d=vec2(1, 0).rotate(a), r=560 + 30 * ph, a=0.34, art="breath")


def _pt_still(w, B, ph):
    """얼음 땡: 숫자가 0이 되는 순간 움직이고 있으면 얼어붙음"""
    T = 2.4 - 0.2 * ph
    w._rd["still"] = [w.time, w.time + T]
    w._rd["msg"] = ("0이 되면 멈춰요!", w.time)
    _rd_later(w, T, "still")
    if ph >= 2:
        _rd_later(w, T + 0.5, "icicle")
    return T + 1.0


@_rd_step
def _st_still(w, B, ph):
    w._rd["still"] = None
    bad = 0
    for p in _rd_team(w):
        if p.__dict__.get("_yt_mv", 0.0) > 45.0 and w.time >= getattr(p, "frozen_until", 0.0):
            bad += 1
            _rd_hurt(w, p, 0.34)
            p.frozen_until = max(getattr(p, "frozen_until", 0.0), w.time + 1.1)
            _nfx(w, "ring", vec2(p.pos), 0.5, r0=70, r1=10, c=(150, 220, 255))
    w._rd["msg"] = ("얼음!" if bad else "땡!", w.time)
    w.trigger_shake(8 if bad else 3, 0.2)
    _sfx("boom" if bad else "round", 0.7)


_RD_SET["yeti"] = ((_pt_roll, _pt_icicle), (_pt_roll, _pt_icicle, _pt_breath), (_pt_roll, _pt_icicle, _pt_breath, _pt_still))
_IM_K["yeti"] = (("눈덩이", "_pt_roll", 5.5, "attack"), ("고드름 비", "_pt_icicle", 6.5, "trap"), ("얼음 땡", "_pt_still", 12.0, "cc"))
_yt_tick_prev = _rd_tick


def _rd_tick(w, dt):
    r = w._rd
    if r.get("kind") != "yeti":
        return _yt_tick_prev(w, dt)
    t = w.time
    S = r.get("still")
    for i, p in enumerate(w._rd_party):                                           # 최근 움직임 (순간이동·밀림 포함)
        q = p.__dict__.get("_yt_p")
        v = (p.pos - q).length() / max(dt, 1e-4) if q is not None else 0.0
        p._yt_mv = p.__dict__.get("_yt_mv", 0.0) * 0.82 + min(v, 900.0) * 0.18
        if S is not None and S[1] - t < 0.42 and p.alive and q is not None and (not p.is_human or getattr(p, "net_ai", False)) and i % 3 != int(S[1] * 7) % 3:
            p.pos = vec2(q)                                                        # AI 팀원: 대체로 맞춰 멈추지만 가끔 놓침
        p._yt_p = vec2(p.pos)
    _yt_tick_prev(w, dt)
    ice = r.setdefault("ice", [])
    for g in w.__dict__.get("_rd_done", []):                                      # 방금 떨어진 고드름 자리
        if g.get("art") == "ice" and not g.get("iced") and g.get("done") == t:
            g["iced"] = True
            ice.append([vec2(g["p"]), t + 6.0])
    if ice:
        r["ice"] = ice = [q for q in ice if t < q[1]]
        for p in _rd_team(w):
            if any((p.pos - q[0]).length_squared() < 84 ** 2 for q in ice):
                p.slow_until, p.slow_amount = max(getattr(p, "slow_until", 0.0), t + 0.15), 0.4


_yt_floor_prev = _rd_floor


def _rd_floor(w):
    r, t, sc = w._rd, w.time, w.screen
    if r.get("kind") == "yeti":
        for q, e in r.get("ice") or []:                                            # 얼음판
            f = min(1.0, (e - t) / 0.8)
            pygame.draw.circle(sc, (78, 122, 168), q, int(84 * f))
            pygame.draw.circle(sc, (160, 206, 238), q, int(84 * f), 4)
            for i in range(4):
                v = vec2(52 * f, 0).rotate(i * 97 + q.x)
                pygame.draw.line(sc, (190, 226, 248), q - v * 0.2, q + v, 2)
    _yt_floor_prev(w)
    if r.get("kind") != "yeti":
        return
    for g in r["tg"]:
        a, u = g.get("art"), max(0.0, min(1.0, (t - g["t0"]) / max(0.01, g["t1"] - g["t0"])))
        if a == "ice":                                                             # 떨어지는 고드름
            x, y = g["p"].x, g["p"].y - 640 * (1 - u) ** 1.4
            pygame.draw.polygon(sc, (90, 150, 206), [(x - 24, y - 120), (x + 24, y - 120), (x, y + 8)])
            pygame.draw.polygon(sc, (206, 238, 255), [(x - 16, y - 116), (x + 4, y - 116), (x - 2, y - 14)])
    for g in w.__dict__.get("_rd_done", []):
        u = (t - g["done"]) / 0.28
        if g.get("art") == "roll":                                                 # 굴러가는 눈덩이
            q = g["p"] + g["d"] * (g["len"] * min(1.0, u * 1.1))
            for i in range(5):
                k = q - g["d"] * 70 * i
                pygame.draw.circle(sc, (226, 238, 252), k, max(4, 62 - 12 * i))
            pygame.draw.circle(sc, (168, 192, 224), q, 74)
            pygame.draw.circle(sc, (244, 250, 255), q - vec2(8, 10), 62)
            for i in range(3):
                pygame.draw.arc(sc, (176, 200, 230), (q.x - 50, q.y - 50, 100, 100), u * 20 + i * 2.1, u * 20 + i * 2.1 + 1.0, 6)
        elif g.get("art") == "breath":
            a0 = math.degrees(math.atan2(g["d"].y, g["d"].x))
            for i in range(26):
                z = (i * 0.137 + u * 0.9) % 1.0
                q = g["p"] + vec2(g["r"] * z, 0).rotate(a0 + math.sin(i * 12.9) * math.degrees(g["a"]) * 0.9)
                pygame.draw.circle(sc, (236, 248, 255), q, 3 + (i % 4) * 2)
        elif g.get("art") == "ice":
            for i in range(8):
                v = vec2(1, 0).rotate(45 * i + g["p"].x)
                pygame.draw.line(sc, (224, 244, 255), g["p"] + v * (20 + 60 * u), g["p"] + v * (40 + 86 * u), max(1, int(7 * (1 - u))))
    S = r.get("still")
    if S is not None:                                                             # 얼음 땡: 선수마다 줄어드는 고리와 숫자
        u = max(0.0, min(1.0, (t - S[0]) / (S[1] - S[0])))
        for p in _rd_team(w):
            mv = p.__dict__.get("_yt_mv", 0.0) > 45.0
            c = (255, 110, 110) if mv else (130, 255, 190)
            pygame.draw.circle(sc, c, p.pos, int(44 + 90 * (1 - u)), 6)
            pygame.draw.circle(sc, c, p.pos, 44, 2)


_yt_hud_prev = _rd_hud


def _yt_count(sc, w):
    S = w._rd.get("still") if w._rd.get("kind") == "yeti" else None
    if S is not None:
        _ui_for_screen().text(sc, "%.1f" % max(0.0, S[1] - w.time), (WIDTH // 2, int(HEIGHT * 0.40)), 120, (170, 226, 255), center=True)


def _rd_hud(sc, w, now, t0):
    r = _yt_hud_prev(sc, w, now, t0)
    _yt_count(sc, w)
    return r


_yt_imhud_prev = _im_hud


def _im_hud(sc, w, now, t0):
    r = _yt_imhud_prev(sc, w, now, t0)
    _yt_count(sc, w)
    return r
