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
        if not sk.can_use(t) or _rw_blocked(self, t) or getattr(self, 'ow_grab', None):
            return False
        w = self.world
        tg = _rw_near(self, 520 if mode == 'q' else 650)
        if tg is None:
            return False
        if mode == 'q':
            d = _rw_dir(self, tg)
            self.ow_spin = {'t0': t, 'a': math.atan2(d.y, d.x) - 0.5, 'hit': []}
            _rwf(w, 'banner', self.pos, 1.3, txt='고개 270도', c=(255, 200, 40))
        else:
            self.ow_grab = {'t0': t, 'tg': tg, 'home': vec2(self.pos), 'at': vec2(tg.pos), 'got': False}
            _rwf(w, 'banner', tg.pos, 1.2, txt='낚아채기!!', c=(255, 90, 40))
        sk.ready_at = t + sk.cooldown
        if hasattr(w, 'trigger_shake'):
            w.trigger_shake(10, 0.25)
        return True
    return f

Player.cast_skill_q = _ow_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _ow_cast('e', Player.cast_skill_e)

_ow_take_prev = Player.take_damage

def _ow_take(self, dmg, attacker):
    if self.archetype == 'owl' and getattr(self, 'ow_grab', None):
        dmg *= 0.5
    if attacker is not None and attacker is not self and attacker.archetype == 'owl' and not _ow_facing(self, attacker.pos):
        dmg *= 1.25
    return _ow_take_prev(self, dmg, attacker)

Player.take_damage = _ow_take

_OW_SWEEP, _OW_DUR, _OW_R = 4.712, 1.4, 470.0

_ow_up_prev = World.update

def _ow_update(self, *a, **k):
    r = _ow_up_prev(self, *a, **k)
    if getattr(self, 'state', '') != 'playing':
        return r
    t = self.time
    for p in self.players:
        if p.archetype != 'owl':
            continue
        if not p.alive:
            p.ow_spin = p.ow_grab = None
            continue
        sp = getattr(p, 'ow_spin', None)
        if sp:
            u = (t - sp['t0']) / _OW_DUR
            swept = min(1.0, u) * _OW_SWEEP
            for e in _rw_foes(p):
                v = e.pos - p.pos
                if e in sp['hit'] or v.length() > _OW_R + e.radius:
                    continue
                rel = (math.atan2(v.y, v.x) - sp['a']) % 6.2832
                if rel <= swept + 0.12:
                    sp['hit'].append(e)
                    seen = _ow_facing(e, p.pos)
                    e.take_damage(220, p)
                    if seen:
                        e.frozen_until = max(getattr(e, 'frozen_until', 0.0), t + 0.55)
                    else:
                        e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 1.5), 0.5
                    _rwf(self, 'ring', e.pos, 0.4, r=90, c=(255, 210, 60))
            if u >= 1:
                p.ow_spin = None
        g = getattr(p, 'ow_grab', None)
        if g:
            p._bs_skipmove = True
            tg = g['tg']
            el = t - g['t0']
            if not g['got']:
                u = min(1.0, el / 0.3)
                if tg.alive:
                    g['at'] = vec2(tg.pos)
                p.pos = g['home'].lerp(g['at'], u)
                if u >= 1:
                    g['got'] = True
                    if not tg.alive:
                        p.ow_grab = None
                        p.pos = g['home']
                    else:
                        tg.take_damage(150, p)
                        _rwf(self, 'ow_wings', p.pos, 0.6)
            else:
                u = min(1.0, (el - 0.3) / 0.55)
                p.pos = g['at'].lerp(g['home'], u)
                if tg.alive:
                    tg.pos = vec2(p.pos) + vec2(0, 30)
                    tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), t + 0.1)
                if u >= 1:
                    p.ow_grab = None
                    p.pos = vec2(g['home'])
                    if tg.alive:
                        tg.pos = vec2(g['home'])
                        tg.frozen_until = max(tg.frozen_until, t + 0.6)
                        tg.take_damage(200, p)
                        _rwf(self, 'ring', p.pos, 0.6, r=200, c=(255, 120, 40))
                        if hasattr(self, 'trigger_shake'):
                            self.trigger_shake(15, 0.3)
        ai = (not p.is_human) or getattr(p, 'net_ai', False)
        if ai and t >= getattr(p, 'ow_think', 0.0) and t >= getattr(p, 'frozen_until', 0.0):
            p.ow_think = t + 0.25
            e = _rw_near(p, 640)
            if e is not None:
                if (e.pos - p.pos).length() < 430:
                    p.cast_skill_q(t, e.pos - p.pos)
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
        x, y = p.pos.x, p.pos.y
        sp = getattr(p, 'ow_spin', None)
        if sp:
            ang = sp['a'] + min(1.0, (now - sp['t0']) / _OW_DUR) * _OW_SWEEP
            lay = pygame.Surface(sc.get_size(), pygame.SRCALPHA)
            trail = [(x, y)] + [(x + math.cos(ang - i * 0.1) * _OW_R, y + math.sin(ang - i * 0.1) * _OW_R) for i in range(9)]
            pygame.draw.polygon(lay, (255, 200, 40, 70), trail)
            sc.blit(lay, (0, 0))
            end = (x + math.cos(ang) * _OW_R, y + math.sin(ang) * _OW_R)
            pygame.draw.line(sc, (255, 190, 30), (x, y), end, 26)
            pygame.draw.line(sc, (255, 250, 200), (x, y), end, 9)
            _ow_owl(sc, x, y, 52, False, now)
        g = getattr(p, 'ow_grab', None)
        if g:
            if g['got']:
                pygame.draw.line(sc, (255, 150, 40), (g['home'].x, g['home'].y), (x, y), 5)
            _ow_owl(sc, x, y - 26, 58, False, now)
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
    if self.archetype == 'owl' and self.alive and getattr(self, 'ow_grab', None):
        return None
    r = _ow_pdraw_prev(self, *a, **k)
    if self.archetype == 'owl' and self.alive and a and isinstance(a[0], pygame.Surface) and 'owl' not in globals().get('_HERO_FX', ()):
        _ow_owl(a[0], self.pos.x, self.pos.y, int(self.radius), False, self.world.time)
    return r

Player.draw = _ow_pdraw
