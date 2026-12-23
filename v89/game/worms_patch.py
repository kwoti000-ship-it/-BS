# -*- coding: utf-8 -*-
# cheat_patch 앞(hunter 뒤)에서 exec: 신캐 너를 조지러 가는 지렁이들
rep('    "hunter",\n]\nBRAWLER_SKILL_NAMES', '    "hunter",\n    "worms",\n]\nBRAWLER_SKILL_NAMES')
rep('    "hunter": {"Q": "눈 깔아",', '    "worms": {"Q": "뿔뿔이", "E": "밑에서 간다", "DASH": "꿈틀 돌진"},\n    "hunter": {"Q": "눈 깔아",')
rep('    "hunter": "헌터 아이즈",\n', '    "hunter": "헌터 아이즈",\n    "worms": "너를 조지러 가는 지렁이들",\n')
rep('    "hunter": "marksman",\n', '    "hunter": "marksman",\n    "worms": "assassin",\n', 2)
rep('    "hunter": (2200, 170, 0.8, 520, 240),', '    "hunter": (2200, 170, 0.8, 520, 240),\n    "worms": (2600, 110, 0.65, 420, 245),')
rep('        elif self.archetype == "hunter":\n',
    '        elif self.archetype == "worms":\n            self.max_hp = 2600\n            self.speed = 245\n            self.damage = 110\n            self.fire_rate = 0.65\n            self.range = 420\n            self.bullet_speed = 520\n'
    '        elif self.archetype == "hunter":\n')
rep('        if self.archetype == "hunter":\n            self.skill_q = Skill(10.0)',
    '        if self.archetype == "worms":\n            self.skill_q = Skill(10.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(11.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "hunter":\n            self.skill_q = Skill(10.0)')

rep("        if a == 'hunter':\n            if not self.can_use(t):\n", r'''        if a == 'worms':
            if not self.can_use(t) or getattr(user, 'wm_mode', None):
                return
            tg = None
            bd = 620.0 if mode == 'e' else 480.0
            for e in w.players:
                if e.alive and e.team != user.team and e.archetype != 'heist_safe':
                    dd = (e.pos - user.pos).length()
                    if dd < bd:
                        bd, tg = dd, e
            if tg is None:
                return
            self.ready_at = t + self.cooldown
            user.wm_tg = tg
            user.wm_t0 = w.time
            if mode == 'q':
                user.wm_mode = 'scatter'
                user.wm_until = w.time + 2.6
                user.wm_swarm = []
                for i in range(9):
                    a0 = i * 6.283 / 9
                    user.wm_swarm.append({'pos': user.pos + vec2(math.cos(a0), math.sin(a0)) * 20, 'a': a0, 'next': 0.0, 'trail': []})
                _nfx(w, 'wm_burst', user.pos.copy(), 0.6)
                _nfx(w, 'wm_banner', user.pos.copy(), 1.2, txt='흩어져!!')
            else:
                user.wm_mode = 'burrow'
                user.wm_until = w.time + 2.2
                user.wm_trail = []
                _nfx(w, 'wm_burst', user.pos.copy(), 0.6)
                _nfx(w, 'wm_banner', tg.pos.copy(), 1.5, txt='밑에 있다...', follow=tg)
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(9, 0.25)
            return
        if a == 'hunter':
            if not self.can_use(t):
''')

rep("        elif self.archetype == 'hunter':\n            self._he_tick(dt)\n",
    "        elif self.archetype == 'worms':\n            self._wm_tick(dt)\n"
    "        elif self.archetype == 'hunter':\n            self._he_tick(dt)\n")

