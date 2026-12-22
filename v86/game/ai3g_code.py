# ======================= AI3g: 브롤러별 판단 스타일 (시뮬레이션으로 찾은 표) =======================
# 브롤러마다 잘 맞는 싸움 방식이 다름 (붙을지·뺄지, 스킬을 언제 아낄지).  손으로 캐릭터 규칙을 쓰지 않고
# 시뮬레이션 A/B 로 브롤러마다 가장 이기는 스타일을 골라 표(_AI3_STY_T)에 담음.
#   _ai3_sd : 녹아웃 간격 배율 (작을수록 붙음)
#   _ai3_skh: 긴 쿨 스킬 아끼기 — 1 상대 체력 낮거나 묶였을 때, 2 내 체력 낮을 때, 3 가까울 때, 4 멀어도 바로
_AI3_STY_T = {}          # {"*": {arch: {knob: val}}, mode: {...}}
for _k in ('_ai3_sd', '_ai3_skh'):
    _AI3_DEF.setdefault(_k, 0.0)


def _ai3_sty_get(self, name):
    st = getattr(self, '_ai3_sty', None)
    if st:
        d = st.get(self.archetype)
        if d is not None and name in d:
            return d[name]
    if _AI3_STY_T:
        try:
            m = _ai3_mode_key(self.world)
        except Exception:
            m = "knockout"
        for key in (m, "*"):
            d = (_AI3_STY_T.get(key) or {}).get(self.archetype)
            if d is not None and name in d:
                return d[name]
    return None


def _ai3_k(self, name):
    try:
        if _CN() is not None:
            return 0.0
    except Exception:
        pass
    v = _ai3_sty_get(self, name)
    if v is not None:
        return v
    return getattr(self, name, _AI3_DEF.get(name, 0.0))


def _bs_kv(self, name, default=0.0):
    if _CN() is not None:
        return default
    v = _ai3_sty_get(self, name)
    if v is not None:
        return v
    return getattr(self, name, _BS_KDEF.get(name, default))


_ai3g_wd_prev = _ai3_want_dist


def _ai3_want_dist(self, foe):
    w = _ai3g_wd_prev(self, foe)
    try:
        sd = float(_ai3_k(self, '_ai3_sd') or 0.0)
        if sd > 0 and abs(sd - 1.0) > 1e-6:
            mr = float(getattr(self, "range", 300) or 300)
            w = max(70.0, min(mr * 1.02, w * sd))
    except Exception:
        pass
    return w


def _ai3g_skill(self, mode_):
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
            near = L < mr * 0.95
            if mode_ == 1:
                cond = tg.hp < tg.max_hp * 0.55 or t < getattr(tg, "frozen_until", 0.0) or t < getattr(tg, "slow_until", 0.0)
            elif mode_ == 2:
                cond = self.hp < self.max_hp * 0.55
            elif mode_ == 3:
                cond = L < mr * 0.6
            else:
                cond = True
                near = L < mr * 1.15
            ok = near and (cond or t - since > 6.0)
        if ok:
            try:
                cast(t, d)
            except Exception:
                pass
            setattr(self, "_ai3_rdy_" + nm, None)
            return


_ai3g_sp_prev = _ai3_skill_policy


def _ai3_skill_policy(self):
    try:
        m = int(_ai3_k(self, '_ai3_skh') or 0)
    except Exception:
        m = 0
    if m:
        return _ai3g_skill(self, m)
    return _ai3g_sp_prev(self)


_ai3g_pt_prev = _bs_pro_tick


def _bs_pro_tick(self, target, enemies):
    try:
        if int(_ai3_k(self, '_ai3_skh') or 0):
            return          # 스킬은 _ai3_skill_policy(스타일) 가 결정
    except Exception:
        pass
    return _ai3g_pt_prev(self, target, enemies)
