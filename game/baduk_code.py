# ===== V125 신캐 바둑기사: 평타가 떨어진 자리에 바둑돌이 남고, 돌로 에워싼 땅을 '집'으로 만들어 터뜨림 =====
_BD_LIFE, _BD_MAX = 13.0, 9


def _bd_put(p, q):
    """바둑돌 하나를 바닥에 놓음 (흑백 번갈아)"""
    w = p.world
    q = vec2(max(70, min(WIDTH - 70, q.x)), max(70, min(HEIGHT - 70, q.y)))
    L = p.__dict__.setdefault('bd_st', [])
    n = p.bd_n = getattr(p, 'bd_n', 0) + 1
    L.append([q, w.time, n % 2])
    del L[:-_BD_MAX]


def _bd_hull(L):
    """돌들을 바깥으로 둘러싼 다각형 (반시계). 3개 미만이면 빈 목록"""
    P = sorted((round(s[0].x, 3), round(s[0].y, 3)) for s in L)
    if len(P) < 3:
        return []

    def half(Q):
        h = []
        for c in Q:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(c)
        return h[:-1]
    H = half(P) + half(P[::-1])
    return H if len(H) >= 3 else []


def _bd_in(H, q, pad=0.0):
    """q 가 다각형 안(또는 테두리에서 pad 안쪽)인지"""
    if not H:
        return False
    for i, a in enumerate(H):
        b = H[(i + 1) % len(H)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ex, ey) or 1.0
        if (ex * (q.y - a[1]) - ey * (q.x - a[0])) / L < -pad:
            return False
    return True


def _bd_area(H):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(H, H[1:] + H[:1]))) / 2.0


def _bd_cast(mode, prev):
    def f(self, t, aim_dir):
        if self.archetype != 'baduk':
            return prev(self, t, aim_dir)
        sk = self.skill_q if mode == 'q' else self.skill_e
        if not sk.can_use(t) or _rw_blocked(self, t):
            return False
        w = self.world
        if mode == 'q':
            tg = _rw_near(self, 560)
            if tg is None:
                return False
            c = vec2(tg.pos) + getattr(tg, 'vel', vec2()) * 0.18
            d = _rw_dir(self, tg)
            w.__dict__.setdefault('bd_drop', []).extend([self, c + d.rotate(60 + 120 * i) * 165, t + 0.34 + 0.09 * i] for i in range(3))
            _rwf(w, 'banner', self.pos, 1.0, txt='착수', c=(235, 240, 255))
        else:
            H = _bd_hull(getattr(self, 'bd_st', []))
            if not H:
                if self.is_human and not getattr(self, 'net_ai', False) and t >= getattr(self, 'bd_tip', 0.0):
                    self.bd_tip = t + 1.5
                    _rwf(w, 'banner', self.pos, 1.0, txt='돌이 3개 필요해요', c=(200, 210, 240))
                return False
            ai = (not self.is_human) or getattr(self, 'net_ai', False)
            if ai and not any(_bd_in(H, e.pos, 6) for e in _rw_foes(self)):
                return False
            self.bd_e = {'t': t + 0.55, 'H': H, 'n': len(self.bd_st)}
            _rwf(w, 'bd_grid', self.pos, 0.55, H=H)
            _rwf(w, 'banner', self.pos, 1.2, txt='계가!!', c=(255, 226, 130))
        sk.ready_at = t + sk.cooldown
        return True
    return f


Player.cast_skill_q = _bd_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _bd_cast('e', Player.cast_skill_e)
_bd_take_prev = Player.take_damage


def _bd_take(self, dmg, attacker):
    """단수: 돌에 에워싸인 적은 바둑기사에게 20% 더 아프게 맞음"""
    if attacker is not None and attacker is not self and getattr(attacker, 'archetype', '') == 'baduk' and _bd_in(_bd_hull(getattr(attacker, 'bd_st', [])), self.pos):
        dmg *= 1.2
    return _bd_take_prev(self, dmg, attacker)


Player.take_damage = _bd_take
_bd_up_prev = World.update


