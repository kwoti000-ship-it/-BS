# ======================= V85 밴픽: 출전 순서까지 서로 수 싸움 (내쉬 균형) + 모드별 릴레이 보정 =======================
# 완성된 두 조합의 값 = 양쪽이 서로 순서를 최선으로 고를 때의 릴레이 승률 (6x6 순서 게임의 균형값).
#   V84 는 "상대는 강한 순으로 나온다"고 가정 → 상대가 순서를 바꾸면 깨지는 조합을 좋게 봤음.
# 사람 상대(로컬): 사람 출전 순서 = 사람이 고른 순서 (공개 정보) → 그 순서를 그대로 보고 카운터.
# 모드별 릴레이 이월(carry)은 실제 경기 7,978판으로 맞춤.  공개 정보(밴·픽·픽 순서)만 씀.
import itertools as _v85_it

_V85_W = {"nc": 18, "nb": 12, "pool": 26, "fp": 160, "nash": 1.0,
          "c_knockout": 0.8, "c_gemgrab": 0.8, "c_hotzone": 0.9, "c_heist": 0.2, "c_boss": 0.5, "struct": 1.0}
_V85_KNOWN = [False]      # True: 상대 출전 순서 = 상대 픽 순서 (사람)


def _v85_carry(mode):
    return float(_V85_W.get("c_" + str(mode), _V84_W.get("carry", 0.72)))


# 실제 경기 구조 (게임 코드 그대로):
#   녹아웃 = 경기 전체 릴레이 / 젬그랩·핫존 = 매 라운드 1번부터, 죽으면 다음 선수(1→2→3→1 순환), 3판 2선승
#   하이스트 = 같은 순환이지만 실측상 릴레이(이월 낮음)가 더 잘 맞음 / 보스 사냥 = 라운드마다 시작 선수가 1·2·3번으로 바뀜
# 순환 모델: 결투 D번 동안 진 쪽이 다음 선수로 바뀜, 이긴 쪽은 다친 채 계속(c) → 결투 승수로 라운드 승률.
# 모드별 형태·수치는 V83/V84 경쟁전 7,978경기 로그 가능도로 맞춤 (릴레이 대비 로그손실 핫존 0.648→0.604, 젬그랩 0.650→0.625)
_V85_ST = {"knockout": ("chain", 10, 0.5, 1.1), "gemgrab": ("chain", 8, 0.55, 1.1), "hotzone": ("chain", 8, 0.55, 1.05),
           "boss": ("rot", 8, 0.5, 1.0), "heist": ("relay", 0, 0.2, 1.0)}


def _v85_relayP(P, c):
    n, m = len(P), len(P[0]) if P else 0
    memo = {}

    def f(i, j, who):
        if i >= n:
            return 0.0
        if j >= m:
            return 1.0
        k = (i, j, who)
        if k in memo:
            return memo[k]
        p = P[i][j]
        if who == 0:
            p *= c
        elif who == 1:
            p = 1 - (1 - p) * c
        r = p * f(i, j + 1, 0) + (1 - p) * f(i + 1, j, 1)
        memo[k] = r
        return r
    return f(0, 0, -1)


def _v85_chain(P, D, c, s0, sc):
    n, m = len(P), len(P[0])
    st = {(s0 % n, s0 % m, 0): 1.0}
    mu = 0.0
    var = 0.0
    for _ in range(D):
        nx = {}
        q = 0.0
        for (i, j, w), pr in st.items():
            p = P[i][j]
            if w == 1:
                p *= c
            elif w == 2:
                p = 1.0 - (1.0 - p) * c
            q += pr * p
            k1 = (i, (j + 1) % m, 1)
            k2 = ((i + 1) % n, j, 2)
            nx[k1] = nx.get(k1, 0.0) + pr * p
            nx[k2] = nx.get(k2, 0.0) + pr * (1.0 - p)
        st = nx
        mu += q
        var += q * (1.0 - q)
    import math as _m
    z = (mu - D * 0.5) / _m.sqrt(max(1e-6, var))
    r = 0.5 * (1.0 + _m.erf(z / 1.4142135623730951))
    return min(0.999, max(0.001, 0.5 + (r - 0.5) * sc))


