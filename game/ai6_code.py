# ======================= V99: AI6 — 실제로 닿는 거리를 알고, 이길 수 있는 거리에서 싸움 =======================
# 거리별 실제 초당 피해표(dps_table.py, 전 브롤러 실측)로 "지금 체력에서 어느 거리가 나한테 제일 유리한가"를 계산한다.
#   _ai6_ds : 그 거리로 움직이려는 힘 (0 = 예전 방식)      _ai6_od : 목표가 있는 모드에서의 힘
#   _ai6_fr : 사거리 값이 틀린 브롤러도 실제로 닿으면 평타를 쏨
#   _ai6_sk : 실제로 잰 스킬 모양·사거리로 맞을 때만 쓰고, 마무리되면 아끼지 않음
#   _ai6_p2 : 두 번 꺾는 회피까지 내다봄
_AI3_DEF.update({'_ai6_ds': 0.0, '_ai6_od': 0.0, '_ai6_fr': 0, '_ai6_sk': 0, '_ai6_p2': 0, '_ai6_yb': 0, '_ai6_yk': 0.5, '_ai6_T': 3.0, '_ai6_la': 1.0})
_A6_STEP, _A6_N = 25.0, 44
_A6_C = {}


def _a6_tab(arch):
    """25px 간격 초당 피해 (부드럽게 이은 값)"""
    c = _A6_C.get(arch)
    if c is None:
        T = _DPS_T.get(arch)
        if T is None:
            return None
        T = [float(v) for v in T]
        for i in range(len(T)):                                  # 폭발 한 번에 튄 값은 이웃 중앙값의 1.6배로 자름
            m = sorted(T[max(0, i - 2):i + 3])
            T[i] = min(T[i], 1.6 * m[len(m) // 2] + 5.0)
        S = [T[0]] + [(T[i - 1] + 2 * T[i] + T[i + 1]) / 4.0 if T[i] and T[i + 1] else float(T[i]) for i in range(1, len(T) - 1)] + [T[-1]]
        out = []
        for k in range(_A6_N):
            x = k * _A6_STEP
            if x <= _DPS_D[0]:
                out.append(float(S[0]))
                continue
            for i in range(1, len(_DPS_D)):
                if x <= _DPS_D[i]:
                    f = (x - _DPS_D[i - 1]) / float(_DPS_D[i] - _DPS_D[i - 1])
                    out.append(S[i - 1] * (1 - f) + S[i] * f)
                    break
            else:
                out.append(float(S[-1]))
        c = _A6_C[arch] = out
    return c


def _a6_reach(arch):
    """평타가 실제로 의미 있게 닿는 가장 먼 거리"""
    c = _a6_tab(arch)
    if not c:
        return None
    m = max(c)
    r = 0
    for k, v in enumerate(c):
        if v > m * 0.12:
            r = k
    return r * _A6_STEP


def _a6_adv(self, foe):
    """거리별 (내가 상대 체력을 깎는 비율 - 상대가 내 체력을 깎는 비율) / 초"""
    A, B = _a6_tab(self.archetype), _a6_tab(foe.archetype)
    if A is None or B is None:
        return None
    t = self.world.time
    ka = getattr(self, "_orb_dm", 1.0) / max(150.0, foe.hp)
    kb = getattr(foe, "_orb_dm", 1.0) / max(150.0, self.hp) * float(_ai3_k(self, '_ai6_la') or 1.0)
    if t < getattr(foe, "frozen_until", 0.0) - 0.15:
        kb = 0.0
    return [a * ka - b * kb for a, b in zip(A, B)]


def _a6_want(self, foe):
    """앞으로 T초 동안 이득이 가장 큰 거리 (가는 길에서 얻고 잃는 것까지 계산)"""
    c = getattr(self, "_a6_wc", None)
    t = self.world.time
    if c is not None and t < c[0] and c[2] is foe:
        return c[1]
    adv = _a6_adv(self, foe)
    if adv is None:
        return None
    L = (foe.pos - self.pos).length()
    k0 = max(1, min(_A6_N - 1, int(L / _A6_STEP + 0.5)))
    T = float(_ai3_k(self, '_ai6_T') or 3.0)
    near, far = max(40.0, _ai3_speed(self) * 0.85), max(40.0, _ai3_speed(self) * 0.55)      # 다가가기는 쉽고 벌리기는 어려움
    best, bk = -1e18, k0
    for step, sp in ((-1, near), (1, far)):
        acc, tm, k = 0.0, 0.0, k0
        while True:
            v = acc + adv[k] * max(0.0, T - tm) - 0.00002 * abs(k - k0)
            if v > best:
                best, bk = v, k
            k += step
            if k < 1 or k >= _A6_N or tm > T:
                break
            h = _A6_STEP / sp
            tm += h
            acc += adv[k] * h
    w = max(foe.radius + self.radius + 4.0, bk * _A6_STEP)
    if c is not None and c[2] is foe:
        w = c[1] * 0.5 + w * 0.5
    self._a6_wc = (t + 0.15, w, foe)
    return w


_a6_wd_prev = _ai3_want_dist


def _ai3_want_dist(self, foe):
    if _ai3_k(self, '_ai6_ds'):
        w = _a6_want(self, foe)
        if w is not None:
            return w
    return _a6_wd_prev(self, foe)


_a6_plan_prev = _ai3_plan


def _ai3_plan(self, iv):
    try:
        w = self.world
        if _ai3_k(self, '_ai6_fr') and w.time >= self.next_fire:
            foe = _ai3_foe(self)
            if foe is not None:
                d = foe.pos - self.pos
                L = d.length()
                c = _a6_tab(self.archetype)
                if c and c[min(_A6_N - 1, int(L / _A6_STEP))] > max(c) * 0.08 and w.grid.los((self.pos.x, self.pos.y), (foe.pos.x, foe.pos.y)):
                    self.fire(w.time, _bs_aim(self, foe, self.bullet_speed))
        kd = float(_ai3_k(self, '_ai6_ds') or 0.0)
        mode = getattr(w, "mode", "")
        objm = mode in ("gemgrab", "hotzone", "heist", "yujunball") or getattr(w, "boss_hunt", False)
        if objm:
            kd = float(_ai3_k(self, '_ai6_od') or 0.0)
        if kd:
            foe = _ai3_foe(self)
            if foe is not None:
                d = foe.pos - self.pos
                L = d.length()
                if 1 < L < 760:
                    want = _a6_want(self, foe)
                    if want is not None:
                        e = max(-1.0, min(1.0, (L - want) / 90.0)) * kd
                        base = iv if iv is not None else vec2(0, 0)
                        bl = base.length()
                        if not objm and bl > 1e-6:                       # 싸우는 모드: 예전 '앞으로/뒤로' 성분은 버리고 옆 움직임만 남김
                            n = d / L
                            base = base / bl
                            base = base - n * base.dot(n) * min(1.0, kd)
                        elif bl > 1.0:
                            base = base / bl
                        if objm and _ai4_stake(self) > 0.45:
                            e *= 0.5
                        iv = base + d / L * e
    except Exception:
        pass
    return _a6_plan_prev(self, iv)


# ---- 스킬: 거리별 실측 효과표(skill_dmg.py)로 '지금 쓰면 얼마나 이득인가'를 보고 씀 ----
_AI3_DEF.update({'_ai6_vt': 0.45, '_ai6_sw': 0.0, '_ai6_pr': 0})
_A6_SK = {}


def _a6_sk(arch, i):
    """(거리별 이득 25px 간격, 최대 이득, 회복량, 이동 거리)"""
    c = _A6_SK.get((arch, i))
    if c is None:
        r = _SKD.get(arch)
        if r is None:
            return None
        D, C, heal, mv, cd, use = r[i]
        tb = _a6_tab(arch)
        pk = min(500.0, sorted(tb)[-6]) if tb else 200.0
        v = [min(1500.0, float(a)) + min(3.0, b) * pk * 0.75 for a, b in zip(D, C)]
        out = []
        for k in range(_A6_N):
            x = k * _A6_STEP
            if x <= _SKD_D[0]:
                out.append(v[0])
                continue
            for j in range(1, len(_SKD_D)):
                if x <= _SKD_D[j]:
                    f = (x - _SKD_D[j - 1]) / float(_SKD_D[j] - _SKD_D[j - 1])
                    a, b = v[j - 1], v[j]
                    out.append(a * (1 - f) + b * f if a and b else (a if f < 0.5 else b))
                    break
            else:
                out.append(v[-1])
        m = max(out)
        # 잡음처럼 작은 피해(기본 평타 몇 발 값)뿐이면 효과 없음으로 봄
        c = _A6_SK[(arch, i)] = (out, m if m >= 35.0 else 0.0, float(heal), float(mv), use)
    return c


def _a6_near(self):
    """가장 가까운 때릴 대상(금고·보스 포함)까지의 거리와 대상"""
    best, bd = None, 1e18
    for e in self.world.players:
        if e.alive and e.team != self.team and e.archetype != "sandbag":
            d = (e.pos - self.pos).length_squared()
            if d < bd:
                bd, best = d, e
    return best, bd ** 0.5 if best is not None else 1e9


def _a6_gain(self, i, e, L):
    s = _a6_sk(self.archetype, i)
    if s is None or s[1] <= 0:
        return None
    return s[0][min(_A6_N - 1, max(0, int(L / _A6_STEP + 0.5)))]


def _a6_cast(prev, i):
    def f(self, t, aim_dir, *a, **k):
        try:
            th = float(_ai3_k(self, '_ai6_sk') or 0.0) and float(_ai3_k(self, '_ai6_vt') or 0.0)
            if th and _ai3_is_ai(self):
                s = _a6_sk(self.archetype, i)
                if s is not None and s[4] and s[1] > 0 and s[2] < self.max_hp * 0.12:
                    e, L = _a6_near(self)
                    if e is None:
                        return False
                    L2 = L
                    try:                                                   # 0.15초 뒤 거리
                        L2 = (e.pos + e.vel * 0.15 - self.pos).length()
                    except Exception:
                        pass
                    g = max(_a6_gain(self, i, e, L), _a6_gain(self, i, e, L2)) if L2 < L else min(_a6_gain(self, i, e, L), _a6_gain(self, i, e, L2))
                    if g < s[1] * th and g < e.hp:
                        return False
        except Exception:
            pass
        return prev(self, t, aim_dir, *a, **k)
    return f


Player.cast_skill_q = _a6_cast(Player.cast_skill_q, 0)
Player.cast_skill_e = _a6_cast(Player.cast_skill_e, 1)

_a6_adv_prev = _a6_adv


def _a6_ready(p, i, t):
    s = getattr(p, "skill_q" if i == 0 else "skill_e", None)
    if s is None or (i and s is getattr(p, "skill_q", None)):
        return False
    return getattr(s, "ready_at", 0.0) <= t + 0.6 and t >= getattr(p, "skill_silence_until", 0.0) - 0.3


def _a6_adv(self, foe):
    """평타 교환 + 준비된 스킬이 주는 이득까지 합친 거리별 유불리"""
    A = _a6_adv_prev(self, foe)
    k = float(_ai3_k(self, '_ai6_sw') or 0.0)
    if A is None or not k:
        return A
    t = self.world.time
    T = float(_ai3_k(self, '_ai6_T') or 3.0)
    A = list(A)
    for p, o, sg in ((self, foe, 1.0), (foe, self, -1.0)):
        for i in (0, 1):
            if _a6_ready(p, i, t):
                s = _a6_sk(p.archetype, i)
                if s is not None and s[1] > 0:
                    c = sg * k / T / max(150.0, o.hp)
                    A = [x + min(y, o.hp) * c for x, y in zip(A, s[0])]
    return A


_a6_sp_prev = _ai3_skill_policy


def _ai3_skill_policy(self):
    """효과가 최대에 가까운 거리면 바로, 이 한 방으로 끝낼 수 있으면 무조건, 회복은 낭비 없을 때"""
    try:
        if _ai3_k(self, '_ai6_pr'):
            w = self.world
            t = w.time
            if t >= getattr(self, "frozen_until", 0.0) and t >= getattr(self, "skill_silence_until", 0.0):
                foe = _ai3_foe(self)
                if foe is not None:
                    d = foe.pos - self.pos
                    L = d.length()
                    los = None
                    for i, nm, cast in ((0, "skill_q", self.cast_skill_q), (1, "skill_e", self.cast_skill_e)):
                        s = getattr(self, nm, None)
                        if s is None or (i and s is getattr(self, "skill_q", None)) or not s.can_use(t):
                            continue
                        r = _a6_sk(self.archetype, i)
                        if r is None or not r[4]:
                            continue
                        go = False
                        if r[2] >= self.max_hp * 0.08 and r[2] > r[1] * 0.5:
                            go = self.max_hp - self.hp > r[2] * 0.85 or self.hp < self.max_hp * 0.35
                        elif r[1] > 0 and t >= getattr(foe, "invulnerable_until", 0.0):
                            g = _a6_gain(self, i, foe, L)
                            if g >= r[1] * 0.8 or g >= foe.hp > 0:
                                if los is None:
                                    los = w.grid.los((self.pos.x, self.pos.y), (foe.pos.x, foe.pos.y))
                                go = los
                        if go and cast(t, d):
                            return
    except Exception:
        pass
    return _a6_sp_prev(self)


# ---- 두 번 꺾는 회피: 한 방향으로 쭉 가서는 못 피하는 탄막을 '이쪽으로 0.18초 → 저쪽' 으로 빠져나감 ----
_A6_D = [(math.cos(i * math.tau / 12), math.sin(i * math.tau / 12)) for i in range(12)] + [(0.0, 0.0)]


def _a6_threats(self, H):
    w = self.world
    px, py = self.pos.x, self.pos.y
    rr = float(getattr(self, "radius", 20) or 20)
    out = []
    for b in w.bullets:
        o = b.owner
        if not b.alive or o is None or o.team == self.team:
            continue
        vx, vy = b.vel.x, b.vel.y
        vv = vx * vx + vy * vy
        if vv < 400.0:
            continue
        rx, ry = b.pos.x - px, b.pos.y - py
        d2 = rx * rx + ry * ry
        if d2 > 490000.0:
            continue
        if rx * vx + ry * vy > 0 and d2 > (rr + b.radius + 40) ** 2:
            continue
        T = H
        md = getattr(b, "max_dist", None)
        if md:
            T = min(T, max(0.0, float(md) - (b.pos - b.origin).length()) / math.sqrt(vv))
        if T <= 0.0:
            continue
        t0 = -(rx * vx + ry * vy) / vv                                   # 대충 닿을 수 있는 탄만 (내가 움직여도)
        cx, cy = rx + vx * min(T, max(0.0, t0)), ry + vy * min(T, max(0.0, t0))
        rad = rr + float(b.radius)
        if cx * cx + cy * cy > (rad + 330.0 * H) ** 2 or _w5_blocked(self, b):
            continue
        out.append((rx, ry, vx, vy, rad, float(getattr(b, "damage", 100.0) or 100.0), T))
    out.sort(key=lambda q: q[0] * q[0] + q[1] * q[1])
    return out[:14]


def _a6_seg(rx, ry, ux, uy, t0, t1, rad):
    """상대 위치 (rx,ry) 가 (ux,uy) 로 t0~t1 동안 움직일 때 가장 가까운 거리^2"""
    v2 = ux * ux + uy * uy
    s = 0.0 if v2 < 1e-6 else -(rx * ux + ry * uy) / v2
    s = 0.0 if s < 0.0 else (t1 - t0 if s > t1 - t0 else s)
    x, y = rx + ux * s, ry + uy * s
    return x * x + y * y


def _a6_dang(B, ax, ay, bx, by, t1, mg):
    """0~t1 은 속도 (ax,ay), 그 뒤는 (bx,by) 로 움직일 때 맞을 피해 (스치면 일부)"""
    tot = 0.0
    for rx, ry, vx, vy, rad, dm, T in B:
        e = t1 if T > t1 else T
        d = _a6_seg(rx, ry, vx - ax, vy - ay, 0.0, e, rad)
        if T > t1:
            d = min(d, _a6_seg(rx + (vx - ax) * t1, ry + (vy - ay) * t1, vx - bx, vy - by, t1, T, rad))
        if d < rad * rad:
            tot += dm
        elif d < (rad + mg) ** 2:
            tot += dm * 0.3
    return tot


_a6_plan_prev2 = _ai3_plan


def _ai3_plan(self, iv):
    out = _a6_plan_prev2(self, iv)
    try:
        k = float(_ai3_k(self, '_ai6_p2') or 0.0)
        if not k or out is None:
            return out
        w = self.world
        t = w.time
        c = getattr(self, "_a6_p2c", None)
        if c is not None and t < c[0]:
            return c[1] if c[1] is not None else out
        B = _a6_threats(self, 0.6)
        res = None
        if B:
            sp = _ai3_speed(self)
            L = out.length()
            ox, oy = (out.x / L, out.y / L) if L > 1e-6 else (0.0, 0.0)
            d0 = _a6_dang(B, ox * sp, oy * sp, ox * sp, oy * sp, 0.18, 12.0)
            if d0 > 0.0:
                g = w.grid
                px, py = self.pos.x, self.pos.y
                wl = getattr(g, "walls", False)
                wt = k * 3.0 / max(300.0, 0.6 * self.hp + 0.2 * self.max_hp)
                best, bs = None, -d0 * wt + 0.12
                for ax, ay in _A6_D:
                    qx, qy = px + ax * sp * 0.22, py + ay * sp * 0.22
                    if qx < 30 or qy < 30 or qx > WIDTH - 30 or qy > HEIGHT - 30 or g.blocked(int(qx // TILE), int(qy // TILE)):
                        continue
                    if wl and (ax or ay) and not _walk_ok(g, px, py, qx, qy, 12.0):
                        continue
                    al = (ax * ox + ay * oy - 1.0) * 0.10
                    if al <= bs:
                        continue
                    m = 1e18
                    for bx, by in ((ax, ay), (-ay, ax), (ay, -ax), (-ax, -ay), (0.0, 0.0)):
                        d = _a6_dang(B, ax * sp, ay * sp, bx * sp, by * sp, 0.18, 12.0)
                        if d < m:
                            m = d
                            if m <= 0.0:
                                break
                    s = al - m * wt
                    if s > bs:
                        bs, best = s, (ax, ay)
                if best is not None:
                    res = vec2(best[0], best[1]) * max(1.0, L)
        self._a6_p2c = (t + 0.033, res)
        if res is not None:
            return res
    except Exception:
        pass
    return out


# ---- 팀 싸움 판단 (3대3): 같이 때리기 · 여럿에게 노출되는 자리 피하기 · 같이 움직이기 ----
_AI3_DEF.update({'_ai6_foc': 0, '_ai6_tm': 0.0, '_ai6_ta': 4.0, '_ai6_tb': 4.0, '_ai6_tc': 0.12, '_ai6_td': 0.35})


def _a6_side(w, team, me=None):
    return [p for p in w.players if p.alive and p.team == team and p is not me and p.archetype not in ("heist_safe", "sandbag", "bruiser_turret") and not getattr(p, "is_boss", False)]


def _a6_at(c, d):
    return c[min(_A6_N - 1, int(d / _A6_STEP + 0.5))]


def _a6_focus(self, target, enemies):
    """빨리 잡을 수 있는 적 + 아군이 이미 때리는 적 + 젬·공을 든 적을 먼저"""
    A = _a6_tab(self.archetype)
    if A is None or target is None or getattr(target, "is_boss", False):
        return target
    w = self.world
    mates = _a6_side(w, self.team, self)
    m = max(A)
    yb = getattr(w, "yb", None)
    best, bs = None, 1e18
    for e in enemies:
        if e.archetype in ("heist_safe", "sandbag") or getattr(e, "is_boss", False):
            continue
        d = (e.pos - self.pos).length()
        if d > 900:
            continue
        rt = _a6_at(A, d)
        s = max(60.0, e.hp) / max(rt, 0.15 * m, 1.0)
        if rt < 0.3 * m:
            s += d / 260.0
        if not w.grid.los((self.pos.x, self.pos.y), (e.pos.x, e.pos.y)):
            s = s * 1.5 + 1.5
        if w.time < getattr(e, "invulnerable_until", 0.0) - 0.2:
            s += 3.0
        for q in mates:
            if getattr(q, "_a6_tg", None) is e:
                s *= 0.78
        gc = getattr(e, "gems_count", 0)
        if gc >= 3:
            s *= max(0.45, 1.0 - 0.07 * gc)
        if yb is not None and yb["own"] is e:
            s *= 0.4
        if e is getattr(self, "_a6_tg", None):
            s *= 0.85
        if s < bs:
            bs, best = s, e
    if best is None:
        return target
    self._a6_tg = best
    return best


_a6_tgt_prev = _bs_pro_target


def _bs_pro_target(self, target, enemies):
    try:
        if _ai3_k(self, '_ai6_foc') and target is not None and target.archetype != "heist_safe" and len(_a6_side(self.world, self.team)) + len(enemies) > 2:
            return _a6_focus(self, target, enemies)
    except Exception:
        pass
    return _a6_tgt_prev(self, target, enemies)


def _a6_field(self, iv, k):
    """아홉 자리(제자리+8방향)를 '때릴 수 있는 양 - 맞을 양 + 아군과의 거리 + 가려던 방향' 으로 비교해 이동을 섞음"""
    w = self.world
    t = w.time
    c = getattr(self, "_a6_fc", None)
    if c is None or t >= c[0]:
        foes = _a6_side(w, 1 - self.team if self.team in (0, 1) else -1)
        mates = _a6_side(w, self.team, self)
        if not foes or (not mates and len(foes) < 2):
            c = self._a6_fc = (t + 0.3, None)
        else:
            A = _a6_tab(self.archetype)
            a_, b_, c_, d_ = (float(_ai3_k(self, n)) for n in ('_ai6_ta', '_ai6_tb', '_ai6_tc', '_ai6_td'))
            tg = getattr(self, "target", None)
            F = []
            for e in foes:
                B = _a6_tab(e.archetype)
                if B is None or A is None:
                    continue
                de = (e.pos - self.pos).length()
                if de > 1100:
                    continue
                near = sum(1 for q in mates if (q.pos - e.pos).length() < de - 15)          # 나보다 가까운 아군이 있으면 덜 노려짐
                fz = t < getattr(e, "frozen_until", 0.0)
                F.append((e.pos.x + e.vel.x * 0.25, e.pos.y + e.vel.y * 0.25, B, 0.0 if fz else (1.0, 0.45, 0.25)[min(2, near)], max(80.0, e.hp), 1.3 if e is tg else 1.0))
            dr = None
            if F and A is not None:
                hp = max(80.0, self.hp)
                sp = _ai3_speed(self)
                L = iv.length() if iv is not None else 0.0
                ix, iy = (iv.x / L, iv.y / L) if L > 1e-6 else (0.0, 0.0)
                px, py = self.pos.x, self.pos.y
                g = w.grid
                best, bs = None, -1e18
                for i in range(9):
                    ux, uy = (0.0, 0.0) if i == 8 else (math.cos(i * 0.7854), math.sin(i * 0.7854))
                    qx, qy = px + ux * sp * 0.55, py + uy * sp * 0.55
                    if i < 8 and (qx < 40 or qy < 40 or qx > WIDTH - 40 or qy > HEIGHT - 40 or g.blocked(int(qx // TILE), int(qy // TILE))):
                        continue
                    off = inc = 0.0
                    for ex, ey, B, pr, eh, fw in F:
                        dd = math.hypot(ex - qx, ey - qy)
                        off = max(off, _a6_at(A, dd) / eh * fw)
                        inc += _a6_at(B, dd) * pr / hp
                    s = a_ * min(off, 0.6) - b_ * min(inc, 1.2) + d_ * (ux * ix + uy * iy)
                    if mates:
                        dn = min(math.hypot(q.pos.x - qx, q.pos.y - qy) for q in mates)
                        s -= c_ * (max(0.0, dn - 330.0) / 200.0 + max(0.0, 90.0 - dn) / 60.0)
                    if s > bs:
                        bs, best = s, (ux, uy)
                dr = best
            c = self._a6_fc = (t + 0.12, dr)
    if c[1] is None:
        return iv
    v = vec2(c[1][0], c[1][1])
    if iv is None or iv.length_squared() < 1e-9:
        return v * k
    L = iv.length()
    return iv * (1.0 - k) + v * (k * L)


_a6_plan_prev3 = _ai3_plan


def _ai3_plan(self, iv):
    try:
        k = float(_ai3_k(self, '_ai6_tm') or 0.0)
        if k:
            yb = getattr(self.world, "yb", None)
            if yb is None or not _yb_on(self.world) or (yb["own"] is not self and _ai4_stake(self) < 0.9):
                iv = _a6_field(self, iv, k)
    except Exception:
        pass
    return _a6_plan_prev3(self, iv)


# ---- 스킬 회전: 준비되면 바로 돌림 (스킬에 딸린 가젯·강화·쿨타임 회전까지 치면 아끼는 것보다 이득) ----
#   _ai6_sp : 이 거리(px) 안에 적이 있으면 준비되는 즉시. _ai6_sm : 이동기는 싸움에 도움이 되는 방향일 때만
_AI3_DEF.update({'_ai6_sp': 0.0, '_ai6_sm': 0})
_a6_sp_prev2 = _ai3_skill_policy


def _ai3_skill_policy(self):
    try:
        S = float(_ai3_k(self, '_ai6_sp') or 0.0)
        if S:
            w = self.world
            t = w.time
            if t >= getattr(self, "frozen_until", 0.0) and t >= getattr(self, "skill_silence_until", 0.0):
                foe = _ai3_foe(self)
                if foe is not None:
                    d = foe.pos - self.pos
                    L = d.length()
                    if 1 < L < S:
                        for i, nm, cast in ((0, "skill_q", self.cast_skill_q), (1, "skill_e", self.cast_skill_e)):
                            s = getattr(self, nm, None)
                            if s is None or (i and s is getattr(self, "skill_q", None)) or not s.can_use(t):
                                continue
                            r = _a6_sk(self.archetype, i)
                            if r is not None and r[2] >= self.max_hp * 0.1 and r[2] > r[1] and self.hp > self.max_hp * 0.93:
                                continue                                   # 회복 전용은 다쳤을 때
                            if _ai3_k(self, '_ai6_sm') and r is not None and r[3] > 150 and L > r[3] + float(self.range) * 0.9:
                                continue
                            if cast(t, d):
                                return
    except Exception:
        pass
    return _a6_sp_prev2(self)


# ---- 브롤러마다 싸우는 거리: AI 가 믿는 사거리를 m 배로 (실제 탄 사거리는 그대로) ----
#   _ai6_rm : 모두에게 같은 배율 (시험용). _A6_RM : 캐릭터별 배율 (클라우드 미러전으로 고른 값)
_AI3_DEF.update({'_ai6_rm': 0.65, '_ai6_ru': 0})
_A6_RM = {}
_a6_ua_prev = Player.update_ai


def _a6_rm(self):
    m = float(_ai3_k(self, '_ai6_rm') or 0.0)
    if not m and _ai3_k(self, '_ai6_ru'):
        m = _A6_RM.get(self.archetype, 0.0)
    return m


def _a6_update_ai(self, dt):
    m = _a6_rm(self) if (not self.is_human or getattr(self, "net_ai", False)) else 0.0
    if not m or m == 1.0:
        return _a6_ua_prev(self, dt)
    r0 = self.range
    self._a6_r = (r0, r0 * m)
    self.range = r0 * m
    try:
        return _a6_ua_prev(self, dt)
    finally:
        if self.range == r0 * m:
            self.range = r0
        self._a6_r = None


Player.update_ai = _a6_update_ai


def _a6_real_range(prev):
    def f(self, *a, **k):
        r = getattr(self, "_a6_r", None)
        if r is None or self.range != r[1]:
            return prev(self, *a, **k)
        self.range = r[0]
        try:
            return prev(self, *a, **k)
        finally:
            if self.range == r[0]:
                self.range = r[1]
    return f


Player.fire = _a6_real_range(Player.fire)
Player.cast_skill_q = _a6_real_range(Player.cast_skill_q)
Player.cast_skill_e = _a6_real_range(Player.cast_skill_e)
Player.blink = _a6_real_range(Player.blink)
