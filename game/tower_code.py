# ======================= V110: 도전의 탑 (이길 때마다 능력을 하나 골라 강해지는 혼자 모드) =======================
# 저장: progress.json (탑 기록 · 이어하기). 온라인/랭킹전에는 쓰이지 않음 (_tw 가 붙은 선수에게만 동작)
_PG = [None]


def _pg_load():
    if _PG[0] is None:
        d = {}
        try:
            with open(os.path.join(BASE_DIR, "progress.json"), encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            d = {}
        _PG[0] = d if isinstance(d, dict) else {}
    return _PG[0]


def _pg_save():
    try:
        p = os.path.join(BASE_DIR, "progress.json")
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            json.dump(_pg_load(), f, ensure_ascii=False)
        os.replace(p + ".tmp", p)
    except Exception:
        pass


def _pg_clean(s):
    """백업 코드 안의 진행 기록을 게임이 쓰는 모양으로 다시 만듦 (진행 중인 도전은 옮기지 않음)"""
    t = s.get("tower") if isinstance(s.get("tower"), dict) else {}
    by = t.get("by") if isinstance(t.get("by"), dict) else {}
    return {"tower": {"best": _bk_int(t.get("best"), 0, 999, 0), "clears": _bk_int(t.get("clears"), 0, 10 ** 5, 0), "tries": _bk_int(t.get("tries"), 0, 10 ** 6, 0), "day": {"d": str(t["day"].get("d"))[:8], "best": _bk_int(t["day"].get("best"), 0, 999, 0), "n": _bk_int(t["day"].get("n"), 0, 9999, 0)} if isinstance(t.get("day"), dict) else {},
                      "by": {k: _bk_int(v, 0, 999, 0) for k, v in by.items() if k in BRAWLER_KO_NAME}}}


# id: (이름, 설명 f(레벨), 등급 0 일반 1 희귀 2 전설, 최대 레벨, 색)
_TW_AUG = {
    "power": ("힘", lambda n: "피해 +%d%%" % (12 * n), 0, 5, (236, 92, 84)),
    "vital": ("강인함", lambda n: "최대 체력 +%d%%" % (18 * n), 0, 5, (92, 200, 110)),
    "haste": ("연사", lambda n: "공격 속도 +%d%%" % (14 * n), 0, 4, (246, 170, 60)),
    "swift": ("질주", lambda n: "이동 속도 +%d%%" % (10 * n), 0, 3, (90, 190, 250)),
    "focus": ("집중", lambda n: "스킬 쿨타임 -%d%%" % round(100 * (1 - 0.87 ** n)), 0, 4, (150, 120, 250)),
    "reach": ("긴 팔", lambda n: "사거리 +%d%%" % (12 * n), 0, 3, (110, 160, 230)),
    "guard": ("단단함", lambda n: "받는 피해 -%d%%" % round(100 * (1 - 0.9 ** n)), 0, 4, (150, 160, 184)),
    "regen": ("재생", lambda n: "3초 안 맞으면 1초마다 체력 %d%% 회복" % (3 * n), 0, 3, (70, 206, 150)),
    "vamp": ("흡혈", lambda n: "준 피해의 %d%%만큼 회복" % (10 * n), 1, 3, (206, 50, 84)),
    "frost": ("서리 탄", lambda n: "평타에 맞은 적 %d%% 느려짐" % (18 + 10 * n), 1, 3, (130, 214, 255)),
    "burn": ("불씨", lambda n: "평타에 맞은 적이 3초 동안 불탐 (평타의 %d%%)" % (35 * n), 1, 3, (255, 128, 50)),
    "thorn": ("가시 갑옷", lambda n: "받은 피해의 %d%%를 돌려줌" % (25 * n), 1, 3, (160, 190, 90)),
    "berserk": ("벼랑 끝", lambda n: "내 체력 40%% 아래면 피해 +%d%%" % (35 * n), 1, 2, (230, 60, 60)),
    "combo": ("연계", lambda n: "스킬을 쓰고 3초 동안 피해 +%d%%" % (28 * n), 1, 3, (190, 110, 240)),
    "shield": ("보호막", lambda n: "층마다 최대 체력 %d%% 보호막으로 시작" % (25 * n), 1, 3, (90, 170, 255)),
    "hunter": ("선제공격", lambda n: "체력 70%% 넘는 적에게 피해 +%d%%" % (25 * n), 1, 3, (240, 190, 80)),
    "blades": ("회전 칼날", lambda n: "칼날 %d개가 내 주위를 돎" % (n + 1), 2, 3, (220, 226, 240)),
    "split": ("갈래 탄", lambda n: "평타마다 양옆으로 탄이 더 나감 (피해 %d%%)" % (25 + 15 * n), 2, 2, (250, 220, 90)),
    "bolt": ("번개 사슬", lambda n: "평타 4번 맞힐 때마다 번개 (피해 %d%%)" % (70 + 50 * n), 2, 3, (255, 236, 96)),
    "revive": ("불사조", lambda n: "쓰러지면 체력 45%로 한 번 부활", 2, 1, (255, 150, 60)),
    "exec": ("처형", lambda n: "체력 %d%% 아래로 떨어진 적은 즉시 쓰러짐" % (8 + 5 * n), 2, 2, (130, 30, 50)),
    "drone": ("드론", lambda n: "드론 %d대가 따라다니며 자동 사격" % n, 2, 2, (90, 220, 220)),
    "giant": ("거인", lambda n: "최대 체력 +60%, 몸이 커지고 조금 느려짐", 2, 1, (180, 130, 90)),
    "glass": ("유리 대포", lambda n: "피해 +50%, 최대 체력 -25%", 2, 1, (240, 130, 210)),
}
_TW_RAR = (("일반", (120, 136, 176)), ("희귀", (86, 140, 255)), ("전설", (255, 186, 66)))
_TW_TOP = 15                      # 이 층을 이기면 탑 정복. 그 뒤로는 끝없이


def _tw_rate(id_, n):
    """붙일 때 한 번 적용되는 능력치"""


def _tw_apply(p, augs, fresh=True):
    """선수에게 능력을 붙임 (층마다 새 선수라서 한 번만 부름)"""
    p._tw = dict(augs)
    g = p._tw.get
    p._tw_dm = 1.0 + 0.12 * g("power", 0) + (0.5 if g("glass") else 0.0)
    hp = (1.0 + 0.18 * g("vital", 0)) * (1.6 if g("giant") else 1.0) * (0.75 if g("glass") else 1.0)
    p.max_hp = float(p.max_hp) * hp
    p.hp = p.max_hp
    p._orb_fr = getattr(p, "_orb_fr", 1.0) * (1.0 + 0.14 * g("haste", 0))
    p._orb_sp = getattr(p, "_orb_sp", 1.0) * (1.0 + 0.10 * g("swift", 0)) * (0.93 if g("giant") else 1.0)
    p._orb_rg = getattr(p, "_orb_rg", 1.0) * (1.0 + 0.12 * g("reach", 0))
    if g("giant"):
        p.radius = p.radius * 1.35
    f = 0.87 ** g("focus", 0)
    if f < 1.0:
        for s in {id(x): x for x in (getattr(p, "skill_q", None), getattr(p, "skill_e", None), getattr(p, "skill", None)) if x is not None}.values():
            if getattr(s, "cooldown", 0):
                s.cooldown = max(0.5, s.cooldown * f)
    p._tw_sh = p._tw_sh0 = 0.25 * g("shield", 0) * p.max_hp
    p._tw_rev = 1 if g("revive") else 0
    p._tw_hits = 0
    p._tw_ht = -9.0
    p._tw_sk = -9.0


def _tw_foes(p):
    return [e for e in p.world.players if e.alive and e.team != p.team and e.archetype not in ("heist_safe", "sandbag")]


def _tw_main(p):
    """본체인지 (소환수·포탑 제외)"""
    return p.archetype not in ("heist_safe", "sandbag", "bruiser_turret", "zeropang_summon", "infinity_drone")


def _tw_hit(p, e, dmg):
    """능력으로 주는 피해: 다른 능력을 다시 부르지 않음"""
    w = p.world
    old = getattr(w, "_tw_in", False)
    w._tw_in = True
    try:
        e.take_damage(dmg, p)
    finally:
        w._tw_in = old


def _tw_bolt(p, e, lv):
    w = p.world
    d = float(p.damage) * (0.7 + 0.5 * lv)
    a, seen = p.pos.copy(), set()
    tg = e
    for _ in range(3):
        if tg is None:
            break
        seen.add(id(tg))
        w.__dict__.setdefault("_tw_fx", []).append(("bolt", a, tg.pos.copy(), w.time, 0.28))
        a = tg.pos.copy()
        _tw_hit(p, tg, d)
        d *= 0.7
        L = [x for x in _tw_foes(p) if id(x) not in seen and (x.pos - a).length() < 420]
        tg = min(L, key=lambda x: (x.pos - a).length_squared()) if L else None
    _sfx("crit", 0.6, p.pos, w)


_tw_take_prev = Player.take_damage


def _tw_take(self, dmg, attacker):
    b = self.__dict__.get("_tw")
    a = attacker.__dict__.get("_tw") if attacker is not None and attacker is not self else None
    if (a is None and b is None) or not dmg or dmg <= 0 or not self.alive:
        return _tw_take_prev(self, dmg, attacker)
    w = self.world
    t = w.time
    proc = not getattr(w, "_tw_in", False)
    t_ = t - w.__dict__.get("_tw_t0", 0.0)                                    # 보스 러시는 보스마다 새로 셈
    if t_ > 80.0 and attacker is not None:                                     # 오래 끌면 서로 피해가 점점 커짐
        dmg *= 1.0 + (t_ - 80.0) / 20.0
    if a is not None:
        dmg *= getattr(attacker, "_tw_dm", 1.0)
        if a.get("berserk") and attacker.hp < attacker.max_hp * 0.4:
            dmg *= 1.0 + 0.35 * a["berserk"]
        if a.get("combo") and t - getattr(attacker, "_tw_sk", -9.0) < 3.0:
            dmg *= 1.0 + 0.28 * a["combo"]
        if a.get("hunter") and self.hp > self.max_hp * 0.7:
            dmg *= 1.0 + 0.25 * a["hunter"]
    if b is not None:
        if b.get("guard"):
            dmg *= 0.9 ** b["guard"]
        self._tw_ht = t
        sh = getattr(self, "_tw_sh", 0.0)
        if sh > 0:
            use = min(sh, dmg)
            self._tw_sh = sh - use
            dmg -= use
            if self._tw_sh <= 0:
                _nfx(w, "ring", self.pos.copy(), 0.4, r0=20, r1=90, c=(120, 190, 255))
            if dmg <= 0:
                return 0.0
    hp0 = self.hp
    r = _tw_take_prev(self, dmg, attacker)
    lost = hp0 - max(0.0, self.hp)
    if lost <= 0 or not proc:
        return r
    if a is not None and attacker.alive:
        if a.get("vamp"):
            attacker.hp = min(attacker.max_hp, attacker.hp + lost * 0.10 * a["vamp"])
        jb = getattr(self, "_jc_b", None)
        if getattr(attacker, "_jc_in", False) or (jb is not None and jb[0] is attacker and jb[1] == t):      # 평타로 맞은 것
            if self.alive:
                if a.get("frost"):
                    self.slow_until = max(getattr(self, "slow_until", 0.0), t + 1.0)
                    self.slow_amount = max(getattr(self, "slow_amount", 0.0) if t < getattr(self, "slow_until", 0.0) else 0.0, 0.18 + 0.10 * a["frost"])
                if a.get("burn"):
                    o = getattr(self, "_tw_burn", None)
                    self._tw_burn = (t + 3.0, lost * 0.35 * a["burn"] / 6.0, attacker, o[3] if o is not None else t + 0.5)
            if a.get("bolt"):
                attacker._tw_hits = getattr(attacker, "_tw_hits", 0) + 1
                if attacker._tw_hits >= 4:
                    attacker._tw_hits = 0
                    if self.alive:
                        _tw_bolt(attacker, self, a["bolt"])
        if a.get("exec") and self.alive and 0 < self.hp < self.max_hp * (0.08 + 0.05 * a["exec"]):
            w.damage_texts.append([self.pos.copy() + vec2(0, -50), "처형!", (255, 90, 110), 1.2])
            _nfx(w, "ring", self.pos.copy(), 0.4, r0=10, r1=120, c=(255, 60, 90))
            _tw_hit(attacker, self, self.hp * 3 + 500)
    if b is not None and b.get("thorn") and attacker is not None and attacker is not self and attacker.alive and attacker.team != self.team:
        _tw_hit(self, attacker, min(lost * 0.25 * b["thorn"], attacker.max_hp * 0.10))
    return r


Player.take_damage = _tw_take
_tw_die_prev = Player.die


def _tw_die(self, attacker):
    if self.__dict__.get("_tw_rev", 0) > 0:
        self._tw_rev -= 1
        w = self.world
        self.alive = True
        self.hp = self.max_hp * 0.45
        self.shield_until = max(getattr(self, "shield_until", 0.0), w.time + 1.5)
        w.damage_texts.append([self.pos.copy() + vec2(0, -60), "불사조!", (255, 170, 70), 1.8])
        for r1 in (120, 200, 280):
            _nfx(w, "ring", self.pos.copy(), 0.6, r0=20, r1=r1, c=(255, 150, 60))
        for e in _tw_foes(self):
            d = e.pos - self.pos
            if 1 < d.length() < 280:
                e.vel += d.normalize() * 700
        _sfx("hyper", 1.0)
        return
    return _tw_die_prev(self, attacker)


Player.die = _tw_die
_tw_fire_prev = Player.fire


def _tw_fire(self, t, aim_dir, *a, **k):
    sp = self.__dict__.get("_tw")
    if not sp or not sp.get("split"):
        return _tw_fire_prev(self, t, aim_dir, *a, **k)
    w = self.world
    n0 = len(w.bullets)
    r = _tw_fire_prev(self, t, aim_dir, *a, **k)
    try:
        new = [b for b in w.bullets[n0:] if b.owner is self and b.vel.length_squared() > 1]
        if new:
            import copy as _cp
            b = new[len(new) // 2]
            for sg in (-1, 1):
                c = _cp.copy(b)
                c.vel = b.vel.rotate(13 * sg)
                c.vel_init = vec2(c.vel)
                c.pos = vec2(b.pos)
                c.origin = vec2(b.origin)
                c.hit_targets = set()
                c.damage = b.damage * (0.25 + 0.15 * sp["split"])
                w.bullets.append(c)
    except Exception:
        pass
    return r


Player.fire = _tw_fire


def _tw_tick(w, dt):
    t = w.time
    for p in list(w.players):
        bn = p.__dict__.get("_tw_burn")
        if bn is not None and p.alive:
            if t >= bn[3]:
                p._tw_burn = bn[:3] + (t + 0.5,)
                if bn[2].alive:
                    _tw_hit(bn[2], p, bn[1])
                w.skill_fx.append([p.pos + vec2(random.uniform(-12, 12), random.uniform(-16, 6)), 0.0, 11.0, (255, 130, 40), 0.35])
            if t >= bn[0]:
                p._tw_burn = None
        a = p.__dict__.get("_tw")
        if not a or not p.alive:
            continue
        rd = max(getattr(s, "ready_at", 0.0) for s in (p.skill_q, p.skill_e)) if getattr(p, "skill_q", None) is not None and getattr(p, "skill_e", None) is not None else 0.0
        if rd > getattr(p, "_tw_rd", 0.0) + 0.3 and t > 0.2:
            p._tw_sk = t
        p._tw_rd = rd
        if a.get("regen") and t - getattr(p, "_tw_ht", -9.0) > 3.0 and p.hp < p.max_hp:
            p.hp = min(p.max_hp, p.hp + p.max_hp * 0.03 * a["regen"] * dt)
        if a.get("blades"):
            n = a["blades"] + 1
            hit = p.__dict__.setdefault("_tw_bl", {})
            for i in range(n):
                q = p.pos + vec2(1, 0).rotate(math.degrees(t * 3.4) + 360.0 * i / n) * 92
                for e in _tw_foes(p):
                    if (e.pos - q).length_squared() < (e.radius + 20) ** 2 and t >= hit.get(w.players.index(e), 0.0):
                        hit[w.players.index(e)] = t + 0.45
                        _tw_hit(p, e, float(p.damage) * 0.35 + e.max_hp * 0.01)
                        w.skill_fx.append([vec2(e.pos), 0.0, 20.0, (230, 236, 255), 0.18])
        for i in range(a.get("drone", 0)):
            nx = p.__dict__.setdefault("_tw_dr", {})
            if t >= nx.get(i, 1.0 + 0.6 * i):
                q = p.pos + vec2(-34 if i == 0 else 34, -46)
                L = [e for e in _tw_foes(p) if (e.pos - q).length() < 620]
                if L:
                    e = min(L, key=lambda x: (x.pos - q).length_squared())
                    d = e.pos + e.vel * 0.18 - q
                    if d.length_squared() > 1:
                        nx[i] = t + 1.3
                        b = Bullet(p, q, d.normalize() * 620, float(p.damage) * 0.45, radius=6, life=1.4, max_dist=700)
                        b.color_override = (110, 240, 240)
                        w.bullets.append(b)


_tw_up_prev = World.update


def _tw_update(self, dt):
    r = _tw_up_prev(self, dt)
    if self.__dict__.get("_tw_on") and self.state == "playing":
        _tw_tick(self, dt)
    return r


World.update = _tw_update
_tw_nfx_prev = _nfx_draw


def _nfx_draw(w):
    _tw_nfx_prev(w)
    if not w.__dict__.get("_tw_on"):
        return
    sc, t = w.screen, w.time
    for p in w.players:
        a = p.__dict__.get("_tw")
        if not a or not p.alive:
            continue
        x, y = int(p.pos.x), int(p.pos.y)
        if getattr(p, "_tw_sh", 0) > 0:
            R = int(p.radius + 15)
            pygame.draw.circle(sc, (130, 196, 255), (x, y), R, 2 + int(4 * p._tw_sh / max(1.0, p._tw_sh0)))
        if a.get("blades"):
            n = a["blades"] + 1
            for i in range(n):
                an = math.degrees(t * 3.4) + 360.0 * i / n
                q = p.pos + vec2(1, 0).rotate(an) * 92
                f, s = vec2(1, 0).rotate(an + 90), vec2(1, 0).rotate(an)
                pts = [q + f * 26, q + s * 9, q - f * 20, q - s * 9]
                pygame.draw.polygon(sc, (232, 238, 252), pts)
                pygame.draw.polygon(sc, (120, 140, 190) if p.team == 0 else (200, 110, 120), pts, 2)
        for i in range(a.get("drone", 0)):
            q = p.pos + vec2(-34 if i == 0 else 34, -46 + math.sin(t * 4 + i * 2) * 5)
            pygame.draw.circle(sc, (24, 40, 60), q, 12)
            pygame.draw.circle(sc, (100, 230, 230), q, 10, 3)
            pygame.draw.circle(sc, (230, 255, 255), q, 3)
    fx = w.__dict__.get("_tw_fx")
    if fx:
        w._tw_fx = fx = [f for f in fx if t - f[3] < f[4]]
        for _k, a, b, t0, d in fx:
            u = 1.0 - (t - t0) / d
            R = random.Random(int(t0 * 1000) + int(u * 5))
            n = max(3, int((b - a).length() / 40))
            v = b - a
            nm = vec2(-v.y, v.x)
            nm = nm.normalize() if nm.length_squared() > 0 else vec2(0, 1)
            pts = [a + v * (i / n) + nm * (0 if i in (0, n) else R.uniform(-18, 18)) for i in range(n + 1)]
            pygame.draw.lines(sc, (255, 226, 90), False, pts, max(2, int(9 * u)))
            pygame.draw.lines(sc, (255, 255, 240), False, pts, max(1, int(4 * u)))


# ---------------- 능력 그림 ----------------
def _tw_icon(surf, k, c, r):
    """능력 그림 (r = 반지름)"""
    W_ = (255, 255, 255)
    x, y = c
    s = r / 30.0
    P = lambda a, b: (x + a * s, y + b * s)
    ln = lambda a, b, w=5: pygame.draw.line(surf, W_, P(*a), P(*b), max(2, int(w * s)))
    ci = lambda a, b, rr, w=0: pygame.draw.circle(surf, W_, P(a, b), max(2, int(rr * s)), max(2, int(w * s)) if w else 0)
    po = lambda L, w=0: pygame.draw.polygon(surf, W_, [P(*q) for q in L], max(2, int(w * s)) if w else 0)
    heart = [(0, 17), (-17, 0), (-17, -9), (-9, -15), (0, -8), (9, -15), (17, -9), (17, 0)]
    if k == "power":
        ln((-13, 13), (12, -12), 7); po([(16, -16), (14, -2), (2, -14)]); ln((-15, 3), (-3, 15), 5)
    elif k == "vital":
        po(heart)
    elif k == "haste":
        for i in (-9, 0, 9):
            po([(i - 6, -13), (i + 6, 0), (i - 6, 13), (i - 1, 0)])
    elif k == "swift":
        po([(4, -18), (-12, 4), (-1, 4), (-5, 18), (12, -4), (1, -4)])
    elif k == "focus":
        ci(0, 0, 16, 4); ln((0, 0), (0, -10), 4); ln((0, 0), (8, 4), 4)
    elif k == "reach":
        ln((-16, 0), (16, 0), 5); po([(18, 0), (8, -8), (8, 8)]); po([(-18, 0), (-8, -8), (-8, 8)])
    elif k in ("guard", "shield"):
        po([(0, -18), (15, -12), (13, 6), (0, 18), (-13, 6), (-15, -12)], 0 if k == "guard" else 5)
        if k == "shield":
            ci(0, -1, 5)
    elif k == "regen":
        pygame.draw.rect(surf, W_, pygame.Rect(P(-5, -16), (10 * s, 32 * s))); pygame.draw.rect(surf, W_, pygame.Rect(P(-16, -5), (32 * s, 10 * s)))
    elif k == "vamp":
        po([(0, -18), (11, 3), (0, 3), (-11, 3)]); ci(0, 5, 11)
    elif k == "frost":
        for i in range(3):
            a = vec2(17, 0).rotate(60 * i + 30)
            ln((a.x, a.y), (-a.x, -a.y), 4)
            for sg in (-1, 1):
                q = a * 0.62
                f = a.normalize().rotate(45 * sg) * 7
                ln((q.x, q.y), (q.x + f.x, q.y + f.y), 3); ln((-q.x, -q.y), (-q.x - f.x, -q.y - f.y), 3)
    elif k == "burn":
        po([(1, -19), (12, -2), (11, 10), (0, 18), (-11, 10), (-12, 0), (-5, -5), (-3, -12)])
    elif k == "thorn":
        ci(0, 0, 8)
        for i in range(8):
            a = vec2(18, 0).rotate(45 * i); b, d = vec2(9, 0).rotate(45 * i - 18), vec2(9, 0).rotate(45 * i + 18)
            po([(a.x, a.y), (b.x, b.y), (d.x, d.y)])
    elif k == "berserk":
        po(heart, 4); po([(2, -10), (-6, 3), (1, 3), (-2, 13), (7, -1), (0, -1)])
    elif k == "combo":
        ci(-7, 0, 10, 4); ci(7, 0, 10, 4)
    elif k == "hunter":
        ci(0, 0, 13, 4)
        for a in ((0, -19, 0, -7), (0, 19, 0, 7), (-19, 0, -7, 0), (19, 0, 7, 0)):
            ln(a[:2], a[2:], 4)
    elif k == "blades":
        for i in range(3):
            f = vec2(18, 0).rotate(120 * i - 90); g = vec2(8, 0).rotate(120 * i - 35)
            po([(0, 0), (f.x, f.y), (g.x, g.y)])
    elif k == "split":
        for a in (-32, 0, 32):
            f = vec2(17, 0).rotate(a - 90)
            ln((0, 14), (f.x, f.y + 2), 4); ci(f.x, f.y + 1, 5)
    elif k == "bolt":
        po([(5, -19), (-11, 3), (-1, 3), (-6, 19), (11, -4), (1, -4)])
    elif k == "revive":
        po([(0, -16), (5, -4), (19, -10), (11, 6), (3, 8), (0, 18), (-3, 8), (-11, 6), (-19, -10), (-5, -4)])
    elif k == "exec":
        ci(0, -4, 13); pygame.draw.rect(surf, W_, pygame.Rect(P(-7, 6), (14 * s, 10 * s)))
        for a in (-5, 5):
            pygame.draw.circle(surf, (60, 16, 30), P(a, -4), max(2, int(3.6 * s)))
    elif k == "drone":
        ci(0, 3, 10, 4); ci(0, 3, 3); ln((-17, -11), (17, -11), 4); ln((0, -11), (0, -6), 4)
    elif k == "giant":
        ci(0, -12, 6); po([(-13, -4), (13, -4), (9, 9), (7, 18), (-7, 18), (-9, 9)])
    elif k == "glass":
        po([(0, -18), (14, -5), (0, 18), (-14, -5)], 4); ln((-14, -5), (14, -5), 3); ln((0, -18), (0, 18), 2)
    else:
        ci(0, 0, 10)


_TW_IC = {}


def _tw_badge(k, d):
    """능력 구슬 그림 (한 번만 만들어 둠)"""
    s = _TW_IC.get((k, d))
    if s is None:
        o = GLASSUI.orb(d, _TW_AUG[k][4])
        s = _TW_IC[(k, d)] = o.copy()
        _tw_icon(s, k, (s.get_width() / 2.0, s.get_height() / 2.0), d * 0.5 * 0.72)
    return s


# ---------------- 층 만들기 ----------------
def _tw_kind(fl):
    if fl % 5 == 0:
        return "boss"
    if fl >= 3 and fl % 5 == 3:
        return "duo" if fl < 8 else "trio"
    return "duo" if fl > 6 and fl % 5 == 1 else "one"


def _tw_make_floor(run):
    """다음 층의 상대를 정해 run 에 적어 둠 (능력을 고르기 전에 보여 줌 · 이어하기 때도 같은 상대)"""
    fl = run["floor"]
    R = random.Random(run["seed"] * 1009 + fl * 7919)
    pool = [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random", run["me"]) and a not in run.get("met", [])[-24:]]
    k = _tw_kind(fl)
    n = {"boss": 1, "duo": 2, "trio": 3, "one": 1}[k]
    try:                                                                      # 처음엔 약한 상대, 층 주인은 강한 상대
        ts = {a: g for g, v in _TL_NOW.items() for a in v.split()}
        want = "CD" if fl <= 2 else "CDB" if fl <= 4 else "S+A" if k == "boss" else None
        q = [a for a in pool if want is None or ts.get(a, "B") in (("S", "S+", "A") if k == "boss" else tuple(want))]
        pool = q if len(q) >= n + 4 else pool
    except Exception:
        pass
    en = R.sample(pool, n)
    nb = max(0, (fl - 4) // 2) + (1 if k == "boss" else 0)
    ids = [a for a in _TW_AUG if a not in ("revive", "reach") and (fl >= 9 or _TW_AUG[a][2] < 2)]
    au = {}
    for _ in range(min(7, nb)):
        a = R.choice([x for x in ids if au.get(x, 0) < _TW_AUG[x][3]])
        au[a] = au.get(a, 0) + 1
    if k == "boss" and fl >= 10:
        au["revive"] = 1
    run["foe"] = {"kind": k, "en": en, "au": au}


def _tw_scale(fl, kind):
    """(체력 배율, 피해 배율)"""
    h = 0.42 + 0.065 * fl
    d = 0.34 + 0.040 * fl
    if fl > _TW_TOP:
        h *= 1.07 ** (fl - _TW_TOP)
        d *= 1.05 ** (fl - _TW_TOP)
    m = {"one": (1.0, 1.0), "duo": (0.55, 0.60), "trio": (0.40, 0.46), "boss": (1.7, 1.0)}[kind]
    return h * m[0], d * m[1]


_TW_MAPS = [None]


def _tw_world(screen, font, kc, run, sim=False):
    """이번 층의 경기장"""
    fo = run["foe"]
    en = fo["en"]
    globals()["_BOSS_NEXT"] = False
    _BS_OFF[0] = not sim                                                      # 상대 칸은 AI 가 조종 (이 표시가 없으면 켜자마자 들어온 첫 판에서 상대가 가만히 있었음)
    lo = {0: [run["load"]], 1: [random_loadout_for_brawler(en[0])]}
    w = World(screen, font, mode="knockout", two_players=sim, practice_pair=None, competitive_lineups=([run["me"]], [en[0]]),
              competitive_loadouts=lo, key_config=kc, is_3p=False, is_training=False, training_brawler=None)
    w.grid = GridMap(mode="knockout", map_data=pick_map("knockout", random.Random(run["seed"] + run["floor"] * 31))[1])
    e0 = next(p for p in w.players if p.team == 1)
    for a in en[1:]:
        q = w.create_player(_tl_name(a), 1, vec2(e0.pos), a, is_human=False, loadout=random_loadout_for_brawler(a))
        q.lane = 0
        q.control = None
        w.players.append(q)
    _bs_relocate(w)
    for i, p in enumerate([p for p in w.players if p.team == 1]):                 # 겹치지 않게 벌려 세움
        if i:
            for dy in (90 * (1 if i % 2 else -1), -90 * (1 if i % 2 else -1), 0):
                q = p.pos + vec2(0, dy)
                if not w.grid.blocked(int(q.x // TILE), int(q.y // TILE)):
                    p.pos = q
                    break
    w.is_duel_mode = False
    w.gas_start = 45.0
    w.powerups = [] if hasattr(w, "powerups") else None
    w._tower = run
    w._tw_on = True
    w.check_round_end = lambda: None                                           # 승패는 탑이 직접 정함
    h, d = _tw_scale(run["floor"], fo["kind"])
    me = next(p for p in w.players if p.team == 0)
    for p in w.players:
        if p.team == 1:
            _tw_apply(p, fo["au"])
            p.max_hp *= h
            p.hp = p.max_hp
            p._tw_sh *= h
            p._tw_sh0 *= h
            p._tw_dm *= d
            if fo["kind"] == "boss":
                p.radius = min(34.0, p.radius * 1.45)
                p.name = "층 주인 " + p.name
    _tw_apply(me, run["aug"])
    me.hp = max(1.0, me.max_hp * run["hp"])
    return w, me


def _tw_choices(run, salt=0):
    """고를 능력 3개"""
    R = random.Random(run["seed"] * 31 + run["floor"] * 977 + salt * 104729)
    boss = _tw_kind(run["floor"] - 1) == "boss"
    out = []
    A = run["aug"]
    for i in range(3):
        x = R.random()
        rar = 2 if (boss or x < 0.13) else 1 if x < 0.50 else 0
        L = []
        while not L and rar >= 0:
            L = [k for k, v in _TW_AUG.items() if v[2] == rar and A.get(k, 0) < v[3] and k not in out and not (k == "split" and not run.get("gun", True))
                 and not (k == "glass" and A.get("giant")) and not (k == "giant" and A.get("glass"))]
            rar -= 1
        if not L:
            L = [k for k, v in _TW_AUG.items() if A.get(k, 0) < v[3] and k not in out]
        if L:
            out.append(R.choice(L))
    return out


def _tw_rec():
    t = _pg_load().setdefault("tower", {})
    if not isinstance(t.get("by"), dict):
        t["by"] = {}
    t.setdefault("best", 0)
    t.setdefault("clears", 0)
    return t


_TW_KIND_KO = {"one": "1대1", "duo": "상대 둘", "trio": "상대 셋", "boss": "층 주인"}


def _tw_foe_strip(ui, sc, run, r):
    """다음 층 상대 소개 줄"""
    fo = run["foe"]
    ui.panel(sc, r)
    boss = fo["kind"] == "boss"
    ui.text(sc, "%d층" % run["floor"], (r.x + 40, r.y + 26), 52, (255, 214, 110) if boss else (255, 255, 255))
    ui.text(sc, _TW_KIND_KO[fo["kind"]], (r.x + 42, r.y + 94), 28, (255, 150, 140) if boss else (190, 200, 226), bold=False)
    x = r.x + 230
    for a in fo["en"]:
        h = _hero(a, 110)
        if h is not None:
            sc.blit(h, h.get_rect(midbottom=(x + 60, r.y + 126)))
        else:
            try:
                f = _v100_face(a, 96, False)
                sc.blit(f, f.get_rect(center=(x + 60, r.y + 74)))
            except Exception:
                pass
        t = _ui_font_big(24).render(_tl_name(a), True, (255, 255, 255))
        if t.get_width() > 190:
            t = pygame.transform.smoothscale(t, (190, t.get_height() * 190 // t.get_width()))
        sc.blit(t, t.get_rect(midtop=(x + 60, r.y + 128)))
        x += 210
    x = max(x + 30, r.x + 900)
    if fo["au"]:
        ui.text(sc, "상대 능력", (x, r.y + 22), 24, (190, 200, 226), bold=False)
        for i, (k, n) in enumerate(fo["au"].items()):
            b = _tw_badge(k, 60)
            bx = x + i * 98
            sc.blit(b, b.get_rect(center=(bx + 34, r.y + 88)))
            ui.text(sc, _TW_AUG[k][0] + (" %d" % n if n > 1 else ""), (bx + 34, r.y + 126), 19, (220, 226, 246), center=True, bold=False)


def _tw_pick(screen, run):
    """능력 고르기 화면. 반환: 고른 능력 / None (그만하고 나가기 = 이어하기로 저장됨)"""
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    old_side = _ux_side_copy()
    L = _tw_choices(run, run.get("salt", 0))
    ui.enter()
    t0 = _bs_time.time()
    cw, ch, gap = 470, 500, 40
    x0 = (WIDTH - cw * 3 - gap * 2) // 2
    R = [pygame.Rect(x0 + i * (cw + gap), 196, cw, ch) for i in range(3)]
    back = pygame.Rect(60, 40, 170, 70)
    rr = pygame.Rect(WIDTH // 2 - 190, 722, 380, 76)
    fo = pygame.Rect(120, 868, WIDTH - 240, 176)
    while True:
        clk.tick(60)
        now = _bs_time.time()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            hit = None
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if pygame.K_1 <= ev.key <= pygame.K_3 and ev.key - pygame.K_1 < len(L):
                    hit = ev.key - pygame.K_1
                if ev.key == pygame.K_r:
                    hit = "r"
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                if rr.collidepoint(ev.pos):
                    hit = "r"
                for i in range(len(L)):
                    if R[i].collidepoint(ev.pos):
                        hit = i
            if hit == "r":
                if run.get("reroll", 0) > 0:
                    run["reroll"] -= 1
                    run["salt"] = run.get("salt", 0) + 1
                    L = _tw_choices(run, run["salt"])
                    if not run.get("rush"):
                        _tw_rec()["drun" if run.get("daily") else "run"] = run
                        _pg_save()
                    ui.enter()
                    _sfx("pick", 0.8)
            elif hit is not None and now - t0 > 0.35:                                  # 전투 중 연타가 그대로 눌리지 않게
                _sfx("step_ok", 1.0)
                return L[hit]
        ui.update_mouse()
        ui.background(screen)
        _ux_side_put(old_side)
        ui.text(screen, "능력을 하나 고르세요", (WIDTH // 2, 50), 62, (255, 255, 255), center=True)
        ui.text(screen, ("물결 %d번 막음  ·  이번 물결에 쓸 능력" % (run["floor"] - 1)) if run.get("sv") else ("보스 러시 %d/5  ·  고른 능력은 팀 모두에게 적용돼요" % run["floor"]) if run.get("rush") else "%d층까지 올라왔어요 · 남은 체력 %d%%%s" % (run["floor"] - 1, round(run["hp"] * 100), " · 재도전 1번 남음" if run.get("life") else "") if run["floor"] > 1 else "처음 능력은 공짜예요. 상대를 보고 골라 보세요", (WIDTH // 2, 134), 28, (196, 204, 230), center=True, bold=False)
        ui.button(screen, back, "← 그만" if run.get("rush") else "← 저장", "tw_back", (52, 54, 66), size=30)
        for i, k in enumerate(L):
            nm, ds, rar, mx, col = _TW_AUG[k]
            lv = run["aug"].get(k, 0)
            r = R[i]
            h = ui._h("twp%d" % i, r)
            e = max(0.0, min(1.0, (now - ui.state_t0 - i * 0.07) / 0.3))
            e = 1 - (1 - e) ** 3
            q = r.move(0, int((1 - e) * 60 - 8 * h))
            rc = _TW_RAR[rar][1]
            screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(c * 0.42) for c in rc), 226, 36, 8, glow=rc if h > 0.5 or rar == 2 else None), q.topleft)
            ui.text(screen, _TW_RAR[rar][0], (q.centerx, q.y + 26), 28, (196, 206, 236) if rar == 0 else (170, 206, 255) if rar == 1 else (255, 214, 120), center=True)
            b = _tw_badge(k, 150)
            screen.blit(b, b.get_rect(center=(q.centerx, q.y + 158 + int(math.sin(now * 2 + i) * 4))))
            ui.text(screen, nm, (q.centerx, q.y + 254), 48, (255, 255, 255), center=True)
            f = _ui_font_big(28)
            words, lines = ds(lv + 1).split(" "), [""]
            for wd in words:
                if f.size((lines[-1] + " " + wd).strip())[0] > q.w - 56 and lines[-1]:
                    lines.append("")
                lines[-1] = (lines[-1] + " " + wd).strip()
            for j, s in enumerate(lines):
                ui.text(screen, s, (q.centerx, q.y + 324 + j * 38), 28, (226, 232, 250), center=True, bold=False)
            for j in range(mx):                                                    # 레벨 점
                c = (q.centerx + int((j - (mx - 1) / 2.0) * 30), q.bottom - 42)
                pygame.draw.circle(screen, rc if j < lv else (255, 255, 255) if j == lv else (70, 78, 110), c, 9 if j <= lv else 7, 0 if j <= lv else 3)
        ui.button(screen, rr, "다시 뽑기 (%d번 남음)" % run.get("reroll", 0), "tw_re", (74, 78, 104), enabled=run.get("reroll", 0) > 0, size=30)
        x = WIDTH // 2 - 30 * (len(run["aug"]) - 1)                                 # 지금 가진 능력
        for k, n in run["aug"].items():
            b = _tw_badge(k, 46)
            screen.blit(b, b.get_rect(center=(x, 834)))
            if n > 1:
                ui.text(screen, str(n), (x + 20, 836), 22, (255, 236, 150), center=True)
            x += 60
        _tw_foe_strip(ui, screen, run, fo)
        ui.draw_toasts(screen)
        pygame.display.flip()


_TW_HUD_F = {}


def _tw_hud(sc, w, me, run, t_real, over=False):
    """전투 중 표시: 가진 능력 · 층 시작 안내"""
    k = 1.25 if TOUCHUI.ANDROID else 1.0
    x, y = int(24 * k), int(150 * k)
    d = int(40 * k)
    f = _ui_font_big(int(18 * k))
    for i, (a, n) in enumerate(run["aug"].items()):
        b = _tw_badge(a, d)
        cx, cy = x + d // 2 + (i % 2) * int(d * 1.2), y + d // 2 + (i // 2) * int(d * 1.2)
        sc.blit(b, b.get_rect(center=(cx, cy)))
        if n > 1:
            s = f.render(str(n), True, (255, 238, 150))
            sc.blit(s, s.get_rect(center=(cx + d * 0.42, cy + d * 0.36)))
    if t_real < 2.2 and not over:
        a = min(1.0, t_real / 0.18) * min(1.0, (2.2 - t_real) / 0.4)
        fo = run["foe"]
        boss = fo["kind"] == "boss"
        c = _TW_HUD_F.get("b")
        key = (run["seed"], run["floor"])
        if c is None or c[0] != key:
            s = pygame.Surface((WIDTH, 220), pygame.SRCALPHA)
            pygame.draw.rect(s, (60, 10, 20, 190) if boss else (12, 16, 40, 180), (0, 20, WIDTH, 180))
            for yy in (20, 196):
                pygame.draw.rect(s, (255, 190, 80) if boss else (130, 160, 255), (0, yy, WIDTH, 4))
            t1 = _ui_font_big(92).render("%d층" % run["floor"] + (" · 층 주인" if boss else ""), True, (255, 224, 130) if boss else (255, 255, 255))
            t2 = _ui_font_big(38).render("  ·  ".join(_tl_name(q) for q in fo["en"]), True, (230, 234, 250))
            s.blit(t1, t1.get_rect(center=(WIDTH // 2, 80)))
            s.blit(t2, t2.get_rect(center=(WIDTH // 2, 160)))
            c = _TW_HUD_F["b"] = (key, s)
        c[1].set_alpha(int(255 * a))
        sc.blit(c[1], (0, int(HEIGHT * 0.24)))


def _tw_fight(screen, font, kc, run):
    """한 층 싸우기. 반환: 'win' / 'lose' / 'quit'"""
    w, me = _tw_world(screen, font, kc, run)
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    clk = pygame.time.Clock()
    _bs_music("clutch" if run["foe"]["kind"] == "boss" else "battle")
    _sfx("vs" if run["foe"]["kind"] == "boss" else "go", 1.0)
    t0 = _bs_time.time()
    end = None
    try:
        while True:
            dt = min(0.05, clk.tick(FPS) / 1000.0)
            w.fps = 1.0 / dt if dt > 0 else 0.0
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if (ev.type in _UX_BG and end is None) or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)):
                    if end is None and _pause_menu(screen, font, w, False) == "quit":
                        return "quit"
                    clk.tick()
                    break
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_r, -1):
                    continue
                w.handle_event(ev)
            n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1
            sl = 0.35 if end is not None else 1.0                                  # 마지막 순간은 느리게
            for _ in range(n):
                w.update(dt / n * sl)
            if w.state in ("round_over", "match_over"):
                w.state = "playing"
            if end is None:
                foes = [p for p in w.players if p.team == 1 and p.alive and _tw_main(p)]
                if not me.alive:
                    end = ("lose", _bs_time.time())
                    _sfx("lose", 1.0)
                elif not foes:
                    end = ("win", _bs_time.time())
                    run["hp"] = max(0.05, min(1.0, me.hp / max(1.0, me.max_hp)))
                    _sfx("win", 1.0)
            screen.fill((0, 0, 0))
            w.draw()
            now = _bs_time.time()
            _tw_hud(screen, w, me, run, now - t0, end is not None)
            if end is not None:
                ui = _ui_for_screen()
                u = now - end[1]
                ui.text(screen, "%d층 통과!" % run["floor"] if end[0] == "win" else "쓰러졌어요", (WIDTH // 2, int(HEIGHT * 0.30 - 30 * max(0.0, 1 - u / 0.2))), 110,
                        (255, 228, 120) if end[0] == "win" else (255, 140, 140), center=True)
            pygame.display.flip()
            if end is not None and now - end[1] > 1.5:
                return end[0]
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()


def _tw_again_card(screen, run):
    """목숨을 써서 같은 층 다시: 잠깐 알려 주고 바로 시작"""
    ui = _ui_for_screen()
    ui.enter()
    bg = GLASSUI.blurred(screen, None, 16, 0.40)
    clk = pygame.time.Clock()
    t0 = _bs_time.time()
    _sfx("hyper", 0.8)
    while _bs_time.time() - t0 < 1.9:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
        screen.blit(bg, (0, 0))
        ui.text(screen, "한 번 더!", (WIDTH // 2, 400), 110, (255, 228, 120), center=True)
        ui.text(screen, "%d층을 체력 70%%로 다시 시작해요. 이번에 지면 도전이 끝나요" % run["floor"], (WIDTH // 2, 550), 36, (230, 234, 250), center=True, bold=False)
        pygame.display.flip()


def _tw_result(screen, run, new_best):
    """끝난 뒤 기록 화면. 반환: True = 다시 도전"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    rec = _tw_rec()
    fl = run["floor"] - 1
    a = pygame.Rect(WIDTH // 2 - 430, 900, 410, 110)
    b = pygame.Rect(WIDTH // 2 + 20, 900, 410, 110)
    _bs_music("menu")
    pan = pygame.Rect(WIDTH // 2 - 620, 190, 1240, 670)
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return False
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_r:
                return True
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and _bs_time.time() - t0 > 0.4:
                if a.collidepoint(ev.pos):
                    return True
                if b.collidepoint(ev.pos):
                    return False
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "새 기록!" if new_best else "도전 끝", (WIDTH // 2, 60), 84, (255, 226, 120) if new_best else (255, 255, 255), center=True)
        ui.panel(screen, pan)
        h = _hero(run["me"], 330)
        if h is not None:
            screen.blit(h, h.get_rect(midbottom=(pan.x + 230, pan.y + 480)))
        else:
            try:
                f = _v100_face(run["me"], 220, False)
                screen.blit(f, f.get_rect(center=(pan.x + 230, pan.y + 300)))
            except Exception:
                pass
        ui.text(screen, _tl_name(run["me"]), (pan.x + 230, pan.y + 500), 36, (255, 255, 255), center=True)
        x = pan.x + 460
        ui.text(screen, "%d층" % fl, (x, pan.y + 50), 120, (255, 255, 255))
        ui.text(screen, "내 최고 %d층  ·  이 캐릭터 최고 %d층  ·  정복 %d번" % (rec["best"], rec["by"].get(run["me"], 0), rec["clears"]), (x, pan.y + 210), 28, (196, 204, 230), bold=False)
        ui.text(screen, "모은 능력", (x, pan.y + 280), 28, (190, 200, 226), bold=False)
        for i, (k, n) in enumerate(run["aug"].items()):
            bx, by = x + 40 + (i % 7) * 104, pan.y + 366 + (i // 7) * 118
            s = _tw_badge(k, 70)
            screen.blit(s, s.get_rect(center=(bx, by)))
            ui.text(screen, _TW_AUG[k][0] + (" %d" % n if n > 1 else ""), (bx, by + 40), 20, (222, 228, 246), center=True, bold=False)
        ui.button(screen, a, "다시 도전", "tw_again", (49, 130, 246), size=40)
        ui.button(screen, b, "메뉴로", "tw_menu", (52, 54, 66), size=40)
        pygame.display.flip()


def _tw_home(screen, font):
    """탑 첫 화면. 반환: ('new', 캐릭터) / ('resume', run) / None"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    while True:
        clk.tick(60)
        rec = _tw_rec()
        run = rec.get("run")
        bts = ([("resume", "%d층부터 이어하기" % run["floor"], (232, 150, 50))] if run else []) + [("new", "새로 도전" if run else "캐릭터 고르고 시작", (49, 130, 246))]
        bts.append(("daily", "오늘의 도전 · %s" % _tl_name(_t2_daily_me()), (190, 80, 210)))
        B = [(k, l, c, pygame.Rect(1080, 520 + i * 112, 760, 98)) for i, (k, l, c) in enumerate(bts)]
        shr = pygame.Rect(1600, 520 + len(bts) * 112, 240, 60)
        go = None
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    go = bts[0][0]
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                go = next((k for k, _l, _c, r in B if r.collidepoint(ev.pos)), None)
                if shr.collidepoint(ev.pos) and _t2_daily()["best"]:
                    _t2_share()
        if go == "daily":
            dr = rec.get("drun")
            return ("resume", dr) if isinstance(dr, dict) and dr.get("daily") == _t2_day() else ("daily", None)
        if go == "resume":
            return ("resume", run)
        if go == "new":
            a = _bs_pick(screen, "도전의 탑", "끝까지 함께할 브롤러를 골라요")
            if a is not None:
                return ("new", a)
            ui.enter()
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "tw_hb", (52, 54, 66), size=30)
        ui.text(screen, "도전의 탑", (WIDTH // 2, 50), 76, (255, 255, 255), center=True)
        now = _bs_time.time()
        cx, by = 520, 1010                                                       # 탑 그림: 아래부터 층층이, 최고 기록까지 불이 켜짐
        for i in range(_TW_TOP):
            fw = 380 - i * 13
            r = pygame.Rect(0, 0, fw, 48)
            r.midbottom = (cx, by - i * 54)
            on = i < rec["best"]
            boss = (i + 1) % 5 == 0
            col = (236, 150, 60) if boss else (96, 112, 220)
            screen.blit(GLASSUI.slab(r.w, r.h, col if on else (40, 44, 84), 235 if on else 170, 14, 5), r.topleft)
            for j in range(3):
                q = pygame.Rect(0, 0, 22, 24)
                q.center = (r.centerx + (j - 1) * fw // 4, r.centery)
                gl = on and (math.sin(now * 1.3 + i * 1.7 + j * 2.1) > -0.6)
                pygame.draw.rect(screen, (255, 232, 150) if gl else (22, 24, 52), q, border_radius=7)
            ui.text(screen, str(i + 1), (r.x - 44, r.y + 6), 28, (255, 214, 120) if boss else (170, 180, 214), center=True, bold=boss)
        x = 1080
        ui.text(screen, "내 최고 %d층" % rec["best"], (x, 200), 64, (255, 232, 140))
        ui.text(screen, "정복 %d번 · 도전 %d번" % (rec["clears"], rec.get("tries", 0)), (x, 290), 28, (196, 204, 230), bold=False)
        for i, s in enumerate(("한 층을 이길 때마다 능력을 하나 골라요.", "체력은 층마다 45%만 회복돼요.", "5층마다 강한 층 주인이 기다려요.", "져도 한 번은 같은 층을 다시 할 수 있어요.") if not run else ("도전이 저장돼 있어요. 새로 시작하면 사라져요.",)):
            ui.text(screen, s, (x, 340 + i * 40), 27, (226, 232, 250), bold=False)
        for k, l, c, r in B:
            ui.button(screen, r, l, "tw_" + k, c, size=40)
        dd = _t2_daily()
        ui.text(screen, "오늘 기록 %d층 · %d번 도전" % (dd["best"], dd["n"]) if dd["n"] else "오늘은 모두 이 캐릭터와 같은 상대예요. 친구와 비교해 보세요", (x + 4, 536 + len(bts) * 112), 25, (232, 210, 250), bold=False)
        if dd["best"]:
            ui.button(screen, shr, "기록 복사", "tw_shr", (74, 78, 104), size=26)
        L = sorted(rec["by"].items(), key=lambda v: -v[1])[:5]
        if L:
            ui.text(screen, "캐릭터별 최고", (x, 905), 24, (190, 200, 226), bold=False)
            for i, (a, n) in enumerate(L):
                qx = x + 70 + i * 152
                try:
                    f = _hero(a, 90) or _v100_face(a, 80, False)
                    screen.blit(f, f.get_rect(midbottom=(qx, 1022)))
                except Exception:
                    pass
                ui.text(screen, "%d층" % n, (qx, 1026), 26, (255, 255, 255), center=True)
        pygame.display.flip()


def _tw_new_run(me, seed=None):
    return {"me": me, "seed": seed if seed is not None else random.randrange(1, 10 ** 8), "floor": 1, "aug": {}, "hp": 1.0, "reroll": 2, "salt": 0, "met": [],
            "load": random_loadout_for_brawler(me), "gun": me not in _ATK_MELEE, "need": True, "life": 1}


def _tw_win(run):
    """층 통과: 회복하고 다음 층으로. 최고 기록이면 True"""
    rec = _tw_rec()
    fl = run["floor"]
    best = fl > rec["best"]
    rec["best"] = max(rec["best"], fl)
    rec["by"][run["me"]] = max(int(rec["by"].get(run["me"], 0) or 0), fl)
    if fl == _TW_TOP:
        rec["clears"] += 1
    run["met"] = (run.get("met", []) + run["foe"]["en"])[-24:]
    run["hp"] = min(1.0, run["hp"] + (0.7 if run["foe"]["kind"] == "boss" else 0.45))
    run["floor"] += 1
    run["salt"] = 0
    if run["foe"]["kind"] == "boss":
        run["reroll"] = min(4, run.get("reroll", 0) + 1)
    run["need"] = True
    _tw_make_floor(run)
    return best


def run_tower(screen, font, key_config=None):
    kc = key_config or load_key_config()
    again = None
    while True:
        r = again if again else _tw_home(screen, font)
        again = None
        if r is None:
            return
        rec = _tw_rec()
        if r[0] in ("new", "daily"):
            run = _tw_new_run(r[1]) if r[0] == "new" else _t2_daily_run()
            if r[0] == "daily":
                _t2_daily()["n"] += 1
            _tw_make_floor(run)
            rec["tries"] = rec.get("tries", 0) + 1
            rec["drun" if run.get("daily") else "run"] = run
            _ux_recent(run["me"])
            _pg_save()
        else:
            run = r[1]
        nb = False
        while True:
            if run.get("need"):
                k = _tw_pick(screen, run)
                if k is None:
                    _pg_save()
                    break
                run["aug"][k] = run["aug"].get(k, 0) + 1
                run["need"] = False
                _pg_save()
            res = _tw_fight(screen, font, kc, run)
            if res == "win":
                fl = run["floor"]
                nb = _tw_win(run) or nb
                _pg_save()
                if fl == _TW_TOP:
                    _ui_for_screen().toast("탑 정복! 이제 끝없는 층이 이어져요", (255, 220, 110))
                continue
            if res == "lose" and run.get("life", 0) > 0:                          # 도전마다 한 번은 같은 층을 다시
                run["life"] -= 1
                run["hp"] = 0.7
                _pg_save()
                _tw_again_card(screen, run)
                continue
            rec.pop("drun" if run.get("daily") else "run", None)                                                  # 지거나 도중에 나가면 끝
            _pg_save()
            if _tw_result(screen, run, nb):
                again = ("daily", None) if run.get("daily") else ("new", run["me"])
            break
        _bs_music("menu")