rep("    def _he_tick(self, dt):\n", r'''    def _wm_tick(self, dt):
        w = self.world
        now = w.time
        foes = [e for e in w.players if e.alive and e.team != self.team and e.archetype != 'heist_safe']
        near = min(foes, key=lambda e: (e.pos - self.pos).length_squared()) if foes else None
        md = getattr(self, 'wm_mode', None)
        tg = getattr(self, 'wm_tg', None)
        if md:
            self._bs_skipmove = True
            self.next_fire = max(getattr(self, 'next_fire', 0.0), now + 0.1)
            if tg is None or not tg.alive:
                tg = self.wm_tg = near
        if md == 'scatter':
            sw = self.wm_swarm
            gather = now >= self.wm_until - 0.7
            cen = vec2()
            for i, s in enumerate(sw):
                if tg is not None:
                    a = s['a'] + (now - self.wm_t0) * 2.4
                    R = 0 if gather else 210 + 80 * math.sin(now * 5 + i * 1.9)
                    goal = tg.pos + vec2(math.cos(a), math.sin(a)) * R
                    d = goal - s['pos']
                    L = d.length()
                    if L > 1:
                        d /= L
                        wob = 0.0 if gather else math.sin(now * 13 + i * 2.3) * 0.9
                        step = min(L, (720 if gather else 560) * dt)
                        s['pos'] += vec2(d.x - d.y * wob, d.y + d.x * wob) * step
                    if (s['pos'] - tg.pos).length() < tg.radius + 16 and now >= s['next']:
                        s['next'] = now + 0.8
                        tg.take_damage(65, self)
                        _nfx(w, 'spark', s['pos'].copy(), 0.2)
                s['trail'].append((s['pos'].x, s['pos'].y))
                del s['trail'][:-9]
                cen += s['pos']
            self.pos = cen / len(sw)
            if now >= self.wm_until or tg is None:
                self.wm_mode = None
                self.wm_swarm = []
                if tg is not None:
                    self.pos = tg.pos + vec2(0, -2)
                    for e in foes:
                        if (e.pos - tg.pos).length() < 150 + e.radius:
                            e.take_damage(320, self)
                            e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.2)
                            e.slow_amount = 0.5
                _nfx(w, 'wm_knot', self.pos.copy(), 0.8)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(13, 0.3)
        elif md == 'burrow':
            if tg is not None:
                d = tg.pos - self.pos
                L = d.length()
                if L > 1:
                    sp = 300 + 220 * min(1.0, (now - self.wm_t0) / 1.5)
                    d /= L
                    self.pos += d * min(L, sp * dt)
                self.wm_trail.append((self.pos.x, self.pos.y))
                del self.wm_trail[:-40]
            if tg is None or now >= self.wm_until or ((tg.pos - self.pos).length() < 24 and now - self.wm_t0 > 0.6):
                self.wm_mode = None
                if tg is not None:
                    hit = (tg.pos - self.pos).length() < 170
                    self.pos = tg.pos + vec2(0, -2) if hit else tg.pos + (self.pos - tg.pos) * 0.2
                    if hit:
                        tg.take_damage(480, self)
                        tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), now + 0.8)
                _nfx(w, 'wm_maw', self.pos.copy(), 0.9)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(16, 0.35)
        if (not self.is_human or getattr(self, 'net_ai', False)) and not md and near is not None and now >= getattr(self, 'wm_think', 0.0) and now >= getattr(self, 'frozen_until', 0.0):
            self.wm_think = now + 0.2
            v = near.pos - self.pos
            if v.length() < 420:
                self.cast_skill_q(now, v)
            if 180 < v.length() < 600 or self.hp < self.max_hp * 0.4:
                self.cast_skill_e(now, v)
        # 평타 지렁이: 살짝 유도 + 꿈틀
        for b in w.bullets:
            if b.alive and b.owner is self and getattr(b, 'wm_k', 0):
                sp = b.vel.length()
                if sp <= 0:
                    continue
                d = b.vel / sp
                if near is not None:
                    want = near.pos - b.pos
                    if 0 < want.length() < 260:
                        d = (d + want.normalize() * (4.0 * dt)).normalize()
                        b.vel = d * sp
                b.pos += vec2(-d.y, d.x) * (math.cos(now * 16 + b.wm_k * 2.1) * 120 * dt)

    def _he_tick(self, dt):
''')

rep("        if _ok and self.next_fire != _nf and self.archetype == 'hunter':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'worms':\n"
    "            _w = self.world\n"
    "            _new = _w.bullets[_nb0:]\n"
    "            if _new:\n"
    "                _b0 = _new[0]\n"
    "                _b0.damage, _b0.radius, _b0.wm_k = self.damage, 10, 1\n"
    "                for _i, _ang in ((2, 0.28), (3, -0.28)):\n"
    "                    _v = _b0.vel.rotate_rad(_ang)\n"
    "                    _bx = Bullet(self, _b0.pos.copy(), _v, self.damage, radius=10, max_dist=420)\n"
    "                    _bx.wm_k = _i\n"
    "                    _w.bullets.append(_bx)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'hunter':\n")

