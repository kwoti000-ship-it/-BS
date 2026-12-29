# ======================= V124: 협동 서바이벌 (온라인 협동 레이드 방의 다섯째 난이도) =======================
# 물결 사이에 바닥 발판으로 능력을 고름. 전부 시뮬 안에서 정해지므로 두 기기가 같음


def _sd_world(screen, font, kc, a, b, seed):
    w, h, B = _rd_world(screen, font, kc, a, "golem", "easy", mate=b)
    H = [p for p in w._rd_party if p.is_human]
    w.players[:] = H
    w.humans = list(H)
    w._rd_party = H
    w._rd = {"kind": "sv", "boss": H[0], "tg": [], "ev": [], "ph": 0, "dm": 1.0, "msg": None, "lv": "norm", "lives": 1, "mv": None, "pos": vec2(WIDTH / 2, HEIGHT / 2), "t0": w.time, "end": None,
             "sv": {"n": 0, "q": [], "next": 0.0, "kill": 0, "t0": w.time}, "rush": 1,
             "rn": {"order": [], "run": {"sv": True, "rush": True, "me": "", "seed": int(seed), "floor": 1, "aug": {}, "gun": False}, "pick": None, "vote": None}}
    w._rd_net = w._sv = w._tw_on = True
    for i, p in enumerate(H):
        p._tw = {}
        p._tw_dm = 1.0
        p.pos = vec2(WIDTH * (0.42 + 0.16 * i), HEIGHT * 0.78)
    _sd_open(w)
    return w


def _sd_open(w):
    """물결 사이: 쓰러진 사람도 일어나 능력을 고름"""
    r = w._rd
    rn = r["rn"]
    r["tg"] = []
    for b in w.bullets:
        if getattr(b.owner, "team", 0) == 1:
            b.alive = False
    for i, p in enumerate(w._rd_party):
        if not p.alive:
            p.alive = True
            p.pos = vec2(WIDTH * (0.42 + 0.16 * i), HEIGHT * 0.78)
            p.hp = max(1.0, p.max_hp * 0.5)
        p.frozen_until = 0.0
        p.shield_until = max(getattr(p, "shield_until", 0.0), w.time + 1.0)
    rn["run"]["floor"] = r["sv"]["n"] + 1
    rn["pick"] = [_tw_choices(rn["run"]), w.time + 10.0]
    rn["vote"] = None


