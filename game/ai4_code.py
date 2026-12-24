# ======================= AI4 (V94): 상황 판단 — 맞아도 이득이면 간다 / 스킬은 상황에 맞게 =======================
#   _ai4_hz : 장판을 '밟으면 무조건 나쁨'이 아니라 실제로 잃을 체력으로 계산
#   _ai4_rd : 탄 위험을 내 체력 대비로 (탱커는 덜 피하고 밀고 들어감)
#   _ai4_st : 목표가 급할수록(상대 카운트다운·점령·금고) 위험을 더 감수, 이기는 중이면 더 조심
#   _ai4_gem: 젬 묶음의 가치 vs 들어가서 잃을 체력을 비교해서 함정 위 젬도 이득이면 주우러 감
#   _ai4_us : 사거리 밖에서도 의미 있는 스킬 사용 (1 회복, 2 목표 지점에 설치, 4 이동기로 목표·도망, 8 긴 스킬은 스킬 사거리로, 16 미리 소환)
#   _ai4_zn : 폭탄·필드 같은 특수 장판도 위험 구역으로 인식
# A/B: 켠 AI 대 끈 AI 4,800판 51.4% (다섯 모드 모두 50% 초과), 함정 깔고 젬 지키는 상대로는 72% → 79%
_AI3_DEF.update({'_ai4_hz': 10.0, '_ai4_rd': 0.5, '_ai4_st': 1, '_ai4_gem': 1, '_ai4_us': 31, '_ai4_zn': 1})


def _ai4_stake(self):
    w = self.world
    t = w.time
    c = getattr(self, '_ai4_sc', None)
    if c is not None and t < c[0]:
        return c[1]
    v = 0.0
    try:
        mode = getattr(w, 'mode', '')
        left = float(getattr(w, 'remaining', 99.0))
        if mode == 'gemgrab':
            tg = _bs_team_gems(w)
            mine = tg.get(self.team, 0)
            en = max([x for k, x in tg.items() if k != self.team] or [0])
            if getattr(w, 'gem_countdown_active', False):
                if w.gem_countdown_team == self.team:
                    v = -0.5
                else:
                    v = 0.55 + 0.45 * (1.0 - max(0.0, min(1.0, float(getattr(w, 'gem_countdown_timer', 15.0)) / 15.0)))
            else:
                v = max(-0.3, min(0.6, (en - mine) / 10.0))
                if left < 25 and en >= mine:
                    v += 0.4
        elif getattr(w, 'boss_hunt', False):
            v = 0.0
        elif mode == 'yujunball' and getattr(w, 'yb', None) is not None:
            v = _yb_stake(self)
        elif mode == 'hotzone':
            my = w.hotzone_progress.get(self.team, 0.0)
            en = max([x for k, x in w.hotzone_progress.items() if k != self.team] or [0.0])
            cz, R = w.hotzone_center, float(w.hotzone_radius)
            me_in = (self.pos - cz).length() <= R
            en_in = any(e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - cz).length() <= R for e in w.players)
            if en_in and not me_in:
                v = 0.35 + max(0.0, (en - my) / 100.0) * 0.8 + (0.35 if en > 75 else 0.0)
            elif en > my + 12:
                v = 0.3
            elif me_in and not en_in:
                v = -0.2
        elif mode == 'heist':
            ms = es = None
            for p in w.players:
                if p.archetype == 'heist_safe' and p.alive:
                    if p.team == self.team:
                        ms = p
                    else:
                        es = p
            if ms is not None and es is not None:
                d = es.hp / max(1.0, es.max_hp) - ms.hp / max(1.0, ms.max_hp)
                v = max(-0.2, min(0.5, d * 1.2)) + (0.3 if left < 30 and d >= 0 else 0.0)
    except Exception:
        v = 0.0
    v = max(-0.5, min(1.0, v))
    self._ai4_sc = (t + 0.2, v)
    return v


_AI4_ZN = ("reze_bombs", "shockworld_fields", "oblivion_fields", "perfect_face_zones", "charger_bombs", "zeropang_traps", "reguard_traps", "traps", "grenades")


