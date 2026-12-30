# ================ V153: 팀 콜 — 셋이 한 명을 정하고 같이 들어감 · 상대 기술이 빠진 순간을 노림 (중계 경기에서만) ================
_LGQ = {"go": 1.8, "pun": 0.95, "kill": 1.1, "dur": 2.8, "rest": 1.5, "sync": 0.55, "foc": 1, "cc": 1, "move": 1}
_LGQ_N = [0, 0]                                                                  # 시험용: 부른 콜, 그중 잡아낸 콜


def _lgq_spent(e, t):
    """공격 기술이 전부 빠졌고 돌아오려면 2.2초 넘게 남았나 (방금 5초 안에 쓴 것만)"""
    n, late = 0, 0.0
    for i, nm in ((0, "skill_q"), (1, "skill_e")):
        s = getattr(e, nm, None)
        if s is None or i and s is getattr(e, "skill_q", None):
            continue
        r = _a6_sk(e.archetype, i)
        if r is None or r[1] <= 0 and r[2] <= 0:
            continue
        left = float(getattr(s, "ready_at", 0.0)) - t
        if left < 2.2:
            return False
        n += 1
        late = max(late, float(getattr(s, "cooldown", 0.0) or 0.0) - left)
    return n > 0 and late < 5.0


def _lgq_pow(p, d, t, T=2.5):
    """p 가 거리 d 에서 T초 동안 넣을 수 있는 피해 (평타 + 준비된 기술)"""
    A = _a6_tab(p.archetype)
    v = (_a6_at(A, d) if A is not None else 60.0) * T
    for i in (0, 1):
        if _a6_ready(p, i, t):
            s = _a6_sk(p.archetype, i)
            if s is not None and s[1] > 0:
                v += s[0][min(_A6_N - 1, max(0, int(d / _A6_STEP + 0.5)))] * 0.6
    return v


def _lgq_reach(p):
    return min(float(p.range), float(_a6_reach(p.archetype) or p.range)) * 0.8


def _lgq_look(w, team, t):
    """(점수, 상대, 종류, 참가자). 지금 셋이 들어갈 만한 가장 좋은 상대"""
    P = [p for p in w.players if p.alive and "_lgb_tr" in p.__dict__]
    us, foes = [p for p in P if p.team == team], [p for p in P if p.team != team]
    best = None
    if len(us) < 2:
        return None
    for e in foes:
        if t < getattr(e, "invulnerable_until", 0.0) - 0.3:
            continue
        G = []
        for p in us:
            d = (p.pos - e.pos).length()
            r = _lgq_reach(p)
            go = max(0.0, d - r) / max(120.0, float(getattr(p, "speed", 250.0) or 250.0))
            if go < 1.9 and p.hp > p.max_hp * 0.3:
                G.append((p, min(d, r), go))
        if len(G) < 2:
            continue
        N = [q for q in foes if (q.pos - e.pos).length() < 460]
        ours = sum(_lgq_pow(p, d, t) for p, d, _ in G)
        them = sum(_lgq_pow(q, 300.0, t) for q in N if t >= getattr(q, "frozen_until", 0.0) - 0.3)
        k = ours / max(80.0, e.hp)
        s = ours / max(80.0, sum(q.hp for q in N)) / max(0.05, them / max(80.0, sum(p.hp for p, _, _ in G)))
        sp = _lgq_spent(e, t)
        kind = "pun" if sp else "gang" if len(N) == 1 and len(G) >= 2 else "all"
        if s < (_LGQ["pun"] if sp else _LGQ["go"]) or k < _LGQ["kill"]:
            continue
        v = min(2.0, k) + 0.4 * min(3.0, s) + (0.6 if sp else 0.0) + (0.3 if len(N) == 1 else 0.0)
        if best is None or v > best[0]:
            best = (v, e, kind, [p for p, _, _ in G])
    return best


_lgq_tick_prev, _lgq_think_prev, _lgq_tgt_prev = _lgx_tick, _lgb_think, _bs_pro_target