def _bd_update(self, *a, **k):
    B = [(b, vec2(b.pos)) for b in self.bullets if getattr(getattr(b, 'owner', None), 'archetype', '') == 'baduk' and b.alive]
    r = _bd_up_prev(self, *a, **k)
    if getattr(self, 'state', '') != 'playing':
        return r
    t = self.time
    if B:
        live = {id(b) for b in self.bullets if b.alive}
        for b, q in B:                                                            # 맞거나 다 날아간 자리에 돌이 남음
            if id(b) not in live and b.owner.alive:
                _bd_put(b.owner, vec2(b.pos) if (b.pos - q).length() < 60 else q)
    D = self.__dict__.get('bd_drop')
    if D:
        for d in [x for x in D if t >= x[2]]:
            p, q = d[0], d[1]
            if p.alive:
                _bd_put(p, q)
                _rwf(self, 'bd_slam', p.bd_st[-1][0], 0.45)
                for e in _rw_foes(p):
                    if (e.pos - q).length() < 84 + e.radius:
                        e.take_damage(195, p)
        self.bd_drop = [x for x in D if t < x[2]]
    for p in self.players:
        if p.archetype != 'baduk':
            continue
        if 'bd_e' not in p.__dict__:
            p.bd_e = None
        L = p.__dict__.setdefault('bd_st', [])
        if not p.alive:
            p.bd_st, p.bd_e = [], None
            continue
        if L and t - L[0][1] > _BD_LIFE:
            p.bd_st = [s for s in L if t - s[1] <= _BD_LIFE]
        g = p.bd_e
        if g and t >= g['t']:
            p.bd_e = None
            hit = 0
            for e in _rw_foes(p):
                if _bd_in(g['H'], e.pos, 14):
                    hit += 1
                    e.take_damage(290 + 45 * g['n'], p)
                    e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 2.0), 0.5
            _rwf(self, 'bd_house', p.pos, 0.95, H=g['H'], n=max(1, int(_bd_area(g['H']) / 3600.0)), hit=hit)
            p.bd_st = []
            if hasattr(self, 'trigger_shake'):
                self.trigger_shake(16 if hit else 7, 0.35)
        ai = (not p.is_human) or getattr(p, 'net_ai', False)
        if ai and t >= getattr(p, 'bd_think', 0.0) and t >= getattr(p, 'frozen_until', 0.0):
            p.bd_think = t + 0.2
            e = _rw_near(p, 560)
            if e is not None:
                if not p.cast_skill_e(t, e.pos - p.pos):
                    p.cast_skill_q(t, e.pos - p.pos)
    return r


World.update = _bd_update


def _bd_stone(sc, x, y, s, white, a=255):
    """윤기 나는 바둑돌"""
    x, y, s = int(x), int(y), int(max(3, s))
    c, hi, ed = ((246, 246, 250), (255, 255, 255), (150, 158, 184)) if white else ((30, 30, 42), (150, 160, 190), (120, 150, 220))
    pygame.draw.ellipse(sc, (6, 8, 16), (x - s, y - s * 0.45 + 5, s * 2, s * 1.35))
    pygame.draw.ellipse(sc, ed, (x - s - 2, y - s * 0.72 - 2, s * 2 + 4, s * 1.44 + 4))
    pygame.draw.ellipse(sc, c, (x - s, y - s * 0.72, s * 2, s * 1.44))
    pygame.draw.ellipse(sc, hi, (x - s * 0.55, y - s * 0.5, s * 0.7, s * 0.34))


