# ======================= V86: 보스 사냥을 핫존과 분리 + 밴픽은 전적을 안 보고 모드별 실측표로만 =======================
# 보스 사냥은 핫존 맵을 빌려 써서 내부 모드 이름이 'hotzone' 이다 → 화면 표시·추천·출전 순서·기록에서 핫존으로 섞이던 것을 여기서 가른다.
_DR_MODE_KO["boss"] = "보스 사냥"
_DR_MODE_BAN_TIP["boss"] = "보스 막타 +34점! 순간 화력 센 브롤러를 넘겨주면 위험해!"
MAP_NAMES["boss"] = "보스 사냥 맵"


def _draft_mode(mode):
    """밴픽·추천·출전 순서에 쓰는 진짜 모드 (보스 사냥이면 'boss')"""
    return "boss" if mode == "hotzone" and globals().get("_BOSS_NEXT") else mode


def _tl_mode_tier(a, mode):
    """그 모드의 티어 (모드 표에 없으면 전체 티어)"""
    for t, v in ((globals().get("_TL_MODE") or {}).get(mode) or {}).items():
        if a in v.split():
            return t
    return _dr_tier_of(a)


# ======================= V86 밴픽 엔진: 자리별 맞대결 무게 + 몇 수 앞까지 탐색 =======================
# 경쟁전 로그로 '내 i번 선수 대 상대 j번 선수' 상성이 경기 승부에 주는 무게(_V86_W)를 재 보니 모드마다 완전히 다르다:
#   하이스트·보스 사냥 = 1번끼리가 거의 전부 / 젬그랩 = 1번 > 2번 / 녹아웃(경기 전체 릴레이) = 마지막 3번이 제일 큼.
# 점수 = Σ 무게[i][j] × (1대1 승률[i][j] − 0.5) + Σ 세기[i번 자리][내 선수] − Σ 세기[j번 자리][상대 선수].
#   상성은 전 브롤러 × 전 브롤러를 모드마다 직접 붙여 잰 표, 세기는 실제 3대3 경쟁전 로그에서 잰 값
#   (1대1에서 센 브롤러와 경쟁전에서 센 브롤러가 다름: 세기를 넣으면 경기 결과 적중률 64% → 71%).
# 사람은 고른 순서대로 나오고(공개 정보) AI 는 마지막에 순서를 정하므로, 그걸 전제로 알파베타 탐색. 전적은 전혀 안 본다.
import math as _v86_m

_V86_PERM = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))
_V86_W = {"knockout": (0.7, 0.2, 0.0, 0.9, 0.7, 1.6), "gemgrab": (1.8, 0.6, 0.5, 1.1, 0.4, 0.1), "hotzone": (1.5, 0.8, 0.6, 0.7, 0.5, 0.7),
          "heist": (2.8, 0.1, 0.0, 0.1, 0.2, 0.0), "boss": (1.8, 0.5, 0.4, 0.2, 0.2, 0.2)}      # 무게 11, 12, 13, 22, 23, 33 (좌우 대칭). 표에 "w" 가 있으면 그걸 씀
_V86_K = {"eta": 3.5, "ban": 20, "beam": (0, 0, 30, 16, 12, 10, 20), "bbeam": (0, 0, 10, 6, 5, 4, 8), "rbeam": (0, 0, 16, 10, 8, 6, 12)}      # 이보다 더 넓게 봐도 이득이 없음 (최선 상대 기준 +0.1%p 이하)


