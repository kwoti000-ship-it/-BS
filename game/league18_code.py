# ================ V153: 이유를 말하는 해설 + 편한 카메라 (중계 경기에서만) ================
_lgv_ev_prev, _lgv_read_prev, _lgv_tick_prev, _lgv_adj_prev = _lg_say_events, _lg_read, _lgx_tick, _lgb_adjust


def _lgx_tick(w, dt):
    """킬이 난 순간의 상황을 적어 둠: 몇 대 몇이었나, 콜이 있었나, 기술이 빠져 있었나"""
    r = _lgv_tick_prev(w, dt)
    K = w._lg["kills"]
    V = w.__dict__.setdefault("_lgv", [])
    P = [p for p in w.players if "_lgb_tr" in p.__dict__]
    B = w.__dict__.setdefault("_lgv_b", {})
    while len(V) < len(K):
        t, at, vi, pos = K[len(V)][:4]
        vi, s = tuple(vi[:2]), vi[0]
        foe = [p for p in P if p.alive and p.team != s and (p.pos - pos).length() < 620]
        al = [p for p in P if p.alive and p.team == s and p._lg[:2] != vi and (p.pos - pos).length() < 620]
        q = w.__dict__.get("_lgq")
        call = None
        if q:
            c = q[1 - s]
            if c["tg"] is not None and tuple(c["tg"]._lg[:2]) == vi:
                call = c["kind"]
            elif c["hist"] and w.time - c["hist"][-1][0] < 0.5 and tuple(c["hist"][-1][3]._lg[:2]) == vi:
                call = c["hist"][-1][2]
        a = next((p for p in P if isinstance(at, tuple) and p._lg[:2] == tuple(at[:2])), None)
        V.append({"t": t, "at": tuple(at[:2]) if isinstance(at, tuple) else None, "vi": vi, "n": (len(foe), len(al) + 1), "call": call, "st": B.get(vi, "fight"),
                  "ast": a._lgb_st[0] if a is not None else "", "ahp": a.hp / max(1.0, a.max_hp) if a is not None and a.alive else 1.0, "tr": w.time_in_round})
    for p in P:
        if p.alive:
            B[p._lg[:2]] = p._lgb_st[0]
    return r


def _lgv_why(m, d, short=False):
    """킬의 이유 한 마디. 적어 둔 사실에서만 고름"""
    T, R = m["t"], R_VIS
    pn = lambda q: _LG_T[T[q[0]]][6][q[1]]
    V, S = pn(d["vi"]), _LG_T[T[1 - d["vi"][0]]][0]
    A = pn(d["at"]) if d["at"] else S
    f, a = d["n"]
    if d["call"] == "pun":
        return "기술이 빠진 틈" if short else R.choice(("%s 기술이 빠진 걸 보고 들어갔어요. %s가 끝냅니다" % (V, A), "%s, 기술 없이 서 있다가 당했습니다. %s가 그 틈을 봤어요" % (V, A)))
    if d["call"]:
        return "한 명 집중 공격" if short else R.choice(("%s 한 명만 노렸습니다. %s가 마무리합니다" % (V, A), "%s, 정한 대로 %s부터 잡아냅니다" % (S, V), "%s에게 화력이 몰렸습니다! 버틸 수가 없죠" % V, "호흡이 딱 맞네요. %s, 피할 틈도 없었어요" % V, "%s가 신호를 주고 %s가 끝냅니다!" % (S, A) if d["at"] else "%s 아웃! %s의 합이 좋습니다" % (V, S)))
    if d["at"] and d["ast"] == "flank":
        return "옆으로 돌아간 한 명" if short else "%s가 옆으로 돌아갔습니다! %s는 뒤를 못 봤어요" % (A, V)
    if f >= 2 and a == 1:
        return "%d대1 상황" % f if short else R.choice(("%s, %d대1이었어요. 도와줄 동료가 멀었습니다" % (V, f), "%s 주변에 아무도 없었습니다. 이건 버틸 수가 없죠" % V))
    if d["at"] and d["ahp"] < 0.22:
        return "종이 한 장 차이 맞대결" if short else R.choice(("%s 체력 %d%% 남기고 이겼습니다! 정말 한 끗 차이예요", "%s, 체력 %d%%로 살아남았습니다! 이걸 이기네요")) % (A, max(1, d["ahp"] * 100))
    if d["st"] in ("save", "fall", "reset", "cover"):
        return "빠지던 상대 추격" if short else R.choice(("%s 빠지려고 했는데 늦었습니다. %s가 끝까지 따라갔어요" % (V, A), "%s, 도망가다 잡혔습니다! %s의 추격이 매섭네요" % (V, A), "한 발만 빨랐어도 살았는데요. %s가 %s 놓치지 않습니다" % (A, V)))
    if d["at"] and f == 1 and a == 1:
        return "1대1 맞대결" if short else "%s와 %s의 1대1! %s가 이겨 냅니다" % (A, V, A)
    return "정면 싸움" if short else None


