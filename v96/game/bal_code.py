# ===== V93 밸패: 기존 스킬 + 추가 기능 =====
_BL_DELAY = {('sans', 'e'): 250, ('zeropang', 'q'): 280, ('sans', 'q'): 90, ('trapper', 'q'): 180, ('trapper', 'e'): 180}

def _bl_after(p, mode, t):
    a, w = p.archetype, p.world
    if a == 'gundevil' and mode == 'e':
        p.bl_guard = (t + 3.0, 0.5)
    elif a == 'yoin' and mode == 'q':
        p.bl_drain = t + 4.0
    elif a == 'higuruma' and mode == 'q':
        tg = _rw_near(p, 520)
        if tg is not None:
            old = vec2(p.pos)
            p.pos = tg.pos - _rw_dir(p, tg) * (tg.radius + p.radius + 8)
            _rwf(w, 'beam', old, 0.4, to=p.pos, c=(255, 210, 60), wd=40)
    elif a == 'shadow' and mode == 'e':
        p.bl_guard = (t + 2.5, 0.3)
        _rwf(w, 'ring', p.pos, 0.8, r=120, c=(170, 90, 255))
    elif a == 'reguard' and mode == 'q':
        p.bl_refl = t + 3.0
    elif a == 'okinawa' and mode == 'q':
        p.speed_boost_until = max(getattr(p, 'speed_boost_until', 0.0), t + 3.0)
        _rwf(w, 'ring', p.pos, 0.6, r=100, c=(80, 190, 255))
    elif a == 'aizen' and mode == 'e':
        p.bl_seal = t + 3.0
    elif a == 'leesin_corrupted' and mode == 'e':
        p.bl_antiheal = t + 5.0
        p.bl_hp = p.hp
    elif a == 'trickster' and mode == 'q':
        p.frozen_until = max(getattr(p, 'frozen_until', 0.0), t + 0.5)

def _bl_new(p, mode, t, aim):
    a, w = p.archetype, p.world
    if a == 'despair' and mode == 'e':
        p.bl_pull = (vec2(p.pos), t + 5.0)
    elif a == 'crashno' and mode == 'q':
        p.bl_reset = t + 2.5
    elif a == 'mocobomb' and mode == 'e':
        d = aim.normalize() if aim.length_squared() > 0 else vec2(1, 0)
        c = p.pos + d * 220
        for e in _rw_foes(p):
            v = e.pos - c
            if v.length() < 310 and v.length_squared() > 0:
                for _ in range(12):
                    nxt = e.pos + v.normalize() * 12
                    if w.grid.blocked(*w.grid.world_to_grid(nxt)):
                        break
                    e.pos = nxt
        _rwf(w, 'ring', c, 0.6, r=330, c=(255, 200, 90))

def _bl_cast(mode, prev):
    def f(self, t, aim_dir):
        key = (self.archetype, mode)
        if key in _BL_DELAY:
            sk = self.skill_q if mode == 'q' else self.skill_e
            if getattr(self, 'bl_pend', None) or not sk.can_use(t) or _rw_blocked(self, t):
                return False
            self.bl_pend = (t + 1.0, mode, vec2(aim_dir), prev)
            _rwf(self.world, 'bl_warn', self.pos, 1.0, r=_BL_DELAY[key], own=self)
            return True
        ok = prev(self, t, aim_dir)
        if ok:
            _bl_after(self, mode, t)
            _bl_new(self, mode, t, aim_dir)
        return ok
    return f

Player.cast_skill_q = _bl_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _bl_cast('e', Player.cast_skill_e)

_bl_take_prev = Player.take_damage

