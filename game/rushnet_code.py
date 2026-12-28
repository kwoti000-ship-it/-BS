# ======================= V122: 협동 보스 러시 (온라인 협동 레이드의 네 번째 난이도) =======================
# 한 경기장 안에서 보스 다섯이 차례로 나옴. 사이마다 바닥의 발판 셋 중 하나를 둘이 밟아서 능력을 고름 (전부 시뮬 안에서 정해지므로 두 기기가 같음)
_RN_PAD = 125
_RN_LV = ("보스 러시",)


def _rn_ratio(k, n):
    """능력 k 의 레벨이 n 일 때 능력치 배율 (체력, 연사, 속도, 사거리, 쿨타임)"""
    return ((1.0 + 0.18 * n if k == "vital" else 1.6 if k == "giant" and n else 0.75 if k == "glass" and n else 1.0), 1.0 + 0.14 * n if k == "haste" else 1.0,
            1.0 + 0.10 * n if k == "swift" else 0.93 if k == "giant" and n else 1.0, 1.0 + 0.12 * n if k == "reach" else 1.0, 0.87 ** n if k == "focus" else 1.0)


def _rn_add(p, aug, k):
    """이미 싸우고 있는 선수에게 능력 하나를 더함 (바뀐 만큼만 곱함)"""
    n = aug[k]
    a, b = _rn_ratio(k, n - 1), _rn_ratio(k, n)
    f = [y / x for x, y in zip(a, b)]
    p._tw = dict(aug)
    p._tw_dm = 1.0 + 0.12 * aug.get("power", 0) + (0.5 if aug.get("glass") else 0.0)
    p.max_hp = float(p.max_hp) * f[0]
    p._orb_fr = getattr(p, "_orb_fr", 1.0) * f[1]
    p._orb_sp = getattr(p, "_orb_sp", 1.0) * f[2]
    p._orb_rg = getattr(p, "_orb_rg", 1.0) * f[3]
    if k == "giant" and n == 1:
        p.radius = p.radius * 1.35
    if f[4] != 1.0:
        for s in {id(x): x for x in (getattr(p, "skill_q", None), getattr(p, "skill_e", None), getattr(p, "skill", None)) if x is not None}.values():
            if getattr(s, "cooldown", 0):
                s.cooldown = max(0.5, s.cooldown * f[4])


def _rn_ready(p, aug):
    """보스가 바뀔 때마다: 체력 · 보호막 · 부활 다시 채움"""
    p._tw_sh = p._tw_sh0 = 0.25 * aug.get("shield", 0) * p.max_hp
    p._tw_rev = 1 if aug.get("revive") else 0
    p._tw_hits = 0
    p._tw_ht = p._tw_sk = -9.0
    p.hp = p.max_hp


def _rn_pads():
    return [vec2(WIDTH * f, HEIGHT * 0.52) for f in (0.27, 0.50, 0.73)]


def _rn_start(w, order, seed):
    r = w._rd
    r["rn"] = {"order": list(order), "run": {"rush": True, "me": "", "seed": int(seed), "floor": 1, "aug": {}, "gun": False}, "pick": None, "vote": None}
    r["rush"] = 1
    r["lives"] = 5
    B = r["boss"]
    B.alive = False
    B.hp = 0.0
    for p in w._rd_party:
        p._tw = {}
        p._tw_dm = 1.0
    _rn_open(w)


def _rn_open(w):
    """능력 고르기 시작: 쓰러진 사람도 일어남"""
    r = w._rd
    rn = r["rn"]
    r["tg"], r["ev"], r["mv"], r["pull"], r["quad"], r["hold"], r["trail"] = [], [], None, None, None, -1.0, []
    for b in w.bullets:
        if b.owner is r["boss"] or getattr(b.owner, "team", 0) == 1:
            b.alive = False
    for p in w.players:
        if p.team == 1 and p is not r["boss"] and p.alive:
            p.alive = False
    rn["pick"] = [_tw_choices(rn["run"]), w.time + (12.0 if r["rush"] == 1 else 10.0)]
    rn["vote"] = None
    for i, p in enumerate(w._rd_party):
        if not p.alive:
            p.alive = True
            p.pos = vec2(WIDTH * 0.15, HEIGHT / 2 + (i - 1) * 110)
        p._rd_at = None
        p.hp = p.max_hp
        p.frozen_until = 0.0
    r["msg"] = ("발판을 밟아 능력을 고르세요!", w.time)


def _rn_go(w, k):
    """고른 능력을 팀 모두에게 주고 다음 보스를 부름"""
    r = w._rd
    rn = r["rn"]
    run, i = rn["run"], r["rush"] - 1
    aug = run["aug"]
    aug[k] = aug.get(k, 0) + 1
    for p in w._rd_party:
        _rn_add(p, aug, k)
        _rn_ready(p, aug)
        _nfx(w, "ring", vec2(p.pos), 0.6, r0=10, r1=130, c=_TW_AUG[k][4])
        p.shield_until = max(getattr(p, "shield_until", 0.0), w.time + 1.5)
    rn["pick"] = None
    hp, dm, cap = _rs_scale(i)
    B = r["boss"]
    kd = rn["order"][i]
    far = WIDTH * 0.80 if sum(p.pos.x for p in w._rd_party) / len(w._rd_party) < WIDTH / 2 else WIDTH * 0.20
    r.update(kind=kd, ph=0, last=None, bk={}, cap=cap, dm=dm, pos=vec2(far, HEIGHT / 2), hit=-9.0)
    r["next"] = w.time + 2.4
    r["t1"] = w._tw_t0 = w.time
    B.max_hp = B.hp = 80000.0 * hp
    B.alive = True
    B.pos = vec2(r["pos"])
    B.name = B._rd_nm = _RD_BOSS[kd][0]
    B._damage_assistors = {}
    r["msg"] = ("%s!  %s 등장" % (_TW_AUG[k][0], B.name), w.time)
    for q in range(3):
        _nfx(w, "ring", vec2(B.pos), 0.7 + q * 0.1, r0=30, r1=200 + q * 90, c=_RD_BOSS[kd][2])
    _sfx("hyper", 1.0)


