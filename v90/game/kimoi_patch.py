# -*- coding: utf-8 -*-
# apply_patches.py 에서 perf_patch 뒤에 exec: 신캐 키모이 (침 뱉기 · 얼굴에 달라붙기 · 허물+벌레떼 · 징그러움 구토)
rep('    "dragunov",\n]\nBRAWLER_SKILL_NAMES', '    "dragunov",\n    "kimoi",\n]\nBRAWLER_SKILL_NAMES')
rep('    "dragunov": {"Q": "거치 사격", "E": "연막탄", "DASH": "포복 이동"},', '    "dragunov": {"Q": "거치 사격", "E": "연막탄", "DASH": "포복 이동"},\n    "kimoi": {"Q": "얼굴에 찰싹", "E": "허물 벗기", "DASH": "꿈틀 대시"},')
rep('    "dragunov": "드라고노프",\n', '    "dragunov": "드라고노프",\n    "kimoi": "키모이",\n')
rep('    "dragunov": "marksman",\n', '    "dragunov": "marksman",\n    "kimoi": "controller",\n', 2)
rep('    "dragunov": (1900, 190, 0.75, 640, 220),', '    "dragunov": (1900, 190, 0.75, 640, 220),\n    "kimoi": (2300, 130, 0.55, 430, 235),')
rep('        elif self.archetype == "dragunov":\n            self.max_hp = 1900\n',
    '        elif self.archetype == "kimoi":\n            self.max_hp = 2300\n            self.speed = 235\n            self.damage = 130\n            self.fire_rate = 0.55\n            self.range = 430\n            self.bullet_speed = 820\n'
    '        elif self.archetype == "dragunov":\n            self.max_hp = 1900\n')
rep('        if self.archetype == "dragunov":\n            self.skill_q = Skill(8.0)',
    '        if self.archetype == "kimoi":\n            self.skill_q = Skill(10.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(11.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "dragunov":\n            self.skill_q = Skill(8.0)')

rep("        if a == 'dragunov':\n            if not self.can_use(t):\n", r'''        if a == 'kimoi':
            if not self.can_use(t):
                return
            if mode == 'q':
                tg = None
                bd = 340.0
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe':
                        dd = (e.pos - user.pos).length()
                        if dd < bd:
                            bd, tg = dd, e
                if tg is None:
                    return
                self.ready_at = t + self.cooldown
                _nfx(w, 'km_leap', user.pos.copy(), 0.35, to=tg.pos.copy())
                user.km_on = tg
                user.km_on_until = w.time + 2.4
                user.km_bite = w.time + 0.1
                _nfx(w, 'km_banner', tg.pos.copy(), 1.3, txt='얼굴에 찰싹!!', follow=tg)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(12, 0.3)
            else:
                self.ready_at = t + self.cooldown
                w.km_husk = [h for h in getattr(w, 'km_husk', []) if h['o'] is not user]
                w.km_husk.append({'pos': user.pos.copy(), 'o': user, 'hp': 900.0, 't0': w.time, 'until': w.time + 3.5})
                user.frozen_until = 0.0
                user.slow_until = 0.0
                user.mp_root_until = 0.0
                user.mp_glitch_until = 0.0
                user.speed_boost_until = max(getattr(user, 'speed_boost_until', 0.0), w.time + 2.0)
                _nfx(w, 'ring', user.pos.copy(), 0.5, r0=20, r1=150, c=(190, 230, 120))
                _nfx(w, 'shout', user.pos.copy(), 1.0, txt='스르륵... 허물!', c=(210, 240, 150))
            return
        if a == 'dragunov':
            if not self.can_use(t):
''')

rep("        elif self.archetype == 'dragunov':\n            self._dg_tick(dt)\n",
    "        elif self.archetype == 'kimoi':\n            self._km_tick(dt)\n"
    "        elif self.archetype == 'dragunov':\n            self._dg_tick(dt)\n")