class _V86Eng:
    def __init__(self, tbl, mode, ids):
        t = (tbl.get("modes") or {})
        mt = t.get(mode) or t.get("knockout") or {}
        self.ids = ids
        self.ix = {a: i for i, a in enumerate(ids)}
        self.X = [[(_v86_p(tbl, mt, a, b) - 0.5) if a != b else 0.0 for b in ids] for a in ids]
        a, b, c, d, e, f = (tbl.get("w") or {}).get(mode) or _V86_W.get(mode) or _V86_W["knockout"]
        self.W = [[a, b, c], [b, d, e], [c, e, f]]
        W = self.W
        v = (tbl.get("v") or {}).get(mode) or {}
        self.V = [[float((v.get(x) or (0, 0, 0))[i]) for x in ids] for i in range(3)]      # 자리별 경쟁전 세기
        self.wj = [0.5 * (W[0][j] + W[1][j] + W[2][j]) / 3.0 + 0.5 * max(W[0][j], W[1][j], W[2][j]) for j in range(3)]
        self.meta = self._meta(float(_V86_K["eta"]))
        sw = sum(self.wj)
        self.vm = [(self.V[0][i] + self.V[1][i] + self.V[2][i]) / 3.0 for i in range(len(ids))]
        self.pw = [sw * m + v_ for m, v_ in zip(self.meta, self.vm)]      # 이 모드에서의 종합 세기 (밴 순위용)
        self.rank = sorted(range(len(ids)), key=lambda i: -self.pw[i])

    def _meta(self, eta, it=30):
        """메타 강함: 강한 브롤러일수록 자주 만난다고 보고 잰 평균 승률"""
        X, n = self.X, len(self.X)
        q, s = [1.0 / n] * n, [0.0] * n
        for _ in range(it):
            s = [0.5 * a + 0.5 * sum(x * y for x, y in zip(q, r)) for a, r in zip(s, X)]
            m = max(s)
            e = [_v86_m.exp(eta * (v - m) * 2.0) for v in s]
            t = sum(e)
            q = [0.5 * a + 0.5 * b / t for a, b in zip(q, e)]
        return s

    # A = AI (순서를 마지막에 정함), F = 사람 (고른 순서대로 나옴). 점수는 항상 A 기준 로짓.
    def slot(self, A, F):
        X, W, V = self.X, self.W, self.V
        return [[W[i][0] * X[a][F[0]] + W[i][1] * X[a][F[1]] + W[i][2] * X[a][F[2]] + V[i][a] for i in range(3)] for a in A]

    def vf(self, F):
        V = self.V
        return sum(V[j][b] for j, b in enumerate(F))

    def order(self, A, F):
        c = self.slot(A, F)
        p = max(_V86_PERM, key=lambda p: c[p[0]][0] + c[p[1]][1] + c[p[2]][2])
        return [A[k] for k in p]

    def cand_a(self, F, av, k):
        X, wj, me, nf, V = self.X, self.wj, self.meta, len(F), self.V
        rest = sum(wj[nf:])
        sc = [(sum(wj[j] * X[a][F[j]] for j in range(nf)) + rest * me[a] + max(V[0][a], V[1][a], V[2][a]), a) for a in av]
        sc.sort(reverse=True)
        return [a for _s, a in sc[:k]]

    def cand_f(self, A, F, av, k):
        X, me, na, j = self.X, self.meta, len(A), len(F)
        t, vj = self.wj[j], self.V[j]
        sc = [((-sum(X[a][b] for a in A) + (3 - na) * me[b]) / 3.0 * t * 2.0 + vj[b], b) for b in av]
        sc.sort(reverse=True)
        return [b for _s, b in sc[:k]]

    def last_f(self, A, F, av, lo):
        X, W, V = self.X, self.W, self.V
        c = [[W[i][0] * X[a][F[0]] + W[i][1] * X[a][F[1]] + V[i][a] for i in range(3)] for a in A]
        v2, cf = V[2], self.vf(F)
        w0, w1, w2 = W[0][2], W[1][2], W[2][2]
        x0, x1, x2 = X[A[0]], X[A[1]], X[A[2]]
        base = [(c[p[0]][0] + c[p[1]][1] + c[p[2]][2], p) for p in _V86_PERM]
        best, bb = 1e9, None
        for b in av:
            y = (x0[b], x1[b], x2[b])
            m = -1e9
            k = cf + v2[b]
            for s, p in base:
                v = s + w0 * y[p[0]] + w1 * y[p[1]] + w2 * y[p[2]] - k
                if v > m:
                    m = v
                    if m >= best:
                        break
            if m < best:
                best, bb = m, b
                if best <= lo:
                    break
        return best, bb

    def last_a(self, A, F, av, hi):
        W = self.W
        V0, V1, V2 = self.V
        hi += self.vf(F)
        c = self.slot(A, F)
        a0, a1 = c[0], c[1]
        r0, r1, r2 = max(a0[1] + a1[2], a0[2] + a1[1]), max(a0[0] + a1[2], a0[2] + a1[0]), max(a0[0] + a1[1], a0[1] + a1[0])
        best, bb = -1e9, None
        f0, f1, f2 = F
        W0, W1, W2 = W
        for a in av:
            r = self.X[a]
            x, y, z = r[f0], r[f1], r[f2]
            v = max(W0[0] * x + W0[1] * y + W0[2] * z + r0 + V0[a], W1[0] * x + W1[1] * y + W1[2] * z + r1 + V1[a], W2[0] * x + W2[1] * y + W2[2] * z + r2 + V2[a])
            if v > best:
                best, bb = v, a
                if best >= hi:
                    break
        return best - self.vf(F), bb

    def search(self, A, F, av, turn_a, beam, lo=-1e9, hi=1e9):
        """알파베타. beam[k] = 남은 픽 k개일 때 볼 후보 수 (0 = 전부)"""
        left = 6 - len(A) - len(F)
        if left <= 0:
            c = self.slot(A, F)
            return max(c[p[0]][0] + c[p[1]][1] + c[p[2]][2] for p in _V86_PERM) - self.vf(F), None
        k = beam[left]
        if turn_a:
            cs = self.cand_a(F, av, k) if k else av
            if left == 1:
                return self.last_a(A, F, cs, hi)
            best, bb = -1e9, None
            for a in cs:
                v = self.search(A + [a], F, [x for x in av if x != a], False, beam, max(lo, best), hi)[0]
                if v > best:
                    best, bb = v, a
                    if best >= hi:
                        break
            return best, bb
        cs = self.cand_f(A, F, av, k) if k else av
        if left == 1:
            return self.last_f(A, F, cs, lo)
        best, bb = 1e9, None
        for b in cs:
            v = self.search(A, F + [b], [x for x in av if x != b], True, beam, lo, min(hi, best))[0]
            if v < best:
                best, bb = v, b
                if best <= lo:
                    break
        return best, bb

    def ban(self, un, a_first, for_a=True, top=1):
        """이 브롤러를 뺐을 때 끝까지 고른 결과가 제일 좋은 밴. AI 는 밴을 나중에 연달아 하므로 하나씩 최선으로, 사람 추천은 AI 밴 3개가 강한 순으로 더 빠진다고 봄"""
        av = [i for i in range(len(self.ids)) if i not in un]
        pos = {x: k for k, x in enumerate(self.rank)}
        rk = sorted(av, key=lambda i: pos[i])
        nb = 0 if for_a else min(3, max(0, 5 - len(un)))
        out = []
        for b in rk[:int(_V86_K["ban"])]:
            rest = [x for x in rk if x != b][nb:]
            if a_first is None:
                v = sum(self.search([], [], rest, f, _V86_K["bbeam"])[0] for f in (True, False)) / 2.0
            else:                              # 이미 찾은 top 개보다 못한 밴은 끝까지 안 봄 (결과는 같고 몇 배 빠름)
                th = sorted((x[0] for x in out), reverse=True)[top - 1] if len(out) >= top else None
                lo, hi = (th if for_a and th is not None else -1e9), (-th if not for_a and th is not None else 1e9)
                v = self.search([], [], rest, a_first, _V86_K["bbeam"], lo, hi)[0]
            out.append((v if for_a else -v, b))
        out.sort(key=lambda x: -x[0])
        return out[:top]


