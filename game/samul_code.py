# ===== V129 신캐 장단이: 몸 둘레 고리가 좁혀지는 박자에 맞춰 치면 '덩!' 하고 큰 북소리가 나감 =====
_SM_PER, _SM_WIN, _SM_MAX = 0.9, 0.135, 8
_SM_C = ((232, 60, 70), (60, 120, 235), (255, 206, 60))


def _sm_st(p):
    if 'sm_b0' not in p.__dict__:
        p.sm_b0 = p.world.time            # 마지막 박
        p.sm_per = _SM_PER
        p.sm_heat = 0                     # 흥 0~8
        p.sm_ok = -9.0                    # 마지막으로 정박을 친 때
        p.sm_q = 0                        # 남은 네 박자
        p.sm_e = 0.0                      # 휘모리 끝나는 때
        p.sm_rng = []                     # 퍼지는 울림 [중심, 시작, 피해, 이미 맞은 번호들]
        p.sm_n = 0
    return p


def _sm_ai(p):
    return (not p.is_human) or getattr(p, 'net_ai', False)


_sm_fire_prev = Player.fire


def _sm_fire(self, t, aim_dir):
    if self.archetype != 'samul':
        return _sm_fire_prev(self, t, aim_dir)
    _sm_st(self)
    to = self.sm_b0 + self.sm_per - t                                              # 다음 박까지
    on = to < _SM_WIN or t - self.sm_b0 < _SM_WIN
    if _sm_ai(self) and not on and to < self.fire_rate + 0.02 and self.can_fire(t):
        return None                                                               # AI 는 박을 놓치지 않게 잠깐 기다림
    n0, B = self.next_fire, {id(b) for b in self.world.bullets}
    r = _sm_fire_prev(self, t, aim_dir)
    if self.next_fire == n0:
        return r
    new = [b for b in self.world.bullets if id(b) not in B and b.owner is self]
    if on and self.sm_ok < t - _SM_WIN * 2.2:
        self.sm_ok = t
        self.sm_heat = min(_SM_MAX, self.sm_heat + 1)
        self.sm_n += 1
        for b in new:
            b.damage *= 2.1 + 0.07 * self.sm_heat
            b.radius = 24
            b.sm_big = self.sm_n % 3 + 1
        _rwf(self.world, 'sm_hit', self.pos, 0.42, big=True, n=self.sm_n, h=self.sm_heat)
    else:
        for b in new:
            b.damage *= 0.75
            b.sm_big = 0
        _rwf(self.world, 'sm_hit', self.pos, 0.25, big=False, n=0, h=0)
    return r


Player.fire = _sm_fire


def _sm_cast(mode, prev):
    def f(self, t, aim_dir):
        if self.archetype != 'samul':
            return prev(self, t, aim_dir)
        sk = self.skill_q if mode == 'q' else self.skill_e
        if not sk.can_use(t) or _rw_blocked(self, t):
            return False
        _sm_st(self)
        if _sm_ai(self) and _rw_near(self, 330 if mode == 'q' else 470) is None:
            return False
        if mode == 'q':
            self.sm_q = 4
            _rwf(self.world, 'banner', self.pos, 1.0, txt='네 박자', c=(255, 226, 130))
        else:
            self.sm_e = t + 5.0
            self.sm_per = _SM_PER / 2
            self.sm_b0 = t - self.sm_per
            self.speed_boost_until = max(getattr(self, 'speed_boost_until', 0.0), t + 5.0)
            _rwf(self.world, 'banner', self.pos, 1.4, txt='휘모리!!', c=(255, 120, 110))
        sk.ready_at = t + sk.cooldown
        return True
    return f


Player.cast_skill_q = _sm_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _sm_cast('e', Player.cast_skill_e)
_sm_up_prev = World.update