rep("    def _dg_tick(self, dt):\n", r'''    def _km_gross(self, e, n):
        w = self.world
        now = w.time
        if e.archetype == 'heist_safe' or now < getattr(e, 'km_immune', 0.0):
            return
        e.km_gross = getattr(e, 'km_gross', 0) + n
        e.km_gross_t = now
        if e.km_gross >= 5:
            e.km_gross = 0
            e.km_immune = now + 5.0
            e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.7)
            e.km_flee_at = now + 0.7
            e.km_flee_by = self
            _nfx(w, 'km_puke', e.pos.copy(), 1.4, follow=e, ang=math.atan2(e.pos.y - self.pos.y, e.pos.x - self.pos.x))
            _nfx(w, 'shout', e.pos.copy(), 1.1, txt='우웨에엑!!', c=(170, 255, 80), follow=e)
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(8, 0.2)

    def _km_tick(self, dt):
        w = self.world
        now = w.time
        tg = getattr(self, 'km_on', None)
        if tg is not None:
            if now >= self.km_on_until or not tg.alive:
                self.km_on = None
                self.pos = tg.pos + vec2(0, -2)
                _nfx(w, 'ring', tg.pos.copy(), 0.35, r0=20, r1=110, c=(170, 230, 90))
            else:
                self.pos = tg.pos + vec2(0, -14)       # 좌표가 완전히 겹치면 방향 계산(normalize)이 터짐
                self._bs_skipmove = True
                tg.slow_until = max(getattr(tg, 'slow_until', 0.0), now + 0.15)
                tg.slow_amount = 0.5
                if now >= self.km_bite:
                    self.km_bite = now + 0.3
                    hp0 = tg.hp
                    tg.take_damage(105, self)
                    self.hp = min(self.max_hp, self.hp + max(0.0, hp0 - tg.hp) * 0.5)
                    self._km_gross(tg, 1)
                    _nfx(w, 'spark', tg.pos.copy() + vec2(math.cos(now * 17) * 30, math.sin(now * 17) * 30), 0.2)
        for e in w.players:
            if not e.alive or e.team == self.team:
                continue
            if getattr(e, 'km_gross', 0) and now - getattr(e, 'km_gross_t', 0.0) > 3.0:
                e.km_gross -= 1
                e.km_gross_t = now
            fa = getattr(e, 'km_flee_at', 0.0)
            if fa and getattr(e, 'km_flee_by', None) is self and now >= fa:
                e.km_flee_at = 0.0
                if not getattr(e, 'is_boss', False):
                    d = e.pos - self.pos
                    e.knockback_dir = d.normalize() if d.length_squared() > 0 else vec2(1, 0)
                    e.knockback_speed = 260.0
                    e.knockback_until = now + 1.3
                    _nfx(w, 'bubble', e.pos.copy(), 1.2, txt='오지마!!', follow=e)
        n = 0
        for b in w.bullets:
            if b.alive and b.owner is self and getattr(b, 'km_k', 0):
                n += 1
                v = b.vel.normalize() if b.vel.length_squared() > 0 else vec2(1, 0)
                b.pos += vec2(-v.y, v.x) * (math.sin(now * 18 + b.km_k * 2.1) * 90 * dt)
        husks = getattr(w, 'km_husk', [])
        keep = []
        for h in husks:
            if h['o'] is not self:
                keep.append(h)
                continue
            for b in w.bullets:
                if b.alive and b.owner is not None and getattr(b.owner, 'team', None) != self.team and (b.pos - h['pos']).length() < 40:
                    b.alive = False
                    h['hp'] -= b.damage
            if now >= h['until'] or h['hp'] <= 0:
                bugs = [x for x in getattr(w, 'km_bugs', []) if x['o'] is not self]
                for i in range(8):
                    a = i * 0.785
                    bugs.append({'pos': h['pos'] + vec2(math.cos(a), math.sin(a)) * 30, 'o': self, 'until': now + 3.5, 'i': i})
                w.km_bugs = bugs
                _nfx(w, 'ring', h['pos'].copy(), 0.45, r0=10, r1=190, c=(120, 80, 40))
                _nfx(w, 'shout', h['pos'].copy(), 1.0, txt='바글바글!!', c=(230, 170, 90))
            else:
                keep.append(h)
        w.km_husk = keep
        bugs = []
        for bg in getattr(w, 'km_bugs', []):
            if bg['o'] is not self:
                bugs.append(bg)
                continue
            if now >= bg['until']:
                continue
            best = None
            bd = 460.0
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    dd = (e.pos - bg['pos']).length()
                    if dd < bd:
                        bd, best = dd, e
            if best is not None:
                if bd < best.radius + 10:
                    best.take_damage(95, self)
                    self._km_gross(best, 1)
                    _nfx(w, 'spark', bg['pos'].copy(), 0.2)
                    continue
                d = (best.pos - bg['pos']).normalize()
                wob = math.sin(now * 14 + bg['i'] * 1.7) * 0.8
                bg['pos'] += vec2(d.x - d.y * wob, d.y + d.x * wob) * (270 * dt)
            bugs.append(bg)
        w.km_bugs = bugs
        if (not self.is_human or getattr(self, 'net_ai', False)) and now >= getattr(self, 'km_think', 0.0) and now >= getattr(self, 'frozen_until', 0.0):
            self.km_think = now + 0.2
            best = None
            bd = 9999.0
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    dd = (e.pos - self.pos).length()
                    if dd < bd:
                        bd, best = dd, e
            if best is not None:
                if bd < 330 and getattr(self, 'km_on', None) is None:
                    self.cast_skill_q(now, best.pos - self.pos)
                if bd < 380 and (self.hp < self.max_hp * 0.75 or bd < 220):
                    self.cast_skill_e(now, best.pos - self.pos)

    def _dg_tick(self, dt):
''')