def _ai4_zones(self):
    w = self.world
    t = w.time
    c = getattr(w, '_ai4_znc', None)
    if c is None or t >= c[0]:
        L = []
        for nm in _AI4_ZN:
            for d in getattr(w, nm, None) or ():
                try:
                    g = d.get if isinstance(d, dict) else (lambda k, z=None, _d=d: getattr(_d, k, z))
                    o = g("owner")
                    tm = g("team", getattr(o, "team", None))
                    p = g("pos")
                    if tm is not None and p is not None:
                        L.append((tm, p, float(g("radius", 80.0) or 80.0)))
                except Exception:
                    pass
        c = w._ai4_znc = (t + 0.05, L)
    return [(p, r, 220.0) for tm, p, r in c[1] if tm != self.team]


def _ai4_haz_cost(self, a, b):
    """a 에서 b 까지 걸어가면서 장판에 잃을 체력"""
    w = self.world
    H = []
    for h in getattr(w, "hazards", None) or ():
        try:
            if h[3] != self.team and h[6] in (0, 2, 3) and h[4] > 0.2:
                H.append((h[0], float(h[1]), float(h[2])))
        except Exception:
            pass
    if not H:
        return 0.0
    d = b - a
    L = d.length()
    sp = _ai3_speed(self)
    n = max(1, int(L / 24.0))
    dt = L / n / sp
    tot = 0.0
    for i in range(1, n + 1):
        q = a + d * (i / n)
        for p, r, v in H:
            if (q - p).length_squared() < r * r:
                tot += v * dt
    return tot


def _ai4_gem_goal(self, fighters):
    """젬 묶음: 얻는 가치 - (장판 + 적 사격으로 잃을 체력의 가치). 이득이면 (목표, 감수하고 들어감 여부)"""
    w = self.world
    gems = getattr(w, "gems", None)
    if not gems:
        return None
    tg = _bs_team_gems(w)
    mine = tg.get(self.team, 0)
    en = max([x for k, x in tg.items() if k != self.team] or [0])
    stk = _ai4_stake(self)
    foe = min(fighters, key=lambda e: (e.pos - self.pos).length_squared()) if fighters else None
    hp = max(1.0, self.hp)
    sp = _ai3_speed(self)
    best, bv = None, 0.0
    for g in gems:
        n = sum(1 for q in gems if (q - g).length_squared() < 8100)
        d = (g - self.pos).length()
        val = 0.0
        for i in range(n):
            tot = mine + i + 1
            val += 0.05 + (0.10 if 7 <= tot <= 10 else 0.03) + (0.05 if en >= 6 else 0.0)
        val *= 1.0 + 0.8 * max(0.0, stk)
        haz = _ai4_haz_cost(self, self.pos, g) * 1.9            # 들어갔다 나오기
        fire = 0.0
        if foe is not None and t_ok(w, foe):
            fd = (foe.pos - g).length()
            er = float(getattr(foe, "range", 300) or 300)
            if fd < er * 1.05:
                fire = _ai3_dps(foe) * 0.35 * min(2.0, d / sp + 0.4)
            if fd + 60 < d and (foe.pos - g).length() < 220:
                val *= 0.45                                            # 상대가 먼저 줍는 젬
        lose = (haz + fire) / hp
        if lose > 0.9:
            continue
        cost = 0.30 * lose + 0.25 * max(0.0, lose - 0.5) + 0.02 * d / sp
        v = val - cost
        if v > bv:
            bv, best = v, (g, haz > 1.0)
    return best


def t_ok(w, e):
    return w.time >= getattr(e, "frozen_until", 0.0)


_ai4_objm_prev = _bs_obj_move


def _bs_obj_move(self, mv, target, dist, enemies):
    try:
        w = self.world
        if _ai3_k(self, '_ai4_gem') and getattr(w, "mode", "") == "gemgrab" and not getattr(w, "is_training", False):
            fighters = [e for e in enemies if e.archetype != "heist_safe"]
            cd = getattr(w, "gem_countdown_active", False) and getattr(w, "gem_countdown_team", None) == self.team
            if not cd:
                g = _ai4_gem_goal(self, fighters)
                if g is not None:
                    goal, thru = g
                    v = goal - self.pos
                    if v.length_squared() > 1:
                        if thru:
                            self._ai4_cm = (goal, w.time + 0.35)
                        ne = min(((e.pos - self.pos).length() for e in fighters), default=9999.0)
                        fight = ne < max(self.range, 220.0) * 1.15
                        sw = 0.95 if (thru or not fight) else 0.62
                        vn = v.normalize()
                        return (mv.normalize() * (1.0 - sw) + vn * sw) if mv.length_squared() > 0 else vn * sw
    except Exception:
        pass
    return _ai4_objm_prev(self, mv, target, dist, enemies)


