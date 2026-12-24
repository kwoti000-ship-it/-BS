
# ======================= AI3: 이동 계획 · 적응형 조준 (V81~) =======================
# 손잡이(플레이어 속성)로 켜고 끔: A/B 에서 새 쪽만 켜고 비교. 기본값은 _AI3_DEF.
# 온라인(_CN() 있음)에서는 전부 꺼짐 → 기존 동작 그대로 (동기화 안전).
_AI3_DEF = {'_ai3_mv': 1.0, '_ai3_aim': 1.0, '_ai3_sp': 1.0, '_ai3_obj': 1.0, '_ai3_sk': 1.0, '_ai3_spam': 1.0, '_ai3_hst': 0.0, '_ai3_bl': 1.0, '_ai3_hsh': 1.0, '_ai3_orb': 0.0}   # V81 채택: 클라우드 1,000판 66.5% (V80 대비), 풀매치 65.7%
_AI3_DIRS = [vec2(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(16)]


def _ai3_k(self, name):
    try:
        if _CN() is not None:
            return 0.0
    except Exception:
        pass
    return getattr(self, name, _AI3_DEF.get(name, 0.0))


def _ai3_foe(self):
    w = self.world
    best, bd = None, 1e18
    for e in w.players:
        if not e.alive or e.team == self.team or e.archetype in ("heist_safe", "sandbag") or getattr(e, "is_boss", False):
            continue
        d = (e.pos - self.pos).length_squared()
        if d < bd:
            bd, best = d, e
    return best


def _ai3_speed(self):
    sp = float(getattr(self, "speed", 220.0) or 220.0)
    t = self.world.time
    if t < getattr(self, "slow_until", 0.0):
        sp *= max(0.2, 1.0 - float(getattr(self, "slow_amount", 0.3) or 0.3))
    return max(60.0, sp)


def _ai3_want_dist(self, foe):
    mr = float(getattr(self, "range", 300) or 300)
    er = float(getattr(foe, "range", 300) or 300)
    if mr > er + 70:
        return min(mr - 35.0, max(er + 75.0, mr * 0.7))
    if mr < er - 70:
        return max(90.0, mr * 0.55)
    return mr * 0.78


def _ai4_stake(self):
    return 0.0


def _ai4_zones(self):
    return []


def _ai3_plan(self, iv):
    w = self.world
    t = w.time
    cache = getattr(self, "_ai3_pc", None)
    if cache is not None and t < cache[0]:
        return cache[1]
    if iv is not None:
        iv = _w5_steer(self, iv)                         # V95: 벽이 있는 맵이면 돌아가는 방향으로 고침
    wl_ = getattr(w.grid, "walls", False)
    p0 = self.pos
    sp = _ai3_speed(self)
    H = float(getattr(self, '_ai3_H', 0.65))
    WD = float(getattr(self, '_ai3_wd', 3.0))
    MG = float(getattr(self, '_ai3_mg', 16.0))
    WL = float(getattr(self, '_ai3_wl', 0.25))
    rr = float(getattr(self, "radius", 20) or 20)
    bl = []
    for b in w.bullets:
        if not b.alive or b.owner is None or getattr(b.owner, "team", None) == self.team:
            continue
        v = b.vel
        vs = v.length_squared()
        if vs < 400.0:
            continue
        rel = p0 - b.pos
        if rel.length_squared() > 640000.0:
            continue
        vl = vs ** 0.5
        tmax = H
        md = getattr(b, "max_dist", None)
        if md:
            try:
                left = float(md) - (b.pos - b.origin).length()
                tmax = min(tmax, max(0.0, left) / vl)
            except Exception:
                pass
        if tmax <= 0.0:
            continue
        if rel.dot(v) < 0 and rel.length_squared() > (rr + float(getattr(b, "radius", 8)) + 40) ** 2:
            continue
        if wl_ and _w5_blocked(self, b):
            continue
        dm = float(getattr(b, "damage", 100.0) or 100.0)
        bl.append((b.pos, v, rr + float(getattr(b, "radius", 8) or 8), dm, tmax))
    haz = []
    for h in getattr(w, "hazards", []) or []:
        try:
            hpos, hrad, hval, hteam, hrem, hcol, hkind = h[:7]
            if hteam != self.team and hkind in (0, 2):
                haz.append((hpos, float(hrad), float(hval)))
        except Exception:
            pass
    k4z = float(_ai3_k(self, '_ai4_hz') or 0.0)          # 장판: 고정 벌점 대신 '실제로 잃을 체력'으로 판단
    k4r = float(_ai3_k(self, '_ai4_rd') or 0.0)          # 탄 위험도 내 체력 대비로
    stk = _ai4_stake(self) if getattr(w, 'mode', '') == 'yujunball' or _ai3_k(self, '_ai4_st') else 0.0        # 지금 목표가 얼마나 급한가 (-0.5 ~ 1)
    cmt = getattr(self, '_ai4_cm', None)
    cmt = cmt if cmt is not None and t < cmt[1] else None              # 손해를 감수하고 들어가기로 정한 상태
    if k4r:
        WD *= (1200.0 / max(200.0, 0.5 * self.hp + 0.3 * self.max_hp)) ** k4r
    if stk > 0:
        WD *= 1.0 - 0.55 * stk
    elif stk < 0:
        WD *= 1.0 - 0.6 * stk
    if cmt is not None:
        WD *= 0.6
    if _ai3_k(self, '_ai4_zn'):
        haz += _ai4_zones(self)
    foe = _ai3_foe(self)
    mode = getattr(w, "mode", "")
    objm = mode in ("gemgrab", "hotzone", "heist") or getattr(w, "boss_hunt", False)
    hz = None
    if mode == "hotzone" and not getattr(w, "boss_hunt", False) and _ai3_k(self, '_ai3_obj'):
        try:
            if (p0 - w.hotzone_center).length() <= w.hotzone_radius * 1.05:
                hz = (w.hotzone_center, float(w.hotzone_radius))
        except Exception:
            hz = None
    il = iv.length() if iv is not None else 0.0
    inn = iv / il if il > 1e-6 else vec2(0, 0)
    use_sp = _ai3_k(self, '_ai3_sp') and foe is not None and not objm
    want = _ai3_want_dist(self, foe) if use_sp else 0.0
    perp = None
    if foe is not None:
        fd = foe.pos - p0
        if fd.length_squared() > 1:
            fn = fd.normalize()
            perp = vec2(-fn.y, fn.x) * getattr(self, "_ai3_side", 1.0)
    g = w.grid
    W_, H_ = WIDTH, HEIGHT
    cands = list(_AI3_DIRS) + [vec2(0, 0)]
    if il > 1e-6:
        cands.append(inn)
    orb = None
    if _ai3_k(self, '_ai3_orb'):
        try:
            orb = _ai3_orb_pick(self, foe)
        except Exception:
            orb = None
    best, bs, bdang = None, -1e18, 0.0
    for c in cands:
        vp = c * sp
        if c.x or c.y:
            q = p0 + vp * 0.22
            try:
                if g.blocked(int(q.x // TILE), int(q.y // TILE)) or (wl_ and not _walk_ok(g, p0.x, p0.y, q.x, q.y, 12.0)):
                    continue
            except Exception:
                pass
            if q.x < 30 or q.y < 30 or q.x > W_ - 30 or q.y > H_ - 30:
                continue
        dang = 0.0
        for bp, bv, rad, dm, tmax in bl:
            r0 = bp - p0
            vr = bv - vp
            v2 = vr.length_squared()
            ts = 0.0 if v2 < 1e-6 else max(0.0, min(tmax, -(r0.dot(vr)) / v2))
            dmin = (r0 + vr * ts).length()
            if dmin < rad:
                dang += dm * (1.0 + 0.6 * (1.0 - ts / H))
            elif dmin < rad + MG:
                dang += dm * 0.35 * (1.0 - (dmin - rad) / MG)
        pe = p0 + vp * 0.3
        hzc = 0.0
        if k4z:
            for hp_, hr, hd in haz:
                for ts in (0.12, 0.3, 0.5):
                    dd = (p0 + vp * ts - hp_).length()
                    if dd < hr:
                        hzc += hd * 0.17 * (1.0 + 0.35 * (1.0 - dd / (hr + 1.0)))
            hzc = hzc / max(1.0, self.hp) * k4z * (0.12 if cmt is not None else 1.0 - 0.6 * max(0.0, stk))
        else:
            for hp_, hr, hd in haz:
                dd = (pe - hp_).length()
                if dd < hr + rr:
                    dang += 60.0 * (1.0 - dd / (hr + rr + 1.0)) + 30.0
        s = -dang / 100.0 * WD - hzc
        if il > 1e-6:
            s += (c.dot(inn) if (c.x or c.y) else 0.0) * ((1.2 if objm else 0.8) * (1.0 + 0.8 * max(0.0, stk)) + (0.8 if cmt is not None else 0.0))
        if use_sp:
            d1 = (pe - foe.pos).length()
            s -= min(1.5, abs(d1 - want) / 220.0) * (0.45 if objm else 0.9)
        if perp is not None and (c.x or c.y):
            s += c.dot(perp) * (WL if il > 1e-6 else WL * 0.5)
        if orb is not None and (c.x or c.y):
            s += c.dot(orb[0]) * orb[1]
        if hz is not None:
            dz = (pe - hz[0]).length()
            if dz > hz[1] * 0.9:
                s -= 2.5 + min(2.0, (dz - hz[1] * 0.9) / 60.0)
        if il <= 1e-6 and (c.x or c.y):
            s -= 0.45
        if s > bs:
            bs, best, bdang = s, c, dang
    if best is None:
        best = inn
        bdang = 0.0
    try:
        if _ai3_k(self, '_ai3_bl') and bl and bdang > max(180.0, self.hp * 0.16):
            _ai3_escape(self, bl, rr, sp)
    except Exception:
        pass
    if perp is not None and best.length_squared() > 0:
        lat = best.dot(perp)
        if lat < -0.3:
            self._ai3_side = -getattr(self, "_ai3_side", 1.0)
    if t >= getattr(self, "_ai3_flip", 0.0):
        self._ai3_flip = t + random.uniform(0.5, 1.3)
        if random.random() < 0.5:
            self._ai3_side = -getattr(self, "_ai3_side", 1.0)
    out = best * max(1.0, il) if (best.x or best.y) else vec2(0, 0)
    self._ai3_pc = (t + float(getattr(self, '_ai3_cc', 0.033)), out)
    return out


_ai3_move_prev = Player.move


def _ai3_move(self, dt, grid, input_vec):
    try:
        if getattr(self, "_aih_on", False) and _ai3_k(self, '_ai3_mv') and self.alive and self.archetype not in ("heist_safe", "sandbag", "bruiser_turret"):
            if not (self.is_human and not getattr(self, "net_ai", False)):
                self._aih_on = False
                input_vec = _ai3_plan(self, input_vec if input_vec is not None else vec2(0, 0))
    except Exception:
        pass
    return _ai3_move_prev(self, dt, grid, input_vec)


Player.move = _ai3_move


# ---- 적응형 조준: 상대 이동을 (빠른 평균 속도, 느린 평균 속도) 로 설명하는 계수를 실시간 학습 ----
_AI3_HB = (0.15, 0.3, 0.45, 0.6, 0.8)


class _Ai3Track:
    __slots__ = ("tg", "v1", "v2", "lp", "lt", "smp", "acc")

    def __init__(self, tg, t):
        self.tg = tg
        self.v1 = vec2(0, 0)
        self.v2 = vec2(0, 0)
        self.lp = vec2(tg.pos.x, tg.pos.y)
        self.lt = t
        self.smp = []
        self.acc = [[0.0] * 5 for _ in _AI3_HB]


def _ai3_track(self, target):
    w = self.world
    t = w.time
    tr = getattr(self, "_ai3_tr", None)
    if tr is None or tr.tg is not target:
        tr = self._ai3_tr = _Ai3Track(target, t)
        return tr
    dt = t - tr.lt
    if dt >= 1.0 / 90.0:
        v = (target.pos - tr.lp) / dt
        if v.length_squared() > 810000:
            v.scale_to_length(900)
        a1 = min(1.0, dt / 0.08)
        a2 = min(1.0, dt / 0.45)
        tr.v1 = tr.v1 + (v - tr.v1) * a1
        tr.v2 = tr.v2 + (v - tr.v2) * a2
        tr.lp = vec2(target.pos.x, target.pos.y)
        tr.lt = t
        if not tr.smp or t - tr.smp[-1][0] >= 0.05:
            tr.smp.append((t, vec2(target.pos.x, target.pos.y), vec2(tr.v1.x, tr.v1.y), vec2(tr.v2.x, tr.v2.y), [False] * len(_AI3_HB)))
        keep = []
        for s in tr.smp:
            ts, ps, s1, s2, done = s
            age = t - ts
            for i, Hb in enumerate(_AI3_HB):
                if not done[i] and age >= Hb:
                    done[i] = True
                    y = target.pos - ps
                    x1 = s1 * Hb
                    x2 = s2 * Hb
                    A = tr.acc[i]
                    lam = 0.985
                    A[0] = A[0] * lam + x1.dot(x1)
                    A[1] = A[1] * lam + x1.dot(x2)
                    A[2] = A[2] * lam + x2.dot(x2)
                    A[3] = A[3] * lam + x1.dot(y)
                    A[4] = A[4] * lam + x2.dot(y)
            if age < _AI3_HB[-1] + 0.05:
                keep.append(s)
        tr.smp = keep[-40:]
    return tr


def _ai3_coef(tr, T):
    best_i = min(range(len(_AI3_HB)), key=lambda i: abs(_AI3_HB[i] - T))
    S11, S12, S22, S1y, S2y = tr.acc[best_i]
    Hb = _AI3_HB[best_i]
    mu = 2500.0 * Hb * Hb
    a11, a12, a22 = S11 + mu, S12, S22 + mu
    b1, b2 = S1y + mu * 1.0, S2y
    det = a11 * a22 - a12 * a12
    if abs(det) < 1e-9:
        return 1.0, 0.0
    a = (b1 * a22 - b2 * a12) / det
    b = (a11 * b2 - a12 * b1) / det
    return max(-0.5, min(1.5, a)), max(-0.8, min(1.5, b))


_ai3_tvel_prev = _bs_tvel


def _bs_tvel(self, target):
    try:
        if _ai3_k(self, '_ai3_aim') and target is not None:
            tr = _ai3_track(self, target)
            d = (target.pos - self.pos).length()
            T = d / max(200.0, float(getattr(self, "bullet_speed", 800.0) or 800.0))
            a, b = _ai3_coef(tr, T)
            return tr.v1 * a + tr.v2 * b
    except Exception:
        pass
    return _ai3_tvel_prev(self, target)


# ---- 스킬 조준: 평타처럼 예측 위치로 (스킬 탄속은 쏴 보고 배움) ----
def _ai3_is_ai(self):
    return not (self.is_human and not getattr(self, "net_ai", False))


def _ai3_skill_aim(self, key, aim_dir):
    tg = getattr(self, "target", None)
    if tg is None or not getattr(tg, "alive", False) or tg.team == self.team or tg.archetype in ("heist_safe",):
        tg = _ai3_foe(self)
    if tg is None or aim_dir is None or aim_dir.length_squared() < 1:
        return aim_dir
    d = tg.pos - self.pos
    dist = d.length()
    if dist < 30 or dist > 1300:
        return aim_dir
    if aim_dir.normalize().dot(d / dist) < 0.75:
        return aim_dir
    sp = getattr(self, "_ai3_ssp", {}).get(key, 900.0)
    tr = _ai3_track(self, tg)
    T = dist / max(200.0, sp)
    a, b = _ai3_coef(tr, T)
    v = tr.v1 * a + tr.v2 * b
    pred = tg.pos + v * T
    T = (pred - self.pos).length() / max(200.0, sp)
    pred = tg.pos + v * min(1.0, T)
    out = pred - self.pos
    return out if out.length_squared() > 1 else aim_dir


def _ai3_learn_ssp(self, key, n0):
    try:
        L = [b.vel.length() for b in self.world.bullets[n0:] if b.owner is self and b.vel.length_squared() > 2500]
        if L:
            L.sort()
            m = L[len(L) // 2]
            d = dict(getattr(self, "_ai3_ssp", {}))
            d[key] = d.get(key, m) * 0.5 + m * 0.5
            self._ai3_ssp = d
    except Exception:
        pass


_ai3_cq_prev = Player.cast_skill_q
_ai3_ce_prev = Player.cast_skill_e


def _ai3_cast_q(self, t, aim_dir, *a, **k):
    if _ai3_k(self, '_ai3_sk') and _ai3_is_ai(self):
        try:
            aim_dir = _ai3_skill_aim(self, "q", aim_dir)
        except Exception:
            pass
        n0 = len(self.world.bullets)
        r = _ai3_cq_prev(self, t, aim_dir, *a, **k)
        _ai3_learn_ssp(self, "q", n0)
        return r
    return _ai3_cq_prev(self, t, aim_dir, *a, **k)


def _ai3_cast_e(self, t, aim_dir, *a, **k):
    if _ai3_k(self, '_ai3_sk') and _ai3_is_ai(self):
        try:
            aim_dir = _ai3_skill_aim(self, "e", aim_dir)
        except Exception:
            pass
        n0 = len(self.world.bullets)
        r = _ai3_ce_prev(self, t, aim_dir, *a, **k)
        _ai3_learn_ssp(self, "e", n0)
        return r
    return _ai3_ce_prev(self, t, aim_dir, *a, **k)


Player.cast_skill_q = _ai3_cast_q
Player.cast_skill_e = _ai3_cast_e


# ---- 모드 판단 ----
def _ai3_dps(p):
    fr = float(getattr(p, "fire_rate", 0.5) or 0.5)
    return float(getattr(p, "damage", 100) or 100) / max(0.12, fr)


def _ai3_heist_plan(self):
    """하이스트: 내가 먼저 깰 수 있으면 금고 경주, 아니면 막기. 반환 ('race'|'defend', 내 금고, 적 금고, 적)"""
    w = self.world
    ms = es = None
    for p in w.players:
        if p.alive and p.archetype == "heist_safe":
            if p.team == self.team:
                ms = p
            else:
                es = p
    foe = _ai3_foe(self)
    if es is None:
        return None
    t = w.time
    my = getattr(self, "_ai3_hz", None)
    if my is not None and t < my[0]:
        return my[1]
    mr = max(150.0, float(self.range))
    trav_me = max(0.0, (es.pos - self.pos).length() - mr * 0.8) / max(80.0, _ai3_speed(self))
    t_me = trav_me + es.hp / max(1.0, _ai3_dps(self) * 0.85)
    if foe is not None and ms is not None:
        er = max(150.0, float(getattr(foe, "range", 300)))
        trav_en = max(0.0, (ms.pos - foe.pos).length() - er * 0.8) / max(80.0, float(getattr(foe, "speed", 220)))
        t_en = trav_en + ms.hp / max(1.0, _ai3_dps(foe) * 0.85)
    else:
        t_en = 1e9
    near_my = foe is not None and ms is not None and (foe.pos - ms.pos).length() < max(260.0, float(getattr(foe, "range", 300)) * 1.05)
    if t_me <= t_en * 1.08:
        res = ("race", ms, es, foe)
    elif near_my or t_en < t_me * 0.75:
        res = ("defend", ms, es, foe)
    else:
        res = ("race", ms, es, foe)
    self._ai3_hz = (t + 0.4, res)
    return res


_ai3_objt_prev = _bs_obj_target


def _bs_obj_target(self, target, enemies):
    try:
        if _ai3_k(self, '_ai3_hsh') and getattr(self.world, "mode", "") == "heist" and not getattr(self.world, "boss_hunt", False):
            r0 = _ai3_objt_prev(self, target, enemies)
            if r0 is not None and r0.archetype == "heist_safe" and self.world.time < getattr(r0, "shield_until", 0.0) - 0.25:
                foe = _ai3_foe(self)
                if foe is not None and (foe.pos - self.pos).length() < float(self.range) * 1.6:
                    return foe
            return r0
        if _ai3_k(self, '_ai3_hst') and getattr(self.world, "mode", "") == "heist" and not getattr(self.world, "boss_hunt", False):
            pl = _ai3_heist_plan(self)
            if pl is not None:
                kind, ms, es, foe = pl
                if kind == "race":
                    if foe is not None and (foe.pos - self.pos).length() < float(self.range) * 0.55 and foe.hp < foe.max_hp * 0.3:
                        return foe
                    return es
                if foe is not None:
                    return foe
    except Exception:
        pass
    return _ai3_objt_prev(self, target, enemies)


_ai3_objm_prev = _bs_obj_move


def _bs_obj_move(self, mv, target, dist, enemies):
    try:
        w = self.world
        if _ai3_k(self, '_ai3_obj') and not getattr(w, "is_training", False):
            mode = getattr(w, "mode", "")
            if mode == "heist" and not getattr(w, "boss_hunt", False) and _ai3_k(self, '_ai3_hst'):
                pl = _ai3_heist_plan(self)
                if pl is not None:
                    kind, ms, es, foe = pl
                    if kind == "race":
                        g = es.pos + (self.pos - es.pos).normalize() * min(float(self.range) * 0.75, max(60.0, (self.pos - es.pos).length())) if (self.pos - es.pos).length_squared() > 1 else es.pos
                        v = g - self.pos
                        if v.length_squared() < 400:
                            return vec2(0, 0)
                        return v.normalize()
                    if foe is not None and ms is not None:
                        g = ms.pos + (foe.pos - ms.pos) * 0.45
                        v = g - self.pos
                        if v.length_squared() < 900:
                            return mv
                        vn = v.normalize()
                        return (mv.normalize() * 0.35 + vn * 0.65) if mv.length_squared() > 0 else vn
            if mode == "hotzone" and not getattr(w, "boss_hunt", False):
                c, R = w.hotzone_center, w.hotzone_radius
                dz = (self.pos - c).length()
                if dz > R * 0.6:
                    vn = (c - self.pos).normalize()
                    base = _ai3_objm_prev(self, mv, target, dist, enemies)
                    k = 0.85 if dz > R else 0.6
                    return (base.normalize() * (1 - k) + vn * k) if base.length_squared() > 0 else vn
    except Exception:
        pass
    return _ai3_objm_prev(self, mv, target, dist, enemies)


# ---- 스킬 정책: 쿨 짧은 스킬은 준비되면 바로 연타, 긴 스킬은 맞히기 좋은 순간에 ----
def _ai3_skill_policy(self):
    w = self.world
    t = w.time
    if t < getattr(self, "frozen_until", 0.0):
        return
    tg = getattr(self, "target", None)
    if tg is None or not getattr(tg, "alive", False) or tg.team == self.team:
        tg = _ai3_foe(self)
    if tg is None:
        return
    d = tg.pos - self.pos
    L = d.length()
    if L < 1:
        return
    mr = float(getattr(self, "range", 300) or 300)
    try:
        los = w.grid.los((self.pos.x, self.pos.y), (tg.pos.x, tg.pos.y))
    except Exception:
        los = True
    if not los and L > 160:
        return
    good = t < getattr(tg, "frozen_until", 0.0) or t < getattr(tg, "slow_until", 0.0) or tg.hp < tg.max_hp * 0.45 or self.hp < self.max_hp * 0.45
    for nm, cast in (("skill_q", self.cast_skill_q), ("skill_e", self.cast_skill_e)):
        s = getattr(self, nm, None)
        if s is None or (nm == "skill_e" and s is getattr(self, "skill_q", None)):
            continue
        try:
            if not s.can_use(t):
                setattr(self, "_ai3_rdy_" + nm, None)
                continue
        except Exception:
            continue
        cd = float(getattr(s, "cooldown", 6.0) or 6.0)
        since = getattr(self, "_ai3_rdy_" + nm, None)
        if since is None:
            setattr(self, "_ai3_rdy_" + nm, t)
            since = t
        if cd <= 4.5:
            ok = L < mr * 1.15
        else:
            ok = L < mr * 0.95 and (good or t - since > 1.0 or L < mr * 0.55)
        if ok:
            try:
                cast(t, d)
            except Exception:
                pass
            setattr(self, "_ai3_rdy_" + nm, None)
            return


_ai3_move_prev2 = Player.move


def _ai3_move2(self, dt, grid, input_vec):
    try:
        if getattr(self, "_aih_on", False) and _ai3_k(self, '_ai3_spam') and self.alive and _ai3_is_ai(self) and self.archetype not in ("heist_safe", "sandbag", "bruiser_turret"):
            _ai3_skill_policy(self)
    except Exception:
        pass
    return _ai3_move_prev2(self, dt, grid, input_vec)


Player.move = _ai3_move2


# ---- 밴픽: 남은 픽을 끝까지 굴려 보고(롤아웃) 3명 릴레이 승률이 가장 높은 쪽 ----
def _ai3_relay(my, en, mode, carry=0.72):
    try:
        mo = _v69_order(list(my), mode)
        eo = _v69_order(list(en), mode)
    except Exception:
        mo, eo = list(my), list(en)
    memo = {}

    def f(i, j, who):
        if i >= len(mo):
            return 0.0
        if j >= len(eo):
            return 1.0
        k = (i, j, who)
        if k in memo:
            return memo[k]
        p = _v71_pwin(mo[i], eo[j], mode)
        if who == 0:
            p *= carry
        elif who == 1:
            p = 1 - (1 - p) * carry
        r = p * f(i, j + 1, 0) + (1 - p) * f(i + 1, j, 1)
        memo[k] = r
        return r
    return f(0, 0, -1)


def _ai3_quick(c, opp, mode):
    s = _v71_str(c, mode)
    if not opp:
        return s
    return 0.5 * s + 0.5 * sum(_v71_pwin(c, e, mode) for e in opp) / len(opp)


def _ai3_roll(my, en, av, mode, me_next):
    my, en, av = list(my), list(en), list(av)
    turn = 0 if me_next else 1
    while (len(my) < 3 or len(en) < 3) and av:
        if turn == 0 and len(my) < 3:
            c = max(av, key=lambda x: _ai3_quick(x, en, mode))
            my.append(c)
            av.remove(c)
        elif turn == 1 and len(en) < 3:
            c = max(av, key=lambda x: _ai3_quick(x, my, mode))
            en.append(c)
            av.remove(c)
        turn = 1 - turn
    return _ai3_relay(my, en, mode)


def _ai3_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        if not _v71_table().get("modes"):
            return _v71_pick(ban, unavailable, archetypes, my, enemy, default)
        mode = _BS_CUR_MODE[0]
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default
        if ban:
            cand = sorted(av, key=lambda a: -_v71_str(a, mode))[:10]
            best, bv = None, -1.0
            for b in cand:
                rest = [x for x in av if x != b]
                v = _ai3_roll(my, enemy, rest, mode, False) * 0.5 + _ai3_roll(my, enemy, rest, mode, True) * 0.5
                if v > bv:
                    bv, best = v, b
            return best or default
        cand = sorted(av, key=lambda a: -_ai3_quick(a, enemy, mode))[:16]
        best, bv = None, -1.0
        for c in cand:
            rest = [x for x in av if x != c]
            v = _ai3_roll(list(my) + [c], enemy, rest, mode, False)
            if v > bv:
                bv, best = v, c
        return best or default
    except Exception:
        return default



def _ai3_escape(self, bl, rr, sp):
    """피할 수 없는 탄: 점멸(F)이나 슬라이딩으로 가장 안전한 쪽으로"""
    w = self.world
    t = w.time
    can_b = t >= getattr(self, "blink_ready_at", 0.0)
    can_s = self.archetype in ('bruiser', 'vanguard', 'corrupted_toxic', 'trapper', 'guardian', 'reinhard', 'akani', 'subaru', 'shironi', 'aoni', 'sukuna', 'magma', 'slasher') and t >= getattr(self, "slide_ready", 0.0)
    if not (can_b or can_s):
        return
    p0 = self.pos
    g = w.grid
    foe = _ai3_foe(self)
    best, bv = None, 1e18
    for c in _AI3_DIRS:
        q = p0 + c * 180.0
        try:
            if g.blocked(int(q.x // TILE), int(q.y // TILE)):
                continue
        except Exception:
            pass
        if q.x < 40 or q.y < 40 or q.x > WIDTH - 40 or q.y > HEIGHT - 40:
            continue
        dang = 0.0
        for bp, bv_, rad, dm, tmax in bl:
            r0 = bp - q
            v2 = bv_.length_squared()
            ts = 0.0 if v2 < 1e-6 else max(0.0, min(tmax, -(r0.dot(bv_)) / v2))
            if (r0 + bv_ * ts).length() < rad + 10:
                dang += dm
        val = dang
        if foe is not None:
            df = (q - foe.pos).length()
            val += abs(df - float(getattr(self, "range", 300)) * 0.75) * 0.05
        if val < bv:
            bv, best = val, c
    if best is None:
        return
    if can_b:
        self.last_move_dir = vec2(best.x, best.y)
        try:
            self.aim = vec2(best.x, best.y) * 100
        except Exception:
            pass
        self.blink(t)
    elif can_s:
        self.slide(t, best)



_AI3_ORBV = {"damage": 1.2, "firespeed": 1.1, "maxhp": 1.0, "cooldown": 0.8, "range": 0.7, "speed": 0.6, "pierce": 0.9,
             "hyper": 0.9, "shield": 0.4, "cd_reset": 0.6, "lifesteal": 0.6, "crit": 0.7, "regen": 0.5}


def _ai3_orb_pick(self, foe):
    """오브(파워업): 값어치 / 거리, 적이 훨씬 가까우면 포기. 반환 (방향, 가중치) 또는 None"""
    w = self.world
    pus = getattr(w, "powerups", None)
    if not pus:
        return None
    hpr = self.hp / max(1.0, self.max_hp)
    best, bu = None, 0.0
    for pos, kind in pus:
        v = _AI3_ORBV.get(kind, 0.5)
        if kind == "heal":
            v = 1.3 if hpr < 0.6 else (0.5 if hpr < 0.85 else 0.1)
        dm = (pos - self.pos).length()
        if foe is not None:
            de = (pos - foe.pos).length()
            if de < dm * 0.65 and dm > 120:
                continue
        u = v * 320.0 / (320.0 + dm)
        if u > bu:
            bu, best = u, pos
    if best is None or bu < 0.22:
        return None
    d = best - self.pos
    if d.length_squared() < 1:
        return None
    mode = getattr(w, "mode", "")
    k = 0.55 if mode in ("hotzone", "heist") or getattr(w, "boss_hunt", False) else 1.0
    return (d.normalize(), min(1.3, bu * 1.4) * k)