def _bl_take(self, dmg, attacker):
    t = self.world.time
    g = getattr(self, 'bl_guard', None)
    if g and t < g[0]:
        dmg *= g[1]
    if self.archetype == 'yuta' and getattr(self, 'yuta_rika_active', False) and t < getattr(self, 'yuta_rika_until', 0.0):
        dmg *= 0.6
    before, was = self.hp, self.alive
    r = _bl_take_prev(self, dmg, attacker)
    lost = before - self.hp
    if attacker is not None and lost > 0 and getattr(attacker, 'team', self.team) != self.team:
        if t < getattr(attacker, 'bl_drain', 0.0) and attacker.alive:
            attacker.hp = min(attacker.max_hp, attacker.hp + lost * 0.4)
        if t < getattr(attacker, 'bl_seal', 0.0):
            self.skill_silence_until = max(getattr(self, 'skill_silence_until', 0.0), t + 2.0)
    if was and not self.alive and attacker is not None and attacker.archetype == 'crashno' and t < getattr(attacker, 'bl_reset', 0.0):
        attacker.skill_q.ready_at = t
    return r

Player.take_damage = _bl_take

_bl_up_prev = World.update

def _bl_update(self, *a, **k):
    r = _bl_up_prev(self, *a, **k)
    if getattr(self, 'state', '') != 'playing':
        return r
    t = self.time
    for p in self.players:
        pend = getattr(p, 'bl_pend', None)
        if pend:
            if not p.alive:
                p.bl_pend = None
            elif t >= pend[0]:
                p.bl_pend = None
                if pend[3](p, t, pend[2]):
                    _bl_after(p, pend[1], t)
        if not p.alive:
            continue
        dt = a[0] if a and isinstance(a[0], float) else 1.0 / 60
        if p.archetype == 'hitman' and t < getattr(p, 'hm_stealth_until', 0.0):
            p.hp = min(p.max_hp, p.hp + p.max_hp * 0.05 * dt)
        pull = getattr(p, 'bl_pull', None)
        if pull and t < pull[1]:
            for e in _rw_foes(p):
                v = pull[0] - e.pos
                if 30 < v.length() < 320:
                    nxt = e.pos + v.normalize() * (90 * dt)
                    if not self.grid.blocked(*self.grid.world_to_grid(nxt)):
                        e.pos = nxt
        if t < getattr(p, 'bl_antiheal', 0.0):
            if p.hp > p.bl_hp:
                p.hp = p.bl_hp + (p.hp - p.bl_hp) * 0.5
            p.bl_hp = p.hp
        if t < getattr(p, 'bl_refl', 0.0):
            for b in self.bullets:
                o = getattr(b, 'owner', None)
                if b.alive and o is not None and o.team != p.team and (b.pos - p.pos).length() < p.radius + 34:
                    b.owner, b.vel, b.origin, b.hit_targets = p, b.vel * -1, b.pos.copy(), set()
                    b.damage *= 1.5
                    b.color_override = (0, 255, 255)
    # 해골병이 죽으면 폭발 + 감속
    now = list(getattr(self, 'dc_skels', []))
    alive = {id(s) for s in now if s.get('alive', True) and s.get('hp', 1) > 0}
    for s in self.__dict__.get('bl_skels', []):
        if id(s) not in alive:
            o = s.get('owner')
            if o is None:
                continue
            for e in _rw_foes(o):
                if (e.pos - s['pos']).length() < 95 + e.radius:
                    e.take_damage(70, o)
                    e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 1.5), 0.5
            _rwf(self, 'ring', s['pos'], 0.45, r=100, c=(150, 255, 150))
    self.bl_skels = [s for s in now if id(s) in alive]
    return r

World.update = _bl_update

_bl_fx_prev = World.draw_skill_fx

def _bl_draw(self):
    r = _bl_fx_prev(self)
    sc, now = self.screen, self.time
    for f in self.__dict__.get('rw_fx', []):
        u = (now - f['t0']) / f['d']
        if f['k'] == 'bl_warn' and 0 <= u < 1 and f['own'].alive:
            c = (int(f['own'].pos.x), int(f['own'].pos.y))
            pygame.draw.circle(sc, (255, 50, 40), c, f['r'], 6)
            pygame.draw.circle(sc, (255, 140, 40), c, max(4, int(f['r'] * u)), 4)
            txt = _ui_font_big(52).render('!', True, (255, 60, 40))
            sc.blit(txt, (c[0] - txt.get_width() // 2, c[1] - 110))
    return r

World.draw_skill_fx = _bl_draw
