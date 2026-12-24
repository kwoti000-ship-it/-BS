# ===== V91 리메이크 =====
_RW = ("sacrifice", "yoin", "gundevil", "death_creator", "higuruma", "hitman", "hunter")

def _rwf(w, k, pos, dur, **kw):
    d = {'k': k, 'p': vec2(pos), 't0': w.time, 'd': dur}
    d.update(kw)
    w.__dict__.setdefault('rw_fx', []).append(d)

def _rw_foes(p):
    return [e for e in p.world.players if e.alive and e.team != p.team and e.archetype != 'heist_safe']

def _rw_near(p, reach=9999.0):
    best, bd = None, reach
    for e in _rw_foes(p):
        d = (e.pos - p.pos).length()
        if d < bd:
            best, bd = e, d
    return best

def _rw_dir(p, tg, fallback=None):
    v = (tg.pos - p.pos) if tg is not None else (fallback or vec2(1, 0))
    return v.normalize() if v.length_squared() > 0 else vec2(1, 0)

def _rw_blocked(p, t):
    return t < getattr(p, 'frozen_until', 0.0) or t < getattr(p, 'skill_silence_until', 0.0)

def _rw_cast(mode, prev):
    def f(self, t, aim_dir):
        a = self.archetype
        if a == 'higuruma':
            sk = self.skill_q if mode == 'q' else self.skill_e
            if not sk.can_use(t) or _rw_blocked(self, t):
                return False
            w = self.world
            if mode == 'q':
                tg = _rw_near(self, 460)
                if tg is None:
                    return False
                sin = getattr(tg, 'rw_sin', 0)
                until = t + 3.0 + 1.5 * sin
                for s in (getattr(tg, 'skill_q', None), getattr(tg, 'skill_e', None)):
                    if s is not None:
                        s.ready_at = max(s.ready_at, until)
                tg.slow_until, tg.slow_amount = max(getattr(tg, 'slow_until', 0.0), until), 0.6
                if sin >= 3:
                    tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), t + 0.9)
                tg.take_damage(150 + 90 * sin, self)
                _rwf(w, 'gavel', tg.pos, 1.0, txt='몰수')
            else:
                self.rw_sword_until = t + 8.0
                self.speed_boost_until = max(getattr(self, 'speed_boost_until', 0.0), t + 8.0)
                _rwf(w, 'banner', self.pos, 1.4, txt='처형인의 검', c=(255, 215, 80))
            sk.ready_at = t + sk.cooldown
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(10, 0.25)
            return True
        ok = prev(self, t, aim_dir)
        if not ok:
            return ok
        w = self.world
        if a == 'sacrifice' and mode == 'e':
            tg = _rw_near(self, 700)
            d = _rw_dir(self, tg, aim_dir)
            dmg = min(2500.0, self.max_hp * (0.5 + 0.6 * max(0.0, 1.0 - self.hp / self.max_hp)))
            w.damage_texts.append([vec2(self.pos), "혈사포 %d" % dmg, (255, 60, 90), 1.2])
            for e in _rw_foes(self):
                rel = e.pos - self.pos
                along = rel.dot(d)
                if 0 < along < 620 and abs(rel.x * d.y - rel.y * d.x) < 55 + e.radius:
                    e.take_damage(dmg, self)
                    e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 1.5), 0.5
                    self.hp = min(self.max_hp, self.hp + dmg * 0.25)
            _rwf(w, 'beam', self.pos, 0.6, to=self.pos + d * 620, c=(210, 20, 50), wd=110)
        elif a == 'yoin' and mode == 'e':
            tg = _rw_near(self, 480)
            if tg is not None:
                back = _rw_dir(self, tg)
                old = vec2(self.pos)
                self.pos = tg.pos + back * (tg.radius + self.radius + 4)
                tg.take_damage(220, self)
                _rwf(w, 'beam', old, 0.4, to=self.pos, c=(120, 60, 220), wd=34)
                _rwf(w, 'ring', self.pos, 0.6, r=110, c=(150, 90, 255))
        elif a == 'gundevil' and mode == 'e':
            d = _rw_dir(self, _rw_near(self), aim_dir)
            side = vec2(-d.y, d.x)
            for i in range(-8, 9):
                b = Bullet(self, self.pos + side * (i * 38), d * 820, 90, radius=8, max_dist=1300, pierce=True)
                w.bullets.append(b)
            _rwf(w, 'banner', self.pos, 1.2, txt='일제 사격!!', c=(255, 90, 40))
        elif a == 'death_creator' and mode == 'e':
            n = getattr(self, 'rw_skulls', 0)
            if n >= 3:
                self.rw_skulls = 0
                self.rw_giant = {'pos': vec2(self.pos), 'until': t + 6.0, 'next': t + 0.6, 'dmg': 100 + 30 * n}
                _rwf(w, 'banner', self.pos, 1.4, txt='거대 해골 강림', c=(190, 255, 190))
        elif a == 'hitman' and mode == 'e':
            self.hm_stealth_until = max(getattr(self, 'hm_stealth_until', 0.0), t + 8.0)
            self.rw_trap_next = t
        return ok
    return f