def _sm_update(self, *a, **k):
    r = _sm_up_prev(self, *a, **k)
    if getattr(self, 'state', '') != 'playing':
        return r
    t = self.time
    for p in self.players:
        if p.archetype != 'samul':
            continue
        _sm_st(p)
        if not p.alive:
            p.sm_q, p.sm_e, p.sm_heat, p.sm_rng, p.sm_per = 0, 0.0, 0, [], _SM_PER
            continue
        p.fire_rate = 0.225 if t < p.sm_e else 0.3
        while t >= p.sm_b0 + p.sm_per:
            p.sm_b0 += p.sm_per
            if t - p.sm_ok > p.sm_per * 2.4:
                p.sm_heat = max(0, p.sm_heat - 1)
            if p.sm_q > 0 and t >= getattr(p, 'frozen_until', 0.0):               # 네 박자: 박마다 울림이 퍼짐
                p.sm_q -= 1
                p.sm_rng.append([vec2(p.pos), t, 105 + 9 * p.sm_heat + 25 * (p.sm_q == 0), []])
                _rwf(self, 'sm_wave', p.pos, 0.5, n=p.sm_q)
                if hasattr(self, 'trigger_shake'):
                    self.trigger_shake(5, 0.12)
        if p.sm_e and t >= p.sm_e:                                                 # 휘모리 마무리
            p.sm_e, p.sm_per = 0.0, _SM_PER
            _rwf(self, 'sm_end', p.pos, 0.95, h=p.sm_heat)
            if hasattr(self, 'trigger_shake'):
                self.trigger_shake(18, 0.4)
            for e in _rw_foes(p):
                v = e.pos - p.pos
                if v.length() < 290 + e.radius:
                    e.take_damage(210 + 28 * p.sm_heat, p)
                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), t + 0.55)
        for g in p.sm_rng:
            R = 330 * min(1.0, (t - g[1]) / 0.42)
            for e in _rw_foes(p):
                j = getattr(e, 'player_id', id(e))
                v = e.pos - g[0]
                if j not in g[3] and v.length() < R + e.radius:
                    g[3].append(j)
                    e.take_damage(g[2], p)
                    if e.alive and v.length_squared() > 1 and '_rdk' not in e.__dict__:
                        e.knockback_dir, e.knockback_speed, e.knockback_until = v.normalize(), 300.0, t + 0.12
        p.sm_rng = [g for g in p.sm_rng if t - g[1] < 0.42]
        if _sm_ai(p) and t >= getattr(p, 'sm_think', 0.0) and t >= getattr(p, 'frozen_until', 0.0):
            p.sm_think = t + 0.2
            e = _rw_near(p, 520)
            if e is not None:
                if not p.cast_skill_e(t, e.pos - p.pos):
                    p.cast_skill_q(t, e.pos - p.pos)
    return r


World.update = _sm_update
_sm_fx_prev = World.draw_skill_fx


def _sm_txt(sc, s, c, size, col, a=1.0):
    im = _ui_font_big(size).render(s, True, col)
    sh = _ui_font_big(size).render(s, True, (40, 14, 20))
    if a < 1.0:
        im.set_alpha(int(255 * a))
        sh.set_alpha(int(255 * a))
    q = im.get_rect(center=(int(c[0]), int(c[1])))
    for o in ((-4, 0), (4, 0), (0, -4), (0, 5)):
        sc.blit(sh, q.move(o))
    sc.blit(im, q)


def _sm_star(sc, c, R, col, n, rot, w=0):
    P = [vec2(R if i % 2 == 0 else R * 0.62, 0).rotate(rot + 180.0 * i / n) + c for i in range(n * 2)]
    pygame.draw.polygon(sc, col, P, w)


