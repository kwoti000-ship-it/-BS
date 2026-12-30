# ================ V153: 감독 재량 — 두 감독이 같은 정보·같은 카드 수로 승률만 보고 동시에 결정 ================
_LGC_CARD = {"default": 3, "gemgrab": 2, "hotzone": 2, "yujunball": 2}


def _lgk2_x(a, foes, mode):
    """이 캐릭터가 상대 셋에게 갖는 유불리 합 (승률 계산식 _lg_prob 과 같은 단위)"""
    m = "knockout" if mode == "default" else mode
    x = 0.0
    for b in foes:
        p = max(0.04, min(0.96, _lg_pw(a, b, m)))
        x += math.log(p / (1 - p))
    return x * 0.09 * 3.0 / max(1, len(foes))


def _lgk2_form(m, t):
    """점검: 이번 세트에서 실제로 뛴 기록. 기대만큼 못 한 자리는 내려서 봄 (판이 쌓일수록 더 믿음)"""
    H = m.setdefault("form", {})
    out = []
    for j in range(3):
        a = m["pk"][t][j]
        L = H.get((t, a)) or [0, 0.0]
        out.append(L[1] / max(1, L[0]) * min(1.0, 0.5 + 0.25 * L[0]))
    return out


def _lgk2_note(m):
    """판이 끝날 때마다 여섯 명의 기록을 같은 식으로 적음: 피해 몫 + 킬·데스"""
    H, D = m.setdefault("form", {}), m["last"]
    tot = sum(max(0.0, D[(t, j)][2]) for t in (0, 1) for j in range(3)) or 1.0
    for t in (0, 1):
        for j in range(3):
            k, d, dm = D[(t, j)][:3]
            v = 0.55 * (6.0 * dm / tot - 1.0) + 0.25 * (k - d)
            L = H.setdefault((t, m["pk"][t][j]), [0, 0.0])
            L[0] += 1
            L[1] += max(-1.5, min(1.5, v))


def _lgk2_plan(m, t, foe, cards, need, no=()):
    """foe 를 상대로 한 가장 좋은 교체들 [(이득, 자리, 새 캐릭터)]. 이득은 예상 승률 차이"""
    md, me = m["mode"], m["pk"][t]
    un = set(m["pk"][0]) | set(m["pk"][1]) | m["used0"] | set(m.get("bans") or ()) | set(no)
    P = sorted(a for a in (m.get("pool") or _lg_ids()) if a not in un)
    F = _lgk2_form(m, t)
    now = [_lgk2_x(me[j], foe, md) + 0.10 * F[j] for j in range(3)]
    V = sorted(((_lgk2_x(a, foe, md), a) for a in P), reverse=True)[:3]
    base, out = sum(now), []
    pr = lambda x: 1.0 / (1.0 + math.exp(-x))
    for j in sorted(range(3), key=lambda j: now[j]):                               # 가장 못 하는 자리부터
        if len(out) >= min(cards, len(V)):
            break
        x, a = V[len(out)]
        g = pr(base - now[j] + x) - pr(base)
        if g < (0.03 if cards - len(out) > 1 or need else 0.05):                   # 마지막 카드는 확실할 때 (지면 끝이면 아끼지 않음)
            break
        out.append((g, j, a))
        base += x - now[j]
    return out


def _lgb_adjust(m, win):
    pk = m["pk"] = [list(m["pk"][0]), list(m["pk"][1])]
    md, T, g = m["mode"], m["t"], m["g"]
    if m["game"] <= 1 or "used0" not in m:
        m["used0"], m["form"] = set(m["used"]), {}
        m["sub"] = [_LGC_CARD[md]] * 2
    _lgk2_note(m)
    can = m["ru"] not in ("mirror", "lucky", "king")
    nd = _LG_G2W[md]
    plan = [[], []]
    if can:
        need = [g[1 - t] >= nd - 1 for t in (0, 1)]
        first = [_lgk2_plan(m, t, pk[1 - t], m["sub"][t], need[t]) for t in (0, 1)]    # 상대가 그대로 나올 때
        foe = [list(pk[1]), list(pk[0])]                                           # foe[t]: t 가 만날 상대
        for t in (0, 1):
            for _, j, a in first[1 - t]:
                foe[t][j] = a
        no = set()
        while True:                                                                # 상대가 바꿀 것까지 한 번 더 내다봄. 둘이 같은 캐릭터를 부르면 둘 다 못 쓰고 다시 고름
            plan = [_lgk2_plan(m, t, pk[1 - t] + foe[t], m["sub"][t], need[t], no) for t in (0, 1)]
            x = {q[2] for q in plan[0]} & {q[2] for q in plan[1]}
            if not x:
                break
            no |= x
    out = {}
    D = m["last"]
    for t in (0, 1):
        F = _lgk2_form(m, t)
        lo, hi = min(range(3), key=lambda j: F[j]), max(range(3), key=lambda j: F[j])
        q = plan[t][0][1] if plan[t] else lo if t != win else hi
        k, d, dm = D[(t, q)][:3]
        see = "점검: %s %d킬 %d데스, 피해 %s" % (_lg_nm(pk[t][q]), k, d, "{:,}".format(int(dm)))
        if plan[t]:
            txt = " · ".join("%s → %s" % (_lg_nm(pk[t][j]), _lg_nm(a)) for _, j, a in plan[t]) + "  (승률 %+d%%)" % round(100 * sum(x[0] for x in plan[t]))
        elif not can:
            txt = "이 규칙에서는 교체가 없어요"
        elif m["sub"][t] <= 0:
            txt = "교체 카드를 다 써서 그대로 간다"
        else:
            txt = "바꿔도 이득이 없어 그대로 간다"
        out[t] = [txt, None, None, 0, see, {j: (a, pk[t][j]) for _, j, a in plan[t]}, m["sub"][t] - len(plan[t])]
    z = max(((q[0], t, q[1], q[2]) for t in (0, 1) for q in plan[t]), default=None)
    m["subin"] = z[1:] if z else None                                              # 해설이 지켜볼 교체 선수
    for t in (0, 1):                                                               # 둘 다 정한 뒤에 한꺼번에 공개
        for _, j, a in plan[t]:
            m["used"].add(pk[t][j])
            pk[t][j] = a
            m["sub"][t] -= 1
    return out
