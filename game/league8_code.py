# ================ V147: 팀 색깔 — 팀마다 잘하는 작전이 있고 그걸 자주 씀 ================
_LGH_STY = ["rush", "wild", "wall", "area", "area", "poke", "mix", "wild"]           # 처음 8팀의 성향 순서와 같음
_LGH_MORE = ("rush mix wild wall wall poke mix rush poke area wall wall rush poke area poke area mix wall rush wall rush poke wild rush mix wall area area poke wild area").split()
_LGH_OPEN = {"rush": ("mid", "split"), "poke": ("hide", "bot"), "wall": ("mid", "bait"), "area": ("hide", "top"), "mix": ("top", "bot", "split"), "wild": ("bait", "split")}


def _lgh_plan(t):
    """팀의 대표 작전"""
    if t < 8:
        return _LGH_STY[t]
    return _LGH_MORE[t - 8]


def _lgh_pick(R, t):
    """이번 세트 작전: 55%는 대표 작전, 나머지는 변화구"""
    h = _lgh_plan(t)
    return h if R.random() < 0.55 else R.choice([k for k in _LG_PLAN if k != h])


_lgh_plan_prev, _lgh_read_prev = _lgo_plan, _lg_read


def _lgo_plan(w, m):
    """초반 작전도 팀 색깔을 따라감 (45%). 바로 전에 쓴 건 여전히 피함"""
    R, keep = w._lgx["R"], w._lgx["R"].choice

    def ch(L):
        if L and isinstance(L[0], str) and L[0] in _LGO:
            t = ch.t
            ch.t += 1
            F = [k for k in _LGH_OPEN[_lgh_plan(m["t"][t])] if k in L] if t < 2 else []
            if F and R.random() < 0.45:
                return keep(F)
        return keep(L)
    ch.t = 0
    R.choice = ch
    try:
        return _lgh_plan_prev(w, m)
    finally:
        del R.choice


def _lg_read(w, m):
    out = _lgh_read_prev(w, m)
    P = m.get("plan")
    if P and w.time_in_round < 14 and m["ru"] not in ("mirror", "lucky"):
        for t in (0, 1):
            h, nm = _lgh_plan(m["t"][t]), _LG_T[m["t"][t]][0]
            if P[t] == h:
                out.append(("pl%d" % t, R_VIS.choice(["%s 하면 역시 %s! 오늘도 자기 색깔 그대로입니다", "%s, 이번에도 %s를 들고 나왔습니다. 알고도 막기 어려워요"]) % (nm, _LG_PLAN[h][0])))
            else:
                out.append(("pl%d" % t, "%s, 오늘은 평소와 다르게 %s를 꺼냈습니다!" % (nm, _LG_PLAN[P[t]][0])))
    return out