def _v85_mp(P, mode):
    """순서가 정해진 두 조합(행=내 순서, 열=상대 순서의 1대1 승률표)의 경기 승률"""
    if not P or not P[0]:
        return 0.5
    if not _V85_W.get("struct", 1.0):
        return _v85_relayP(P, _v85_carry(mode))
    kind, D, c, sc = _V85_ST.get(mode, _V85_ST["knockout"])
    if kind == "relay":
        return _v85_relayP(P, c)
    if kind == "rot":
        r0, r1, r2 = (_v85_chain(P, D, c, s, sc) for s in (0, 1, 2))
        return r0 * r1 + r0 * (1 - r1) * r2 + (1 - r0) * r1 * r2
    r = _v85_chain(P, D, c, 0, sc)
    return r * r * (3.0 - 2.0 * r)


def _v85_base(my, en, mode):
    return [[_v71_pwin(a, b, mode) for b in en] for a in my]


def _v85_seq_p(my, en, mode):
    return _v85_mp(_v85_base(list(my), list(en), mode), mode)


def _v85_mat(my, en, mode):
    my, en = list(my), list(en)
    base = _v85_base(my, en, mode)
    pi = list(_v85_it.permutations(range(len(my))))
    qi = list(_v85_it.permutations(range(len(en))))
    M = [[_v85_mp([[base[a][b] for b in q] for a in p], mode) for q in qi] for p in pi]
    return [[my[a] for a in p] for p in pi], [[en[b] for b in q] for q in qi], M


def _v85_nash(M, iters=None):
    """제로섬 행렬 게임 (행=나, 최대화) 가상 플레이 → (값, 내 혼합, 상대 혼합)"""
    n, m = len(M), len(M[0])
    it = int(iters or _V85_W.get("fp", 160))
    rc, cc = [0] * n, [0] * m
    rs, cs = [0.0] * n, [0.0] * m       # 행 누적 보수 (상대 혼합 대비), 열 누적 보수
    i, j = 0, 0
    lo, hi = 0.0, 1.0
    for k in range(1, it + 1):
        rc[i] += 1
        cc[j] += 1
        for a in range(n):
            rs[a] += M[a][j]
        for b in range(m):
            cs[b] += M[i][b]
        i = max(range(n), key=lambda a: rs[a])
        j = min(range(m), key=lambda b: cs[b])
        hi = min(hi, rs[i] / k) if k > 1 else rs[i] / k
        lo = max(lo, cs[j] / k) if k > 1 else cs[j] / k
    tot = float(sum(rc))
    return 0.5 * (lo + hi), [x / tot for x in rc], [x / sum(cc) for x in cc]


def _v85_eval(my, en, mode):
    try:
        if _V85_KNOWN[0]:
            return max(_v85_seq_p(p, en, mode) for p in _v85_it.permutations(list(my)))
        if not _V85_W.get("nash", 1.0):
            eo = _v69_order(list(en), mode)
            return max(_v85_seq_p(p, eo, mode) for p in _v85_it.permutations(list(my)))
        P, Q, M = _v85_mat(my, en, mode)
        return _v85_nash(M)[0]
    except Exception:
        return 0.5