def _v86_p(tbl, mt, a, b):
    """1대1 승률: 전 브롤러 상성표(mat)가 있으면 그 값, 없으면 예전 방식(실력+쌍 기록)"""
    raw = mt.get("mat")
    old = tbl.get("stale") or ()                 # 상성표를 잰 뒤로 스킬·스탯이 바뀐 브롤러 → 최신 실력값으로
    if raw is not None and a not in old and b not in old:
        dec = mt.get("_dec")
        if dec is None:
            import base64
            dec = mt["_dec"] = (base64.b64decode(raw), {x: i for i, x in enumerate(tbl.get("ids") or [])})
        by, ix = dec
        i, j = ix.get(a), ix.get(b)
        if i is not None and j is not None and i != j:
            n = len(ix)
            lo, hi = (i, j) if i < j else (j, i)
            p = by[lo * n - lo * (lo + 1) // 2 + hi - lo - 1] / 255.0
            return p if i < j else 1.0 - p
    g = mt.get("g", {})
    ga, gb = float(g.get(a, 1.0)), float(g.get(b, 1.0))
    p = ga / (ga + gb)
    w, n = mt.get("pair", {}).get(a + "|" + b, (0.0, 0))
    k = float(tbl.get("k", 3.0))
    return (w + k * p) / (n + k) if n else p


def _v71_pwin(a, b, mode):
    if a == b:
        return 0.5
    t = _v71_table()
    m = t.get("modes") or {}
    return _v86_p(t, m.get(mode) or m.get("knockout") or {}, a, b)


_V86_E = {}


def _v86_eng(mode):
    t = _v71_table()
    k = (id(t), mode)
    e = _V86_E.get(k)
    if e is None:
        if len(_V86_E) > 12:
            _V86_E.clear()
        e = _V86_E[k] = _V86Eng(t, mode, [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random")])
    return e


def _v86_pick(ban, unavailable, my, enemy, mode, ai_first=None):
    """AI 의 밴/픽 한 번. enemy = 사람이 고른 순서 그대로"""
    e = _v86_eng(mode)
    un = {e.ix[a] for a in unavailable if a in e.ix}
    if ban:
        return e.ids[e.ban(un, ai_first)[0][1]]
    A, F = [e.ix[a] for a in my], [e.ix[a] for a in enemy]
    return e.ids[e.search(A, F, [i for i in range(len(e.ids)) if i not in un], True, _V86_K["beam"])[1]]


def _v86_order(my, enemy, mode):
    e = _v86_eng(mode)
    return [e.ids[i] for i in e.order([e.ix[a] for a in my], [e.ix[a] for a in enemy])]


# ---- 폰에서 화면이 안 멈추게 뒤에서 계산 ----
_V86_JOB = {}


def _v86_bg(key, fn):
    """key 의 계산이 끝났으면 (True, 값), 아니면 (False, None) 을 주고 뒤에서 계산"""
    j = _V86_JOB.get(key)
    if j is None:
        import threading
        if len(_V86_JOB) > 80:
            _V86_JOB.clear()
        j = _V86_JOB[key] = [False, None]

        def run():
            try:
                j[1] = fn()
            except Exception:
                j[1] = None
            j[0] = True
        threading.Thread(target=run, daemon=True).start()
    return j[0], j[1]


def _v86_ai_turn(ban, unavailable, archetypes, my, enemy, default, mode, ai_first):
    """로컬 경쟁전 AI 차례: 계산이 끝나면 브롤러 id, 아직이면 None"""
    key = ("ai", ban, mode, ai_first, tuple(unavailable), tuple(my), tuple(enemy))
    done, r = _v86_bg(key, lambda: _v86_pick(ban, list(unavailable), list(my), list(enemy), mode, ai_first))
    if not done:
        return None
    if r in archetypes and r not in unavailable:
        return r
    _BS_CUR_MODE[0] = mode                 # 계산이 실패해도 밴픽이 멈추지 않게: 이전 방식 → 그래도 안 되면 아무나
    r = _v84_game_pick(ban, unavailable, archetypes, my, enemy, default)
    if r in archetypes and r not in unavailable:
        return r
    return next(a for a in archetypes if a not in unavailable)


def _v86_rec_calc(phase, un, my, enemy, mode, me_first):
    """추천 패널: 고른 순서대로 나가는 사람(F) 입장에서 좋은 순 3개 (예상 승률, 브롤러)"""
    e = _v86_eng(mode)
    ux = {e.ix[a] for a in un if a in e.ix}
    if phase < 3:
        return [(None, e.ids[b]) for _v, b in e.ban(ux, None if me_first is None else not me_first, False, 3)]
    A, F = [e.ix[a] for a in enemy], [e.ix[a] for a in my]
    av = [i for i in range(len(e.ids)) if i not in ux]
    out = []
    lim = []
    for b in e.cand_f(A, F, av, 16):
        hi = sorted(lim)[2] if len(lim) >= 3 else 1e9          # 3등보다 나쁜 건 대충만 봄
        v = e.search(A, F + [b], [x for x in av if x != b], True, _V86_K["rbeam"], -1e9, hi)[0]
        lim.append(v)
        out.append((v, e.ids[b]))
    out.sort(key=lambda x: x[0])
    return [(1.0 / (1.0 + _v86_m.exp(v)), a) for v, a in out[:3]]


def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks, me_first=None, idle=None):
    """밴/픽 추천 패널: 내 전적이 아니라 AI 밴픽과 같은 모드별 실측 계산으로"""
    mode = rec_mode if rec_mode in (_v71_table().get("modes") or {}) else "knockout"
    un = list(dict.fromkeys(list(bans) + list(picks)))
    res = {"mode_key": rec_mode or "competitive", "phase": phase, "bans": [], "picks": [], "counters": [], "tip": "",
           "counter_boost": {}, "my_picks": list(my_picks), "enemy_picks": list(enemy_picks)}
    if idle:                                # 동전 던지는 중·AI 차례: 추천은 계산하지 않고, 엔진 준비만 미리
        _v86_bg(("eng", mode), lambda: _v86_eng(mode) and None)
        res["tip"] = idle
        return res
    key = ("rec", mode, min(phase, 3), me_first, tuple(un), tuple(my_picks), tuple(enemy_picks))
    done, top = _v86_bg(key, lambda: _v86_rec_calc(phase, un, list(my_picks), list(enemy_picks), mode, me_first))
    if not done or not top:
        res["tip"] = "가장 좋은 %s 계산하는 중…" % ("픽" if phase >= 3 else "밴")
        return res
    if phase >= 3:
        res["picks"] = [(a, _drafter_role(a), v * 100.0) for v, a in top]
        if enemy_picks:
            av = [a for a in BRAWLER_TYPES if a not in un and a not in ("heist_safe", "sandbag", "random")]
            res["counters"] = sorted(av, key=lambda a: -sum(_v71_pwin(a, e, mode) for e in enemy_picks))[:4]
        res["tip"] = "%s 실측 상성 기준 1순위예요" % _DR_MODE_KO.get(rec_mode, "이 모드")
        if _CN() is None:
            res["tip"] = "%s 실측 상성 기준 · AI가 최선으로 받아쳐도 예상 승률 %d%%" % (_DR_MODE_KO.get(rec_mode, "이 모드"), round(top[0][0] * 100))
    else:
        res["bans"] = [(a, _drafter_role(a)) for _v, a in top]
        res["tip"] = _DR_MODE_BAN_TIP.get(rec_mode, "가장 강한 브롤러를 밴하면 편해져요")
    return res


_v86_go_prev = _v84_game_order


def _v84_game_order(ai_picks, human_picks, mode):
    try:
        return _v86_order(list(ai_picks), list(human_picks), mode)
    except Exception:
        return _v86_go_prev(ai_picks, human_picks, mode)