def _lgx_tick(w, dt):
    t = w.time
    C = w.__dict__.get("_lgq")
    if C is None:
        C = w._lgq = [{"tg": None, "end": 0.0, "at": 0.1 + 0.06 * s, "rest": 0.0, "kind": "", "who": [], "t0": 0.0, "hist": []} for s in (0, 1)]
    if w.state == "playing" and "_lgb" in w.__dict__:
        for s in (0, 1):
            c = C[s]
            if c["tg"] is not None and (not c["tg"].alive or t > c["end"]):
                ok = not c["tg"].alive
                c["hist"].append((t, ok, c["kind"], c["tg"], len(c["who"])))
                _LGQ_N[1] += ok
                c["tg"], c["rest"] = None, t + (0.2 if ok else _LGQ["rest"])       # 잡았으면 바로 다음 상대로
            if t < c["at"] or w.mode == "yujunball" or not _LGB_V[int(w._lgb[s])].get("team"):   # 유준볼은 공이 먼저라 시험에서 손해였음
                continue
            c["at"] = t + 0.15
            if c["tg"] is None and t >= c["rest"]:
                b = _lgq_look(w, s, t)
                if b is not None:
                    c.update(tg=b[1], kind=b[2], who=b[3], end=t + _LGQ["dur"], t0=t)
                    _LGQ_N[0] += 1
    return _lgq_tick_prev(w, dt)


def _lgq_call(p):
    C = p.world.__dict__.get("_lgq")
    if C is None or p.team not in (0, 1):
        return None
    c = C[p.team]
    return c if c["tg"] is not None and c["tg"].alive and p in c["who"] else None


def _bs_pro_target(self, target, enemies):
    if "_lgb_tr" in self.__dict__ and _LGQ["foc"]:
        c = _lgq_call(self)
        if c is not None and target is not None:
            e = c["tg"]
            if (e.pos - self.pos).length() < max(float(self.range) * 1.1, 420.0) and self.world.grid.los((self.pos.x, self.pos.y), (e.pos.x, e.pos.y)):
                self._a6_tg = e
                return e
    return _lgq_tgt_prev(self, target, enemies)


def _lgb_think(p, w):
    k, v = _lgq_think_prev(p, w)
    c = _lgq_call(p) if _LGQ["move"] else None
    if c is None or k in ("save", "clutch", "carry") or w.mode == "yujunball" and w.yb.get("own") is p:
        return k, v
    e = c["tg"]
    d = e.pos - p.pos
    L = d.length()
    r = _lgq_reach(p)
    if L <= r or L < 1:
        return ("fight", None) if k == "fall" else (k, v if k != "group" else None)
    sp = max(120.0, float(getattr(p, "speed", 250.0) or 250.0))
    me = (L - r) / sp
    late = max((max(0.0, (e.pos - q.pos).length() - _lgq_reach(q)) / max(120.0, float(getattr(q, "speed", 250.0) or 250.0)) for q in c["who"] if q.alive), default=0.0)
    if late - me > _LGQ["sync"] and w.time - c["t0"] < 1.2:                        # 먼저 닿는 사람은 늦는 동료를 기다렸다가 같이 들어감
        return "fight", None
    return "go", d / L


def _lgq_cast(prev, i):
    def f(self, t, aim_dir, *a, **k):
        if "_lgb_tr" in self.__dict__ and _LGQ["cc"] and _LGB_V[int(self.world._lgb[self.team])].get("team"):
            r = _SKD.get(self.archetype)
            if r is not None:                                                      # 이미 묶인 상대에게 묶는 기술을 겹쳐 쓰지 않고 풀릴 때 이어서
                e, L = _a6_near(self)
                if e is not None and getattr(e, "frozen_until", 0.0) - t > 0.45:
                    D, C = r[i][0], r[i][1]
                    j = min(range(len(_SKD_D)), key=lambda q: abs(_SKD_D[q] - L))
                    if C[j] > 0.4 and float(D[j]) < e.hp * 0.35:
                        return False
        return prev(self, t, aim_dir, *a, **k)
    return f


Player.cast_skill_q = _lgq_cast(Player.cast_skill_q, 0)
Player.cast_skill_e = _lgq_cast(Player.cast_skill_e, 1)


# ---------------- 보이기: 지금 누구를 노리는지 표적 표시 ----------------
_lgq_txt_prev = _LgText.draw
_LGQ_KO = {"pun": "기술 빠짐!", "gang": "고립!", "all": "집중!"}


