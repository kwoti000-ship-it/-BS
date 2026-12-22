

# ======================= AI3b (V82 후보): 교전 계산 · 보스 막타 · 젬 운영 =======================
_AI3_DEF.update({'_ai3_duel': 0.0, '_ai3_boss': 0.0, '_ai3_gem': 0.0})


def _ai3_hitrate(self, key):
    """관측 명중률 (EMA): key='me' 내가 맞힌 비율, 'en' 적이 나를 맞힌 비율"""
    return getattr(self, "_ai3_hr_" + key, 0.4)


def _ai3_duel_eval(self, foe):
    """싸우면 이기는가: (내 처치시간 / 적 처치시간). 1 보다 작으면 유리"""
    my_dps = _ai3_dps(self) * getattr(self, "_orb_dm", 1.0) * 0.45
    en_dps = _ai3_dps(foe) * getattr(foe, "_orb_dm", 1.0) * 0.45
    t = self.world.time
    for nm in ("skill_q", "skill_e"):
        s = getattr(self, nm, None)
        try:
            if s is not None and s.can_use(t):
                my_dps *= 1.15
        except Exception:
            pass
    ttk_me = max(1.0, foe.hp) / max(1.0, my_dps)
    ttk_en = max(1.0, self.hp) / max(1.0, en_dps)
    return ttk_me / max(0.1, ttk_en)


def _ai3_duel_intent(self, iv):
    """불리한 교전이면 상대 사거리 밖으로 빠져서 회복(재생 장비) 후 재진입, 유리하면 압박"""
    w = self.world
    mode = getattr(w, "mode", "")
    if mode in ("hotzone",) or getattr(w, "boss_hunt", False):
        return iv
    foe = _ai3_foe(self)
    if foe is None:
        return iv
    d = foe.pos - self.pos
    L = d.length()
    if L < 1:
        return iv
    r = _ai3_duel_eval(self, foe)
    er = float(getattr(foe, "range", 300) or 300)
    mr = float(getattr(self, "range", 300) or 300)
    hpr = self.hp / max(1.0, self.max_hp)
    t = w.time
    st = getattr(self, "_ai3_dst", None)
    if st is None or t >= st[0]:
        if r > 1.35 and hpr < 0.6:
            mode_ = "back"
        elif r < 0.7:
            mode_ = "push"
        else:
            mode_ = "norm"
        st = self._ai3_dst = (t + 0.5, mode_)
    m = st[1]
    if mode == "heist":
        if m == "back" and L < er + 60:
            return iv * 0.4 + (-d / L) * 0.9
        return iv
    if mode == "gemgrab":
        mine = getattr(self, "gems_count", 0)
        if m == "back" and (mine > 0 or L < er + 40):
            return iv * 0.3 + (-d / L) * 1.0
        return iv
    if m == "back":
        if L < er + 110:
            return iv * 0.25 + (-d / L) * 1.0
        return iv * 0.5
    if m == "push":
        if L > mr * 0.7:
            return iv * 0.4 + (d / L) * 0.9
    return iv


_ai3_plan_prev_b = _ai3_plan


def _ai3_plan(self, iv):
    try:
        if _ai3_k(self, '_ai3_duel'):
            iv = _ai3_duel_intent(self, iv)
    except Exception:
        pass
    return _ai3_plan_prev_b(self, iv)


# ---- 보스 사냥: 보스 체력이 내 순간 화력 안으로 들어오면 막타 집중, 아니면 상대를 견제 ----
_ai3_bosst_prev = _bs_boss_target


def _bs_boss_target(self, target, enemies):
    try:
        w = self.world
        if _ai3_k(self, '_ai3_boss') and getattr(w, 'boss_hunt', False):
            boss = None
            for p in w.players:
                if getattr(p, 'is_boss', False) and p.alive:
                    boss = p
                    break
            if boss is None:
                return target
            foe = _ai3_foe(self)
            burst = _ai3_dps(self) * getattr(self, "_orb_dm", 1.0) * 2.5
            for nm in ("skill_q", "skill_e"):
                s = getattr(self, nm, None)
                try:
                    if s is not None and s.can_use(w.time):
                        burst += float(self.damage) * 2.0
                except Exception:
                    pass
            if boss.hp <= burst * 1.6 or boss.hp < boss.max_hp * 0.22:
                return boss
            if foe is not None:
                df = (foe.pos - self.pos).length()
                db = (foe.pos - boss.pos).length()
                if df < float(self.range) * 1.05 or db < float(foe.range) * 1.1:
                    return foe
            return boss
    except Exception:
        pass
    return _ai3_bosst_prev(self, target, enemies)


# ---- 점멸 마무리: 체력 낮은 적이 사거리 바로 밖이면 점멸로 붙어서 처치 ----
_AI3_DEF.update({'_ai3_blk': 0.0})


def _ai3_blink_kill(self):
    w = self.world
    t = w.time
    if t < getattr(self, "blink_ready_at", 0.0):
        return
    foe = _ai3_foe(self)
    if foe is None:
        return
    d = foe.pos - self.pos
    L = d.length()
    mr = float(getattr(self, "range", 300) or 300)
    if L < mr * 0.95 or L > mr + 190:
        return
    if foe.hp > float(self.damage) * getattr(self, "_orb_dm", 1.0) * 1.6:
        return
    if self.hp < self.max_hp * 0.3:
        return
    q = self.pos + d / L * 180.0
    try:
        if w.grid.blocked(int(q.x // TILE), int(q.y // TILE)):
            return
    except Exception:
        pass
    self.last_move_dir = d / L
    try:
        self.aim = d / L * 100
    except Exception:
        pass
    self.blink(t)


_ai3_move_prev3 = Player.move


def _ai3_move3(self, dt, grid, input_vec):
    try:
        if getattr(self, "_aih_on", False) and _ai3_k(self, '_ai3_blk') and self.alive and _ai3_is_ai(self) and self.archetype not in ("heist_safe", "sandbag", "bruiser_turret"):
            _ai3_blink_kill(self)
    except Exception:
        pass
    return _ai3_move_prev3(self, dt, grid, input_vec)


Player.move = _ai3_move3
