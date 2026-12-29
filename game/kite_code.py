# ===== V135 신캐 연돌이: 연을 날려 내리꽂고, 나와 연을 잇는 연줄에 닿은 적도 베임. 연은 벽 위로 다님 =====
_KT_R = 460.0


def _kt_st(p):
    if 'kt_p' not in p.__dict__:
        p.kt_p = vec2(p.pos) + vec2(-46, -60)     # 연 자리
        p.kt_to = None                            # 날아가는 목표
        p.kt_t = -9.0                             # 마지막으로 꽂힌 때
        p.kt_hit = False                          # 이번 비행이 도착 때 때리는지
        p.kt_cd = []                              # 줄에 베인 적 [번호, 다시 베이는 때]
        p.kt_q = None                             # 얼레 돌리기 [끝, 시작 각도]
        p.kt_e = None                             # 연 타기 [끝, 시작 자리, 도착 자리]
        p.kt_a = 0.0
    return p


def _kt_aim(p, d):
    """겨눈 쪽의 적 자리, 없으면 끝까지"""
    d = d.normalize()
    best = None
    for e in _rw_foes(p):
        v = e.pos - p.pos
        L = v.length()
        if 1 < L < _KT_R + 60 and v.dot(d) / L > 0.9 and (best is None or L < best):
            best = L
    q = p.pos + d * min(_KT_R, best if best is not None else _KT_R)
    return vec2(max(50, min(WIDTH - 50, q.x)), max(50, min(HEIGHT - 50, q.y)))


_kt_fire_prev = Player.fire


def _kt_fire(self, t, aim_dir):
    if self.archetype != 'kite':
        return _kt_fire_prev(self, t, aim_dir)
    _kt_st(self)
    if self.kt_q is not None or self.kt_e is not None:
        return None
    n0, B = self.next_fire, {id(b) for b in self.world.bullets}
    r = _kt_fire_prev(self, t, aim_dir)
    if self.next_fire != n0:
        self.world.bullets[:] = [b for b in self.world.bullets if id(b) in B or b.owner is not self]
        self.kt_to, self.kt_hit = _kt_aim(self, aim_dir), True
    return r


Player.fire = _kt_fire


