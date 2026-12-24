# -*- coding: utf-8 -*-
# kimoi_patch 뒤에 exec: 신캐 헌터 아이즈 (쌍안 광선 · 눈 깔아 · 눈빛 요격 · 사냥감 응시)
rep('    "kimoi",\n]\nBRAWLER_SKILL_NAMES', '    "kimoi",\n    "hunter",\n]\nBRAWLER_SKILL_NAMES')
rep('    "kimoi": {"Q": "얼굴에 찰싹",', '    "hunter": {"Q": "눈 깔아", "E": "눈빛 요격", "DASH": "먹잇감 추적"},\n    "kimoi": {"Q": "얼굴에 찰싹",')
rep('    "kimoi": "키모이",\n', '    "kimoi": "키모이",\n    "hunter": "헌터 아이즈",\n')
rep('    "kimoi": "controller",\n', '    "kimoi": "controller",\n    "hunter": "marksman",\n', 2)
rep('    "kimoi": (2300, 130, 0.55, 430, 235),', '    "kimoi": (2300, 130, 0.55, 430, 235),\n    "hunter": (2200, 170, 0.8, 520, 240),')
rep('        elif self.archetype == "kimoi":\n',
    '        elif self.archetype == "hunter":\n            self.max_hp = 2200\n            self.speed = 240\n            self.damage = 170\n            self.fire_rate = 0.8\n            self.range = 520\n            self.bullet_speed = 1000\n'
    '        elif self.archetype == "kimoi":\n')
rep('        if self.archetype == "kimoi":\n            self.skill_q = Skill(10.0)',
    '        if self.archetype == "hunter":\n            self.skill_q = Skill(10.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(9.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "kimoi":\n            self.skill_q = Skill(10.0)')

rep("        if a == 'kimoi':\n            if not self.can_use(t):\n", r'''        if a == 'hunter':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = vec2(aim_dir)
            d = d.normalize() if d.length_squared() > 0 else vec2(1, 0)
            if mode == 'q':
                _nfx(w, 'he_glare', user.pos.copy(), 0.9, ang=math.atan2(d.y, d.x))
                for e in w.players:
                    if not e.alive or e.team == user.team or e.archetype == 'heist_safe':
                        continue
                    rel = e.pos - user.pos
                    L = rel.length()
                    if L > 380 + e.radius or (L > 0 and rel.dot(d) / L < 0.8):
                        continue
                    e.take_damage(260, user)
                    e.skill_silence_until = max(getattr(e, 'skill_silence_until', 0.0), w.time + 1.8)
                    e.next_fire = max(getattr(e, 'next_fire', 0.0), w.time + 1.0)
                    e.slow_until = max(getattr(e, 'slow_until', 0.0), w.time + 1.8)
                    e.slow_amount = 0.5
                    _nfx(w, 'shout', e.pos.copy(), 1.2, txt='...눈 깔았다', c=(170, 210, 255), follow=e)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(12, 0.3)
            else:
                user._he_dir = d
                user.he_guard_until = w.time + 2.5
                _nfx(w, 'shout', user.pos.copy(), 1.0, txt='눈빛 요격!', c=(255, 220, 90), follow=user)
            return
        if a == 'kimoi':
            if not self.can_use(t):
''')

rep("        elif self.archetype == 'kimoi':\n            self._km_tick(dt)\n",
    "        elif self.archetype == 'hunter':\n            self._he_tick(dt)\n"
    "        elif self.archetype == 'kimoi':\n            self._km_tick(dt)\n")

