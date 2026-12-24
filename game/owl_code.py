# ===== 신캐 부엉이 =====
def _ow_facing(e, pos):
    v, f = pos - e.pos, getattr(e, 'last_move_dir', vec2(1, 0))
    if v.length_squared() == 0 or f.length_squared() == 0:
        return False
    return f.normalize().dot(v.normalize()) > 0.35

def _ow_cast(mode, prev):
    def f(self, t, aim_dir):
        if self.archetype != 'owl':
            return prev(self, t, aim_dir)
        sk = self.skill_q if mode == 'q' else self.skill_e
        if not sk.can_use(t) or _rw_blocked(self, t) or getattr(self, 'ow_dash', None):
            return False
        w = self.world
        swarm = getattr(self, 'ow_swarm', None)
        tg = _rw_near(self, 620 if (mode == 'q' or not swarm) else 9999)
        if tg is None or (mode == 'q' and swarm):
            return False
        if mode == 'q':
            self.ow_tg = tg
            self.ow_until = t + 4.5
            self.ow_swarm = [{'pos': vec2(self.pos), 'a': i * 6.283 / 7, 'rest': t + 0.4, 'see': False} for i in range(7)]
            _rwf(w, 'ow_eyes', tg.pos, 1.3)
            _rwf(w, 'banner', tg.pos, 1.3, txt='뒤를 보지 마', c=(255, 200, 40))
        else:
            dest = tg.pos - getattr(tg, 'last_move_dir', vec2(1, 0)) * 60
            starts = [vec2(s['pos']) for s in swarm] if swarm else [self.pos + vec2(math.cos(i * .785), math.sin(i * .785)) * 130 for i in range(8)]
            self.ow_dash = {'t0': t, 'from': starts, 'to': vec2(dest), 'split': bool(swarm)}
            self.ow_swarm = None
            _rwf(w, 'banner', dest, 1.3, txt='집 결', c=(255, 90, 40))
        sk.ready_at = t + sk.cooldown
        if hasattr(w, 'trigger_shake'):
            w.trigger_shake(12, 0.3)
        return True
    return f

Player.cast_skill_q = _ow_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _ow_cast('e', Player.cast_skill_e)

_ow_take_prev = Player.take_damage

def _ow_take(self, dmg, attacker):
    if self.archetype == 'owl':
        if getattr(self, 'ow_dash', None):
            return 0.0
        if getattr(self, 'ow_swarm', None):
            dmg *= 0.35
    if attacker is not None and attacker is not self and attacker.archetype == 'owl' and not _ow_facing(self, attacker.pos):
        dmg *= 1.5
    return _ow_take_prev(self, dmg, attacker)

Player.take_damage = _ow_take

_ow_fire_prev = Player.fire

def _ow_fire(self, t, aim_dir):
    if self.archetype == 'owl' and (getattr(self, 'ow_swarm', None) or getattr(self, 'ow_dash', None)):
        return None
    return _ow_fire_prev(self, t, aim_dir)

Player.fire = _ow_fire

_ow_up_prev = World.update

def _ow_update(self, *a, **k):
    r = _ow_up_prev(self, *a, **k)
    if getattr(self, 'state', '') != 'playing':
        return r
    dt = a[0] if a and isinstance(a[0], float) else 1.0 / 60
    t = self.time
    for p in self.players:
        if p.archetype != 'owl':
            continue
        if not p.alive:
            p.ow_swarm = p.ow_dash = None
            continue
        sw, ds = getattr(p, 'ow_swarm', None), getattr(p, 'ow_dash', None)
        if sw:
            tg = p.ow_tg
            if not tg.alive:
                tg = p.ow_tg = _rw_near(p) or tg
            cen = vec2()
            for s in sw:
                s['see'] = _ow_facing(tg, s['pos'])
                if t < s['rest']:
                    goal, sp = tg.pos + vec2(math.cos(s['a']), math.sin(s['a'])) * 250, 700
                else:
                    goal, sp = tg.pos, (0 if s['see'] else 360)
                d = goal - s['pos']
                if d.length() > 1 and sp:
                    s['pos'] += d.normalize() * min(d.length(), sp * dt)
                if t >= s['rest'] and tg.alive and (s['pos'] - tg.pos).length() < tg.radius + 22:
                    s['rest'] = t + 0.9
                    tg.take_damage(90, p)
                    _rwf(self, 'ring', s['pos'], 0.25, r=55, c=(255, 200, 40))
                cen += s['pos']
            p.pos = cen / len(sw)
            p._bs_skipmove = True
            if t >= p.ow_until or not tg.alive:
                p.ow_swarm = None
                p.pos = vec2(sw[0]['pos'])
                _rwf(self, 'ring', p.pos, 0.5, r=120, c=(255, 200, 40))
        elif ds:
            p._bs_skipmove = True
            u = (t - ds['t0']) / 0.6
            if u >= 1:
                p.ow_dash = None
                p.pos = vec2(ds['to'])
                for e in _rw_foes(p):
                    if (e.pos - p.pos).length() < 170 + e.radius:
                        e.take_damage(520 if ds['split'] else 300, p)
                        e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 1.5), 0.5
                _rwf(self, 'ow_wings', p.pos, 0.8)
                _rwf(self, 'ring', p.pos, 0.6, r=220, c=(255, 120, 40))
                if hasattr(self, 'trigger_shake'):
                    self.trigger_shake(16, 0.35)
        ai = (not p.is_human) or getattr(p, 'net_ai', False)
        if ai and t >= getattr(p, 'ow_think', 0.0):
            p.ow_think = t + 0.25
            e = _rw_near(p, 560)
            if e is not None:
                if getattr(p, 'ow_swarm', None):
                    if t >= p.ow_until - 2.0 or p.hp < p.max_hp * 0.4:
                        p.cast_skill_e(t, e.pos - p.pos)
                elif not p.cast_skill_q(t, e.pos - p.pos) and (e.pos - p.pos).length() > 260:
                    p.cast_skill_e(t, e.pos - p.pos)
    return r