def _lg_say_events(w, m, cast, pop, mem):
    E, V = w._lg["ev"], w.__dict__.get("_lgv")
    if E and V and all(e[4] < 2 for e in E):
        s = _lgv_why(m, V[-1])
        if s:
            cast.talk([("why%d" % len(V), s)], 3, 0)                               # 누가 잡았나 + 왜 잡았나를 한 번에
    return _lgv_ev_prev(w, m, cast, pop, mem)


def _lgv_turn(m):
    """이 판의 승부처: 킬 앞뒤로 예상 승률이 이긴 쪽으로 가장 많이 움직인 순간. (기록, 앞, 뒤) 또는 None"""
    H, V, win = (m.get("hist") or [])[:-2], m.get("vlog") or [], m.get("lastwin")
    best = None
    for d in V:
        if d["vi"][0] == win or len(H) < 4:
            continue
        i = int(d["tr"] * 2)
        a, b = H[max(0, min(len(H) - 1, i - 2))], H[max(0, min(len(H) - 1, i + 5))]
        if win == 1:
            a, b = 1 - a, 1 - b
        if best is None or b - a > best[2] - best[1]:
            best = (d, a, b)
    return best if best is not None and best[2] - best[1] > 0.06 else None


def _lg_read(w, m):
    m["vlog"] = w.__dict__.get("_lgv") or []
    out, S, T, R = _lgv_read_prev(w, m), w.__dict__.get("_lgf"), m["t"], R_VIS
    pn = lambda p: _LG_T[T[p._lg[0]]][6][p._lg[1]]
    top = []
    if S:
        for s in (0, 1):
            nm = _LG_T[T[s]][0]
            if S[s]["re"] > w.time:
                top.append(("re%d%d" % (s, S[s]["n"]), R.choice(("%s, 다 같이 뺍니다! 체력도 기술도 밀리는 걸 알아요" % nm, "%s 재정비 들어갑니다. 지금 싸우면 손해거든요" % nm, "%s 무리하지 않습니다. 기술이 돌아올 때까지 기다려요" % nm))))
        for p in w.players:
            if p.alive and "_lgb_tr" in p.__dict__:
                if p._lgb_st[0] == "flank":
                    top.append(("fk" + str(p._lg), R.choice(("%s 혼자 옆으로 돌고 있습니다. 상대가 이걸 봐야 해요" % pn(p), "앞에서 시선을 끌고, %s가 옆구리로 갑니다" % pn(p)))))
                elif p._lgb_st[0] == "cover" and p.hp < p.max_hp * 0.6:
                    top.append(("cv" + str(p._lg), R.choice(("%s, 벽 뒤에서 숨을 고릅니다. 기술 돌아오면 다시 나올 거예요" % pn(p), "%s 잠깐 몸을 숨깁니다. 계속 맞아 줄 이유가 없죠" % pn(p)))))
    return top[:2] + out


def _lgb_adjust(m, win):
    m["lastwin"] = win
    m["turn"] = _lgv_turn(m)
    return _lgv_adj_prev(m, win)


def _lgv_turn_txt(m):
    q = m.get("turn")
    if not q:
        return None
    d, a, b = q
    T = m["t"]
    pn = lambda z: _LG_T[T[z[0]]][6][z[1]]
    return "승부처 %d초  %s가 %s 잡음  ·  %s  ·  승률 %d%% → %d%%" % (d["tr"], pn(d["at"]) if d["at"] else _LG_T[T[1 - d["vi"][0]]][0], pn(d["vi"]), _lgv_why(m, d, True), a * 100, b * 100)