def _sm_draw_fx(self):
    r = _sm_fx_prev(self)
    sc, now = self.screen, self.time
    for b in self.bullets:                                                         # 정박 탄: 돌아가는 삼태극
        n = b.__dict__.get('sm_big')
        if n and b.alive:
            for i in range(3):
                v = vec2(13, 0).rotate(now * 700 + 120 * i)
                pygame.draw.circle(sc, _SM_C[i], b.pos + v, 14)
            pygame.draw.circle(sc, (255, 255, 255), b.pos, 28, 4)
    for p in self.players:
        if p.archetype != 'samul' or not p.alive or 'sm_b0' not in p.__dict__:
            continue
        u = max(0.0, min(1.0, (now - p.sm_b0) / p.sm_per))
        hot = now < p.sm_e
        near = min(u, 1 - u) * p.sm_per < _SM_WIN
        col = (255, 236, 130) if near else _SM_C[int(now / p.sm_per) % 3]
        pygame.draw.circle(sc, (255, 255, 255) if near else (150, 160, 200), p.pos, 34, 5 if near else 2)
        pygame.draw.circle(sc, col, p.pos, int(34 + 56 * (1 - u)), 5 if near else 3)
        for i in range(_SM_MAX):                                                   # 흥
            pygame.draw.circle(sc, (255, 200, 60) if i < p.sm_heat else (50, 56, 84), (p.pos.x - 42 + 12 * i, p.pos.y + 47), 4)
        if hot:                                                                    # 휘모리: 상모 끈이 소용돌이
            L = []
            for i in range(46):
                q = i / 45.0
                L.append(p.pos + vec2(26 + 150 * q, 0).rotate(-now * 620 + 430 * q) + vec2(0, -26 * (1 - q)))
            pygame.draw.lines(sc, (30, 34, 60), False, [q + vec2(0, 5) for q in L], 11)
            pygame.draw.lines(sc, (255, 255, 255), False, L, 8)
            for i in range(0, 45, 9):
                pygame.draw.circle(sc, _SM_C[i // 9 % 3], L[i + 1], 9)
    for f in self.__dict__.get('rw_fx', []):
        u = (now - f['t0']) / f['d']
        if not 0 <= u < 1 or not f['k'].startswith('sm_'):
            continue
        c = vec2(f['p'])
        if f['k'] == 'sm_hit':
            if f['big']:
                k = _SM_C[f['n'] % 3]
                _sm_star(sc, c, 48 + 62 * u, k, 10, 40 * u, max(1, int(9 * (1 - u))))
                _sm_txt(sc, '덩!' if f['n'] % 4 else '얼쑤!', (c.x, c.y - 70 - 34 * u), 44 + 3 * f['h'], (255, 240, 170), 1 - u * u)
            else:
                _sm_txt(sc, '덕', (c.x + 40, c.y - 50 - 16 * u), 24, (190, 200, 226), 1 - u)
        elif f['k'] == 'sm_wave':
            R = 330 * min(1.0, u * 0.5 / 0.42)
            for i in range(3):
                q = R - 26 * i
                if q > 10:
                    pygame.draw.circle(sc, _SM_C[i], c, int(q), max(2, int(16 * (1 - u))))
            for i in range(12):
                v = vec2(1, 0).rotate(30 * i + f['n'] * 15)
                pygame.draw.line(sc, (255, 255, 255), c + v * R * 0.72, c + v * R * 0.96, max(1, int(8 * (1 - u))))
            _sm_txt(sc, ('쿵!!', '따!', '쿵!', '덩!')[f['n'] % 4], (c.x, c.y - 96), 78 if f['n'] == 0 else 58, (255, 236, 150), 1 - u)
        elif f['k'] == 'sm_end':
            g = 1 - (1 - u) ** 3
            for i in range(3):
                _sm_star(sc, c, (300 - 62 * i) * g, _SM_C[i], 16, 60 * u * (1 if i % 2 else -1), max(2, int(26 * (1 - u))))
            if u < 0.25:
                pygame.draw.circle(sc, (255, 250, 220), c, int(290 * (1 - u / 0.25)))
            for i in range(20):                                                    # 오색 천 조각
                v = vec2(1, 0).rotate(18 * i + 7)
                q = c + v * (90 + 330 * g) + vec2(0, 90 * u * u)
                w = vec2(16, 0).rotate(now * 500 + 40 * i)
                pygame.draw.line(sc, (_SM_C + ((255, 255, 255), (70, 190, 110)))[i % 5], q - w, q + w, max(2, int(9 * (1 - u))))
            _sm_txt(sc, '더 덩!!', (c.x, c.y - 165 - 40 * u), 130 if u > 0.07 else 180, (255, 236, 150), min(1.0, (1 - u) * 2.2))
    return r


World.draw_skill_fx = _sm_draw_fx
