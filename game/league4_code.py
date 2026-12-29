# ================ V144: 명경기 — 승부처 연출 · 선수 기록과 상대 전적 · 오늘의 명장면 · 해설 늘리기 ================
def _lgc_state(w):
    c = w.__dict__.get("_lgc")
    if c is None:
        c = w._lgc = {"v": 0.0, "slow": 0.0, "cd": 0.0, "beat": 0.0, "why": "", "hp": {}, "burst": {}, "low": [9, 9], "alone": [0, 0], "best": (0, "")}
    return c


def _lgc_tense(w):
    """지금 얼마나 숨 막히는 순간인가 (0~1)와 이유. 실제 상황으로만 정함"""
    P = [p for p in w.players if p.__dict__.get("_lg") and p.alive]
    n = [sum(1 for p in P if p.team == t) for t in (0, 1)]
    hp = lambda p: p.hp / max(1.0, p.max_hp)
    m = w._lgx["m"] if "_lgx" in w.__dict__ else None
    nd = _LG_G2W[w.mode]
    last = m is not None and min(m["g"]) == nd - 1
    mp = m is not None and max(m["g"]) == nd - 1
    v, why = 0.0, ""
    if w.mode == "default" and min(n) >= 1:
        H = [sum(hp(p) for p in P if p.team == t) for t in (0, 1)]
        if n == [1, 1]:
            v, why = 0.55 + (0.45 if min(H) < 0.4 else 0.2), "마지막 1대1"
        elif min(n) == 1:
            t = n.index(1)
            v, why = 0.45 if H[t] > 0.5 else 0.3, "1대%d · 벼랑 끝 힘 %.1f배" % (n[1 - t], _LGB_EDGE[0] ** (n[1 - t] - 1)) if n[1 - t] > 1 else "1대1"
        elif sum(n) <= 4 and abs(H[0] - H[1]) < 0.6:
            v, why = 0.4, "승부처"
    elif w.mode == "gemgrab" and w.gem_countdown_active:
        c = w.gem_countdown_timer
        v, why = (0.9 if c < 4 else 0.55 if c < 8 else 0.3), "%d초 남음" % math.ceil(c)
    elif w.mode == "hotzone":
        a, b = _lg_score(w)
        if max(a, b) >= 75:
            v, why = (0.85 if min(a, b) >= 70 else 0.45), "끝이 보인다"
    elif w.mode == "yujunball" and w.yb is not None:
        a, b = w.yb["score"]
        if w.remaining < 25 and a == b:
            v, why = 0.7, "한 골이면 끝"
    if v and w.mode == "default" and m is not None:                                # 이미 기운 판은 긴장되지 않음
        q = m.get("live", 0.5)
        v *= max(0.0, min(1.0, (0.5 - abs(q - 0.5)) / 0.16)) if n != [1, 1] else 1.0
    if v > 0.05 and (last or mp):
        v = min(1.0, v + (0.2 if last else 0.1))
        why = ("마지막 판 · " if last else "매치 포인트 · ") + why
    return v, why


def _lgc_slow(w, m):
    """둘 다 한 방이면 끝나는 결투 순간만 짧게 느리게 (한 판에 자주 안 나오게)"""
    c = _lgc_state(w)
    t = _bs_time.time()
    if t < c["slow"]:
        return 0.45
    if t < c["cd"] or w.mode != "default" or _LG_SET["spd"] > 2:
        return 1.0
    P = [p for p in w.players if p.__dict__.get("_lg") and p.alive]
    A, B = [p for p in P if p.team == 0], [p for p in P if p.team == 1]
    if len(A) == 1 and len(B) == 1 and max(A[0].hp / A[0].max_hp, B[0].hp / B[0].max_hp) < 0.45 and (A[0].pos - B[0].pos).length() < 520:
        c["slow"], c["cd"] = t + 1.5, t + 7.0
        _sfx("charge", 0.7)
        return 0.45
    return 1.0


_lgc_hud_prev = _lgx_hud