rep("        if _ok and self.next_fire != _nf and self.archetype == 'dragunov':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'kimoi':\n"
    "            _w = self.world\n"
    "            _new = _w.bullets[_nb0:]\n"
    "            if _new:\n"
    "                _b0 = _new[0]\n"
    "                _b0.damage = self.damage\n"
    "                _b0.radius = 12\n"
    "                _b0.km_k = 1\n"
    "                _d0 = _b0.vel.normalize() if _b0.vel.length_squared() > 0 else vec2(1, 0)\n"
    "                self._aim_d = _d0\n"
    "                for _i, _ang in ((2, 0.2), (3, -0.2)):\n"
    "                    _v = vec2(_b0.vel.x * math.cos(_ang) - _b0.vel.y * math.sin(_ang), _b0.vel.x * math.sin(_ang) + _b0.vel.y * math.cos(_ang))\n"
    "                    _nbx = Bullet(self, _b0.pos.copy(), _v, _b0.damage, radius=12, max_dist=getattr(_b0, 'max_dist', 430) or 430)\n"
    "                    _nbx.km_k = _i\n"
    "                    _w.bullets.append(_nbx)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'dragunov':\n")

rep("    elif a == 'dragunov' and getattr(b, 'dg_k', 0) and p.archetype != 'heist_safe':\n",
    "    elif a == 'kimoi' and getattr(b, 'km_k', 0) and p.archetype != 'heist_safe':\n"
    "        o._km_gross(p, 1)\n"
    "        _nfx(o.world, 'km_splat', p.pos.copy(), 0.45, rot=b.km_k * 1.9)\n"
    "    elif a == 'dragunov' and getattr(b, 'dg_k', 0) and p.archetype != 'heist_safe':\n")

# 피해 보정(징그러운 상대는 키모이를 덜 세게 때림 · 달라붙은 동안 절반) + 전용 이펙트
rep("Bullet.draw = _dg_bdraw\n", r'''Bullet.draw = _dg_bdraw

_km_prev_take = Player.take_damage
def _km_take(self, dmg, attacker):
    try:
        if self.archetype == 'kimoi' and attacker is not None and attacker is not self:
            dmg *= max(0.7, 1.0 - 0.06 * getattr(attacker, 'km_gross', 0))
            if getattr(self, 'km_on', None) is not None:
                dmg *= 0.5
    except Exception:
        pass
    return _km_prev_take(self, dmg, attacker)
Player.take_damage = _km_take

_km_bdraw_prev = Bullet.draw
def _km_bdraw(self, surf):
    if getattr(self, 'km_k', 0):
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            for j, rr in ((3, 4), (2, 6), (1, 9)):
                pygame.draw.circle(surf, (120, 190, 50), (x - int(v.x * j * 13), y - int(v.y * j * 13)), rr)
            pygame.draw.circle(surf, (170, 235, 70), (x, y), 13)
            pygame.draw.circle(surf, (240, 255, 190), (x - 4, y - 4), 4)
            pygame.draw.circle(surf, (60, 110, 20), (x, y), 13, 2)
            return
        except Exception:
            pass
    _km_bdraw_prev(self, surf)
Bullet.draw = _km_bdraw

def _km_face(sc, x, y, R, now):
    pygame.draw.circle(sc, (170, 205, 140), (x, y), R)
    pygame.draw.circle(sc, (70, 100, 50), (x, y), R, 5)
    for sx, er in ((-1, 0.36), (1, 0.24)):
        ex, ey = x + int(sx * R * 0.4), y - int(R * 0.2)
        pygame.draw.circle(sc, (255, 255, 235), (ex, ey), int(R * er))
        pygame.draw.circle(sc, (20, 20, 20), (ex + int(math.sin(now * 9 + sx) * R * 0.08), ey + int(math.cos(now * 7) * R * 0.06)), max(3, int(R * er * 0.35)))
        pygame.draw.circle(sc, (200, 40, 40), (ex, ey), int(R * er), 2)
    mouth = pygame.Rect(x - int(R * 0.65), y + int(R * 0.15), int(R * 1.3), int(R * 0.55))
    pygame.draw.ellipse(sc, (80, 20, 35), mouth)
    for j in range(6):
        tx = mouth.x + 8 + j * (mouth.w - 16) // 6
        pygame.draw.polygon(sc, (235, 230, 160), [(tx, mouth.y + 6), (tx + 9, mouth.y + 6), (tx + 4, mouth.y + 6 + int(R * 0.18))])
    lick = math.sin(now * 12) * R * 0.25
    tip = (x + int(lick), y + int(R * 1.15))
    pygame.draw.line(sc, (235, 90, 130), (x, y + int(R * 0.5)), tip, max(6, int(R * 0.22)))
    pygame.draw.circle(sc, (235, 90, 130), tip, max(4, int(R * 0.12)))
    for j in range(5):
        hx = x - int(R * 0.5) + j * int(R * 0.25)
        pygame.draw.line(sc, (40, 50, 30), (hx, y - int(R * 0.9)), (hx + int(math.sin(now * 5 + j) * 10), y - int(R * 1.35)), 3)
''')

