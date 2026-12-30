# ================ V156: 올스타전 — 시즌이 끝나면 그 시즌에 가장 잘한 여섯 선수가 두 팀으로 ================
_LGA_N = len(_LG_T)                                                                # 진짜 팀 수. 올스타 두 팀은 경기하는 동안만 뒤에 붙음
_LGA_FROM = {}                                                                     # (올스타 팀, 자리) → (원래 팀, 자리)
_lga2_trait, _lga2_plan, _lga2_elo, _lga2_save, _lga2_job, _lga2_clean, _lga2_ndraw = _lgb_trait, _lgh_plan, _lg_elo, _lgc_save, _lga_job, _pg_clean, _lgn_draw


def _lgb_trait(team, seat):
    if team >= _LGA_N:
        team, seat = _LGA_FROM.get((team, seat), (0, seat))
    return _lga2_trait(team, seat)


def _lgh_plan(t):
    return "mix" if t >= _LGA_N else _lga2_plan(t)


def _lg_elo(rec, a, b, win):
    if max(a, b) >= _LGA_N:                                                        # 올스타전은 리그 점수·전적에 안 들어감
        return None
    return _lga2_elo(rec, a, b, win)


def _lgc_save(rec, m, win):
    if max(m["t"]) >= _LGA_N:
        return None
    return _lga2_save(rec, m, win)


def _lgas_pick():
    """올스타 여섯: 본 경기 2번 이상, MVP 횟수 → 킬 순 (시상과 같은 기준). 한 팀에서 최대 두 명"""
    tg, n, out = {_LG_T[i][1]: i for i in range(_LGA_N)}, {}, []
    P = sorted(((v[3], v[1], -v[2], k) for k, v in _lgn_rec()["sp"].items() if v[0] >= 2), reverse=True)
    for q in P:
        t = tg.get(q[3][:-1])
        if t is None or n.get(t, 0) >= 2:
            continue
        n[t] = n.get(t, 0) + 1
        out.append((t, int(q[3][-1])))
        if len(out) == 6:
            return out
    return []


def _lgas_ready(d):
    return d["ch"] >= 0 and int(_lg_rec().get("as", 0) or 0) != d["no"] and len(_lgas_pick()) == 6


def _lgas_play(screen, font, kc, d, need, want):
    P = _lgas_pick()
    if len(P) != 6:
        return
    S = ([P[0], P[3], P[4]], [P[1], P[2], P[5]])                                   # 1위 쪽과 2위 쪽이 공평하게
    del _LG_T[_LGA_N:]
    _LGA_FROM.clear()
    for k in [k for k in _LG_ART if len(k) > 1 and isinstance(k[0], int) and k[0] >= _LGA_N]:
        del _LG_ART[k]
    try:
        for i, L in enumerate(S):
            c = _LG_T[L[0][0]]
            fav = []
            for t, j in L:
                fav.append((_lg_sig(t, j) + _lg_ids()[:4])[:4])
            sg = " ".join(fav[j][q] for q in range(4) for j in range(3))            # 각자 자기 장기 캐릭터를 그대로 가져옴
            _LG_T.append(("팀 " + c[6][L[0][1]], "AS%d" % i, ((255, 190, 60), (120, 116, 255))[i], c[3], "올스타 %s" % ("1위" if i == 0 else "2위") + "가 이끄는 팀", sg, tuple(_LG_T[t][6][j] for t, j in L)))
            for j, q in enumerate(L):
                _LGA_FROM[(_LGA_N + i, j)] = q
        _lg_rec()["as"] = d["no"]
        m = _lg_new(_LGA_N, _LGA_N + 1, need, want, "시즌 %d 올스타전" % d["no"])
        win = _lg_match(screen, font, kc, m)
        d.setdefault("nw", []).append([10, _lg_josa("올스타전은 %s의 승리!" % _LG_T[m["t"][win]][0])])
        _pg_save()
    finally:
        del _LG_T[_LGA_N:]
        _LGA_FROM.clear()


def _lga_job(bt):
    if _LG_SET["auto"] and any(k == "star" for k, _ in bt.L):                       # 틀어 놓기: 다음 시즌 전에 올스타전부터
        return "star", 12.0
    return _lga2_job(bt)


def _pg_clean(s):
    out = _lga2_clean(s)
    try:
        v = int(s["lg"].get("as", 0) or 0)
        if v > 0:
            out["lg"]["as"] = min(9999, v)
    except Exception:
        pass
    return out
