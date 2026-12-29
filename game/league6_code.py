# ================ V145: 선수의 감정 — 경기 중 이모트 · 경기 뒤 한마디 ================
_LGE_KILL = {"ace": (10, 17, 14), "calm": (0, 21), "guard": (0, 7), "ghost": (16, 8), "wild": (20, 14, 3), "brain": (8, 21, 10)}


def _lge_put(w, p, i, force=False):
    """이모트 하나. 같은 선수는 4초에 한 번, 화면 전체에 동시에 셋까지"""
    E = w.__dict__.setdefault("_lge", {})
    now = _bs_time.time()
    q = E.get(p._lg)
    if not force and (q is not None and now - q[1] < 4.0 or sum(1 for v in E.values() if now - v[1] < 2.2) >= 3):
        return
    E[p._lg] = (i, now)
    _sfx("pin%d" % i, 0.55)


_lge_say_prev = _lg_say_events


def _lg_say_events(w, m, cast, pop, mem):
    P = {p._lg: p for p in w.players if p.__dict__.get("_lg")}
    R = R_VIS
    A = lambda t: [p for p in P.values() if p.team == t and p.alive]
    for _, _, a, v, n in w._lg["ev"]:
        k = P.get(a)
        if k is not None and k.alive and (n >= 2 or R.random() < 0.6):
            _lge_put(w, k, (19 if n >= 3 else R.choice((17, 20))) if n >= 2 else R.choice(_LGE_KILL[k._lgb_tr]), n >= 2)
        elif v is not None:
            L = A(v[0])
            if L and R.random() < 0.4:
                _lge_put(w, R.choice(L), R.choice((4, 15, 13)))
    X = w.__dict__.get("_lgx")
    if X is not None:
        for k, v in X["msg"]:
            if k == "go" and v in ("swap", "raid", "hole", "giant"):
                L = A(0) + A(1)
                if L:
                    _lge_put(w, R.choice(L), 13 if v != "giant" else 9)
            elif k == "pass" and v in P:
                _lge_put(w, P[v], R.choice((9, 13)))
            elif k == "boom" and v in P and P[v].alive:
                _lge_put(w, P[v], 18, True)
    g = w.__dict__.setdefault("_lge_f", set())
    if w.mode == "default" and len(A(0)) == len(A(1)) == 1 and "duel" not in g:
        g.add("duel")
        for t in (0, 1):
            _lge_put(w, A(t)[0], 22 if A(t)[0]._lgb_tr in ("ace", "wild", "ghost") else 10, True)
    for p in P.values():
        if p.alive and p.hp < p.max_hp * 0.14 and p._lg not in g:
            g.add(p._lg)
            if R.random() < 0.5:
                _lge_put(w, p, 9)
    return _lge_say_prev(w, m, cast, pop, mem)


_lge_txt_prev = _LgText.draw


def _lge_draw(self, sc, w, r, m):
    _lge_txt_prev(self, sc, w, r, m)
    E = w.__dict__.get("_lge")
    if not E or _LG_SET["hud"] == 0:
        return
    now = _bs_time.time()
    kx, ky = WIDTH / float(r.w), HEIGHT / float(r.h)
    for p in w.players:
        q = E.get(p.__dict__.get("_lg"))
        if q is None or not p.alive or now - q[1] > 2.2 or not r.collidepoint(p.pos.x, p.pos.y):
            continue
        x = max(330, min(WIDTH - 330, (p.pos.x - r.x) * kx + 78))
        y = max(250, min(HEIGHT - 180, (p.pos.y - r.y) * ky - 40))
        try:
            _npl._draw_bubble(sc, q[0], x, y, now - q[1], 0.8)
        except Exception:
            E.pop(p._lg, None)


import netplay as _npl
_LgText.draw = _lge_draw

# ---------------- 경기 뒤 한마디 ----------------
_LGE_SAY = {
    "ace": ["마지막 순간엔 손이 먼저 움직였어요.", "질 거라는 생각은 한 번도 안 했습니다.", "큰 경기일수록 재밌잖아요."],
    "calm": ["서두르지 않은 게 이긴 이유예요.", "동료가 올 때까지 기다린 게 컸습니다.", "상대가 급해지는 게 보였어요."],
    "guard": ["제가 버티면 동료가 해결해 줄 거라 믿었어요.", "앞에 서는 게 제 일이니까요.", "맞는 건 익숙합니다. 이기면 안 아파요."],
    "ghost": ["아무도 저를 안 보고 있더라고요.", "빈틈은 늘 한 번은 옵니다.", "소리 없이 끝내는 게 제일 좋아요."],
    "wild": ["뒤로 가는 법은 안 배웠어요!", "그냥 다 태워 버리고 싶었습니다!", "다음 상대도 빨리 나왔으면 좋겠네요!"],
    "brain": ["밴픽에서 이미 반은 이겼다고 봤어요.", "상대가 언제 빠질지 세고 있었습니다.", "계산대로였어요. 한 번만 빼고요."],
}


def _lge_quote(m, mv, win):
    """MVP 한마디: 이 경기에서 실제로 있었던 일이 있으면 그 이야기부터"""
    t, j = mv
    R = R_VIS
    D = m["st_all"].get(mv) or [0, 0, 0]
    L = []
    if m["need"] > 1 and min(m["s"]) == m["need"] - 1:
        L.append("마지막 세트까지 갈 줄은 몰랐어요. 아직도 손이 떨립니다.")
    if m.get("bestt") and "역전" in m["bestt"]:
        L.append("%s한 판이요? 그때 오히려 마음이 편해졌어요." % m["bestt"])
    if D[1] == 0 and D[0] >= 2:
        L.append("한 번도 안 쓰러진 건 동료들 덕분입니다.")
    if m.get("subin") and m["subin"][0] == t and m["subin"][1] == j:
        L.append("교체로 들어가서 보여 주고 싶었어요.")
    h = _lgc_h2h(m["t"][t], m["t"][1 - t])
    if h[1] > h[0]:
        L.append("이 팀에게는 늘 졌는데, 오늘은 달랐네요.")
    return R.choice(L) if L and R.random() < 0.7 else R.choice(_LGE_SAY[_lgb_trait(m["t"][t], j)])


def _lge_quote_draw(sc, m, mv, win, u):
    if "quote" not in m:
        m["quote"] = _lge_quote(m, mv, win)
    s = m["quote"]
    e = min(1.0, (u - 4.0) / 0.3)
    r = pygame.Rect(70, 930, int(1400 * e), 78)
    pygame.draw.rect(sc, (13, 16, 36), r, border_radius=26)
    pygame.draw.rect(sc, (255, 226, 110), r, 3, border_radius=26)
    if e >= 1:
        t, j = mv
        _lg_t(sc, "%s (%s)" % (_LG_T[m["t"][t]][6][j], _LGB_TRAIT[_lgb_trait(m["t"][t], j)][0]), (r.x + 26, r.y + 22), 28, (255, 232, 150), al="l")
        x = r.x + 26 + _ui_font_big(28).size("%s (%s)" % (_LG_T[m["t"][t]][6][j], _LGB_TRAIT[_lgb_trait(m["t"][t], j)][0]))[0] + 30
        _lg_t(sc, "\u201c" + s + "\u201d", (x, r.y + 18), 33, al="l", mw=r.right - x - 24)