rep("    def _km_gross(self, e, n):\n", r'''    def _he_tick(self, dt):
        w = self.world
        now = w.time
        foes = [e for e in w.players if e.alive and e.team != self.team and e.archetype != 'heist_safe']
        near = min(foes, key=lambda e: (e.pos - self.pos).length_squared()) if foes else None
        prey = getattr(self, 'he_prey', None)
        if prey is not None and (not prey.alive or (prey.pos - self.pos).length() > 620):
            prey = self.he_prey = None
            self.he_lock = 0.0
        if prey is None and near is not None and (near.pos - self.pos).length() <= 600:
            prey = self.he_prey = near
            self.he_lock = 0.0
        if prey is not None:
            old = getattr(self, 'he_lock', 0.0)
            self.he_lock = min(1.0, old + dt / 3.0)
            if old < 1.0 <= self.he_lock:
                _nfx(w, 'he_lock', prey.pos.copy(), 1.0, follow=prey)
        guard = now < getattr(self, 'he_guard_until', 0.0)
        if guard:
            if near is not None:
                v = near.pos - self.pos
                if v.length_squared() > 0:
                    self._he_dir = v.normalize()
            d = getattr(self, '_he_dir', vec2(1, 0))
            for b in w.bullets:
                if b.alive and b.owner is not None and getattr(b.owner, 'team', None) != self.team:
                    rel = b.pos - self.pos
                    L = rel.length()
                    if L < 190 and (L < 1 or rel.dot(d) / L > 0.0):
                        b.alive = False
                        _nfx(w, 'he_drop', b.pos.copy(), 0.7)
        if (not self.is_human or getattr(self, 'net_ai', False)) and near is not None and now >= getattr(self, 'he_think', 0.0) and now >= getattr(self, 'frozen_until', 0.0):
            self.he_think = now + 0.2
            v = near.pos - self.pos
            if v.length() < 360:
                self.cast_skill_q(now, v)
            if v.length() < 520 and any(b.alive and getattr(b.owner, 'team', self.team) != self.team and (b.pos - self.pos).length() < 260 for b in w.bullets):
                self.cast_skill_e(now, v)

    def _km_gross(self, e, n):
''')

# 평타: 두 눈에서 나온 광선이 360 거리에서 한 점으로 교차
rep("        if _ok and self.next_fire != _nf and self.archetype == 'kimoi':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'hunter':\n"
    "            _w = self.world\n"
    "            _new = _w.bullets[_nb0:]\n"
    "            if _new:\n"
    "                _b0 = _new[0]\n"
    "                _d0 = _b0.vel.normalize() if _b0.vel.length_squared() > 0 else vec2(1, 0)\n"
    "                _side = vec2(-_d0.y, _d0.x)\n"
    "                _sp = _b0.vel.length()\n"
    "                _o = self.pos.copy()\n"
    "                _fp = _o + _d0 * 360\n"
    "                for _k, _s in ((0, 1), (1, -1)):\n"
    "                    _st = _o + _side * (22 * _s)\n"
    "                    _v = (_fp - _st).normalize() * _sp\n"
    "                    if _k == 0:\n"
    "                        _bx = _b0\n"
    "                        _bx.pos, _bx.vel = _st, _v\n"
    "                    else:\n"
    "                        _bx = Bullet(self, _st, _v, self.damage, radius=8, max_dist=520)\n"
    "                        _w.bullets.append(_bx)\n"
    "                    _bx.damage = self.damage\n"
    "                    _bx.radius = 8\n"
    "                    _bx.he_k = 1\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'kimoi':\n")

rep("    elif a == 'kimoi' and getattr(b, 'km_k', 0) and p.archetype != 'heist_safe':\n",
    "    elif a == 'hunter' and getattr(b, 'he_k', 0) and p.archetype != 'heist_safe':\n"
    "        _now = o.world.time\n"
    "        if _now - getattr(p, 'he_hit_t', -9.0) < 0.12:\n"
    "            p.he_hit_t = -9.0\n"
    "            _nfx(o.world, 'he_focus', p.pos.copy(), 0.45, follow=p)\n"
    "            p.take_damage(100, o)\n"
    "        else:\n"
    "            p.he_hit_t = _now\n"
    "    elif a == 'kimoi' and getattr(b, 'km_k', 0) and p.archetype != 'heist_safe':\n")

