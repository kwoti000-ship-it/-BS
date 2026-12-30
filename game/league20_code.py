# ================ V154: 리그 이야기 — 연승 · 천적 · 이변 · 시즌 소식 · 시상식 (전부 실제 기록에서) ================
_lgn_put_prev, _lgn_new_prev, _lgn_save_prev, _lgn_clean_prev, _lgn_match_prev = _lgs_put, _lgs_new, _lgc_save, _pg_clean, _lg_match


def _lgn_rec():
    r = _lg_rec()
    for k in ("sk", "du", "sp"):                                                   # 연승(+)·연패(-) / 선수 맞대결 / 이번 시즌 선수 기록
        if not isinstance(r.get(k), dict):
            r[k] = {}
    return r


def _lgn_streak(w, l):
    """연승·연패를 새로 적고 (이긴 팀의 새 연승, 진 팀이 방금까지 하던 연승, 이긴 팀이 방금까지 하던 연패)"""
    S = _lgn_rec()["sk"]
    a, b = _LG_T[w][1], _LG_T[l][1]
    x, y = int(S.get(a, 0)), int(S.get(b, 0))
    S[a], S[b] = max(1, x + 1), min(-1, y - 1)
    return S[a], max(0, y), max(0, -x)


def _lgn_pick(L, *q):
    """같은 결과는 늘 같은 문장 (다시 그려도 안 바뀜)"""
    return L[sum(int(x) * k for x, k in zip(q, (7, 13, 29, 5))) % len(L)]


def _lgs_put(d, i, a, b, s):
    T0 = _lgs_table(d)
    w, l = (a, b) if s[0] > s[1] else (b, a)
    pw, pl = T0.index(w) + 1, T0.index(l) + 1
    _lgn_put_prev(d, i, a, b, s)
    st, br, un = _lgn_streak(w, l)
    W, L_ = _LG_T[w][0], _LG_T[l][0]
    N, rd = d.setdefault("nw", []), d["rd"]
    q = (rd, i, w, l)
    t = None
    if rd == 10:
        t = "%s, 시즌 %d 우승! 결승에서 %s 꺾었다" % (W, d["no"], L_)
    elif rd == 9:
        t = "%s 결승 진출! %s의 시즌은 여기까지" % (W, L_)
    elif rd >= 3 and pw - pl >= 5:
        t = _lgn_pick(("이변! %d위 %s, %d위 %s 잡았다" % (pw, W, pl, L_), "%d위 %s의 반란, %d위 %s 무너졌다" % (pw, W, pl, L_)), *q)
    elif br >= 3:
        t = "%s의 %d연승, %s 앞에서 멈췄다" % (L_, br, W)
    elif un >= 3:
        t = "%s, 드디어 %d연패 탈출" % (W, un)
    elif st >= 3:
        t = _lgn_pick(("%s %d연승! 막을 팀이 없다" % (W, st) if _lgs_table(d).index(w) < 3 else "%s %d연승! 순위표를 거슬러 올라간다" % (W, st), "%s의 질주, 벌써 %d연승째" % (W, st)), *q)
    elif rd >= 2 and _lgs_table(d)[0] == w and T0[0] != w:
        t = "선두가 바뀌었다! %s 1위로" % W
    elif rd >= 1 and int(_lgn_rec()["sk"].get(_LG_T[l][1], 0)) <= -3:
        t = "%s %d연패, 분위기가 무겁다" % (L_, -int(_lgn_rec()["sk"][_LG_T[l][1]]))
    if t:
        N.append([rd, _lg_josa(t)])
        del N[:-14]


def _lgs_new(no):
    r = _lgn_rec()
    r["sp"], r["sk"] = {}, {}
    return _lgn_new_prev(no)


def _lgn_pk(t, j):
    return "%s%d" % (_LG_T[t][1], j)


def _lgc_save(rec, m, win):
    _lgn_save_prev(rec, m, win)
    r, T = _lgn_rec(), m["t"]
    for ((ta, ja), (tb, jb)), n in (m.get("duel") or {}).items():                    # 선수 맞대결 통산
        k = _lgn_pk(T[ta], ja) + ">" + _lgn_pk(T[tb], jb)
        r["du"][k] = int(r["du"].get(k, 0)) + int(n)
    if len(r["du"]) > 700:                                                         # 너무 많아지면 적게 만난 기록부터 버림
        r["du"] = dict(sorted(r["du"].items(), key=lambda x: -x[1])[:500])
    if str(m.get("title", "")).startswith("시즌"):
        mv = _lg_mvp(m["st_all"], win) if m["st_all"] else None
        for (t, j), q in m["st_all"].items():
            v = r["sp"].setdefault(_lgn_pk(T[t], j), [0, 0, 0, 0])
            v[0] += 1
            v[1] += int(q[0])
            v[2] += int(q[1])
            v[3] += (t, j) == mv
    else:
        _lgn_streak(T[win], T[1 - win])