# ---- 상황형 스킬 ----
def _ai4_goal_pos(self):
    """지금 모드에서 차지해야 할 지점 (없으면 None)"""
    w = self.world
    mode = getattr(w, "mode", "")
    if getattr(w, "boss_hunt", False):
        return None
    if mode in ("gemgrab", "hotzone"):
        return w.hotzone_center if hasattr(w, "hotzone_center") else vec2(WIDTH / 2, HEIGHT / 2)
    return None


def _ai4_utility(self):
    """True = 이번 틱에 스킬을 씀"""
    us = int(_ai3_k(self, '_ai4_us') or 0)
    if not us:
        return False
    w = self.world
    t = w.time
    if t < getattr(self, "frozen_until", 0.0) or t < getattr(self, "skill_silence_until", 0.0) or t < getattr(self, "_ai4_ut", 0.0):
        return False
    self._ai4_ut = t + 0.08
    sp = globals().get("_SU", {}).get(self.archetype)
    if not sp:
        return False
    kinds, rng = sp.get("i") or [], sp.get("r") or [None, None]
    foe = _ai3_foe(self)
    fd = (foe.pos - self.pos) if foe is not None else None
    L = fd.length() if fd is not None else 1e9
    mr = float(getattr(self, "range", 300) or 300)
    hpr = self.hp / max(1.0, self.max_hp)
    q0 = getattr(self, "skill_q", None)
    for i, (nm, cast) in enumerate((("skill_q", self.cast_skill_q), ("skill_e", self.cast_skill_e))):
        s = getattr(self, nm, None)
        if s is None or (i and s is q0) or i >= len(kinds):
            continue
        try:
            if not s.can_use(t):
                continue
        except Exception:
            continue
        kind = kinds[i]
        r = rng[i] if i < len(rng) else None
        reach = float(r[1]) if r else mr
        aim = None
        if us & 1 and kind == "heal" and hpr < 0.62:
            aim = fd if fd is not None else vec2(1, 0)
        elif us & 2 and kind == "trap":
            g = _ai4_goal_pos(self)
            if g is not None:
                d = g - self.pos
                mine = sum(1 for h in w.hazards if h[3] == self.team and (h[0] - g).length_squared() < 14400)
                if 60 < d.length() < reach and mine == 0 and L > 150:
                    aim = d
        elif us & 4 and kind == "move":
            g = _ai4_goal_pos(self)
            if hpr < 0.3 and foe is not None and L < 260 and foe.hp / max(1.0, foe.max_hp) > hpr + 0.1:
                aim = -fd
            elif g is not None and (g - self.pos).length() > 380 and L > 420:
                aim = g - self.pos
        if aim is None and foe is not None and us & 8 and r and r[0] in ("l", "c") and reach > mr * 1.05 and kind in ("shot", "aoe", "attack", "cc", "stun", "pull"):
            if mr * 0.95 <= L <= reach * 0.8:
                try:
                    los = r[0] == "c" or w.grid.los((self.pos.x, self.pos.y), (foe.pos.x, foe.pos.y))
                except Exception:
                    los = True
                tn = fd / max(1.0, L)
                lat = abs(foe.vel.x * -tn.y + foe.vel.y * tn.x)
                if los and (r[0] == "c" or lat * L / 950.0 < foe.radius + 30 or t < getattr(foe, "frozen_until", 0.0)):
                    aim = fd
        if aim is None and foe is not None and us & 16 and kind in ("summon", "buff") and mr * 0.95 <= L <= mr * 1.45:
            tn = fd / max(1.0, L)
            if (foe.vel - self.vel).dot(tn) < -60:                   # 서로 가까워지는 중
                aim = fd
        if aim is None or aim.length_squared() < 1:
            continue
        try:
            if cast(t, aim):
                return True
        except Exception:
            pass
    return False


_ai4_sp_prev = _ai3_skill_policy


def _ai3_skill_policy(self):
    try:
        if _ai4_utility(self):
            return
    except Exception:
        pass
    return _ai4_sp_prev(self)