def _lgq_draw(self, sc, w, r, m):
    _lgq_txt_prev(self, sc, w, r, m)
    C = w.__dict__.get("_lgq")
    if not C or _LG_SET["hud"] == 0:
        return
    kx, ky = WIDTH / float(r.w), HEIGHT / float(r.h)
    for s in (0, 1):
        e = C[s]["tg"]
        if e is None or not e.alive or not r.collidepoint(e.pos.x, e.pos.y):
            continue
        u = w.time - C[s]["t0"]
        x, y = (e.pos.x - r.x) * kx, (e.pos.y - r.y) * ky
        R = (e.radius + 16) * kx * (1 + 1.2 * max(0.0, 1 - u / 0.25))              # 처음에 크게 조여 옴
        col = tuple(min(255, c + 60) for c in _LG_T[m["t"][s]][2])
        for i in range(4):
            a = i * math.pi / 2 + math.pi / 4
            cx, cy = x + math.cos(a) * R, y + math.sin(a) * R
            dx, dy = -14 * (1 if math.cos(a) > 0 else -1), -14 * (1 if math.sin(a) > 0 else -1)
            for wd, c in ((9, (12, 14, 30)), (5, col)):
                pygame.draw.lines(sc, c, False, [(cx + dx, cy), (cx, cy), (cx, cy + dy)], wd)
        if u < 1.1:
            _lg_t(sc, _LGQ_KO[C[s]["kind"]], (x + R + 10, y - 16), 26, col, al="l")


_LgText.draw = _lgq_draw

# ---------------- 해설: 실제로 일어난 팀 콜만 ----------------
_lgq_read_prev = _lg_read


def _lg_read(w, m):
    out = _lgq_read_prev(w, m)
    C = w.__dict__.get("_lgq")
    if not C:
        return out
    T, R, top = m["t"], R_VIS, []
    pn = lambda p: _LG_T[T[p._lg[0]]][6][p._lg[1]]
    for s in (0, 1):
        c, nm = C[s], _LG_T[T[s]][0]
        if c["tg"] is not None and w.time - c["t0"] < 1.2:
            e, n = c["tg"], {2: "둘", 3: "셋"}.get(len(c["who"]), "여럿")
            k = ("qc%d%s" % (s, c["kind"]))
            if c["kind"] == "pun":
                top.append((k, R.choice(("%s 기술이 다 빠졌습니다! %s, 바로 들어갑니다!" % (pn(e), nm), "%s, 이 순간을 기다렸어요! %s 지금 아무것도 없습니다" % (nm, pn(e)), "%s 기술 쓴 걸 %s가 봤습니다! 놓치지 않아요" % (pn(e), nm)))))
            elif c["kind"] == "gang":
                top.append((k, R.choice(("%s 혼자 떨어졌습니다! %s %s이 달려들어요" % (pn(e), nm, n), "%s, 고립된 %s 노립니다!" % (nm, pn(e))))))
            else:
                top.append((k, R.choice(("%s, %s이 동시에 들어갑니다! 목표는 %s!" % (nm, n, pn(e)), "신호가 떨어졌습니다! %s 전원 %s에게!" % (nm, pn(e)) if n == "셋" else "%s 둘이 %s 한 명만 봅니다" % (nm, pn(e))))))
        elif c["hist"] and c["hist"][-1][1] and w.time - c["hist"][-1][0] < 2.0:
            _, _, kd, e, n = c["hist"][-1]
            top.append(("qk%d%d" % (s, len(c["hist"])), R.choice({
                "pun": ("완벽합니다! 기술 빠진 틈을 그대로 잡아냈어요!", "%s, 기술 하나 헛쓴 대가가 이렇게 큽니다" % pn(e)),
                "gang": ("혼자 떨어진 %s, 결국 못 빠져나갑니다!" % pn(e), "%s 포위 성공! 도망갈 길이 없었어요" % nm),
                "all": ("%s 합이 딱 맞았습니다! %s 순식간에 사라졌어요!" % (nm, pn(e)), "이게 팀이죠! %s 한 명을 확실하게 지웁니다" % nm)}[kd])))
    return top[:1] + out