def _lgn_points(m):
    """경기 전 관전 포인트 (최대 3개)"""
    r, T = _lgn_rec(), m["t"]
    out = []
    best = None
    for j in range(3):                                                             # 천적·맞수
        for q in range(3):
            x = int(r["du"].get(_lgn_pk(T[0], j) + ">" + _lgn_pk(T[1], q), 0))
            y = int(r["du"].get(_lgn_pk(T[1], q) + ">" + _lgn_pk(T[0], j), 0))
            if x + y >= 4:
                v = (abs(x - y) if max(x, y) >= 2 * min(x, y) + 2 else 0) + (x + y) * 0.3
                if best is None or v > best[0]:
                    best = (v, j, q, x, y)
    for t in (0, 1):
        s, nm = int(r["sk"].get(_LG_T[T[t]][1], 0)), _LG_T[T[t]][0]
        if s >= 2:
            out.append((abs(s) + 1, "%s, %d연승 중" % (nm, s)))
        elif s <= -2:
            out.append((abs(s), "%s, %d연패 탈출 도전" % (nm, -s)))
    if best:
        _, j, q, x, y = best
        a, b = _LG_T[T[0]][6][j], _LG_T[T[1]][6][q]
        s = "%s, %s의 천적? 통산 %d:%d" % ((a, b, x, y) if x > y else (b, a, y, x)) if max(x, y) >= 2 * min(x, y) + 2 else "%s 대 %s, 통산 %d:%d" % (a, b, x, y)
        out.append((3.5, s))
    P = [(int(v[3]), int(v[1]), t, j) for t in (0, 1) for j in range(3) for v in [r["sp"].get(_lgn_pk(T[t], j))] if v and v[0] >= 2]
    if P:
        a = max(P)
        if a[0] >= 2:
            out.append((3.0, "%s, 이번 시즌 MVP %d번" % (_LG_T[T[a[2]]][6][a[3]], a[0])))
    out.sort(key=lambda x: -x[0])
    return [_lg_josa(s) for _, s in out[:3]]


def _lg_match(screen, font, kc, m):
    m["pts"] = _lgn_points(m)
    return _lgn_match_prev(screen, font, kc, m)


def _lgn_awards():
    """시즌 시상: 본 경기 기록에서 [(상, 선수, 팀, 설명)]"""
    P = [(k, v) for k, v in _lgn_rec()["sp"].items() if v[0] >= 2]
    if not P:
        return []
    tg = {q[1]: i for i, q in enumerate(_LG_T)}
    out = []
    for nm, key, tx in (("시즌 MVP", lambda v: (v[3], v[1]), lambda v: "MVP %d번" % v[3]), ("킬 1위", lambda v: (v[1], -v[2]), lambda v: "%d킬" % v[1]),
                        ("생존왕", lambda v: (-v[2] / v[0], v[1]), lambda v: "경기당 %.1f데스" % (v[2] / v[0]))):
        k, v = max(P, key=lambda q: key(q[1]))
        t = tg.get(k[:-1])
        if t is not None and (nm != "시즌 MVP" or v[3] > 0):
            out.append((nm, _LG_T[t][6][int(k[-1])], t, tx(v)))
    return out


def _lgn_draw(screen, d, now):
    """시즌 화면: 우승 뒤에는 시상, 그 전에는 소식 한 줄씩"""
    if d["ch"] >= 0:
        for i, (nm, p, t, tx) in enumerate(_lgn_awards()):
            r = pygame.Rect(1010 + i * 304, 902, 292, 102)
            pygame.draw.rect(screen, (13, 16, 36), r, border_radius=20)
            pygame.draw.rect(screen, _LG_T[t][2], r, 3, border_radius=20)
            _lg_t(screen, nm, (r.centerx, r.y + 6), 22, (255, 226, 120))
            _lg_t(screen, p, (r.centerx, r.y + 32), 32, mw=270)
            _lg_t(screen, tx, (r.centerx, r.y + 72), 20, (200, 210, 236), sh=False)
        return
    N = d.get("nw") or []
    if N:
        N = N[-5:][::-1]
        rd, s = N[int(now / 4.0) % len(N)]
        r = pygame.Rect(1010, 952, 906, 46)
        pygame.draw.rect(screen, (150, 28, 52), r, border_radius=14)
        _lg_t(screen, "소식", (r.x + 18, r.y + 8), 26, (255, 232, 150), al="l")
        _lg_t(screen, s, (r.x + 88, r.y + 8), 26, al="l", mw=800)


def _pg_clean(s):
    out = _lgn_clean_prev(s)
    r = s.get("lg") if isinstance(s.get("lg"), dict) else {}
    o = out.get("lg")
    if not isinstance(o, dict):
        return out
    TG = {q[1] for q in _LG_T}
    ok = lambda k: isinstance(k, str) and k[:-1] in TG and k[-1:] in ("0", "1", "2")
    I = lambda v, m=99999: max(0, min(m, int(v)))
    try:
        o["sk"] = {k: max(-99, min(99, int(v))) for k, v in dict(r.get("sk") or {}).items() if k in TG}
        o["du"] = {k: I(v) for k, v in list(dict(r.get("du") or {}).items())[:800] if k.count(">") == 1 and all(ok(x) for x in k.split(">"))}
        o["sp"] = {k: [I(x) for x in v[:4]] for k, v in dict(r.get("sp") or {}).items() if ok(k) and len(v) >= 4}
    except Exception:
        o["sk"], o["du"], o["sp"] = {}, {}, {}
    try:
        N = r["ss"].get("nw")
        if isinstance(N, list) and isinstance(o.get("ss"), dict):
            o["ss"]["nw"] = [[I(q[0], 10), str(q[1])[:80]] for q in N[-14:]]
    except Exception:
        pass
    return out