def _sd_go(w, k):
    r = w._rd
    run = r["rn"]["run"]
    aug = run["aug"]
    aug[k] = aug.get(k, 0) + 1
    n = r["sv"]["n"] = run["floor"]
    r["rn"]["pick"] = None
    for p in w._rd_party:
        _rn_add(p, aug, k)
        keep = p.hp
        _rn_ready(p, aug)
        p.hp = min(p.max_hp, keep + p.max_hp * 0.30)
        _nfx(w, "ring", vec2(p.pos), 0.6, r0=10, r1=130, c=_TW_AUG[k][4])
    q = _sv_wave(n, random.Random(run["seed"] * 131 + n * 7))
    r["sv"].update(q=q + [x for x in q if x != "king"][: len(q) // 3], next=w.time + 1.0, t0=w.time)
    w._tw_t0 = w.time
    _sfx("hyper", 0.8)


_sd_tick_prev = _rd_tick


def _rd_tick(w, dt):
    r = w._rd
    if not w.__dict__.get("_sv") or r.get("rn") is None:
        return _sd_tick_prev(w, dt)
    t, rn, s = w.time, r["rn"], r["sv"]
    if r["end"] is not None:
        if t - r["end"][1] > 1.6:
            w.match_winner = r["end"][0]
            w.state = "match_over"
        return
    if rn["pick"] is None:
        _sd_tick_prev(w, dt)
        if not any(p.alive for p in w._rd_party):
            r["end"] = (1, t, t - r["t0"])
        elif not s["q"] and not any(p.team == 1 and p.alive for p in w.players):
            _sfx("win", 0.8)
            _sd_open(w)
        return
    w.time_in_round = min(w.time_in_round, 100.0)
    L, end = rn["pick"]
    P = _rn_pads()
    v = [next((i for i, q in enumerate(P[:len(L)]) if (p.pos - q).length() < _RN_PAD), None) for p in w._rd_party]
    got = [i for i in v if i is not None]
    if len(got) == len(v):
        if rn["vote"] is None or rn["vote"][0] != v:
            rn["vote"] = [v, t]
        elif t - rn["vote"][1] > 1.2:
            return _sd_go(w, L[got[0] if len(set(got)) == 1 else random.choice(got)])
    else:
        rn["vote"] = None
    if t >= end:
        _sd_go(w, L[random.choice(got)] if got else random.choice(L))


_sd_ov_prev = _rn_overlay


def _rn_overlay(sc, w):
    if not w.__dict__.get("_sv"):
        return _sd_ov_prev(sc, w)
    ui = _ui_for_screen()
    r = w._rd
    rn = r["rn"]
    L, end = rn["pick"]
    n = rn["run"]["floor"]
    ui.text(sc, "%d번째 물결%s" % (n, "  ·  왕슬라임이 나와요!" if n % 5 == 0 else ""), (WIDTH // 2, 112), 40, (255, 255, 255), center=True)
    ui.text(sc, "발판을 밟아 능력을 고르세요  ·  %d초" % max(0, math.ceil(end - w.time)), (WIDTH // 2, 168), 32, (255, 226, 140), center=True)
    for i, q in enumerate(_rn_pads()[:len(L)]):
        k = L[i]
        have = rn["run"]["aug"].get(k, 0)
        ui.text(sc, _TW_AUG[k][0] + (" %d" % (have + 1) if have else ""), (int(q.x), int(q.y) - 206), 40, (255, 255, 255), center=True)
        ui.text(sc, _TW_AUG[k][1](have + 1), (int(q.x), int(q.y) - 158), 23, (226, 232, 250), center=True, bold=False)
        m = sum(1 for p in w._rd_party if (p.pos - q).length() < _RN_PAD)
        if m:
            ui.text(sc, "%d명" % m, (int(q.x), int(q.y) + 134), 32, (150, 255, 190), center=True)


_sd_hud_prev = _rd_hud


def _rd_hud(sc, w, now, t0):
    if not w.__dict__.get("_sv"):
        return _sd_hud_prev(sc, w, now, t0)
    rn = w._rd.get("rn")
    if rn is None:
        return
    if rn["pick"] is not None:
        return _rn_overlay(sc, w)
    _sv_hud(sc, w, rn["run"])
    me = _rd_me(w)
    if me is not None and not me.alive and w._rd["end"] is None:
        _ui_for_screen().text(sc, "쓰러졌어요. 친구가 이번 물결을 막으면 돌아와요", (WIDTH // 2, int(HEIGHT * 0.62)), 44, (255, 255, 255), center=True)


def _run_surv_duo(screen, font, kc, sess, a, b, mine):
    w = _sd_world(screen, font, kc, a, b, sess.seed & 0xFFFFF)
    sess.intro_until = 0
    clk = pygame.time.Clock()
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    _bs_music("battle")
    try:
        while NETPLAY.run_frame(sess, w, screen, font, clk) == "run":
            pass
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()
    n = max(0, w._rd["sv"]["n"] - (1 if w._rd["rn"]["pick"] is None else 0))
    if w._rd["sv"]["n"]:
        rec = _sv_rec()
        best = n > int(rec.get("duo", 0) or 0)
        if best:
            rec["duo"] = n
        d = 7 * n + (20 if best else 0)
        _mi_data()["dust"] += d
        _ml_gain(mine, 15 + 9 * n)
        _mi_say("물결 %d번 막음  ·  별가루 +%d" % (n, d))
        if n >= 5:
            _ac_add("coop5")
        _ac_check()
        _pg_save()
    if getattr(sess, "rematch_ok", False):
        sess.rematch_ok = False
        _REMATCH[0] = sess