# ---------------- 카메라: 갑자기 홱 돌지 않게 속도를 부드럽게 ----------------
_lgv_cam_prev = _LgCam.step


def _lgv_cam(self, w, dt):
    if _LG_SET["cam"] != "auto" or dt <= 0:
        self.__dict__["vx"] = self.__dict__["vy"] = 0.0
        return _lgv_cam_prev(self, w, dt)
    x, y = self.x, self.y
    r = _lgv_cam_prev(self, w, dt)
    k = min(1.0, dt * 7.0)
    for n, o, new in (("vx", x, self.x), ("vy", y, self.y)):
        v = max(-900.0, min(900.0, (new - o) / dt))
        self.__dict__[n] = self.__dict__.get(n, 0.0) + (v - self.__dict__.get(n, 0.0)) * k
    self.x, self.y = x + self.vx * dt, y + self.vy * dt
    return r


_LgCam.step = _lgv_cam


_lgv_end_prev = _lg_endtalk


def _lg_endtalk(w, m, win):
    """한 줄 평: 이긴 팀이 어떻게 잡았는지 실제로 센 것"""
    L = [q for q in _lgv_end_prev(w, m, win) if q[0] != "e7"]
    K = [_lgv_why(m, d, True) for d in w.__dict__.get("_lgv") or [] if d["vi"][0] != win]
    nm = _LG_T[m["t"][win]][0]
    if K:
        q = max(sorted(set(K)), key=K.count)
        n = K.count(q)
        if n >= 2 and q != "정면 싸움":
            L.insert(0, ("ew" + q, "%s가 잡은 %d번 중 %d번이 '%s'. 이게 오늘 이긴 방법입니다" % (nm, len(K), n, q)))
        elif q != "정면 싸움":
            L.append(("ew" + q, "%s, 결정타는 '%s'에서 나왔습니다" % (nm, q)))
    return L or [("e8", "%s가 이 판을 가져갑니다" % nm)]


# ---------------- 보기 편하게: 팀 색 체력바 · 큰 글자 줄이기 · 버튼 숨기기 ----------------
_lgu_setup_prev, _lgu_font_prev, _lgu_wdraw_prev, _lgu_bdraw_prev, _lgu_ev_prev = _lgx_setup, _ui_font_big, _lg_wdraw, _LgBtns.draw, _lg_events
_LGU_IN = [False]


def _lgx_setup(w, m):
    r = _lgu_setup_prev(w, m)
    A = [_LG_T[t][2] for t in m["t"]]
    if sum(abs(a - b) for a, b in zip(*A)) < 130:                                  # 두 팀 색이 비슷하면 파랑·빨강으로
        A = [(80, 180, 255), (255, 85, 110)]
    w._lg_tc = [(tuple(min(255, int(c * 0.75 + 95)) for c in q), tuple(int(c * 0.80) for c in q), tuple(min(255, int(c * 0.4 + 160)) for c in q)) for q in A]
    return r


def _ui_font_big(size, *a, **k):
    if _LGU_IN[0] and size > 40:                                                   # 경기장 안에 크게 뜨는 기술 글자는 중계에서 작게
        size = 30
    return _lgu_font_prev(size, *a, **k)


def _lg_wdraw(w, buf, r, slow):
    _LGU_IN[0] = True
    try:
        return _lgu_wdraw_prev(w, buf, r, slow)
    finally:
        _LGU_IN[0] = False


def _lgu_bdraw(self, sc, ui, L, y=None):
    N = [q[0] for q in L]
    if "pause" in N and "ok" not in N and not dict((q[0], q[2]) for q in L)["pause"]:
        now = _bs_time.time()
        if now - self.__dict__.setdefault("tap", now) > 5.0:                        # 5초 동안 안 누르면 아래 버튼을 치움. 화면을 누르면 다시 나옴
            self.L = [("pause", pygame.Rect(-90, -90, 1, 1))]
            return None
    return _lgu_bdraw_prev(self, sc, ui, L, y)


_LgBtns.draw = _lgu_bdraw


def _lg_events(bt, keys=()):
    out = _lgu_ev_prev(bt, keys)
    if any(k in ("btn", "down", "wheel", "drag") for k, _ in out):
        bt.__dict__["tap"] = _bs_time.time()
    return out