def _bd_lines(sc, H, step, col, w, f=1.0):
    """다각형 안에만 바둑판 줄을 그음. f = 줄이 그어진 정도 0~1. 교차점 목록을 돌려줌"""
    xs, ys = [q[0] for q in H], [q[1] for q in H]
    E = list(zip(H, H[1:] + H[:1]))

    def cut(k, v):                                                                # k=0: x=v 세로줄, 1: y=v 가로줄
        o = 1 - k
        c = [a[o] + (b[o] - a[o]) * (v - a[k]) / (b[k] - a[k]) for a, b in E if (a[k] - v) * (b[k] - v) < 0]
        return (min(c), max(c)) if len(c) >= 2 else None
    X = range(int(min(xs) // step + 1) * step, int(max(xs)) + 1, step)
    Y = range(int(min(ys) // step + 1) * step, int(max(ys)) + 1, step)
    for v in X:
        c = cut(0, v)
        if c:
            pygame.draw.line(sc, col, (v, c[0]), (v, c[0] + (c[1] - c[0]) * f), w)
    R = {}
    for v in Y:
        c = cut(1, v)
        if c:
            R[v] = c
            pygame.draw.line(sc, col, (c[0], v), (c[0] + (c[1] - c[0]) * f, v), w)
    return [(x, y) for y, c in R.items() for x in X if c[0] < x < c[1]]


_bd_fx_prev = World.draw_skill_fx


def _bd_poly(sc, H, col, al):
    x0, y0 = int(min(q[0] for q in H)), int(min(q[1] for q in H))
    W, h = int(max(q[0] for q in H)) - x0 + 2, int(max(q[1] for q in H)) - y0 + 2
    if W < 3 or h < 3:
        return
    m = pygame.Surface((W, h))
    m.set_colorkey((0, 0, 0))
    m.set_alpha(al)
    pygame.draw.polygon(m, col, [(q[0] - x0, q[1] - y0) for q in H])
    sc.blit(m, (x0, y0))


def _bd_draw_fx(self):
    r = _bd_fx_prev(self)
    sc, now = self.screen, self.time
    for p in self.players:
        if p.archetype != 'baduk' or not p.alive:
            continue
        L = p.__dict__.get('bd_st') or []
        H = _bd_hull(L)
        if H:                                                                     # 지금 에워싼 땅
            _bd_poly(sc, H, (90, 150, 255) if p.team == 0 else (255, 110, 110), 38)
            pygame.draw.polygon(sc, (150, 190, 255) if p.team == 0 else (255, 160, 160), H, 3)
        for q, t0, wh in L:
            left = _BD_LIFE - (now - t0)
            if left < 2.0 and int(now * 8) % 2:
                continue
            u = min(1.0, (now - t0) / 0.18)
            _bd_stone(sc, q.x, q.y - 40 * (1 - u), 17 + 8 * (1 - u), wh)
    for d in self.__dict__.get('bd_drop') or []:                                    # 떨어지는 돌
        u = max(0.0, 1 - (d[2] - now) / 0.5)
        pygame.draw.circle(sc, (255, 255, 255), d[1], 84, 3)
        pygame.draw.circle(sc, (150, 190, 255), d[1], int(84 * (1 - u * 0.75)) + 2, 3)
        _bd_stone(sc, d[1].x, d[1].y - 420 * (1 - u) ** 1.6, 40 - 12 * u, id(d) % 2)
    for f in self.__dict__.get('rw_fx', []):
        u = (now - f['t0']) / f['d']
        if not 0 <= u < 1:
            continue
        if f['k'] == 'bd_grid':                                                   # 줄이 그어지며 예고
            _bd_poly(sc, f['H'], (255, 206, 110), int(50 + 90 * u))
            _bd_lines(sc, f['H'], 60, (255, 240, 200), 3, min(1.0, u * 1.25))
            pygame.draw.polygon(sc, (255, 236, 170), f['H'], 6)
        elif f['k'] == 'bd_slam':
            x, y = f['p']
            for k in range(3):
                pygame.draw.circle(sc, (240, 246, 255) if k % 2 == 0 else (120, 170, 255), (x, y), int(30 + (90 + 34 * k) * u), max(1, int(9 * (1 - u))))
            for k in range(8):
                v = vec2(1, 0).rotate(k * 45 + 20)
                pygame.draw.line(sc, (255, 255, 255), (x + v.x * (30 + 70 * u), y + v.y * (30 + 70 * u)), (x + v.x * (46 + 110 * u), y + v.y * (46 + 110 * u)), max(1, int(6 * (1 - u))))
        elif f['k'] == 'bd_house':                                                # 땅이 집으로 바뀌며 돌이 솟음
            H = f['H']
            cx, cy = sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H)
            if u < 0.85:
                _bd_poly(sc, H, (255, 250, 230) if u < 0.12 else (214, 160, 84), int(230 * (1 - u / 0.85)))
                P = _bd_lines(sc, H, 60, (90, 56, 24), 3)
                for i, (x, y) in enumerate(P[:70]):
                    v = max(0.0, min(1.0, (u - 0.25 * math.hypot(x - cx, y - cy) / 420.0) * 3.2))
                    if 0 < v:
                        _bd_stone(sc, x, y - 70 * math.sin(v * math.pi), 23 * min(1.0, v * 3) * (1 - max(0.0, u - 0.6) / 0.25 if u > 0.6 else 1), (i + int(y // 60)) % 2)
            for k in range(3):
                g = 1.0 + u * (0.10 + 0.12 * k)
                pygame.draw.polygon(sc, (255, 236, 170) if k % 2 == 0 else (255, 180, 70), [(cx + (q[0] - cx) * g, cy + (q[1] - cy) * g) for q in H], max(1, int(12 * (1 - u))))
            im = _ui_font_big(int(110 if u > 0.08 else 150)).render('%d집!' % f['n'], True, (255, 236, 150))
            sh = _ui_font_big(int(110 if u > 0.08 else 150)).render('%d집!' % f['n'], True, (60, 24, 0))
            q = im.get_rect(center=(int(cx), int(cy - 60 * u)))
            for o in ((-5, 0), (5, 0), (0, -5), (0, 6)):
                sc.blit(sh, q.move(o))
            sc.blit(im, q)
    return r


World.draw_skill_fx = _bd_draw_fx