_rn_tick_prev = _rd_tick


def _rd_tick(w, dt):
    r = w._rd
    rn = r.get("rn")
    if rn is None:
        return _rn_tick_prev(w, dt)
    w.time_in_round = min(w.time_in_round, 100.0)                                  # 다섯 보스라 3분을 넘겨도 됨
    B = r["boss"]
    if rn["pick"] is None:
        if B.alive or r["rush"] >= _RS_STAGES or r["end"] is not None:
            return _rn_tick_prev(w, dt)
        r["rush"] += 1                                                             # 보스를 잡음 → 다음 능력
        r["lives"] = min(6, r["lives"] + 1)
        rn["run"]["floor"] = r["rush"]
        _sfx("win", 0.8)
        _rn_open(w)
        return
    L, end = rn["pick"]
    P = _rn_pads()
    H = [p for p in w._rd_party if p.is_human and not getattr(p, "net_ai", False)] or w._rd_party[:1]
    v = [next((i for i, q in enumerate(P[:len(L)]) if (p.pos - q).length() < _RN_PAD), None) for p in H]
    got = [i for i in v if i is not None]
    if len(got) == len(H):                                                         # 둘 다 밟고 1.2초면 결정
        if rn["vote"] is None or rn["vote"][0] != v:
            rn["vote"] = [v, w.time]
        elif w.time - rn["vote"][1] > 1.2:
            return _rn_go(w, L[got[0] if len(set(got)) == 1 else random.choice(got)])
    else:
        rn["vote"] = None
    if w.time >= end:
        _rn_go(w, L[random.choice(got)] if got else random.choice(L))


_rn_nfx_prev = _nfx_draw


def _nfx_draw(w):
    _rn_nfx_prev(w)
    rn = (w.__dict__.get("_rd") or {}).get("rn")
    if not rn or rn["pick"] is None:
        return
    sc, L, t = w.screen, rn["pick"][0], w.time
    for i, q in enumerate(_rn_pads()[:len(L)]):
        k = L[i]
        nm, ds, rar, mx, col = _TW_AUG[k]
        on = sum(1 for p in w._rd_party if p.is_human and (p.pos - q).length() < _RN_PAD)
        c = (int(q.x), int(q.y))
        pygame.draw.circle(sc, tuple(int(x * (0.45 if on else 0.24)) for x in col), c, _RN_PAD)
        pygame.draw.circle(sc, (255, 255, 255) if on else _TW_RAR[rar][1], c, _RN_PAD + int(4 * math.sin(t * 4 + i)), 7 if on else 5)
        b = _tw_badge(k, 96)
        sc.blit(b, b.get_rect(center=(c[0], c[1] - 12)))


def _rn_overlay(sc, w):
    """발판 이름과 설명 · 남은 시간 (선수들 위)"""
    ui = _ui_for_screen()
    r = w._rd
    rn = r["rn"]
    L, end = rn["pick"]
    ui.text(sc, "보스 러시 %d/5  ·  다음 보스 %s" % (r["rush"], _RD_BOSS[rn["order"][r["rush"] - 1]][0]), (WIDTH // 2, 112), 40, (255, 255, 255), center=True)
    ui.text(sc, "발판을 밟아 능력을 고르세요  ·  %d초  ·  팀 목숨 %d" % (max(0, math.ceil(end - w.time)), r["lives"]), (WIDTH // 2, 168), 32, (255, 226, 140), center=True)
    for i, q in enumerate(_rn_pads()[:len(L)]):
        k = L[i]
        nm, ds, rar, mx, col = _TW_AUG[k]
        n = rn["run"]["aug"].get(k, 0)
        x, y = int(q.x), int(q.y)
        ui.text(sc, nm + (" %d" % (n + 1) if n else ""), (x, y - 206), 40, (255, 255, 255), center=True)
        ui.text(sc, ds(n + 1), (x, y - 158), 23, (226, 232, 250), center=True, bold=False)
        m = sum(1 for p in w._rd_party if p.is_human and (p.pos - q).length() < _RN_PAD)
        if m:
            ui.text(sc, "%d명" % m, (x, y + 134), 32, (150, 255, 190), center=True)


_rn_hud_prev = _rd_hud


def _rd_hud(sc, w, now, t0):
    rn = w._rd.get("rn")
    if rn and rn["pick"] is not None:
        return _rn_overlay(sc, w)
    _rn_hud_prev(sc, w, now, t0)
    if rn:                                                                        # 가진 능력
        x = WIDTH // 2 - 430
        for k, n in rn["run"]["aug"].items():
            b = _tw_badge(k, 40)
            sc.blit(b, b.get_rect(center=(x + 20, 196)))
            if n > 1:
                _ui_for_screen().text(sc, str(n), (x + 36, 198), 20, (255, 236, 150), center=True)
            x += 48