Player.cast_skill_q = _rw_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _rw_cast('e', Player.cast_skill_e)

_rw_fire_prev = Player.fire

def _rw_fire(self, t, aim_dir):
    a = self.archetype
    if a == 'higuruma' and t < getattr(self, 'rw_sword_until', 0.0):
        if t < getattr(self, 'next_fire', 0.0) or t < getattr(self, 'frozen_until', 0.0):
            return None
        tg = _rw_near(self, 175)
        if tg is None:
            return None
        self.next_fire = t + 0.55
        d = _rw_dir(self, tg)
        _rwf(self.world, 'slash', self.pos, 0.3, ang=math.atan2(d.y, d.x))
        for e in _rw_foes(self):
            rel = e.pos - self.pos
            if rel.length() < 150 + e.radius and _rw_dir(self, e).dot(d) > 0.3:
                if getattr(e, 'rw_sin', 0) >= 3 and not getattr(e, 'is_boss', False):
                    _rwf(self.world, 'banner', e.pos, 1.5, txt='사 형', c=(255, 40, 40))
                    _rwf(self.world, 'beam', e.pos - vec2(0, 420), 0.5, to=e.pos, c=(255, 210, 60), wd=90)
                    e.rw_sin = 0
                    e.take_damage(999999, self)
                else:
                    e.take_damage(260, self)
        return None
    nf = getattr(self, 'next_fire', 0.0)
    n0 = len(self.world.bullets)
    r = _rw_fire_prev(self, t, aim_dir)
    if getattr(self, 'next_fire', 0.0) == nf:
        return r
    new = [b for b in self.world.bullets[n0:] if b.owner is self]
    if not new:
        return r
    if a == 'sacrifice':
        miss = max(0.0, 1.0 - self.hp / max(1.0, self.max_hp))
        for b in new:
            b.radius = int(b.radius * (1.3 + 1.2 * miss))
            b.damage *= 1.0 + 0.6 * miss
            b.pierce = True
            b.rw_blood = 1
    elif a == 'gundevil':
        n = getattr(self, 'rw_muzzle', 0)
        b0 = new[0]
        for i in range(1, n + 1):
            ang = 0.09 * ((i + 1) // 2) * (1 if i % 2 else -1)
            w_b = Bullet(self, vec2(b0.pos), b0.vel.rotate_rad(ang), b0.damage * 0.55, radius=6, max_dist=self.range)
            w_b.rw_sub = 1
            self.world.bullets.append(w_b)
    elif a == 'hunter' and getattr(self, 'he_lock', 0.0) >= 1.0:
        for b in new:
            b.rw_home = getattr(self, 'he_prey', None)
    return r

Player.fire = _rw_fire

_rw_take_prev = Player.take_damage

def _rw_take(self, dmg, attacker):
    w = self.world
    t = w.time
    a = self.archetype
    foe = attacker is not None and getattr(attacker, 'team', self.team) != self.team
    if t < getattr(self, 'rw_immortal_until', 0.0):
        return 0.0
    if a == 'death_creator' and foe and getattr(self, 'rw_skulls', 0) > 0 and dmg > 0:
        self.rw_skulls -= 1
        _rwf(w, 'ring', self.pos, 0.3, r=60, c=(220, 255, 220))
        dmg = max(0.0, dmg - 150)
        if dmg <= 0:
            return 0.0
    if a == 'sacrifice' and self.alive and dmg >= self.hp and t >= getattr(self, 'rw_pact_ready', 0.0):
        self.rw_pact_ready = t + 20.0
        self.rw_immortal_until = t + 2.0
        self.hp = 1.0
        _rwf(w, 'banner', self.pos, 1.4, txt='피의 계약', c=(255, 30, 60))
        return 0.0
    before, alive = self.hp, self.alive
    r = _rw_take_prev(self, dmg, attacker)
    if not foe:
        return r
    lost = before - self.hp
    if attacker.archetype == 'sacrifice' and lost > 0 and attacker.alive:
        attacker.hp = min(attacker.max_hp, attacker.hp + lost * 0.25)
    if attacker.archetype == 'gundevil' and lost > 0 and t >= getattr(attacker, 'rw_hit_t', 0.0):
        attacker.rw_hit_t = t + 0.25
        attacker.rw_muzzle = min(7, getattr(attacker, 'rw_muzzle', 0) + 1)
        attacker.rw_muzzle_until = t + 3.0
    if a == 'higuruma' and lost > 0 and t >= getattr(attacker, 'rw_sin_t', 0.0):
        attacker.rw_sin_t = t + 1.0
        attacker.rw_sin = min(3, getattr(attacker, 'rw_sin', 0) + 1)
    if attacker.archetype == 'yoin' and alive and not self.alive:
        for s in (attacker.skill_q, attacker.skill_e):
            s.ready_at = t
        attacker.bs_stealth_until = max(getattr(attacker, 'bs_stealth_until', 0.0), t + 1.5)
        _rwf(w, 'banner', attacker.pos, 1.0, txt='초기화', c=(170, 120, 255))
    return r

Player.take_damage = _rw_take

def _rw_tick(w, dt):
    t = w.time
    court = any(p.archetype == 'higuruma' and p.alive for p in w.players)
    for p in w.players:
        a = p.archetype
        if court:
            # 적이 스킬을 쓰면 죄목 +1
            now = tuple(getattr(getattr(p, n, None), 'ready_at', 0.0) for n in ('skill_q', 'skill_e'))
            old = getattr(p, 'rw_cd', now)
            if any(n > o + 1.0 and n > t + 1.0 for n, o in zip(now, old)) and a != 'higuruma':
                if t >= getattr(p, 'rw_cd_lock', 0.0):
                    p.rw_sin = min(3, getattr(p, 'rw_sin', 0) + 1)
                    p.rw_cd_lock = t + 1.0
            p.rw_cd = now
        if not p.alive:
            p.rw_sin = 0
            p.rw_skulls = 0
            p.rw_giant = None
            continue
        ai = (not p.is_human) or getattr(p, 'net_ai', False)
        if a == 'higuruma':
            if t < getattr(p, 'rw_sword_until', 0.0):
                if not getattr(p, 'rw_base_range', 0):
                    p.rw_base_range = p.range
                p.range = 150
                _rw_fire(p, t, vec2(1, 0))
            elif getattr(p, 'rw_base_range', 0):
                p.range, p.rw_base_range = p.rw_base_range, 0
            if ai:
                if _rw_near(p, 440):
                    p.cast_skill_q(t, vec2(1, 0))
                if _rw_near(p, 320):
                    p.cast_skill_e(t, vec2(1, 0))
        elif a == 'gundevil':
            if t >= getattr(p, 'rw_muzzle_until', 0.0):
                p.rw_muzzle = 0
        elif a == 'death_creator':
            if t >= getattr(p, 'rw_skull_next', 0.0):
                p.rw_skull_next = t + 1.5
                p.rw_skulls = min(8, getattr(p, 'rw_skulls', 0) + 1)
            g = getattr(p, 'rw_giant', None)
            if g:
                tg = min(_rw_foes(p), key=lambda e: (e.pos - g['pos']).length_squared(), default=None)
                if t >= g['until']:
                    p.rw_giant = None
                elif tg is not None:
                    d = tg.pos - g['pos']
                    if d.length() > 30:
                        g['pos'] += d.normalize() * min(d.length(), 190 * dt)
                    if t >= g['next'] and (tg.pos - g['pos']).length() < 110:
                        g['next'] = t + 1.0
                        for e in _rw_foes(p):
                            if (e.pos - g['pos']).length() < 120 + e.radius:
                                e.take_damage(g['dmg'], p)
                        _rwf(w, 'ring', g['pos'], 0.5, r=130, c=(180, 255, 180))
        elif a == 'hitman':
            tg = _rw_near(p, 900)
            if tg is not None and tg is getattr(p, 'rw_mark', None):
                p.rw_aim = getattr(p, 'rw_aim', 0.0) + dt
                if p.rw_aim >= 3.0 and t >= getattr(p, 'frozen_until', 0.0):
                    p.rw_aim = 0.0
                    tg.take_damage(600, p)
                    _rwf(w, 'beam', p.pos, 0.6, to=tg.pos, c=(255, 40, 40), wd=40)
                    _rwf(w, 'banner', tg.pos, 1.0, txt='데스 마크', c=(255, 60, 60))
            else:
                p.rw_mark, p.rw_aim = tg, 0.0
            traps = p.__dict__.setdefault('rw_traps', [])
            if t < getattr(p, 'hm_stealth_until', 0.0) and t >= getattr(p, 'rw_trap_next', 0.0):
                p.rw_trap_next = t + 1.0
                traps.append([vec2(p.pos), t + 10.0])
            for tr in traps[:]:
                hit = next((e for e in _rw_foes(p) if (e.pos - tr[0]).length() < 40 + e.radius), None)
                if hit is not None:
                    hit.take_damage(150, p)
                    hit.slow_until, hit.slow_amount = t + 1.5, 0.5
                    _rwf(w, 'ring', tr[0], 0.4, r=80, c=(255, 120, 60))
                if hit is not None or t >= tr[1]:
                    traps.remove(tr)
        elif a == 'hunter':
            lk = getattr(p, 'he_lock', 0.0)
            prey = getattr(p, 'he_prey', None)
            if lk >= 1.0 and getattr(p, 'rw_lk', 0.0) < 1.0 and prey is not None and prey.alive:
                d = _rw_dir(p, prey)
                if (prey.pos - p.pos).length() > 230:
                    old = vec2(p.pos)
                    p.pos = prey.pos - d * 210
                    _rwf(w, 'beam', old, 0.4, to=p.pos, c=(255, 170, 40), wd=50)
                _rwf(w, 'dark', prey.pos, 1.0)
            p.rw_lk = lk
    for b in w.bullets:
        tg = getattr(b, 'rw_home', None)
        if tg is not None and b.alive and tg.alive and b.vel.length_squared() > 0:
            sp = b.vel.length()
            v = b.vel / sp + _rw_dir(b, tg) * (6.0 * dt)
            b.vel = v.normalize() * sp

_rw_up_prev = World.update

def _rw_update(self, *a, **k):
    r = _rw_up_prev(self, *a, **k)
    if getattr(self, 'state', '') == 'playing':
        _rw_tick(self, a[0] if a and isinstance(a[0], float) else 1.0 / 60)
    return r

World.update = _rw_update

def _rw_draw(w):
    sc, now = w.screen, w.time
    for p in w.players:
        if not p.alive:
            continue
        x, y = int(p.pos.x), int(p.pos.y)
        for i in range(getattr(p, 'rw_sin', 0)):
            pygame.draw.circle(sc, (255, 200, 40), (x - 24 + i * 24, y - int(p.radius) - 62), 10)
            pygame.draw.circle(sc, (90, 30, 0), (x - 24 + i * 24, y - int(p.radius) - 62), 10, 3)
        for i in range(getattr(p, 'rw_skulls', 0) if p.archetype == 'death_creator' else 0):
            an = now * 2 + i * 0.785
            sx, sy = x + int(math.cos(an) * 66), y + int(math.sin(an) * 66)
            pygame.draw.circle(sc, (232, 232, 214), (sx, sy), 12)
            for e in (-4, 4):
                pygame.draw.circle(sc, (20, 40, 20), (sx + e, sy - 1), 3)
        g = getattr(p, 'rw_giant', None)
        if g:
            gx, gy = int(g['pos'].x), int(g['pos'].y)
            pygame.draw.circle(sc, (225, 228, 205), (gx, gy - 20), 70)
            pygame.draw.rect(sc, (225, 228, 205), (gx - 40, gy + 24, 80, 44))
            for e in (-26, 26):
                pygame.draw.circle(sc, (20, 10, 10), (gx + e, gy - 26), 19)
                pygame.draw.circle(sc, (90, 255, 120), (gx + e, gy - 26), 7)
            for i in range(5):
                pygame.draw.line(sc, (60, 50, 40), (gx - 32 + i * 16, gy + 30), (gx - 32 + i * 16, gy + 66), 4)
        if p.archetype == 'higuruma' and now < getattr(p, 'rw_sword_until', 0.0):
            an = now * 3
            pygame.draw.line(sc, (255, 225, 110), (x, y), (x + int(math.cos(an) * 105), y + int(math.sin(an) * 105)), 12)
            pygame.draw.circle(sc, (255, 225, 110), (x, y), int(p.radius) + 14, 4)
        if p.archetype == 'gundevil':
            for i in range(getattr(p, 'rw_muzzle', 0)):
                an = i * 0.9 - 1.2
                pygame.draw.line(sc, (70, 70, 80), (x, y), (x + int(math.cos(an) * 58), y + int(math.sin(an) * 58)), 9)
        if p.archetype == 'sacrifice' and now < getattr(p, 'rw_immortal_until', 0.0):
            pygame.draw.circle(sc, (255, 30, 60), (x, y), int(p.radius) + 22, 7)
        if p.archetype == 'hitman':
            m = getattr(p, 'rw_mark', None)
            if m is not None and m.alive and getattr(p, 'rw_aim', 0.0) > 0.3:
                r = int(90 - 20 * p.rw_aim)
                mx, my = int(m.pos.x), int(m.pos.y)
                pygame.draw.circle(sc, (255, 30, 30), (mx, my), r, 4)
                pygame.draw.line(sc, (255, 30, 30), (mx - r - 12, my), (mx + r + 12, my), 2)
                pygame.draw.line(sc, (255, 30, 30), (mx, my - r - 12), (mx, my + r + 12), 2)
            for tr in getattr(p, 'rw_traps', []):
                pygame.draw.circle(sc, (170, 90, 50), (int(tr[0].x), int(tr[0].y)), 16, 4)
    keep = []
    for f in w.__dict__.get('rw_fx', []):
        u = (now - f['t0']) / f['d']
        if not 0 <= u < 1:
            continue
        keep.append(f)
        x, y, k = int(f['p'].x), int(f['p'].y), f['k']
        if k == 'ring':
            pygame.draw.circle(sc, f['c'], (x, y), max(4, int(f['r'] * u)), max(2, int(14 * (1 - u))))
        elif k == 'beam':
            to = (int(f['to'].x), int(f['to'].y))
            wd = max(3, int(f['wd'] * (1 - u)))
            pygame.draw.line(sc, f['c'], (x, y), to, wd)
            pygame.draw.line(sc, (255, 255, 255), (x, y), to, max(1, wd // 3))
        elif k == 'slash':
            a0 = f['ang'] - 1.2 + u * 0.6
            pts = [(x, y)] + [(x + math.cos(a0 + i * 0.24) * 160, y + math.sin(a0 + i * 0.24) * 160) for i in range(9)]
            pygame.draw.lines(sc, (255, 225, 110), False, pts[1:], max(3, int(22 * (1 - u))))
        elif k == 'gavel':
            hy = y - int(260 * max(0.0, 1 - u * 4)) - 70
            pygame.draw.rect(sc, (130, 78, 36), (x - 80, hy - 42, 160, 74), border_radius=14)
            pygame.draw.rect(sc, (255, 215, 90), (x - 80, hy - 42, 160, 74), 6, border_radius=14)
            pygame.draw.rect(sc, (100, 58, 26), (x - 13, hy - 130, 26, 90))
            if u > 0.25:
                pygame.draw.circle(sc, (255, 215, 90), (x, y), int(40 + 130 * u), max(2, int(12 * (1 - u))))
                txt = _ui_font_big(56).render(f['txt'], True, (255, 225, 110))
                sc.blit(txt, (x - txt.get_width() // 2, y + 30))
        elif k == 'dark':
            s = pygame.Surface(sc.get_size(), pygame.SRCALPHA)
            s.fill((0, 0, 0, int(150 * (1 - u))))
            pygame.draw.circle(s, (0, 0, 0, 0), (x, y), 160)
            sc.blit(s, (0, 0))
        elif k == 'banner':
            fn = _ui_font_big(62)
            t1, ol = fn.render(f['txt'], True, f['c']), fn.render(f['txt'], True, (10, 0, 0))
            px, py = x - t1.get_width() // 2, max(20, y - 200 - int(u * 30))
            for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                sc.blit(ol, (px + dx, py + dy))
            sc.blit(t1, (px, py))
    w.rw_fx = keep

_rw_fx_prev = World.draw_skill_fx

def _rw_draw_fx(self):
    r = _rw_fx_prev(self)
    _rw_draw(self)
    return r

World.draw_skill_fx = _rw_draw_fx
