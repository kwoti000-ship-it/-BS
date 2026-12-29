# ================ V146: 초반 작전 — 판마다 시작이 다르게 (섬멸전) ================
_LGO = {   # 이름: (제목, 해설)
    "mid": ("정면 돌파", "%s, 가운데로 곧장 갑니다! 힘으로 누르겠다는 거죠"),
    "top": ("위로 돌기", "%s, 위쪽으로 크게 돕니다! 옆구리를 노려요"),
    "bot": ("아래로 돌기", "%s, 아래쪽 길을 골랐습니다! 정면은 비워 뒀네요"),
    "split": ("양쪽 감싸기", "%s, 위아래로 갈라집니다! 감싸서 잡겠다는 작전이에요"),
    "hide": ("매복", "%s, 안 나옵니다! 수풀에 숨어서 기다려요"),
    "bait": ("미끼 작전", "%s, 한 명만 앞에 보냅니다! 나머지는 뒤에서 기다리고 있어요"),
}


def _lgo_free(w, x, y):
    """벽이 아닌 가장 가까운 자리"""
    for k in range(0, 9):
        for i in range(8 if k else 1):
            a = i * math.tau / 8
            q = vec2(max(70, min(WIDTH - 70, x + math.cos(a) * k * 34)), max(70, min(HEIGHT - 70, y + math.sin(a) * k * 34)))
            if not w.grid.blocked(int(q.x // TILE), int(q.y // TILE)):
                return q
    return vec2(x, y)


def _lgo_plan(w, m):
    X = w._lgx
    R = X["R"]
    X["open"] = [None, None]
    if w.mode != "default":
        return
    P = [p for p in w.players if "_lgb_tr" in p.__dict__]
    old = m.setdefault("opens", [[], []])
    for t in (0, 1):
        L = [k for k in _LGO if k not in old[t][-2:]]                              # 바로 전에 쓴 작전은 안 씀
        k = R.choice(L)
        old[t].append(k)
        X["open"][t] = k
        M = sorted((p for p in P if p.team == t), key=lambda p: -p.max_hp)
        cx = sum(p.pos.x for p in M) / 3.0
        s = 1 if cx < WIDTH / 2 else -1                                            # 앞쪽 방향
        fx = WIDTH / 2 - s * 190
        bush = []
        if k == "hide":
            for gx, gy in w.grid.bushes:
                q = w.grid.grid_to_world_center(gx, gy)
                if (q.x - WIDTH / 2) * s < -40 and abs(q.x - cx) > 60:
                    bush.append(q)
        for j, p in enumerate(M):
            y = {"mid": HEIGHT / 2 + (j - 1) * 110, "top": 170 + j * 80, "bot": HEIGHT - 170 - j * 80, "split": (170, HEIGHT - 170, 250)[j], "hide": p.pos.y, "bait": (HEIGHT / 2, 260, HEIGHT - 260)[j]}[k]
            x = fx if k != "bait" else (WIDTH / 2 - s * 120 if j == 0 else WIDTH / 2 - s * 520)
            g = _lgo_free(w, x, y)
            if k == "hide" and bush:
                g = min(bush, key=lambda q: (q - p.pos).length())
                bush = [q for q in bush if (q - g).length() > 70] or bush
            elif k == "hide":
                g = _lgo_free(w, WIDTH / 2 - s * 560, p.pos.y)
            p._lgo = [g, w.time + (7.0 if k in ("hide", "bait") else 5.0), k, vec2(p.pos), w.time + 1.0]


_lgo_setup_prev, _lgo_think_prev = _lgx_setup, _lgb_think


def _lgx_setup(w, m):
    r = _lgo_setup_prev(w, m)
    _lgo_plan(w, m)
    return r


def _lgb_think(p, w):
    q = p.__dict__.get("_lgo")
    if q is not None:
        t = w.time
        d = min(((e.pos - p.pos).length() for e in w.players if e.alive and e.team != p.team), default=9e9)
        near = d < max(330.0, min(560.0, p.range * 0.95))
        if t > q[1] or near or t - float(getattr(p, "last_damage_time", 0.0) or 0.0) < 0.5 and t > w._lgb_rg0 + 0.6:
            p._lgo = None                                                          # 만났거나 맞았거나 시간이 다 되면 평소대로
            if near:
                for o in w.players:                                                # 한 명이 싸우기 시작하면 다 같이 움직임
                    if o.team == p.team and o.__dict__.get("_lgo") and o is not p:
                        o._lgo[1] = min(o._lgo[1], t + 0.35)
        else:
            if t > q[4]:                                                           # 벽에 막혀 못 가면 그만둠
                if (p.pos - q[3]).length() < 30 and (q[0] - p.pos).length() > 90:
                    p._lgo = None
                    return _lgo_think_prev(p, w)
                q[3], q[4] = vec2(p.pos), t + 1.0
            v = q[0] - p.pos
            L = v.length()
            return "open", v / L if L > 26 else vec2(0, 0)
    return _lgo_think_prev(p, w)


_lgo_read_prev = _lg_read


def _lg_read(w, m):
    out = _lgo_read_prev(w, m)
    X = w.__dict__.get("_lgx")
    if X is not None and w.time_in_round < 6.5 and X.get("open", [None])[0]:
        L = [("op%d%s" % (t, X["open"][t]), _LGO[X["open"][t]][1] % _LG_T[m["t"][t]][0]) for t in (0, 1) if X["open"][t] != "mid"]
        R_VIS.shuffle(L)
        return L + out
    return out


# ---------------- 바닥 이펙트: 큰 것일수록 옅게 (선수가 안 가려지게) ----------------
_lgo_fxa_prev = _fxa_get


def _fxa_get(c, el, r, a):
    if _LG_BIG[0]:
        if r > 70:
            a = a * max(0.42, 1.0 - (r - 70) / 210.0)
            r = max(4, (r + 4) // 8 * 8)                                           # 크기가 조금씩 변할 때마다 새로 만들지 않게
        a = max(64, int(a + 32) // 64 * 64)                                        # 투명도 단계를 줄여 새로 만드는 그림을 줄임
    return _lgo_fxa_prev(c, el, r, a)
