# ======================= V132: 온라인 보스 대결 (협동 레이드 방의 여섯째 난이도) — 한 명은 보스, 한 명은 AI 둘과 도전자 =======================
_VS_T = 150.0               # 이 뒤로는 보스 체력이 저절로 닳음


def _vs_world(screen, font, kc, a, b, kind, boss0):
    """a/b = 첫째(방장)/둘째 사람이 고른 캐릭터, boss0 = 방장이 보스인지"""
    hero, ally = (b, a) if boss0 else (a, b)
    if ally == "tank" or ally == hero:                                             # 보스 몸이 쓰는 이름과 안 겹치게
        ally = "ranger" if hero != "ranger" else "medic"
    w, h, B = _rd_world(screen, font, kc, hero, kind, "norm", mate=ally)
    q = w._rd_party[1]
    q.is_human, q.control = False, None
    h.control, B.control = ("arrows", "wasd") if boss0 else ("wasd", "arrows")
    B.is_human = True
    if boss0:
        h.name = str(h.name).replace("(P1)", "(P2)")
    w.humans = [B, h] if boss0 else [h, B]
    w.human = w.humans[0]
    w._im = {"n": 1, "t": w.time, "dm": 1.0, "cd": 1.0, "sp": 1.0, "at": 0, "eat": 0, "sh": 0.0, "d": 0.0, "aim": vec2(-1, 0), "kill": 0, "tip": -9.0}
    w._rd.update(lives=3, next=1e12, dm=1.0 if kind == "lord" else 1.15)
    w._rd_net = True
    B.max_hp = B.hp = 70000.0
    for p in w._rd_party:
        p._tw, p._tw_dm = {}, 0.8 if p is h else 0.55
        p._bs_force_pro = not p.is_human
    _im_wire(w, B, kind)
    return w, h, B


_vs_tick_prev = _rd_tick


def _rd_tick(w, dt):
    if w.__dict__.get("_im") and w.__dict__.get("_rd_net"):
        r, B = w._rd, w._rd["boss"]
        t = w.time - r["t0"]
        if t > _VS_T and B.alive and r["end"] is None:
            if t - dt <= _VS_T:
                r["msg"] = ("보스의 힘이 빠져나간다!", w.time)
            B.hp = max(1.0, B.hp - B.max_hp * 0.012 * dt)
        w.time_in_round = min(w.time_in_round, 100.0)
        w.remaining = max(w.remaining, 60.0)
        if getattr(B, "net_ai", False) and B.alive and r["end"] is None:              # 친구가 나가면 보스를 AI 가 이어받음
            e = _rd_target(w)
            if e is not None:
                d = e.pos - B.pos
                if d.length() > 260:
                    B.move(dt, w.grid, d)
                B.fire(w.time, d)
                if int(w.time * 60) % 20 == 0:
                    B.cast_skill_q(w.time, d) or B.cast_skill_e(w.time, d) or B.blink(w.time)
    _vs_tick_prev(w, dt)


_vs_me_prev = _rd_me


def _rd_me(w):
    if w.__dict__.get("_im"):
        B = w._rd["boss"]
        c = getattr(w, "cam_control", None) or "wasd"
        return B if B.control == c else next((p for p in w._rd_party if p.control == c), None) or w.human
    return _vs_me_prev(w)


def _vs_title(w, win):
    me = _rd_me(w) is w._rd["boss"]
    if me:
        return "도전자들을 막았다!" if win == 1 else "보스가 쓰러졌다…"
    return "보스를 쓰러뜨렸다!" if win == 0 else "보스에게 졌어요"


_vs_team_prev = _mi_team


def _mi_team(w):
    if w.__dict__.get("_im") and w.__dict__.get("_rd_net"):
        return 1 if _rd_me(w) is w._rd["boss"] else 0
    return _vs_team_prev(w)


_vs_hud_prev = _rd_hud


def _rd_hud(sc, w, now, t0):
    if not (w.__dict__.get("_im") and w.__dict__.get("_rd_net")):
        return _vs_hud_prev(sc, w, now, t0)
    ui, r, m = _ui_for_screen(), w._rd, w._im
    B, me = r["boss"], _rd_me(w)
    _vs_hud_prev(sc, w, now, now - 99)
    x = WIDTH // 2 + 430 + 22
    if me is B:
        s, lf = _IM_K[r["kind"]][2], m["d"] - w.time
        ui.text(sc, "%s: %s" % (s[0], "잠김" if r["ph"] < 1 else "%d초" % math.ceil(lf) if lf > 0 else "준비됨"), (x, 172), 28, (170, 180, 214) if r["ph"] < 1 or lf > 0 else (150, 255, 190))
    if now - t0 < 6:
        ui.text(sc, "내가 보스! 평타와 Q · E · 대시로 도전자 셋을 막아요. 도전자 목숨은 3개" if me is B else "친구가 보스예요! AI 둘과 함께 쓰러뜨려요. 빨간 바닥을 피하세요", (WIDTH // 2, int(HEIGHT * 0.76)), 36, (236, 240, 255), center=True)


def _run_vs(screen, font, kc, sess, a, b, mine, kind):
    boss0 = sess.epoch % 2 == 0
    w, h, B = _vs_world(screen, font, kc, a, b, kind, boss0)
    mb = bool(sess.host) == boss0
    sess.intro_until = 0
    clk = pygame.time.Clock()
    nm0, ko0 = BRAWLER_SKILL_NAMES["tank"], BRAWLER_KO_NAME["tank"]
    if mb:
        BRAWLER_SKILL_NAMES["tank"] = dict(nm0, Q=_IM_K[kind][0][0], E=_IM_K[kind][1][0], DASH=_IM_K[kind][2][0])
        BRAWLER_KO_NAME["tank"] = _RD_BOSS[kind][0]
        _IM_ON[0] = kind
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    _bs_music("clutch")
    try:
        while NETPLAY.run_frame(sess, w, screen, font, clk) == "run":
            pass
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()
        BRAWLER_SKILL_NAMES["tank"], BRAWLER_KO_NAME["tank"] = nm0, ko0
        _IM_ON[0] = None
    e = w._rd["end"]
    if e is not None:
        win = (e[0] == 1) == mb
        d = 40 if win else 12
        _mi_data()["dust"] += d
        if not mb:
            _ml_gain(mine, 60 if win else 25)
        _mi_say(("이겼어요!" if win else "졌어요") + "  ·  별가루 +%d" % d)
        _ac_check()
        _pg_save()
    if getattr(sess, "rematch_ok", False):
        sess.rematch_ok = False
        _REMATCH[0] = sess