def _v85_order(my, en, mode, en_fixed=None, how="nash", salt=0):
    """내 출전 순서. en_fixed: 상대 순서를 아는 경우(사람=픽 순서) 그 순서에 최선.
    how='nash': 순서 수 싸움 균형 혼합에서 뽑음(판마다 결정적), 'l2': 상대가 '내가 강한 순'이라 보고 맞춘다고 가정."""
    try:
        my, en = list(my), list(en)
        if not en:
            return _v69_order(my, mode)
        if en_fixed is not None:
            return list(max(_v85_it.permutations(my), key=lambda o: _v85_seq_p(o, en_fixed, mode)))
        if how == "l2":
            mo0 = _v69_order(my, mode)
            eo = list(max(_v85_it.permutations(en), key=lambda o: 1.0 - _v85_seq_p(mo0, o, mode)))
            return list(max(_v85_it.permutations(my), key=lambda o: _v85_seq_p(o, eo, mode)))
        P, Q, M = _v85_mat(my, en, mode)
        v, x, y = _v85_nash(M)
        import zlib
        r = (zlib.crc32(("|".join(my) + "#" + "|".join(sorted(en)) + "#%d" % salt).encode()) % 10007) / 10007.0
        acc = 0.0
        for p, px in zip(P, x):
            acc += px
            if r <= acc:
                return list(p)
        return list(P[max(range(len(P)), key=lambda a: x[a])])
    except Exception:
        return _v69_order(list(my), mode)


def _v85_val(c, opp, mode):
    return _v84_val(c, opp, mode)


def _v85_roll(my, en, av, mode, me_next):
    my, en = list(my), list(en)
    pool = sorted(av, key=lambda x: -_v71_str(x, mode))[:int(_V85_W.get("pool", 26))]
    turn = 0 if me_next else 1
    while (len(my) < 3 or len(en) < 3) and pool:
        if turn == 0 and len(my) < 3:
            c = max(pool, key=lambda x: _v85_val(x, en, mode))
            my.append(c)
            pool.remove(c)
        elif turn == 1 and len(en) < 3:
            c = max(pool, key=lambda x: _v85_val(x, my, mode))
            en.append(c)
            pool.remove(c)
        turn = 1 - turn
    return _v85_eval(my, en, mode)


def _v85_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        if not _v71_table().get("modes"):
            return _v71_pick(ban, unavailable, archetypes, my, enemy, default)
        mode = _BS_CUR_MODE[0]
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default
        if ban:
            cand = sorted(av, key=lambda a: -_v71_str(a, mode))[:int(_V85_W["nb"])]
            nb_left = max(0, 5 - len([x for x in unavailable]))
            best, bv = None, -1.0
            for b in cand:
                rest = [x for x in av if x != b]
                rest2 = sorted(rest, key=lambda a: -_v71_str(a, mode))[min(nb_left, 4):]
                v = 0.5 * _v85_roll(my, enemy, rest2, mode, True) + 0.5 * _v85_roll(my, enemy, rest2, mode, False)
                if v > bv:
                    bv, best = v, b
            return best or default
        cand = sorted(av, key=lambda a: -_v85_val(a, enemy, mode))[:int(_V85_W["nc"])]
        best, bv = None, -1.0
        for c in cand:
            rest = [x for x in av if x != c]
            v = _v85_roll(list(my) + [c], enemy, rest, mode, False)
            if v > bv:
                bv, best = v, c
        return best or default
    except Exception:
        return default


_V85_USE = {"pick": True, "order": True}      # V85 채택: 사람처럼 순서 고정 상대에게 V84 대비 +4.0%p (1,200경기 짝 비교), AI끼리 V84 상대 55.6% (1,200경기)


_v85_gp_prev = _v84_game_pick
_v85_go_prev = _v84_game_order


def _v84_game_pick(ban, unavailable, archetypes, my, enemy, default):
    if _V85_USE["pick"]:
        old = _V85_KNOWN[0]
        _V85_KNOWN[0] = True          # 로컬 상대 = 사람: 사람 출전 순서는 사람이 고른 순서 그대로
        try:
            return _v85_pick(ban, unavailable, archetypes, my, enemy, default)
        finally:
            _V85_KNOWN[0] = old
    return _v85_gp_prev(ban, unavailable, archetypes, my, enemy, default)


def _v84_game_order(ai_picks, human_picks, mode):
    if _V85_USE["order"]:
        try:
            return _v85_order(list(ai_picks), list(human_picks), mode, en_fixed=list(human_picks))
        except Exception:
            pass
    return _v85_go_prev(ai_picks, human_picks, mode)
