# ================ V153: 프로의 리듬 — 간 보기 · 벽 뒤로 숨기 · 팀 재정비 · 옆으로 돌기 (중계 경기에서만) ================
_LGF = {"hit": 0.22, "hide": 1.3, "gap": 1.6, "reset": 1.9, "rgap": 6.0, "flank": 1, "spent": 1}
_lgf_tick_prev, _lgf_think_prev = _lgx_tick, _lgb_think


def _lgf_on(w, s):
    return bool(_LGB_V[int(w._lgb[s])].get("rh"))


def _lgf_cover(p, w, foes, far=300.0):
    """가까운 자리 중 아무 적에게도 안 보이는 곳 (없으면 사거리 밖). 반환 자리 또는 None"""
    g, x, y = w.grid, p.pos.x, p.pos.y
    E = sorted(foes, key=lambda e: (e.pos - p.pos).length_squared())[:3]
    best, bs = None, 1e9
    for d in (70, 130, 200, 270):
        if d > far:
            break
        for i in range(12):
            a = i * math.tau / 12
            qx, qy = x + math.cos(a) * d, y + math.sin(a) * d
            if qx < 50 or qy < 50 or qx > WIDTH - 50 or qy > HEIGHT - 50 or g.blocked(int(qx // TILE), int(qy // TILE)):
                continue
            n = 0
            for e in E:
                L = math.hypot(e.pos.x - qx, e.pos.y - qy)
                if L < float(e.range) * 1.1 + 30 and g.los((qx, qy), (e.pos.x, e.pos.y)):
                    n += 1
            if n:
                continue
            c = d + 0.35 * max(0.0, 420.0 - math.hypot(E[0].pos.x - qx, E[0].pos.y - qy))
            if w.time >= w.gas_start - 2.0 and math.hypot(qx - WIDTH / 2, qy - HEIGHT / 2) > w.gas_radius * 0.88:
                c += 400
            if c < bs and g.los((x, y), (qx, qy)):
                bs, best = c, vec2(qx, qy)
        if best is not None:
            break
    return best


def _lgx_tick(w, dt):
    if w.state == "playing" and "_lgb" in w.__dict__:
        S = w.__dict__.get("_lgf")
        if S is None:
            S = w._lgf = [{"re": 0.0, "nx": 5.0, "at": 0.0, "n": 0, "hist": []} for _ in (0, 1)]
        t = w.time
        if t >= S[0]["at"]:
            S[0]["at"] = t + 0.2
            A = [[p for p in w.players if p.alive and p.team == s and "_lgb_tr" in p.__dict__] for s in (0, 1)]
            for s in (0, 1):
                for p in A[s]:                                                     # 최근 1.2초 동안 잃은 체력
                    H = p.__dict__.setdefault("_lgf_h", [])
                    H.append(p.hp)
                    del H[:-7]
                c = S[s]
                if not _lgf_on(w, s) or len(A[s]) < 2 or not A[1 - s] or t < c["nx"] or w.mode == "yujunball":
                    continue
                q = w.__dict__.get("_lgq")
                if q and q[s]["tg"] is not None:
                    continue
                if w.mode == "gemgrab" and w.gem_countdown_active or w.mode == "hotzone" and w.hotzone_progress.get(1 - s, 0) > 80:
                    continue
                h = [sum(p.hp / max(1.0, p.max_hp) for p in A[k]) / 3.0 for k in (0, 1)]
                r = [sum(_a6_ready(p, i, t) for p in A[k] for i in (0, 1)) for k in (0, 1)]
                near = any((p.pos - e.pos).length() < 620 for p in A[s] for e in A[1 - s])
                if near and h[s] < h[1 - s] - 0.10 and r[s] <= r[1 - s]:             # 체력도 기술도 밀리면 다 같이 빠져서 다시 준비
                    c["re"], c["nx"] = t + _LGF["reset"], t + _LGF["rgap"]
                    c["n"] += 1
                    c["hist"].append(t)
    return _lgf_tick_prev(w, dt)


def _lgb_think(p, w):
    k, v = _lgf_think_prev(p, w)
    d, t = p.__dict__, w.time
    S = w.__dict__.get("_lgf")
    if S is None or not _lgf_on(w, p.team) or k not in ("fight", "group", "press") or w.mode == "yujunball" and w.yb.get("own") is p:
        return k, v
    foes = [e for e in w.players if e.alive and e.team != p.team and "_lgb_tr" in e.__dict__]
    mates = [q for q in w.players if q.alive and q.team == p.team and q is not p and "_lgb_tr" in q.__dict__]
    if not foes:
        return k, v
    if S[p.team]["re"] > t and mates:
        return "reset", _lgb_away(p, w, foes, mates)
    go = _lgq_call(p) is not None
    # 숨기: 짧은 시간에 많이 맞았거나 기술을 다 쓴 직후. 동료 하나는 늘 앞에 남음
    c = d.get("_lgf_c")
    if c is not None:
        if t < c[1] and not go:
            u = c[0] - p.pos
            L = u.length()
            return "cover", u / L if L > 14 else vec2(0, 0)
        d["_lgf_c"], d["_lgf_n"] = None, t + _LGF["gap"]
    if go:
        return k, v
    if t >= d.get("_lgf_n", 0.0) and mates and sum(1 for q in mates if q.__dict__.get("_lgf_c")) < len(mates) :
        H = d.get("_lgf_h") or [p.hp]
        lost = (max(H) - p.hp) / max(1.0, p.max_hp)
        rd = _a6_ready(p, 0, t) or _a6_ready(p, 1, t)
        if lost > _LGF["hit"] and not rd or lost > _LGF["hit"] * 1.8:
            q = _lgf_cover(p, w, foes)
            if q is not None:
                d["_lgf_c"] = (q, t + _LGF["hide"])
                u = q - p.pos
                L = max(1.0, u.length())
                return "cover", u / L
            d["_lgf_n"] = t + 0.5
    # 옆으로 돌기: 싸움이 붙기 전, 정해진 한 명이 상대 옆구리로
    if _LGF["flank"] and len(mates) == 2 and len(foes) >= 2 and w.mode in ("default", "gemgrab") and p.hp > p.max_hp * 0.6:
        f = S[p.team].get("fk")
        if f is None or not f.alive:
            f = S[p.team]["fk"] = max([p] + mates, key=lambda q: (q._lgb_tr in ("ghost", "ace"), float(getattr(q, "speed", 250)), q._lg[1]))
        if f is p:
            m = (mates[0].pos + mates[1].pos) * 0.5
            c0 = sum((e.pos for e in foes), vec2(0, 0)) / len(foes)
            a = c0 - m
            L = a.length()
            near = min((e.pos - p.pos).length() for e in foes)
            if 380 < L < 1150 and near > float(p.range) * 0.85:
                n = vec2(-a.y, a.x) / L
                sd = d.get("_lgf_s")
                if sd is None or t > sd[1]:
                    sd = d["_lgf_s"] = (1 if (p.pos - m).dot(n) >= 0 else -1, t + 6.0)
                g = c0 + n * sd[0] * 430.0 - a / L * 60.0
                g = vec2(max(80, min(WIDTH - 80, g.x)), max(80, min(HEIGHT - 80, g.y)))
                u = g - p.pos
                h = p.pos + u.normalize() * 60 if u.length() > 1 else p.pos
                if u.length() > 60 and not w.grid.blocked(int(h.x // TILE), int(h.y // TILE)):
                    return "flank", u.normalize()
    return k, v