rep("Bullet.draw = _he_bdraw\n", r'''Bullet.draw = _he_bdraw

_wm_prev_take = Player.take_damage
def _wm_take(self, dmg, attacker):
    md = getattr(self, 'wm_mode', None)
    if md == 'burrow':
        return 0.0
    if md == 'scatter':
        dmg *= 0.35
    return _wm_prev_take(self, dmg, attacker)
Player.take_damage = _wm_take

def _wm_worm(sc, pts, width, now, seed=0, head=True):
    n = len(pts)
    if n < 2:
        return
    for i, (x, y) in enumerate(pts):
        r = max(3, int(width * (0.35 + 0.65 * (i + 1) / n) * (1 + 0.14 * math.sin(now * 20 - i * 1.4 + seed))))
        pygame.draw.circle(sc, (90, 28, 40), (int(x), int(y)), r + 2)
        pygame.draw.circle(sc, (214, 108, 118) if i % 2 else (190, 82, 98), (int(x), int(y)), r)
    if head:
        x, y = int(pts[-1][0]), int(pts[-1][1])
        r = int(width)
        pygame.draw.circle(sc, (40, 0, 8), (x, y), max(3, int(r * 0.62)))
        for j in range(7):
            a = j * 0.898 + now * 4
            pygame.draw.line(sc, (245, 235, 200), (x + int(math.cos(a) * r * 0.62), y + int(math.sin(a) * r * 0.62)), (x + int(math.cos(a) * r * 0.25), y + int(math.sin(a) * r * 0.25)), 3)

def _wm_strand(x, y, a, L, now, seed, n=9):
    ux, uy = math.cos(a), math.sin(a)
    out = []
    for i in range(n):
        d = L * i / (n - 1)
        k = math.sin(now * 10 - i * 0.9 + seed) * 9 * (i / (n - 1))
        out.append((x + ux * d - uy * k, y + uy * d + ux * k))
    return out

_wm_bdraw_prev = Bullet.draw
def _wm_bdraw(self, surf):
    if getattr(self, 'wm_k', 0):
        try:
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            now = pygame.time.get_ticks() / 1000.0
            s = self.wm_k * 2.1
            pts = [(self.pos.x - v.x * j * 9 - v.y * math.sin(now * 16 - j + s) * 7, self.pos.y - v.y * j * 9 + v.x * math.sin(now * 16 - j + s) * 7) for j in range(7, -1, -1)]
            _wm_worm(surf, pts, 10, now, s)
            return
        except Exception:
            pass
    _wm_bdraw_prev(self, surf)
Bullet.draw = _wm_bdraw
''')

rep("    for o in w.players:\n        if not o.alive or o.archetype != 'hunter':\n", r'''    for o in w.players:
        md = getattr(o, 'wm_mode', None)
        if not o.alive or o.archetype != 'worms' or not md:
            continue
        tg = getattr(o, 'wm_tg', None)
        if tg is not None and tg.alive:
            tx, ty = int(tg.pos.x), int(tg.pos.y)
            beat = (now * 2.4) % 1.0
            vg = pygame.Surface((520, 520), pygame.SRCALPHA)
            for j in range(5):
                pygame.draw.circle(vg, (150, 0, 10, int(70 * (1 - beat)) + j * 8), (260, 260), 250 - j * 26, 22)
            sc.blit(vg, (tx - 260, ty - 260))
        if md == 'scatter':
            for i, s in enumerate(getattr(o, 'wm_swarm', [])):
                _wm_worm(sc, s['trail'], 17, now, i)
        else:
            tr = getattr(o, 'wm_trail', [])
            for i, (px, py) in enumerate(tr[::3]):
                pygame.draw.ellipse(sc, (58, 36, 26), (int(px) - 26, int(py) - 14, 52, 28))
                pygame.draw.line(sc, (20, 10, 6), (int(px) - 20, int(py) - 6), (int(px) + 18, int(py) + 8), 4)
            x, y = int(o.pos.x), int(o.pos.y)
            pygame.draw.ellipse(sc, (92, 58, 40), (x - 66, y - 34, 132, 68))
            pygame.draw.ellipse(sc, (35, 18, 10), (x - 66, y - 34, 132, 68), 6)
            for j in range(6):
                a = -2.9 + j * 0.52
                _wm_worm(sc, _wm_strand(x + (j - 2.5) * 16, y, a, 46 + 26 * abs(math.sin(now * 7 + j)), now, j, 7), 8, now, j, False)
    for o in w.players:
        if not o.alive or o.archetype != 'hunter':
''')