World.update = _ow_update

def _ow_owl(sc, x, y, s, seen, now):
    x, y = int(x), int(y)
    flap = 0 if seen else math.sin(now * 18 + x * 0.05) * 14
    for d in (-1, 1):
        pygame.draw.polygon(sc, (74, 52, 36), [(x + d * s * 0.6, y - 6), (x + d * (s + 30), y - 12 - flap * d * d), (x + d * s * 0.7, y + 14)])
    pygame.draw.ellipse(sc, (112, 82, 54), (x - s, y - s, s * 2, s * 2 + 8))
    pygame.draw.ellipse(sc, (196, 170, 128), (x - s // 2 - 3, y, s + 6, s + 4))
    for d in (-1, 1):
        pygame.draw.polygon(sc, (74, 52, 36), [(x + d * s, y - s - 12), (x + d * s * 0.2, y - s + 4), (x + d * s * 0.9, y - 4)])
        ex = x + d * int(s * 0.42)
        pygame.draw.circle(sc, (150, 120, 60) if seen else (255, 205, 40), (ex, y - 6), int(s * 0.4))
        pygame.draw.circle(sc, (10, 0, 0), (ex, y - 6), int(s * 0.18))
    pygame.draw.polygon(sc, (240, 150, 40), [(x - 6, y + 1), (x + 6, y + 1), (x, y + 13)])

_ow_fx_prev = World.draw_skill_fx

def _ow_draw_fx(self):
    r = _ow_fx_prev(self)
    sc, now = self.screen, self.time
    for p in self.players:
        if p.archetype != 'owl' or not p.alive:
            continue
        for s in getattr(p, 'ow_swarm', None) or []:
            _ow_owl(sc, s['pos'].x, s['pos'].y, 24, s['see'], now)
        ds = getattr(p, 'ow_dash', None)
        if ds:
            u = min(1.0, max(0.0, (now - ds['t0']) / 0.6))
            for a in ds['from']:
                q = a.lerp(ds['to'], u * u)
                pygame.draw.line(sc, (255, 170, 40), (int(a.x), int(a.y)), (int(q.x), int(q.y)), 6)
                _ow_owl(sc, q.x, q.y, 26, False, now)
    for f in self.__dict__.get('rw_fx', []):
        u = (now - f['t0']) / f['d']
        x, y = int(f['p'].x), int(f['p'].y)
        if not 0 <= u < 1:
            continue
        if f['k'] == 'ow_eyes':
            h = int(70 * min(1.0, u * 4) * (1 - max(0.0, u - 0.7) / 0.3))
            for d in (-1, 1):
                cx, cy = x + d * 130, y - 90
                if h > 6:
                    pygame.draw.ellipse(sc, (255, 196, 30), (cx - 95, cy - h, 190, h * 2))
                    pygame.draw.ellipse(sc, (20, 6, 0), (cx - 22, cy - h + 3, 44, h * 2 - 6))
                    pygame.draw.ellipse(sc, (110, 50, 0), (cx - 95, cy - h, 190, h * 2), 7)
        elif f['k'] == 'ow_wings':
            span = 320 * min(1.0, u * 3)
            for d in (-1, 1):
                for i in range(7):
                    a = -0.9 + i * 0.27
                    end = (x + d * math.cos(a) * span, y + math.sin(a) * span * 0.8)
                    pygame.draw.line(sc, (150 - i * 8, 110 - i * 6, 70), (x, y), end, max(2, int((26 - i * 2) * (1 - u))))
    return r

World.draw_skill_fx = _ow_draw_fx

_ow_pdraw_prev = Player.draw

def _ow_pdraw(self, *a, **k):
    if self.archetype == 'owl' and self.alive and (getattr(self, 'ow_swarm', None) or getattr(self, 'ow_dash', None)):
        return None
    r = _ow_pdraw_prev(self, *a, **k)
    if self.archetype == 'owl' and self.alive and a and isinstance(a[0], pygame.Surface):
        _ow_owl(a[0], self.pos.x, self.pos.y, int(self.radius), False, self.world.time)
    return r

Player.draw = _ow_pdraw