rep("Bullet.draw = _km_bdraw\n", r'''Bullet.draw = _km_bdraw

_he_prev_take = Player.take_damage
def _he_take(self, dmg, attacker):
    try:
        if attacker is not None and getattr(attacker, 'archetype', None) == 'hunter' and getattr(attacker, 'he_prey', None) is self and getattr(attacker, 'he_lock', 0.0) >= 1.0:
            dmg *= 1.25
    except Exception:
        pass
    return _he_prev_take(self, dmg, attacker)
Player.take_damage = _he_take

_he_bdraw_prev = Bullet.draw
def _he_bdraw(self, surf):
    if getattr(self, 'he_k', 0):
        try:
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            a = (int(self.pos.x), int(self.pos.y))
            b = (int(self.pos.x - v.x * 60), int(self.pos.y - v.y * 60))
            pygame.draw.line(surf, (255, 150, 30), a, b, 11)
            pygame.draw.line(surf, (255, 250, 200), a, b, 4)
            pygame.draw.circle(surf, (255, 230, 120), a, 8)
            return
        except Exception:
            pass
    _he_bdraw_prev(self, surf)
Bullet.draw = _he_bdraw

def _he_eye(sc, x, y, W, now, iris=(255, 180, 30), al=255):
    H = max(8, int(W * 0.36))
    s = pygame.Surface((W + 12, H + 24), pygame.SRCALPHA)
    cx, cy = s.get_width() // 2, s.get_height() // 2
    lid = [(cx - W // 2, cy + H // 8), (cx - W // 4, cy - H // 3), (cx + W // 5, cy - H // 2), (cx + W // 2, cy - H // 3), (cx + W // 4, cy + H // 3), (cx - W // 5, cy + H // 2)]
    pygame.draw.polygon(s, (250, 248, 235, al), lid)
    pygame.draw.circle(s, iris + (al,), (cx, cy), int(H * 0.42))
    pygame.draw.ellipse(s, (15, 5, 0, al), (cx - max(2, H // 12), cy - int(H * 0.38), max(4, H // 6), int(H * 0.76)))
    pygame.draw.circle(s, (255, 255, 255, al), (cx - H // 6, cy - H // 6), max(2, H // 12))
    pygame.draw.polygon(s, (20, 12, 8, al), lid, max(3, W // 22))
    pygame.draw.line(s, (20, 12, 8, al), (cx - W // 2, cy - H // 3), (cx + W // 2, cy - H // 2 - 8), max(4, W // 14))
    sc.blit(s, (x - cx, y - cy))
''')

rep("    for h in getattr(w, 'km_husk', []):\n", r'''    for o in w.players:
        if not o.alive or o.archetype != 'hunter':
            continue
        x, y = int(o.pos.x), int(o.pos.y)
        if now < getattr(o, 'he_guard_until', 0.0):
            d = getattr(o, '_he_dir', vec2(1, 0))
            a0 = math.atan2(d.y, d.x)
            s = pygame.Surface((420, 420), pygame.SRCALPHA)
            pts = [(210, 210)] + [(210 + math.cos(a0 - 1.57 + i * 0.196) * 190, 210 + math.sin(a0 - 1.57 + i * 0.196) * 190) for i in range(17)]
            pygame.draw.polygon(s, (255, 200, 60, 55), pts)
            pygame.draw.lines(s, (255, 225, 110, 230), False, pts[1:], 9)
            sc.blit(s, (x - 210, y - 210))
            _he_eye(sc, x + int(d.x * 115), y + int(d.y * 115), 120, now)
        prey = getattr(o, 'he_prey', None)
        if prey is not None and prey.alive:
            px, py = int(prey.pos.x), int(prey.pos.y)
            lk = getattr(o, 'he_lock', 0.0)
            r = int(prey.radius + 16 + (1 - lk) * 50)
            c = (255, 60, 40) if lk >= 1 else (255, 190, 60)
            for j in range(4):
                a = j * 1.571 + (0 if lk >= 1 else now * 3)
                pygame.draw.arc(sc, c, (px - r, py - r, r * 2, r * 2), a, a + 0.8, 5)
            if lk >= 1:
                _he_eye(sc, px, py - int(prey.radius) - 80, 66, now, (255, 50, 30))
    for h in getattr(w, 'km_husk', []):
''')