rep("        if k.startswith('he_'):\n", r'''        if k.startswith('wm_'):
            u = (now - f['t0']) / f['d']
            if 0 <= u < 1:
                fo = f.get('follow')
                p = fo.pos if fo is not None and fo.alive else f['p']
                x, y = int(p.x), int(p.y)
                if k == 'wm_burst':
                    for j in range(14):
                        a = j * 0.449
                        _wm_worm(sc, _wm_strand(x + math.cos(a) * 190 * u, y + math.sin(a) * 190 * u, a, 70 * (1 - u) + 20, now, j), 12 * (1 - u) + 4, now, j)
                elif k == 'wm_knot':
                    r = 150 * min(1.0, u * 4)
                    for j in range(16):
                        a = j * 0.393 + u * 5
                        pts = [(x + math.cos(a + i * 0.28) * r * (1 - i / 11.0), y + math.sin(a + i * 0.28) * r * (1 - i / 11.0)) for i in range(10)]
                        _wm_worm(sc, pts, 15 * (1 - u) + 4, now, j, False)
                    pygame.draw.circle(sc, (255, 70, 70), (x, y), int(r + 16), max(2, int(14 * (1 - u))))
                elif k == 'wm_maw':
                    R = int(190 * min(1.0, u * 5) * (1.0 if u < 0.7 else (1 - u) / 0.3))
                    if R > 14:
                        pygame.draw.circle(sc, (150, 52, 66), (x, y), R)
                        pygame.draw.circle(sc, (214, 108, 118), (x, y), R, 14)
                        pygame.draw.circle(sc, (25, 0, 6), (x, y), int(R * 0.66))
                        for ring, cnt, ln in ((0.66, 20, 0.22), (0.42, 14, 0.16)):
                            for j in range(cnt):
                                a = j * 6.283 / cnt + ring * 3 + u
                                base = R * ring
                                pygame.draw.polygon(sc, (250, 240, 205), [(x + math.cos(a - 0.09) * base, y + math.sin(a - 0.09) * base), (x + math.cos(a + 0.09) * base, y + math.sin(a + 0.09) * base), (x + math.cos(a) * (base - R * ln), y + math.sin(a) * (base - R * ln))])
                        for j in range(8):
                            a = j * 0.785 + 0.3
                            _wm_worm(sc, _wm_strand(x + math.cos(a) * R, y + math.sin(a) * R, a, R * 0.6, now, j), 13, now, j)
                elif k == 'wm_banner':
                    fnt = _ui_font_big(int(70 + 30 * max(0.0, 1 - u * 6)))
                    jx = int(math.sin(now * 47) * 5)
                    t1 = fnt.render(f['txt'], True, (225, 30, 40))
                    ol = fnt.render(f['txt'], True, (10, 0, 0))
                    px, py = x - t1.get_width() // 2 + jx, max(20, y - 280)
                    for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (5, 5)):
                        sc.blit(ol, (px + dx, py + dy))
                    sc.blit(t1, (px, py))
            continue
        if k.startswith('he_'):
''')

rep('        if self.alive and self.archetype == "hunter":\n', r'''        if self.alive and self.archetype == "worms":
            if getattr(self, 'wm_mode', None):
                return
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            tm = self.world.time
            for j in range(11):
                a = j * 0.571 + math.sin(tm * 1.7 + j) * 0.5
                _wm_worm(surf, _wm_strand(x, y, a, r + 30 + 8 * math.sin(tm * 6 + j * 2), tm, j), 9, tm, j)
            pygame.draw.circle(surf, (120, 40, 54), (x, y), r)
            for j in range(3):
                ex, ey = x + (j - 1) * 13, y - 6 + abs(j - 1) * 5
                pygame.draw.circle(surf, (255, 240, 120), (ex, ey), 6)
                pygame.draw.circle(surf, (20, 0, 0), (ex, ey), 2)
        if self.alive and self.archetype == "hunter":
''')

# 흩어지거나 땅속일 땐 원래 몸을 안 그림
rep('if __name__ == "__main__":', '''_wm_prev_pdraw = Player.draw
def _wm_pdraw(self, *a, **k):
    if self.alive and getattr(self, 'wm_mode', None):
        return
    return _wm_prev_pdraw(self, *a, **k)
Player.draw = _wm_pdraw

if __name__ == "__main__":''')