def _kt_cast(mode, prev):
    def f(self, t, aim_dir):
        if self.archetype != 'kite':
            return prev(self, t, aim_dir)
        sk = self.skill_q if mode == 'q' else self.skill_e
        if not sk.can_use(t) or _rw_blocked(self, t):
            return False
        _kt_st(self)
        if self.kt_e is not None or self.kt_q is not None:
            return False
        ai = (not self.is_human) or getattr(self, 'net_ai', False)
        if mode == 'q':
            if ai and _rw_near(self, 330) is None:
                return False
            v = self.kt_p - self.pos
            self.kt_q = [t + 1.5, math.degrees(math.atan2(v.y, v.x))]
            _rwf(self.world, 'banner', self.pos, 1.0, txt='얼레 돌리기!', c=(150, 220, 255))
        else:
            q = self.kt_p if (self.kt_p - self.pos).length() > 150 else _kt_aim(self, aim_dir if aim_dir.length_squared() > 0 else vec2(1, 0))
            q = vec2(q)
            d = self.pos - q                                                       # 벽 속에는 못 내림 → 내 쪽으로 당김
            for i in range(24):
                if not self.world.grid.blocked(int(q.x // TILE), int(q.y // TILE)):
                    break
                q = q + d / 24.0
            if ai and not any((e.pos - q).length() < 150 for e in _rw_foes(self)):
                return False
            self.kt_e = [t + 0.42, vec2(self.pos), q]
            _rwf(self.world, 'banner', self.pos, 1.0, txt='연 타기!', c=(255, 226, 130))
        sk.ready_at = t + sk.cooldown
        return True
    return f


Player.cast_skill_q = _kt_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _kt_cast('e', Player.cast_skill_e)
_kt_take_prev = Player.take_damage


def _kt_take(self, dmg, attacker=None, *a, **k):
    if self.archetype == 'kite' and self.__dict__.get('kt_e') is not None:         # 하늘에 떠 있는 동안
        return 0.0
    return _kt_take_prev(self, dmg, attacker, *a, **k)


Player.take_damage = _kt_take
_kt_up_prev = World.update


def _kt_cut(p, t, dmg, slow):
    """연줄에 닿은 적을 벰"""
    a, b = p.pos, p.kt_p
    v = b - a
    L2 = v.length_squared()
    if L2 < 900:
        return
    p.kt_cd = [c for c in p.kt_cd if t < c[1]]
    for e in _rw_foes(p):
        i = getattr(e, 'player_id', id(e))
        if any(c[0] == i for c in p.kt_cd):
            continue
        u = max(0.12, min(1.0, (e.pos - a).dot(v) / L2))
        if (a + v * u - e.pos).length() < e.radius + 9:
            p.kt_cd.append([i, t + 0.3])
            e.take_damage(dmg, p)
            if slow:
                e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 0.8), 0.4
            _rwf(p.world, 'kt_cut', vec2(e.pos), 0.22, dr=v.normalize())


def _kt_update(self, dt):
    r = _kt_up_prev(self, dt)
    if getattr(self, 'state', '') != 'playing':
        return r
    t = self.time
    for p in self.players:
        if p.archetype != 'kite':
            continue
        _kt_st(p)
        if not p.alive:
            p.kt_to = p.kt_q = p.kt_e = None
            p.kt_p = vec2(p.pos) + vec2(-46, -60)
            continue
        if p.kt_e is not None:                                                     # 연 타기
            e1, a, b = p.kt_e
            u = max(0.0, min(1.0, 1.0 - (e1 - t) / 0.42))
            p.pos = a + (b - a) * u
            p.kt_p = b + vec2(0, -70 * (1 - u))
            if u >= 1.0:
                p.kt_e = None
                p.kt_t = t
                _rwf(self, 'kt_land', p.pos, 0.6)
                if hasattr(self, 'trigger_shake'):
                    self.trigger_shake(12, 0.25)
                for e in _rw_foes(p):
                    v = e.pos - p.pos
                    if v.length() < 135 + e.radius:
                        e.take_damage(260, p)
                        if v.length_squared() > 1 and e.alive:
                            e.knockback_dir, e.knockback_speed, e.knockback_until = v.normalize(), 420.0, t + 0.16
        elif p.kt_q is not None:                                                   # 얼레 돌리기: 두 바퀴
            e1, a0 = p.kt_q
            u = 1.0 - max(0.0, e1 - t) / 1.5
            R = 120 + 190 * math.sin(min(1.0, u * 1.25) * math.pi / 2)
            p.kt_p = p.pos + vec2(R, 0).rotate(a0 + 760 * u)
            _kt_cut(p, t, 105, True)
            if t >= e1:
                p.kt_q = None
                p.kt_t = t
        else:
            if p.kt_to is not None:
                v = p.kt_to - p.kt_p
                s = 1500 * dt
                if v.length() <= s:
                    p.kt_p, p.kt_to, p.kt_t = vec2(p.kt_to), None, t
                    if p.kt_hit:
                        p.kt_hit = False
                        _rwf(self, 'kt_hit', p.kt_p, 0.35)
                        for e in _rw_foes(p):
                            if (e.pos - p.kt_p).length() < 62 + e.radius:
                                e.take_damage(p.damage, p)
                else:
                    p.kt_p = p.kt_p + v.normalize() * s
            elif t - p.kt_t > 1.1:                                                 # 한동안 안 쏘면 어깨 위로 돌아옴
                v = p.pos + vec2(-46, -60) - p.kt_p
                if v.length() > 6:
                    p.kt_p = p.kt_p + v * min(1.0, 5.0 * dt)
            _kt_cut(p, t, 55, False)
        ai = (not p.is_human) or getattr(p, 'net_ai', False)
        if ai and t >= getattr(p, 'kt_think', 0.0) and t >= getattr(p, 'frozen_until', 0.0):
            p.kt_think = t + 0.2
            e = _rw_near(p, 520)
            if e is not None:
                if not p.cast_skill_q(t, e.pos - p.pos):
                    p.cast_skill_e(t, e.pos - p.pos)
    return r


World.update = _kt_update
_kt_fx_prev = World.draw_skill_fx


def _kt_body(sc, c, ang, s, al=255):
    """방패연 하나 (돌아간 네모 + 가운데 구멍 + 꼬리)"""
    X = vec2(1, 0).rotate(ang)
    Y = vec2(-X.y, X.x)
    P = lambda x, y: c + X * (x * s) + Y * (y * s)
    for sg in (-1, 1):                                                             # 꼬리
        L = [P(sg * 0.6, 1.1 + 0.22 * i) + X * (math.sin(ang * 0.05 + i * 1.1 + c.x * 0.02 + c.y * 0.02) * s * 0.16) for i in range(6)]
        pygame.draw.lines(sc, (80, 200, 130) if sg < 0 else (232, 70, 80), False, L, max(2, int(s * 0.12)))
    pygame.draw.polygon(sc, (28, 30, 52), [P(-0.98, -1.2), P(0.98, -1.2), P(0.98, 1.2), P(-0.98, 1.2)])
    pygame.draw.polygon(sc, (255, 214, 90), [P(-0.86, -1.08), P(0.86, -1.08), P(0.86, 1.08), P(-0.86, 1.08)])
    pygame.draw.polygon(sc, (226, 66, 76), [P(-0.86, -1.08), P(0.86, -1.08), P(0.86, -0.72), P(-0.86, -0.72)])
    pygame.draw.circle(sc, (232, 70, 80), c, int(s * 0.46))
    pygame.draw.circle(sc, (40, 60, 130), c, int(s * 0.24))


def _kt_draw_fx(self):
    r = _kt_fx_prev(self)
    sc, now = self.screen, self.time
    for p in self.players:
        if p.archetype != 'kite' or not p.alive or 'kt_p' not in p.__dict__:
            continue
        spin, ride = p.kt_q is not None, p.kt_e is not None
        a, b = vec2(p.pos.x + 8, p.pos.y), vec2(p.kt_p)
        v = b - a
        n = vec2(-v.y, v.x).normalize() if v.length_squared() > 1 else vec2(0, 1)
        sag = (0 if spin or p.kt_to is not None else 14) + 0.02 * v.length() * math.sin(now * 6)
        L = [a + v * (i / 14.0) + vec2(0, sag * math.sin(math.pi * i / 14.0)) + n * (math.sin(now * 40 + i) * (2 if spin else 0)) for i in range(15)]
        if v.length() > 60:
            pygame.draw.lines(sc, (20, 40, 80), False, [q + vec2(0, 3) for q in L], 5)
            pygame.draw.lines(sc, (120, 220, 255) if spin else (255, 255, 255), False, L, 4 if spin else 2)
            for i in range(1, 14, 3):                                              # 유리 가루 반짝임
                if (int(now * 14) + i) % 4 == 0:
                    pygame.draw.circle(sc, (190, 246, 255), L[i], 4)
        if spin:                                                                   # 휩쓴 자리
            R = v.length()
            a0 = math.degrees(math.atan2(v.y, v.x))
            for i, k in enumerate(((255, 255, 255), (120, 220, 255), (232, 70, 80), (255, 214, 90))):       # 뒤따르는 색 띠
                P = [a + vec2(max(8, R - 24 * i), 0).rotate(a0 - 9 * j) for j in range(18 - 2 * i)]
                for j in range(len(P) - 1):
                    pygame.draw.line(sc, k, P[j], P[j + 1], max(2, int(20 * (1 - j / 18.0))))
            pygame.draw.circle(sc, (120, 220, 255), a, int(R), 3)
        ang = math.degrees(math.atan2(v.y, v.x)) + 90 if v.length() > 90 else 12 * math.sin(now * 2.4)
        sh = b + vec2(14, 34)
        pygame.draw.ellipse(sc, (10, 12, 24), (sh.x - 22, sh.y - 8, 44, 16))
        _kt_body(sc, b, ang, 34 if ride else 27)
    for f in self.__dict__.get('rw_fx', []):
        u = (now - f['t0']) / f['d']
        if not 0 <= u < 1 or not f['k'].startswith('kt_'):
            continue
        c = vec2(f['p'])
        if f['k'] == 'kt_hit':
            for i in range(3):
                pygame.draw.circle(sc, ((255, 255, 255), (120, 200, 255), (232, 70, 80))[i], c, int(20 + (62 + 16 * i) * u), max(1, int(9 * (1 - u))))
            for i in range(6):
                v = vec2(1, 0).rotate(60 * i + 15)
                pygame.draw.line(sc, (255, 255, 255), c + v * (22 + 40 * u), c + v * (36 + 62 * u), max(1, int(6 * (1 - u))))
        elif f['k'] == 'kt_cut':
            d = f['dr']
            pygame.draw.line(sc, (255, 255, 255), c - d * 46 * (1 - u), c + d * 46 * (1 - u), max(1, int(8 * (1 - u))))
        elif f['k'] == 'kt_land':
            g = 1 - (1 - u) ** 3
            for i in range(4):
                pygame.draw.circle(sc, ((255, 255, 255), (60, 110, 230), (232, 70, 80), (255, 220, 110))[i], c, int((40 + 32 * i) * g + 12), max(1, int(14 * (1 - u))))
            for i in range(14):                                                    # 바람
                v = vec2(1, 0).rotate(360.0 / 14 * i)
                n = vec2(-v.y, v.x)
                pygame.draw.lines(sc, (214, 240, 255), False, [c + v * (60 + 110 * g) + n * 14, c + v * (92 + 120 * g), c + v * (60 + 110 * g) - n * 14], max(1, int(6 * (1 - u))))
    return r


World.draw_skill_fx = _kt_draw_fx