rep("        if not k.startswith('km_'):\n            continue\n", r'''        if k.startswith('he_'):
            u = (now - f['t0']) / f['d']
            if 0 <= u < 1:
                fo = f.get('follow')
                p = fo.pos if fo is not None and fo.alive else f['p']
                x, y = int(p.x), int(p.y)
                if k == 'he_glare':
                    a0 = f.get('ang', 0.0)
                    L = 380 * min(1.0, u * 4)
                    al = int(150 * (1 - u))
                    s = pygame.Surface((820, 820), pygame.SRCALPHA)
                    pts = [(410, 410)] + [(410 + math.cos(a0 - 0.64 + i * 0.16) * L, 410 + math.sin(a0 - 0.64 + i * 0.16) * L) for i in range(9)]
                    pygame.draw.polygon(s, (90, 140, 255, al), pts)
                    pygame.draw.polygon(s, (220, 235, 255, min(255, al + 90)), pts, 8)
                    for i in range(1, 8):
                        pygame.draw.line(s, (255, 255, 255, al), (410, 410), pts[i + 1], 3)
                    sc.blit(s, (x - 410, y - 410))
                    W = int(230 * min(1.0, 0.4 + u * 5))
                    for sx in (-1, 1):
                        _he_eye(sc, x + sx * 130, y - 190, W, now, (60, 150, 255), int(255 * min(1.0, (1 - u) * 2.5)))
                elif k == 'he_focus':
                    r = int(30 + 90 * u)
                    for j in range(8):
                        a = j * 0.785
                        pygame.draw.line(sc, (255, 230, 90), (x + int(math.cos(a) * r * 0.4), y + int(math.sin(a) * r * 0.4)), (x + int(math.cos(a) * r), y + int(math.sin(a) * r)), max(2, int(12 * (1 - u))))
                    pygame.draw.circle(sc, (255, 120, 30), (x, y), r, max(2, int(8 * (1 - u))))
                elif k == 'he_lock':
                    W = int(300 - 200 * min(1.0, u * 3))
                    _he_eye(sc, x, y - 130, W, now, (255, 50, 30), int(255 * min(1.0, (1 - u) * 3)))
                    fnt = _ui_font_big(64)
                    tx = fnt.render('사냥감 포착', True, (255, 80, 50))
                    ol = fnt.render('사냥감 포착', True, (30, 0, 0))
                    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                        sc.blit(ol, (x - tx.get_width() // 2 + dx, max(20, y - 270) + dy))
                    sc.blit(tx, (x - tx.get_width() // 2, max(20, y - 270)))
                elif k == 'he_drop':
                    yy = y + int(u * u * 50)
                    pygame.draw.circle(sc, (170, 170, 190), (x, yy), max(3, int(11 * (1 - u))))
                    pygame.draw.circle(sc, (255, 220, 90), (x, yy), int(14 + u * 26), 3)
                    pygame.draw.line(sc, (255, 255, 255), (x - 10, yy - 10), (x + 10, yy + 10), 3)
                    pygame.draw.line(sc, (255, 255, 255), (x + 10, yy - 10), (x - 10, yy + 10), 3)
            continue
        if not k.startswith('km_'):
            continue
''')

rep('        if self.alive and self.archetype == "kimoi":\n', '''        if self.alive and self.archetype == "hunter":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            tm = self.world.time
            pygame.draw.circle(surf, (30, 24, 20), (x, y), r + 9)
            pygame.draw.circle(surf, (255, 170, 40), (x, y), r + 9, 3)
            for sx in (-1, 1):
                _he_eye(surf, x + sx * int(r * 0.62), y - 2, int(r * 1.2), tm)
        if self.alive and self.archetype == "kimoi":
''')
