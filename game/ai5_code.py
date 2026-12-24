# ======================= V95: AI 벽 감지 =======================
# 1) 가려는 방향이 벽이면 몸통 폭을 감안해 돌아가는 길을 찾음 (오목한 벽에 끼지 않게)
# 2) 벽에 막혀 나한테 못 오는 탄은 피하지 않음
# 3) 벽 뒤 상대에게 직선 스킬을 낭비하지 않음
# 4) 체력이 적으면 가까운 벽 뒤로 숨어 시야를 끊음
_AI3_DEF['_ai5_nav'] = 1
_AI3_DEF['_ai5_blk'] = 1
_AI3_DEF['_ai5_sk'] = 1
_AI3_DEF['_ai5_cov'] = 0.0


def _walk_ok(g, ax, ay, bx, by, r=14.0):
    """몸통 폭을 감안해 a→b 로 벽에 안 걸리고 걸어갈 수 있나"""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 1.0:
        return True
    ox, oy = -dy / L * r, dx / L * r
    n = int(L / 15.0) + 1
    G = g.grid
    sx, sy = dx / n, dy / n
    x, y = ax, ay
    for _ in range(n):
        x += sx
        y += sy
        for px, py in ((x + ox, y + oy), (x - ox, y - oy)):
            gx, gy = int(px // TILE), int(py // TILE)
            if gx < 0 or gy < 0 or gx >= MAP_W or gy >= MAP_H or G[gy][gx] == 1:
                return False
    return True


def _nav_to(self, goal):
    """goal 까지 벽을 돌아가는 다음 지점"""
    w = self.world
    g = w.grid
    p = self.pos
    if _walk_ok(g, p.x, p.y, goal.x, goal.y):
        self._nv_p = None
        return goal
    t = w.time
    gc = g.world_to_grid(goal)
    c = getattr(self, "_nv_p", None)
    if c is None or c[0] != gc or t >= c[1]:
        P = g.find_path(g.world_to_grid(p), gc) or []
        c = self._nv_p = [gc, t + 0.45, P, 0]
    P = c[2]
    if not P:
        return goal
    i = min(c[3], len(P) - 1)
    while i < len(P) - 1 and (g.grid_to_world_center(*P[i]) - p).length() < TILE * 0.55:
        i += 1
    j = i
    for k in range(i + 1, min(len(P), i + 9)):
        q = g.grid_to_world_center(*P[k])
        if _walk_ok(g, p.x, p.y, q.x, q.y):
            j = k
        elif k > j + 3:
            break
    c[3] = i
    return g.grid_to_world_center(*P[j])


_bs_obj_waypoint_prev = _bs_obj_waypoint


def _bs_obj_waypoint(self, goal):
    if getattr(self.world.grid, "walls", False) and _ai3_k(self, '_ai5_nav'):
        try:
            return _nav_to(self, goal)
        except Exception:
            return goal
    return _bs_obj_waypoint_prev(self, goal)


def _nav_dir(self, iv):
    """가려는 방향 앞이 벽이면: 벽 너머로 이어지는 길이 있으면 그 길로, 없으면(막다른 곳·테두리) 벽을 타고 옆으로"""
    w = self.world
    g = w.grid
    L = iv.length()
    if L < 1e-3:
        return iv
    p = self.pos
    d = iv / L
    look = 58.0
    if _walk_ok(g, p.x, p.y, p.x + d.x * look, p.y + d.y * look):
        return iv
    t = w.time
    c = getattr(self, "_nv_d", None)
    if c is not None and t < c[0] and d.dot(c[1]) > 0.80 and (c[2] - p).length_squared() > 300 and _walk_ok(g, p.x, p.y, c[2].x, c[2].y, 11.0):
        v = c[2] - p
        return v / max(1.0, v.length()) * L
    hit = False
    goal = None
    for k in range(1, 20):
        x, y = p.x + d.x * k * TILE * 0.5, p.y + d.y * k * TILE * 0.5
        gx, gy = int(x // TILE), int(y // TILE)
        if gx < 1 or gy < 1 or gx >= MAP_W - 1 or gy >= MAP_H - 1:
            break
        if g.grid[gy][gx] == 1:
            hit = True
        elif hit:
            goal = g.grid_to_world_center(gx, gy)
            break
    if goal is not None:
        P = g.find_path(g.world_to_grid(p), g.world_to_grid(goal), 500)
        if P and (len(P) - 1) * TILE < (goal - p).length() * 2.6 + 3 * TILE:
            best = None
            for k in range(1, min(len(P), 10)):
                q = g.grid_to_world_center(*P[k])
                if _walk_ok(g, p.x, p.y, q.x, q.y, 12.0):
                    best = q
                elif best is not None:
                    break
            if best is None and len(P) > 1:
                best = g.grid_to_world_center(*P[1])
            if best is not None and (best - p).length_squared() > 100:
                self._nv_d = (t + 0.35, d, best)
                v = best - p
                return v / max(1.0, v.length()) * L
    s0 = getattr(self, "_nv_s", 1.0)
    for a in (0.6, 1.05, 1.57, 2.1):
        for s in (s0, -s0):
            ca, sa = math.cos(a * s), math.sin(a * s)
            q = vec2(d.x * ca - d.y * sa, d.x * sa + d.y * ca)
            if _walk_ok(g, p.x, p.y, p.x + q.x * look, p.y + q.y * look):
                self._nv_s = s
                return q * L
    return iv


def _w5_blocked(self, b):
    """적 탄이 벽에 막혀 나한테 못 오나 (0.1초씩 기억)"""
    w = self.world
    if not getattr(w.grid, "walls", False) or not _ai3_k(self, '_ai5_blk') or getattr(b, "bypass_terrain", False) or getattr(b, "annihilate_terrain", False):
        return False
    c = self.__dict__.setdefault("_w5_cache", {})
    t = w.time
    e = c.get(id(b))
    if e is not None and t < e[0]:
        return e[1]
    r = False
    v = b.vel
    vs = v.length_squared()
    if vs > 400.0:
        k = max(0.0, min(1.2, (self.pos - b.pos).dot(v) / vs))
        L = math.sqrt(vs) * k
        n = int(L / 20.0) + 1
        G = w.grid.grid
        for i in range(1, n + 1):
            x, y = b.pos.x + v.x * k * i / n, b.pos.y + v.y * k * i / n
            gx, gy = int(x // TILE), int(y // TILE)
            if gx < 0 or gy < 0 or gx >= MAP_W or gy >= MAP_H or G[gy][gx] == 1:
                r = True
                break
    if len(c) > 160:
        c.clear()
    c[id(b)] = (t + 0.1, r)
    return r


def _w5_cover(self, foe):
    """체력이 적을 때: 상대 시야가 끊기는 가장 가까운 자리 (없으면 None)"""
    w = self.world
    g = w.grid
    t = w.time
    c = getattr(self, "_w5_cv", None)
    if c is not None and t < c[0]:
        return c[1]
    p, e = self.pos, foe.pos
    best, bs = None, 1e9
    for r in (75.0, 140.0, 215.0, 300.0):
        for i in range(12):
            a = i * math.tau / 12
            x, y = p.x + math.cos(a) * r, p.y + math.sin(a) * r
            gx, gy = int(x // TILE), int(y // TILE)
            if gx < 1 or gy < 1 or gx >= MAP_W - 1 or gy >= MAP_H - 1 or g.grid[gy][gx] == 1:
                continue
            if (e.x - x) ** 2 + (e.y - y) ** 2 < 140 ** 2 or g.los((x, y), (e.x, e.y)) or not _walk_ok(g, p.x, p.y, x, y):
                continue
            if t >= w.gas_start and math.hypot(x - WIDTH / 2, y - HEIGHT / 2) > w.gas_radius * 0.85:
                continue
            s = r - 0.25 * math.hypot(e.x - x, e.y - y)
            if s < bs:
                bs, best = s, vec2(x, y)
        if best is not None:
            break
    self._w5_cv = (t + 0.3, best)
    return best


def _w5_steer(self, iv):
    """계획을 짜기 전에 '가려는 방향'을 벽 상황에 맞게 고침"""
    w = self.world
    if not getattr(w.grid, "walls", False):
        return iv
    try:
        k = float(_ai3_k(self, '_ai5_cov') or 0.0)
        if k and self.hp < self.max_hp * 0.38 and getattr(w, "mode", "") != "yujunball":
            foe = _ai3_foe(self)
            if foe is not None and foe.hp > float(getattr(self, "damage", 100)) * 1.6 and w.grid.los((self.pos.x, self.pos.y), (foe.pos.x, foe.pos.y)):
                q = _w5_cover(self, foe)
                if q is not None:
                    v = q - self.pos
                    if v.length_squared() > 1:
                        n = iv.normalize() if iv.length_squared() > 1e-6 else vec2(0, 0)
                        iv = n * (1.0 - k) + v.normalize() * k
        if _ai3_k(self, '_ai5_nav'):
            iv = _nav_dir(self, iv)
    except Exception:
        pass
    return iv


_W5_PASS = ("charger", "gojo", "gojo_shibuya", "villain", "saitama")                              # 벽을 통과하거나 넘어가는 직선 스킬


def _w5_cast(prev, i):
    def f(self, t, aim_dir, *a, **k):
        w = self.world
        try:
            if getattr(w.grid, "walls", False) and _ai3_is_ai(self) and _ai3_k(self, '_ai5_sk') and self.archetype not in _W5_PASS:
                d = _SU.get(self.archetype) or {}
                r = (d.get('r') or [None, None])[i]
                kd = (d.get('i') or [None, None])[i]
                if r and r[0] == 'l' and kd in ('attack', 'shot', 'aoe', 'stun', 'cc', 'pull'):
                    tg = getattr(self, "target", None)
                    if tg is not None and tg.alive and not w.grid.los((self.pos.x, self.pos.y), (tg.pos.x, tg.pos.y)):
                        return False
        except Exception:
            pass
        return prev(self, t, aim_dir, *a, **k)
    return f


Player.cast_skill_q = _w5_cast(Player.cast_skill_q, 0)
Player.cast_skill_e = _w5_cast(Player.cast_skill_e, 1)
