# ===== 밸패 14~29 =====
def _b2_after(p, mode, t, aim, n_bul, n_trap):
    a, w = p.archetype, p.world
    if a == 'zeropang' and mode == 'e':
        for tr in getattr(w, 'zeropang_traps', [])[n_trap:]:
            tr['end_time'] = t + 2.8
    elif a == 'leesin_corrupted' and mode == 'q':
        p.b2_miss = t + 1.6
    elif a == 'trapper':
        mine = [h for h in w.hazards if len(h) >= 8 and h[6] == 2 and h[7] is p]
        for h in mine[:-6]:
            w.hazards.remove(h)
    elif a == 'aoni' and mode == 'q':
        p.next_fire = max(getattr(p, 'next_fire', 0.0), t + 0.5)
    elif a == 'shironi' and mode == 'e':
        p.b2_thaw = t + 1.5
    elif a == 'toxic' and mode == 'q':
        for b in w.bullets[n_bul:]:
            if b.owner is p:
                b.vel *= 0.7
    elif a == 'aizen' and mode == 'q':
        p.speed_boost_until = max(getattr(p, 'speed_boost_until', 0.0), t + 3.0)
    elif a == 'shadow' and mode == 'e':
        p.b2_leech, p.b2_leeched = t + 4.0, []
    elif a == 'crashno' and mode == 'e':
        for e in _rw_foes(p):
            if (e.pos - p.pos).length() < 260:
                e.slow_until, e.slow_amount = max(getattr(e, 'slow_until', 0.0), t + 2.0), 0.5

def _b2_cast(mode, prev):
    def f(self, t, aim_dir):
        nb = len(self.world.bullets)
        nt = len(getattr(self.world, 'zeropang_traps', []))
        ok = prev(self, t, aim_dir)
        if ok:
            _b2_after(self, mode, t, aim_dir, nb, nt)
        return ok
    return f

Player.cast_skill_q = _b2_cast('q', Player.cast_skill_q)
Player.cast_skill_e = _b2_cast('e', Player.cast_skill_e)

_b2_take_prev = Player.take_damage

def _b2_take(self, dmg, attacker):
    before = self.hp
    r = _b2_take_prev(self, dmg, attacker)
    if attacker is not None and before - self.hp > 0 and getattr(attacker, 'team', self.team) != self.team:
        t = self.world.time
        if attacker.archetype == 'leesin_corrupted':
            attacker.b2_miss = 0.0
        if attacker.archetype == 'shadow' and t < getattr(attacker, 'b2_leech', 0.0) and self not in attacker.b2_leeched:
            attacker.b2_leeched.append(self)
            attacker.hp = min(attacker.max_hp, attacker.hp + attacker.max_hp * 0.15)
    return r

Player.take_damage = _b2_take

_b2_up_prev = World.update

def _b2_update(self, *a, **k):
    rt = list(getattr(self, 'reguard_traps', []))
    r = _b2_up_prev(self, *a, **k)
    if getattr(self, 'state', '') != 'playing':
        return r
    t = self.time
    # 리기어드 시한 트랩: 터지는 순간 끌어당김
    left = {id(x) for x in getattr(self, 'reguard_traps', [])}
    for tr in rt:
        o = tr.get('owner')
        if id(tr) not in left and o is not None:
            for e in _rw_foes(o):
                v = tr['pos'] - e.pos
                if 20 < v.length() < tr.get('radius', 140) + 120:
                    for _ in range(10):
                        nxt = e.pos + v.normalize() * min(11, v.length() / 10)
                        if self.grid.blocked(*self.grid.world_to_grid(nxt)):
                            break
                        e.pos = nxt
            _rwf(self, 'ring', tr['pos'], 0.5, r=260, c=(0, 160, 255))
    for p in self.players:
        if not p.alive:
            continue
        a_ = p.archetype
        miss = getattr(p, 'b2_miss', 0.0)
        if miss and t >= miss:
            p.b2_miss = 0.0
            p.skill_q.ready_at += 3.0
        if a_ == 'shironi' and t < getattr(p, 'b2_thaw', 0.0):
            for e in _rw_foes(p):
                e.frozen_until = min(getattr(e, 'frozen_until', 0.0), t + 0.8)
        if a_ == 'midorini':
            binds = getattr(p, 'midorini_vine_bind_targets', {})
            for e in _rw_foes(p):
                if id(e) in binds and (e.pos - p.pos).length() > 420:
                    binds.pop(id(e))
                    e.frozen_until = min(getattr(e, 'frozen_until', 0.0), t)
        if a_ == 'despair':
            ln = getattr(p, 'despair_link', None)
            if ln is not None and ln.alive:
                if t >= getattr(ln, 'bl_antiheal', 0.0):
                    ln.bl_hp = ln.hp
                ln.bl_antiheal = max(getattr(ln, 'bl_antiheal', 0.0), t + 0.2)
        if a_ == 'yoin' and t < getattr(p, 'bl_drain', 0.0):
            for b in self.bullets:
                if b.alive and getattr(b.owner, 'team', p.team) != p.team and (b.pos - p.pos).length() < p.radius + 60:
                    if getattr(b, 'hit_targets', None) is None:
                        b.hit_targets = set()
                    b.hit_targets.add(p)
    return r

World.update = _b2_update

_b2_fx_prev = World.draw_skill_fx

def _b2_draw(self):
    r = _b2_fx_prev(self)
    sc, now = self.screen, self.time
    for p in self.players:
        if not p.alive:
            continue
        if p.archetype == 'trickster':
            for m in getattr(p, 'trickster_vector_marks', []):
                c = (int(m.x), int(m.y))
                pygame.draw.circle(sc, (100, 255, 200), c, int(34 + 6 * math.sin(now * 8)), 5)
                pygame.draw.line(sc, (100, 255, 200), (c[0] - 22, c[1] - 22), (c[0] + 22, c[1] + 22), 5)
                pygame.draw.line(sc, (100, 255, 200), (c[0] + 22, c[1] - 22), (c[0] - 22, c[1] + 22), 5)
        pend = getattr(p, 'bl_pend', None)
        if pend and p.archetype == 'sans' and pend[1] == 'q' and pend[2].length_squared() > 0:
            d = pend[2].normalize()
            pygame.draw.line(sc, (255, 60, 40), (p.pos.x, p.pos.y), (p.pos.x + d.x * 1400, p.pos.y + d.y * 1400), 5)
    return r

World.draw_skill_fx = _b2_draw
