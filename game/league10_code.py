# ================ V149: 추격의 힘 (점수 모드) + 맞수 기록 ================
_LGK_UP = {"gemgrab": 1.1, "hotzone": 1.18, "yujunball": 1.18}                       # 한 단계마다 뒤진 팀이 더 아프게, 앞선 팀은 덜 아프게
_LGK_ON = {"gemgrab": True, "hotzone": True, "yujunball": True}
_lgk_take_prev, _lgk_hud_prev, _lgk_read_prev = Player.take_damage, _lgx_hud, _lg_read


def _lgk_gap(w):
    """(뒤진 팀, 단계 0~2). 같은 순간에는 한 번만 계산"""
    g = w.__dict__.get("_lgk_g")
    if g is None or g[0] != w.time:
        a, b = _lg_score(w)
        d = abs(a - b)
        n = {"gemgrab": (4, 8), "hotzone": (25, 50), "yujunball": (1, 2)}[w.mode]
        g = w._lgk_g = (w.time, 0 if a < b else 1, (d >= n[0]) + (d >= n[1]))
    return g[1], g[2]


def _lgk_take(self, dmg, attacker, *a, **k):
    w = self.world
    if "_lgb" in w.__dict__ and _LGK_ON.get(w.mode) and self.team in (0, 1) and getattr(attacker, "team", None) == 1 - self.team:
        t, n = _lgk_gap(w)
        if n:
            dmg = dmg * _LGK_UP[w.mode] ** (-n if self.team == t else n)
    return _lgk_take_prev(self, dmg, attacker, *a, **k)


Player.take_damage = _lgk_take


def _lgx_hud(sc, w, *a, **k):
    r = _lgk_hud_prev(sc, w, *a, **k)
    if "_lgb" in w.__dict__ and _LGK_ON.get(w.mode) and w.state == "playing":
        t, n = _lgk_gap(w)
        if n:
            _lg_t(sc, "추격의 힘 +%d%%" % round((_LGK_UP[w.mode] ** n - 1) * 100), (WIDTH // 2 + (-330 if t == 0 else 330), 146), 24, (255, 190, 90) if n == 1 else (255, 130, 90))
    return r


def _lgk_duel(w, m):
    """이 경기 전체에서 누가 누구를 몇 번 잡았나. 새로 생긴 맞수 소식을 돌려줌"""
    D = m.setdefault("duel", {})
    K = w._lg["kills"]
    i = w.__dict__.get("_lgk_n", 0)
    new = w.__dict__.setdefault("_lgk_new", [])
    while i < len(K):
        at, vi = K[i][1], K[i][2]
        i += 1
        if isinstance(at, tuple) and isinstance(vi, tuple) and at[0] != vi[0]:
            at, vi = tuple(at[:2]), tuple(vi[:2])
            n = D[(at, vi)] = D.get((at, vi), 0) + 1
            b = D.get((vi, at), 0)
            if n >= 3 and n > b:
                new.append((w.time, "nem", at, vi, n, b))
            elif b >= 2 and n == 1:
                new.append((w.time, "rev", at, vi, n, b))
            elif n == b and n >= 2:
                new.append((w.time, "even", at, vi, n, b))
    w._lgk_n = i
    return [q for q in new if w.time - q[0] < 4]


def _lg_read(w, m):
    out = _lgk_read_prev(w, m)
    R, T = R_VIS, m["t"]
    pn = lambda q: _LG_T[T[q[0]]][6][q[1]]
    top = []
    for _, k, at, vi, n, b in _lgk_duel(w, m)[-1:]:
        A, V = pn(at), pn(vi)
        if k == "nem":
            L = ("%s 선수, %s 선수만 벌써 %d번째 잡았습니다! 완전히 천적이에요" % (A, V, n), "또 %s입니다! %s 선수 앞에서 오늘 %d번 쓰러지네요" % (V, A, n), "%s 대 %s, 오늘 %d 대 %d. 한쪽으로 기울었습니다" % (A, V, n, b))
        elif k == "rev":
            L = ("복수 성공! %d번 당했던 %s 선수가 드디어 %s 선수를 잡습니다" % (b, A, V), "%s 선수, 당하고만 있지 않습니다! %s 선수에게 한 번 갚았어요" % (A, V))
        else:
            L = ("%s 대 %s, 이제 %d 대 %d! 둘의 자존심 싸움입니다" % (A, V, n, b), "%s 선수가 따라잡았어요! %s 선수와 %d번씩 주고받았습니다" % (A, V, n))
        top.append(("du%s%s%d%d" % (at, vi, n, b), R.choice(L)))
    if "_lgb" in w.__dict__ and _LGK_ON.get(w.mode):
        t, n = _lgk_gap(w)
        if n:
            nm = _LG_T[T[t]][0]
            out.append(("chase%d%d" % (t, n), R.choice(("%s에게 추격의 힘이 붙었습니다! 아직 끝난 경기가 아니에요" % nm, "뒤지고 있는 %s, 대신 한 방이 더 아픕니다. 앞선 팀도 방심하면 안 돼요" % nm, "점수는 밀려도 싸움은 %s가 더 셉니다. 지금이 뒤집을 기회예요" % nm))))
    return top + out


# ---------------- 장판 테두리: 같은 팀 장판이 겹치면 바깥 윤곽만 (중계 전용) ----------------
_LGK_U = [(math.cos(i * math.tau / 40), math.sin(i * math.tau / 40)) for i in range(41)]


def _lgk_arcs(H, i):
    """i번 장판 테두리에서 다른 같은 편 장판 안에 들어간 부분을 뺀 선들"""
    x, y, r, t = H[i]
    N = []
    for j, (a, b, c, u) in enumerate(H):
        if j != i and u == t:
            d = (a - x) ** 2 + (b - y) ** 2
            if d < (r + c) ** 2:
                if (c > r or c == r and j < i) and d <= (c - r) ** 2 + 60:
                    return ()                                                     # 통째로 덮임
                N.append((a, b, (c - 2) ** 2))
    out, cur = [], []
    for u, v in _LGK_U:
        px, py = x + u * r, y + v * r
        if any((px - a) ** 2 + (py - b) ** 2 < c for a, b, c in N):
            if len(cur) > 1:
                out.append(cur)
            cur = []
        else:
            cur.append((px, py))
    if len(cur) > 1:
        out.append(cur)
    return out


def _lgk_ring(w, scr, team, x, y, r, a):
    c = w.__dict__.get("_lgk_rc")
    if c is None or c[0] != w.time:                                               # 이번 순간의 장판 목록. 안 움직였으면 저번 계산을 그대로 씀
        H = [(int(h[0].x), int(h[0].y), int(h[1]), h[3]) for h in w.__dict__.get("_lgk_hz") or w.hazards if h[4] is None or h[4] > 0.12]
        old = c if c is not None and c[1] == H else None
        c = w._lgk_rc = (w.time, H, old[2] if old else {})
    q = (x, y, r, team)
    L = c[2].get(q)
    if L is None:
        try:
            L = _lgk_arcs(c[1], c[1].index(q))
        except ValueError:                                                        # 막 사라지는 장판은 안 그림
            L = ()
        c[2][q] = L
    if L:
        col = w._lg_tc[team][0] if "_lg_tc" in w.__dict__ and team in (0, 1) else (90, 180, 255) if team == 0 else (255, 95, 125)
        for p in L:
            pygame.draw.lines(scr, col, False, p, 3)