def _lgx_hud(sc, w):
    c = _lgc_state(w)
    v, why = _lgc_tense(w) if w.state == "playing" else (0.0, "")
    c["v"] += (v - c["v"]) * 0.08
    if v:
        c["why"] = why
    x = c["v"]
    if x > 0.62 and not c.get("mus"):                                              # 승부처 음악 (한 판에 한 번)
        c["mus"] = True
        _bs_music("clutch")
    if x > 0.28:
        now = _bs_time.time()
        gap = 0.95 - 0.5 * x
        if now - c["beat"] > gap:                                                  # 심장 소리: 급할수록 빨라짐
            c["beat"] = now
            _sfx("heart", 0.35 + 0.5 * x)
        u = max(0.0, 1 - (now - c["beat"]) / 0.35)
        k = int(6 + 12 * u * x)
        col = (int(120 + 135 * x), int(60 - 30 * x), 60)
        for r in ((0, 0, WIDTH, k), (0, HEIGHT - k, WIDTH, k), (0, 0, k, HEIGHT), (WIDTH - k, 0, k, HEIGHT)):
            pygame.draw.rect(sc, col, r)
        if c["why"] and _LG_SET["hud"]:
            q = pygame.Rect(0, 0, _ui_font_big(30).size(c["why"])[0] + 60, 46)
            q.midtop = (WIDTH // 2, 276)
            pygame.draw.rect(sc, (60, 10, 20), q, border_radius=22)
            pygame.draw.rect(sc, col, q, 3 + int(3 * u), border_radius=22)
            _lg_t(sc, c["why"], (q.centerx, q.y + 4), 30)
    return _lgc_hud_prev(sc, w)


_lgc_tick_prev = _lgx_tick


def _lgx_tick(w, dt):
    """기록용 눈: 3초 동안 넣은 피해, 가장 위험했던 순간, 혼자 남아 버틴 시간"""
    c = _lgc_state(w)
    if w.time >= c.get("at", 0.0):
        c["at"] = w.time + 0.25
        P = [p for p in w.players if p.__dict__.get("_lg")]
        for p in P:
            L = c["burst"].setdefault(p._lg, [])
            L.append(p.damage_dealt)
            del L[:-13]
        for t in (0, 1):
            A = [p for p in P if p.team == t and p.alive]
            E = [p for p in P if p.team != t and p.alive]
            if A and w.mode == "default":
                d = sum(p.hp / max(1.0, p.max_hp) for p in A) - sum(p.hp / max(1.0, p.max_hp) for p in E)
                c["low"][t] = min(c["low"][t], d)
                if len(A) == 1 and len(E) >= 2:
                    c["alone"][t] = max(c["alone"][t], len(E))
    return _lgc_tick_prev(w, dt)


def _lgc_score(w, m, win):
    """이 판이 얼마나 명장면이었나 → (점수, 제목)"""
    c = _lgc_state(w)
    P = [p for p in w.players if p.__dict__.get("_lg") and p.team == win]
    pn = lambda p: _LG_T[m["t"][win]][6][p._lg[1]]
    b = max(P, key=lambda p: _lg_k(p))
    S = [(1.0, "%s의 마무리" % pn(b))]
    if c["alone"][win] >= 2:
        S.append((3.0 + c["alone"][win], "%s, 1대%d를 뒤집다" % (pn(next((p for p in P if p.alive), b)), c["alone"][win])))
    lp = (m.get("lowp") or [0.5, 0.5])[win]
    if lp < 0.3:
        S.append((2.0 + (0.3 - lp) * 8, "승률 %d%%에서 역전" % max(1, round(lp * 100))))
    if w.mode == "default" and _lg_k(b) >= 2:
        S.append((1.5 + _lg_k(b) * 0.6, "%s %d킬" % (pn(b), _lg_k(b))))
    L = [p for p in P if p.alive]
    if w.mode == "default" and len(L) == 1 and L[0].hp < L[0].max_hp * 0.15:
        S.append((3.6, "체력 %d%%로 버틴 %s" % (max(1, round(100 * L[0].hp / L[0].max_hp)), pn(L[0]))))
    if min(m["g"]) == _LG_G2W[m["mode"]] - 1:
        S = [(a + 1.2, s) for a, s in S]
    return max(S)


# ---------------- 기록: 선수 통산 · 상대 전적 ----------------
def _lgc_key(a, b):
    x, y = _LG_T[a][1], _LG_T[b][1]
    return (x + "-" + y, 0) if x < y else (y + "-" + x, 1)


def _lgc_h2h(a, b):
    """(a 가 이긴 수, b 가 이긴 수)"""
    k, f = _lgc_key(a, b)
    v = (_lg_rec().get("vs") or {}).get(k) or [0, 0]
    return (v[1], v[0]) if f else (v[0], v[1])


def _lgc_pl(t, j):
    """선수 통산 [경기, 승, 처치, 쓰러짐, MVP]"""
    return (_lg_rec().get("pl") or {}).get("%s%d" % (_LG_T[t][1], j)) or [0, 0, 0, 0, 0]


def _lgc_save(rec, m, win):
    D = m["st_all"]
    k, f = _lgc_key(*m["t"])
    v = rec.setdefault("vs", {}).setdefault(k, [0, 0])
    v[win ^ f] += 1
    mv = _lg_mvp(D, win) if D else None
    for (t, j), q in D.items():
        r = rec.setdefault("pl", {}).setdefault("%s%d" % (_LG_T[m["t"][t]][1], j), [0, 0, 0, 0, 0])
        r[0] += 1
        r[1] += t == win
        r[2] += int(q[0])
        r[3] += int(q[1])
        r[4] += (t, j) == mv


_lgc_clean_prev = _pg_clean


def _pg_clean(s):
    out = _lgc_clean_prev(s)
    r = s.get("lg") if isinstance(s.get("lg"), dict) else {}
    tg = {t[1] for t in _LG_T}
    for k, n, ok in (("vs", 2, lambda x: len(x) == 7 and x[:3] in tg and x[4:] in tg), ("pl", 5, lambda x: x[:-1] in tg and x[-1] in "012")):
        d = r.get(k) if isinstance(r.get(k), dict) else {}
        out["lg"][k] = {str(a): [_bk_int(x, 0, 99999, 0) for x in v[:n]] for a, v in d.items() if ok(str(a)) and isinstance(v, list) and len(v) == n}
    return out


# ---------------- 해설 늘리기: 같은 사실도 여러 말로, 새로운 볼거리 ----------------
_lgc_read_prev = _lg_read


def _lg_read(w, m):
    out = _lgc_read_prev(w, m)
    c = _lgc_state(w)
    R, T = R_VIS, m["t"]
    P = [p for p in w.players if p.__dict__.get("_lg")]
    A = [p for p in P if p.alive]
    pn = lambda p: _LG_T[T[p._lg[0]]][6][p._lg[1]]
    tn = lambda t: _LG_T[T[t]][0]
    new = []
    nn = [sum(1 for p in A if p.team == t) for t in (0, 1)]
    add = lambda k, *L: new.append((k, R.choice(L)))
    for p in A:
        L = c["burst"].get(p._lg) or [0]
        b = L[-1] - L[0]
        if b > 1500:
            add("burst%s" % (p._lg,), "%s, 3초 만에 %s점! 불이 붙었습니다" % (pn(p), "{:,}".format(int(b))), "보셨나요? %s 선수가 순식간에 %s점을 쏟아 냈어요" % (pn(p), "{:,}".format(int(b))), "%s의 화력이 폭발합니다! 막을 사람이 있나요?" % pn(p))
    for p in A:                                                                    # 밴픽이 지금 어떻게 나오나
        E = [e for e in A if e.team != p.team]
        if E and _lg_k(p) >= 1:
            v = _lg_vs(p.archetype, [e.archetype for e in E], w.mode)
            if v > 0.62:
                add("dr%s" % (p._lg,), "%s를 고른 이유가 나오네요. 남은 상대에게 전부 유리합니다" % _lg_nm(p.archetype), "밴픽에서 가져온 %s, 지금 제값을 합니다" % _lg_nm(p.archetype))
            elif v < 0.36:
                add("drb%s" % (p._lg,), "%s에게 남은 상대는 까다롭습니다. 그런데도 %s 선수가 해내고 있어요" % (_lg_nm(p.archetype), pn(p)))
    for p in P:
        g = _lgc_pl(T[p._lg[0]], p._lg[1])
        if g[0] >= 2 and _lg_k(p) >= 1:
            add("ca%s" % (p._lg,), "%s 선수, 통산 %d경기 %d킬째입니다" % (pn(p), g[0] + 1, g[2] + _lg_k(p) + m["st_all"].get(p._lg, [0])[0]), "통산 MVP %d번, %s 선수가 또 이름값을 합니다" % (g[4], pn(p)) if g[4] else "%s 선수는 아직 MVP가 없어요. 오늘일까요?" % pn(p))
    if w.mode == "default" and nn[0] != nn[1] and min(nn):
        t = 0 if nn[0] < nn[1] else 1
        add("edge", "%s, 벼랑 끝 힘이 켜졌습니다! 수는 적어도 한 방은 더 아파요" % tn(t), "숫자만 보고 들어가면 큰일 납니다. %s 지금 공격이 %.1f배예요" % (tn(t), _LGB_EDGE[0] ** abs(nn[0] - nn[1])))
    a, b = _lgc_h2h(*T)
    if a + b >= 2:
        t = 0 if a > b else 1
        add("h2h", "두 팀 상대 전적은 %d 대 %d. %s" % (a, b, "완전히 팽팽합니다" if a == b else "%s가 천적이에요" % tn(t)))
    sb = m.get("subin")
    if sb and sb[0] < 2:
        p = next((p for p in A if p._lg == (sb[0], sb[1])), None)
        if p is not None and p.archetype == sb[2]:
            add("subok" if _lg_k(p) else "subin", "교체로 들어온 %s, 벌써 %d킬! 감독의 수가 통했습니다" % (_lg_nm(p.archetype), _lg_k(p)) if _lg_k(p) else "교체 투입된 %s, 이제 값어치를 해야 합니다" % _lg_nm(p.archetype))
    if w.mode == "default" and 0 < w.gas_start - w.time < 5:
        add("gas0", "곧 가스가 좁혀 옵니다. 가운데 자리싸움이 시작돼요", "이제 숨을 곳이 줄어듭니다. 가스가 들어와요")
    elif w.mode == "default" and w.time > w.gas_start and w.gas_radius < 520:
        add("gas1", "가스 때문에 도망갈 데가 없습니다. 여기서 끝나요!", "자리가 이만큼 좁아졌습니다! 이제는 정면 승부예요")
    far = [p for p in A if len([q for q in A if q.team == p.team]) >= 2 and min((q.pos - p.pos).length() for q in A if q.team == p.team and q is not p) > 800]
    if far:
        add("far", "%s 선수가 혼자 멀리 떨어져 있어요. 옆을 노리는 걸까요?" % pn(far[0]), "%s, 동료와 갈라졌습니다. 물리면 도와줄 사람이 없어요" % pn(far[0]))
    if c["v"] > 0.6:
        add("ten", "지금 숨 쉬는 소리도 안 들립니다", "손에 땀이 나네요. 여기서 한 발이 전부입니다", "이런 경기를 보려고 오신 거잖아요!", "누가 먼저 실수하느냐입니다")
        new[-1], new[0] = new[0], new[-1]
    k = new[:1] if c["v"] > 0.6 else []
    rest = new[len(k):]
    R.shuffle(rest)
    return k + rest[:2] + out


_lgc_adj_prev = _lgb_adjust


def _lgb_adjust(m, win):
    out = _lgc_adj_prev(m, win)
    lo = 1 - win
    m["subin"] = (lo, out[lo][3], out[lo][1]) if out[lo][1] else None
    return out