rep("    for x in getattr(w, 'bd_spots', []):\n", r'''    for h in getattr(w, 'km_husk', []):
        hx, hy = int(h['pos'].x), int(h['pos'].y)
        hs = pygame.Surface((120, 140), pygame.SRCALPHA)
        pygame.draw.ellipse(hs, (200, 220, 170, 170), (22, 18, 76, 96))
        pygame.draw.ellipse(hs, (110, 130, 80, 220), (22, 18, 76, 96), 4)
        for ex in (44, 76):
            pygame.draw.circle(hs, (30, 30, 20, 220), (ex, 52), 11)
        pygame.draw.lines(hs, (90, 100, 60, 230), False, [(60, 20), (52, 40), (66, 58), (55, 80), (64, 100)], 4)
        sc.blit(hs, (hx - 60, hy - 70))
        left = max(0.0, h['until'] - now)
        pygame.draw.arc(sc, (230, 170, 90), (hx - 62, hy - 66, 124, 124), 1.57, 1.57 + 6.283 * left / 3.5, 6)
    for bg in getattr(w, 'km_bugs', []):
        bx, by = int(bg['pos'].x), int(bg['pos'].y)
        for j in range(3):
            lx = bx - 10 + j * 10
            wig = int(math.sin(now * 30 + j * 2 + bg['i']) * 5)
            pygame.draw.line(sc, (40, 20, 10), (lx, by), (lx + wig, by - 17), 2)
            pygame.draw.line(sc, (40, 20, 10), (lx, by), (lx - wig, by + 17), 2)
        pygame.draw.ellipse(sc, (110, 60, 25), (bx - 17, by - 10, 34, 20))
        pygame.draw.ellipse(sc, (190, 120, 60), (bx - 9, by - 7, 14, 7))
        pygame.draw.line(sc, (40, 20, 10), (bx + 15, by - 3), (bx + 28, by - 14), 2)
        pygame.draw.line(sc, (40, 20, 10), (bx + 15, by + 3), (bx + 28, by + 14), 2)
    for e in w.players:
        if not e.alive:
            continue
        g = getattr(e, 'km_gross', 0)
        if g:
            ex, ey = int(e.pos.x), int(e.pos.y)
            for j in range(5):
                c = (150, 240, 60) if j < g else (60, 60, 60)
                pygame.draw.circle(sc, c, (ex - 40 + j * 20, ey - int(e.radius) - 54), 9)
                pygame.draw.circle(sc, (20, 40, 0), (ex - 40 + j * 20, ey - int(e.radius) - 54), 9, 2)
            for j in range(g):
                ph = (now * 0.8 + j / float(g)) % 1.0
                wx = ex - 30 + j * 16 + int(math.sin(now * 6 + j) * 6)
                pygame.draw.arc(sc, (130, 220, 60), (wx, ey - 20 - int(ph * 60), 16, 22), 0.5, 3.6, 4)
    for o in w.players:
        tg = getattr(o, 'km_on', None)
        if o.alive and o.archetype == 'kimoi' and tg is not None and tg.alive:
            x, y = int(tg.pos.x), int(tg.pos.y)
            R = int(84 + math.sin(now * 14) * 6)
            for j in range(10):
                a = j * 0.628 + now * 1.5
                q = (x + int(math.cos(a) * R * 1.75), y + int(math.sin(a) * R * 1.75))
                m = (x + int(math.cos(a + 0.35) * R * 1.3), y + int(math.sin(a + 0.35) * R * 1.3))
                pygame.draw.lines(sc, (110, 160, 70), False, [(x, y), m, q], 14)
                pygame.draw.circle(sc, (190, 230, 130), q, 11)
            _km_face(sc, x, y, R, now)
    for f in getattr(w, 'nfx', []) or []:
        k = f.get('k', '')
        if not k.startswith('km_'):
            continue
        u = (now - f['t0']) / f['d']
        if u < 0 or u >= 1:
            continue
        fo = f.get('follow')
        p = fo.pos if fo is not None and fo.alive else f['p']
        x, y = int(p.x), int(p.y)
        if k == 'km_splat':
            s = min(1.0, u / 0.25)
            al = int(230 * (1 - u))
            srf = pygame.Surface((240, 240), pygame.SRCALPHA)
            pygame.draw.circle(srf, (140, 220, 50, al), (120, 120), int(48 * s))
            for j in range(9):
                a = j * 0.698 + f.get('rot', 0)
                L = (60 + (j % 3) * 22) * s
                q = (120 + int(math.cos(a) * L), 120 + int(math.sin(a) * L))
                pygame.draw.line(srf, (140, 220, 50, al), (120, 120), q, 10)
                pygame.draw.circle(srf, (170, 240, 80, al), q, 10 + (j % 3) * 3)
            sc.blit(srf, (x - 120, y - 120))
        elif k == 'km_puke':
            ang = f.get('ang', 0.0)
            cols = ((150, 220, 60), (200, 200, 60), (110, 170, 40), (230, 160, 70))
            for j in range(40):
                ph = (u * 3 + j * 0.137) % 1.0
                a = ang + math.sin(j * 7.3) * 0.55
                L = 30 + ph * 230
                pygame.draw.circle(sc, cols[j % 4], (x + int(math.cos(a) * L), y + int(math.sin(a) * L + ph * ph * 40)), max(3, int(18 * (1 - ph * 0.6))))
            pygame.draw.ellipse(sc, (120, 180, 45), (x + int(math.cos(ang) * 150) - 90, y + int(math.sin(ang) * 150) - 30, 180, 70), 8)
        elif k == 'km_leap':
            to = f.get('to', p)
            mx = x + (to.x - x) * min(1.0, u * 1.6)
            my = y + (to.y - y) * min(1.0, u * 1.6) - math.sin(min(1.0, u * 1.6) * 3.14) * 90
            for j in range(1, 7):
                t2 = j / 7.0
                pygame.draw.circle(sc, (130, 200, 60), (int(x + (mx - x) * t2), int(y + (my - y) * t2)), 6 + j * 2)
            _km_face(sc, int(mx), int(my), 46, now)
        elif k == 'km_banner':
            s = 1.0 + 0.5 * max(0.0, 1 - u * 6)
            fnt = _ui_font_big(int(78 * s))
            tx = fnt.render(f['txt'], True, (190, 255, 70))
            ol = fnt.render(f['txt'], True, (40, 0, 40))
            px, py = x - tx.get_width() // 2, y - 260 - tx.get_height() // 2
            py = max(20, py)
            for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (4, 4)):
                sc.blit(ol, (px + dx, py + dy))
            sc.blit(tx, (px, py))
    for x in getattr(w, 'bd_spots', []):
''')

rep('        if self.alive and self.archetype == "dragunov":\n', r'''        if self.alive and self.archetype == "kimoi":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            tm = self.world.time
            if getattr(self, 'km_on', None) is None:
                for j in range(6):
                    a = 0.45 + j * 0.45
                    q = (x + int(math.cos(a) * (r + 16) + math.sin(tm * 9 + j) * 6), y + int(math.sin(a) * (r + 12) + math.cos(tm * 8 + j) * 4))
                    pygame.draw.line(surf, (110, 160, 70), (x, y), q, 8)
                    pygame.draw.circle(surf, (190, 230, 130), q, 5)
                _km_face(surf, x, y, r + 7, tm)
        if self.alive and self.archetype == "dragunov":
''')

# 경기 시작 때 기술 설명 안 뜨게
rep("def _new_kit_intro(self):\n", "def _new_kit_intro(self):\n    return\n")
