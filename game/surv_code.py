# ======================= V124: 서바이벌 — 몰려오는 괴물 떼에서 혼자 버티기. 물결마다 능력 하나 =======================
# 괴물은 Player 를 쓰지만 AI 는 아주 단순하게(쫓기 · 쏘기 · 돌진 · 폭발) 따로 움직임. 예고 도형은 레이드 것을 그대로 씀
_SV_KIND = {
    # id: (이름, 체력, 속도, 몸 크기, 색)
    "slime": ("슬라임", 1.0, 118, 20, (96, 206, 120)),
    "bat": ("박쥐", 0.55, 205, 15, (150, 112, 232)),
    "eye": ("눈알", 0.8, 84, 19, (240, 120, 120)),
    "bull": ("돌진뿔", 1.9, 92, 26, (232, 158, 70)),
    "bomb": ("폭탄이", 0.7, 150, 18, (90, 96, 122)),
    "king": ("왕슬라임", 13.0, 74, 52, (244, 196, 66)),
}
_SV_MAX = 14                 # 한 번에 나와 있는 수 (폰 성능)


def _sv_wave(n, R):
    """n 번째 물결에 나올 괴물 순서"""
    pool = ["slime"] * 5 + (["bat"] * 3 if n >= 2 else []) + (["eye"] * 3 if n >= 3 else []) + (["bomb"] * 2 if n >= 4 else []) + (["bull"] * 2 if n >= 5 else [])
    L = [R.choice(pool) for _ in range(min(34, 7 + 2 * n))]
    if n % 5 == 0:
        L = ["king"] * (1 + n // 15) + L[: len(L) * 2 // 3]
    return L


def _sv_world(screen, font, kc, me, sim=False):
    _BS_OFF[0] = not sim
    globals()["_BOSS_NEXT"] = False
    w = World(screen, font, mode="knockout", two_players=sim, practice_pair=None, competitive_lineups=([me], ["ranger"]),
              competitive_loadouts={0: [random_loadout_for_brawler(me)], 1: [default_loadout_for_brawler("ranger")]}, key_config=kc, is_3p=False, is_training=False, training_brawler=None)
    w.grid = GridMap(mode="knockout", map_data=generate_empty_map())
    _bs_relocate(w)
    h = next(p for p in w.players if p.team == 0)
    h.pos = vec2(WIDTH / 2, HEIGHT / 2)
    w.players[:] = [h]
    w.humans = [h]
    w.human = h
    # 레이드의 예고·탄 도구를 빌려 씀 ("sv" 가 있으면 레이드 보스 로직은 돌지 않음)
    w._rd = {"kind": "sv", "boss": h, "tg": [], "ev": [], "ph": 0, "dm": 1.0, "msg": None, "sv": {"n": 0, "q": [], "next": 0.0, "kill": 0, "t0": w.time}, "end": None}
    w._rd_party = [h]
    w._sv = True
    w._tw_on = True
    w._stats_recorded_for_this_match = True
    w.is_duel_mode = False
    w.gas_start = 1e9
    w.check_round_end = lambda: None
    h._tw = {}
    h._tw_dm = 1.0
    return w, h


def _sv_spawn(w, k, n, q=None):
    nm, hp, sp, rad, col = _SV_KIND[k]
    h = _sv_near(w, vec2(WIDTH / 2, HEIGHT / 2)) or w._rd_party[0]
    if q is None:                                                                 # 벽 가까이, 나에게서 떨어진 곳
        for _ in range(12):
            q = random.choice((vec2(random.uniform(90, WIDTH - 90), random.choice((80, HEIGHT - 80))), vec2(random.choice((80, WIDTH - 80)), random.uniform(90, HEIGHT - 90))))
            if all((q - o.pos).length() > 420 for o in w._rd_party if o.alive):
                break
    p = w.create_player(nm, 1, vec2(q), "ranger", is_human=False)
    p.pos = vec2(q)
    p.lane, p.control = 0, None
    p.is_minion = True
    p.last_pain_voice = 1e12                                                      # 괴물은 사람 대사를 안 함
    p.radius = rad
    p.max_hp = p.hp = (430.0 if len(w._rd_party) == 1 else 640.0) * hp * 1.155 ** (n - 1) * 1.05 ** max(0, n - 10)
    p._svk = k
    p._svx, p._svd, p._svm, p._svw, p._svc, p._svgone = False, None, None, 0.0, 0.0, None     # 늘 있어야 온라인 복구 때 남은 값이 안 섞임
    p._svt = w.time + random.uniform(0.8, 1.8)
    p._svs = sp * min(1.45, 1.0 + 0.018 * n)
    p._svb = w.time
    w.players.append(p)
    _nfx(w, "ring", vec2(q), 0.4, r0=8, r1=rad * 2.4, c=col)
    return p


def _sv_near(w, q):
    """살아 있는 사람 중 가장 가까운 사람"""
    L = [p for p in w._rd_party if p.alive]
    return min(L, key=lambda p: (p.pos - q).length_squared()) if L else None


# 괴물은 Player 의 AI · 발사 · 그리기 대신 이쪽 것을 씀 (객체마다 함수를 달면 온라인 상태 복구 때 엉킴)
_sv_ai_prev, _sv_fire_prev, _sv_pdraw_prev = Player.update_ai, Player.fire, Player.draw


def _sv_ai(self, *a, **k):
    return None if "_svk" in self.__dict__ else _sv_ai_prev(self, *a, **k)


def _sv_fire(self, *a, **k):
    return None if "_svk" in self.__dict__ else _sv_fire_prev(self, *a, **k)


def _sv_pdraw(self, surf, *a, **k):
    return _sv_draw(self.world, self, surf) if "_svk" in self.__dict__ else _sv_pdraw_prev(self, surf, *a, **k)


Player.update_ai, Player.fire, Player.draw = _sv_ai, _sv_fire, _sv_pdraw


def _sv_tick(w, dt):
    r = w._rd
    s, t, h = r["sv"], w.time, w._rd_party[0]
    w.time_in_round = min(w.time_in_round, 100.0)
    n = s["n"]
    E = [p for p in w.players if p.team == 1 and p.alive]
    if len(w.players) > 40:                                                       # 쓰러진 괴물은 목록에서 뺌
        for p in w.players:                                                       # 쏜 탄이 다 사라진 뒤에 (탄이 주인을 가리킴)
            if p.team == 1 and not p.alive and p.__dict__.get("_svgone") is None:
                p._svgone = t + 3.5
        w.players[:] = [p for p in w.players if p.team == 0 or p.alive or t < (p.__dict__.get("_svgone") or 0.0)]
    if s["q"] and t >= s["next"] and len(E) < _SV_MAX:
        for _ in range(min(3, len(s["q"]), _SV_MAX - len(E))):
            E.append(_sv_spawn(w, s["q"].pop(0), n))
        s["next"] = t + 1.5
    dm = (1.0 + 0.055 * n) * 1.09 ** max(0, n - 10)                               # 10번째 물결부터 가파르게
    for p in E:
        k = p._svk
        sp = p._svs
        if t < getattr(p, "frozen_until", 0.0):
            continue
        if t < getattr(p, "slow_until", 0.0):
            sp *= max(0.25, 1.0 - getattr(p, "slow_amount", 0.3))
        h = _sv_near(w, p.pos)
        if h is None:                                                             # 모두 쓰러짐
            break
        g = p.__dict__.get("_svd")
        if g is not None and t >= g[0]:                                           # 예고가 끝나 돌진 시작
            p._svd = None
            p._svm = (vec2(p.pos), vec2(g[1]), t, 0.32)
        m = p.__dict__.get("_svm")
        if m is not None:                                                         # 돌진 중
            u = min(1.0, (t - m[2]) / m[3])
            p.pos = m[0] + (m[1] - m[0]) * u
            if u >= 1.0:
                p._svm = None
            continue
        d = h.pos - p.pos
        L = max(1.0, d.length())
        d = d / L
        go = d
        if t < p.__dict__.get("_svw", 0.0):                                       # 예고하는 동안 멈춤
            go = vec2()
        elif k == "eye":
            go = d if L > 430 else -d if L < 300 else vec2(-d.y, d.x) * 0.6
            if t >= p._svt and L < 760:
                p._svt = t + max(1.5, 2.7 - 0.05 * n)
                for a in ((0,) if n < 9 else (-11, 11)):
                    b = _rd_shot(w, d.rotate(a), 330, 0.10 * dm, r=10, pos=p.pos + d * 26, life=3.0, col=(255, 110, 120))
                    b.owner = p
        elif k == "bull" and t >= p._svt and L < 620:
            p._svt = t + 3.6
            p._svw = t + 0.75
            g = p.pos + d * min(560.0, L + 160)
            g.x, g.y = max(80, min(WIDTH - 80, g.x)), max(80, min(HEIGHT - 80, g.y))
            _rd_tele(w, "line", p.pos, 0.75, 0.20 * dm, d=d, len=max(60.0, (g - p.pos).length()), w=62)
            p._svd = (t + 0.75, vec2(g))
        elif k == "bomb" and L < 92:
            _rd_tele(w, "circle", p.pos, 0.6, 0.22 * dm, r=118)
            p._svw = t + 9.0
            p._svt = t + 0.6
            p._svx = True
        elif k == "king" and t >= p._svt:
            p._svt = t + 3.4
            p._svw = t + 0.95
            _rd_tele(w, "circle", p.pos, 0.95, 0.28 * dm, r=235)
            if len(E) < _SV_MAX:
                for a in (-1, 1):
                    _sv_spawn(w, "slime", max(1, n - 3), p.pos + vec2(a * 70, 40))
        if p.__dict__.get("_svx") and t >= p._svt:
            p.alive = False
            s["kill"] += 1
            continue
        if L < p.radius + h.radius + 2:                                          # 내 몸 안으로 파고들지 않음 (겹치면 저격수 탄이 못 맞힘)
            go = -d * 1.6 if L > 2 else vec2(1.6, 0).rotate(p._svb * 997)
            sp = max(sp, 150.0)
        for q in E:                                                               # 서로 겹치지 않게
            if q is not p and q.alive:
                v = p.pos - q.pos
                z = p.radius + q.radius
                if v.length_squared() < z * z:
                    go = go + (v / max(1.0, v.length())) * 0.7
        q = p.pos + go * (sp * dt)
        p.pos = vec2(max(70, min(WIDTH - 70, q.x)), max(70, min(HEIGHT - 70, q.y)))
        p.vel = go * sp
        if L < p.radius + h.radius + 6 and t >= p.__dict__.get("_svc", 0.0) and h.alive:
            p._svc = t + 0.8
            _sv_hurt(w, p, {"king": 0.14, "bat": 0.045}.get(k, 0.065) * dm, h)
    for g in list(r["tg"]):
        if t >= g["t1"]:
            r["tg"].remove(g)
            for o in w._rd_party:
                if o.alive and _rd_inside(g, o.pos):
                    _sv_hurt(w, None, g["dmg"], o)
            g["done"] = t
            w.__dict__.setdefault("_rd_done", []).append(g)
            _sfx("boom", 0.6, g["p"] if g["k"] == "circle" else None, w)


def _sv_hurt(w, src, f, h=None):
    h = h or w._rd_party[0]
    a = src or next((p for p in w.players if p.team == 1), None)
    h.take_damage(_rd_base(h) * f, a)


_sv_tick_prev = _rd_tick


def _rd_tick(w, dt):
    return _sv_tick(w, dt) if w.__dict__.get("_sv") else _sv_tick_prev(w, dt)


_sv_me_prev = _mi_me


def _mi_me(w):
    return None if w.__dict__.get("_sv") else _sv_me_prev(w)                        # 미션 · 업적의 처치 수에는 안 셈


_sv_kill_prev = World.on_kill


def _sv_on_kill(self, attacker, victim):
    r = _sv_kill_prev(self, attacker, victim)
    if self.__dict__.get("_sv") and victim.team == 1:
        s = self._rd["sv"]
        s["kill"] += 1
        if self.damage_texts and self.damage_texts[-1][1] in VOICE_DEATH.get("ranger", ()):
            self.damage_texts.pop()
        self.__dict__["_bs_kf"] = []                                              # 처치 알림 줄은 끔 (너무 많이 쌓임)
        c = _SV_KIND.get(victim.__dict__.get("_svk"), _SV_KIND["slime"])[4]
        for i in range(5):
            v = vec2(random.uniform(8, 26), 0).rotate(i * 72 + random.uniform(-20, 20))
            self.skill_fx.append([victim.pos + v, 0.0, 9.0, c, 0.35])
        if victim.__dict__.get("_svk") == "bomb" and not victim.__dict__.get("_svx"):
            _rd_tele(self, "circle", victim.pos, 0.55, 0.16, r=105)
    return r


World.on_kill = _sv_on_kill


def _sv_draw(w, p, sf):
    if not p.alive:
        return
    k, t = p._svk, w.time
    c = _SV_KIND[k][4]
    x, y, r = int(p.pos.x), int(p.pos.y), p.radius
    dk = tuple(int(v * 0.55) for v in c)
    lt = tuple(min(255, int(v * 0.6 + 110)) for v in c)
    if getattr(p, "hit_flash_until", 0.0) > t or t - getattr(p, "_tw_ht", -9.0) < 0.06:
        c = (255, 255, 255)
    ph = t * 7 + p._svb * 5
    look = (min((o.pos for o in w._rd_party), key=lambda v: (v - p.pos).length_squared()) - p.pos)
    look = look.normalize() * r * 0.16 if look.length_squared() > 1 else vec2()
    pygame.draw.ellipse(sf, (10, 12, 20), (x - r, y + r * 0.62, r * 2, r * 0.6))
    if k in ("slime", "king"):
        q = math.sin(ph) * 0.12
        a, b = r * (1.08 + q), r * (0.95 - q)
        rc = pygame.Rect(int(x - a), int(y + r * 0.9 - b * 1.9), int(a * 2), int(b * 1.9))
        pygame.draw.ellipse(sf, dk, rc.inflate(6, 6))
        pygame.draw.ellipse(sf, c, rc)
        pygame.draw.ellipse(sf, lt, (rc.x + rc.w * 0.18, rc.y + rc.h * 0.12, rc.w * 0.32, rc.h * 0.22))
        y = rc.centery
        if k == "king":
            g = [(x - r * 0.62, rc.y + 8), (x - r * 0.72, rc.y - r * 0.5), (x - r * 0.3, rc.y - r * 0.12), (x, rc.y - r * 0.68), (x + r * 0.3, rc.y - r * 0.12), (x + r * 0.72, rc.y - r * 0.5), (x + r * 0.62, rc.y + 8)]
            pygame.draw.polygon(sf, (255, 232, 120), g)
            pygame.draw.polygon(sf, (150, 96, 20), g, 3)
    elif k == "bat":
        f = math.sin(ph * 2.4) * r * 0.9
        for sg in (-1, 1):
            pygame.draw.polygon(sf, dk, [(x + sg * r * 0.4, y), (x + sg * r * 2.1, y - f - 6), (x + sg * r * 1.8, y + r * 0.4 - f * 0.4), (x + sg * r * 1.1, y + r * 0.3), (x + sg * r * 0.5, y + r * 0.7)])
            pygame.draw.polygon(sf, c, [(x + sg * r * 0.35, y - r * 0.6), (x + sg * r * 0.75, y - r * 1.5), (x + sg * r * 0.9, y - r * 0.4)])
        pygame.draw.circle(sf, c, (x, y), int(r))
    elif k == "eye":
        pygame.draw.circle(sf, dk, (x, y), int(r + 4))
        pygame.draw.circle(sf, (252, 246, 240), (x, y), int(r))
        q = (x + look.x * 2.2, y + look.y * 2.2)
        pygame.draw.circle(sf, c, q, int(r * 0.58))
        pygame.draw.circle(sf, (24, 14, 24), q, int(r * 0.3))
    elif k == "bull":
        pygame.draw.circle(sf, dk, (x, y), int(r + 4))
        pygame.draw.circle(sf, c, (x, y), int(r))
        for sg in (-1, 1):
            pygame.draw.polygon(sf, (250, 240, 214), [(x + sg * r * 0.55, y - r * 0.7), (x + sg * r * 1.35, y - r * 1.35), (x + sg * r * 0.95, y - r * 0.3)])
        pygame.draw.ellipse(sf, lt, (x - r * 0.5, y + r * 0.2, r, r * 0.55))
    else:
        hot = p.__dict__.get("_svx")
        pygame.draw.circle(sf, (255, 90, 70) if hot and int(t * 14) % 2 else c, (x, y), int(r))
        pygame.draw.circle(sf, lt, (int(x - r * 0.35), int(y - r * 0.4)), max(2, int(r * 0.22)))
        pygame.draw.line(sf, (200, 170, 120), (x + r * 0.5, y - r * 0.8), (x + r * 0.95, y - r * 1.4), 4)
        pygame.draw.circle(sf, (255, 220, 90), (int(x + r * 0.95), int(y - r * 1.4)), 5 + int(2 * math.sin(ph * 3)))
    if k != "eye":
        z = max(3, int(r * 0.24))
        for sg in (-1, 1):
            q = (int(x + sg * r * 0.36 + look.x), int(y - r * 0.05 + look.y))
            pygame.draw.circle(sf, (255, 255, 255), q, z)
            pygame.draw.circle(sf, (20, 16, 32), (int(q[0] + look.x * 0.5), int(q[1] + look.y * 0.5)), max(2, z // 2 + 1))
            if k in ("king", "bull"):
                pygame.draw.line(sf, dk, (q[0] - sg * z, q[1] - z * 0.2), (q[0] + sg * z, q[1] - z * 1.5), 4)
    if p.hp < p.max_hp:
        bw = int(max(36, r * 2))
        pygame.draw.rect(sf, (20, 20, 30), (x - bw // 2 - 1, int(p.pos.y - r * 1.75) - 1, bw + 2, 8))
        pygame.draw.rect(sf, (255, 96, 96), (x - bw // 2, int(p.pos.y - r * 1.75), int(bw * max(0.0, p.hp / p.max_hp)), 6))


def _sv_rec():
    d = _pg_load().get("surv")
    if not isinstance(d, dict):
        d = _pg_load()["surv"] = {}
    return d


_sv_strip_prev = _tw_foe_strip


def _tw_foe_strip(ui, sc, run, r):
    if not run.get("sv"):
        return _sv_strip_prev(ui, sc, run, r)
    n = run["floor"]
    ui.panel(sc, r)
    ui.text(sc, "%d번째 물결" % n, (r.x + 40, r.y + 30), 46, (255, 214, 110) if n % 5 == 0 else (255, 255, 255))
    ui.text(sc, "왕슬라임이 나와요!" if n % 5 == 0 else "최고 기록 %d" % int(_sv_rec().get("best", 0) or 0), (r.x + 42, r.y + 98), 28, (200, 208, 236), bold=False)
    new = {2: "bat", 3: "eye", 4: "bomb", 5: "bull"}
    ks = [k for i, k in ((1, "slime"), (2, "bat"), (3, "eye"), (4, "bomb"), (5, "bull")) if n >= i] + (["king"] if n % 5 == 0 else [])

    class O:
        pass
    w_ = O()
    w_.time, me = _bs_time.time() % 1000, O()
    me.pos = vec2(r.centerx, r.y - 300)
    w_._rd_party = [me]
    for j, k in enumerate(ks):
        p = O()
        p.alive, p._svk, p.pos, p.radius, p._svb, p.hp, p.max_hp = True, k, vec2(r.x + 560 + j * 200, r.y + 76), min(36, _SV_KIND[k][3] * 1.35), j, 1, 1
        p._flat = True
        _sv_draw(w_, p, sc)
        ui.text(sc, _SV_KIND[k][0], (int(p.pos.x), r.y + 128), 24, (255, 226, 130) if new.get(n) == k else (214, 222, 246), center=True)


def _sv_hud(sc, w, run):
    ui = _ui_for_screen()
    s = w._rd["sv"]
    left = len(s["q"]) + sum(1 for p in w.players if p.team == 1 and p.alive)
    ui.text(sc, "물결 %d" % s["n"], (WIDTH // 2, 118), 46, (255, 255, 255), center=True)
    ui.text(sc, "남은 괴물 %d  ·  처치 %d" % (left, s["kill"]), (WIDTH // 2, 172), 28, (255, 226, 140), center=True, bold=False)
    x, y = 24, 150
    for i, (k, n) in enumerate(run["aug"].items()):
        b = _tw_badge(k, 44)
        c = (x + 22 + (i % 2) * 54, y + 22 + (i // 2) * 54)
        sc.blit(b, b.get_rect(center=c))
        if n > 1:
            ui.text(sc, str(n), (c[0] + 16, c[1] + 2), 21, (255, 236, 150), center=True)
    u = w.time - s["t0"]
    if u < 1.6:
        ui.text(sc, "%d번째 물결" % s["n"], (WIDTH // 2, int(HEIGHT * 0.32)), 96, (255, 214, 110) if s["n"] % 5 == 0 else (255, 255, 255), center=True)


def _sv_result(screen, run, w, best, dust):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    _bs_music("menu")
    pan = pygame.Rect(WIDTH // 2 - 620, 220, 1240, 600)
    a, b = pygame.Rect(WIDTH // 2 - 430, 880, 410, 110), pygame.Rect(WIDTH // 2 + 20, 880, 410, 110)
    t0 = _bs_time.time()
    n = run["floor"] - 1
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
        ui.text(screen, "새 기록!" if best else "버티기 끝", (WIDTH // 2, 70), 88, (255, 226, 120) if best else (255, 255, 255), center=True)
        ui.panel(screen, pan)
        f = _hero(run["me"], 330) or _v100_face(run["me"], 220, False)
        screen.blit(f, f.get_rect(midbottom=(pan.x + 230, pan.y + 480)))
        x = pan.x + 480
        ui.text(screen, "물결 %d번 막음" % n, (x, pan.y + 60), 76, (255, 255, 255))
        ui.text(screen, "처치 %d   ·   최고 물결 %d" % (w._rd["sv"]["kill"], int(_sv_rec().get("best", 0) or 0)), (x + 2, pan.y + 170), 34, (255, 232, 150))
        ui.text(screen, "별가루 +%d" % dust, (x + 2, pan.y + 226), 30, (200, 210, 240), bold=False)
        for i, (k, q) in enumerate(list(run["aug"].items())[:16]):
            bd = _tw_badge(k, 60)
            c = (x + 36 + (i % 8) * 88, pan.y + 340 + (i // 8) * 110)
            screen.blit(bd, bd.get_rect(center=c))
            ui.text(screen, _TW_AUG[k][0] + (" %d" % q if q > 1 else ""), (c[0], c[1] + 36), 19, (220, 226, 246), center=True, bold=False)
        ui.button(screen, a, "다시 하기", "sv_again", (49, 130, 246), size=40)
        ui.button(screen, b, "나가기", "sv_quit", (52, 54, 66), size=40)
        pygame.display.flip()


def _sv_begin(w, run):
    s = w._rd["sv"]
    n = s["n"] = run["floor"]
    s["q"] = _sv_wave(n, random.Random(run["seed"] * 131 + n * 7))
    s["next"] = w.time + 1.0
    s["t0"] = w._tw_t0 = w.time
    h = w._rd_party[0]
    keep = h.hp
    _rn_ready(h, run["aug"])
    h.hp = min(h.max_hp, keep + h.max_hp * 0.30)                                   # 물결 사이 회복
    w._rd["tg"], w._rd["ev"] = [], []
    for b in w.bullets:
        b.alive = False


def _sv_play(screen, font, kc, me):
    """반환 (run, 월드) / None = 도중에 그만둠"""
    run = {"sv": True, "rush": True, "me": me, "seed": random.randrange(1, 10 ** 6), "floor": 1, "aug": {}, "hp": 1.0, "salt": 0, "reroll": 3, "lives": 1, "order": [], "gun": False}
    w, h = _sv_world(screen, font, kc, me)
    clk = pygame.time.Clock()
    _bs_music("battle")
    while True:
        k = _tw_pick(screen, run)
        if k is None:
            return run, w
        run["aug"][k] = run["aug"].get(k, 0) + 1
        run["salt"] = 0
        _rn_add(h, run["aug"], k)
        _sv_begin(w, run)
        TOUCHUI.in_match = True
        TOUCHUI.release_all()
        end = None
        try:
            while True:
                dt = min(0.05, clk.tick(FPS) / 1000.0)
                w.fps = 1.0 / dt if dt > 0 else 0.0
                quit_ = False
                for ev in pygame.event.get():
                    if ev.type == pygame.QUIT:
                        pygame.quit()
                        raise SystemExit
                    if (ev.type in _UX_BG and end is None) or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)):
                        if end is None and _pause_menu(screen, font, w, False) == "quit":
                            quit_ = True
                        clk.tick()
                        break
                    if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_r, -1):
                        continue
                    w.handle_event(ev)
                if quit_:
                    return run, w
                n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1
                for _ in range(n):
                    w.update(dt / n * (0.4 if end is not None else 1.0))
                if w.state in ("round_over", "match_over"):
                    w.state = "playing"
                w.remaining = max(w.remaining, 60.0)
                now = _bs_time.time()
                if end is None:
                    if not h.alive:
                        end = ("lose", now)
                        _sfx("lose", 1.0)
                    elif not w._rd["sv"]["q"] and not any(p.team == 1 and p.alive for p in w.players):
                        end = ("win", now)
                        _sfx("win", 0.9)
                screen.fill((0, 0, 0))
                w.draw()
                _sv_hud(screen, w, run)
                if end is not None:
                    _ui_for_screen().text(screen, "막아냈어요!" if end[0] == "win" else "쓰러졌어요", (WIDTH // 2, int(HEIGHT * 0.40)), 100, (150, 255, 190) if end[0] == "win" else (255, 140, 140), center=True)
                pygame.display.flip()
                if end is not None and now - end[1] > 1.2:
                    break
        finally:
            TOUCHUI.in_match = False
            TOUCHUI.release_all()
        if end[0] == "lose":
            return run, w
        run["floor"] += 1


def run_survival(screen, font, kc):
    me = _bs_pick(screen, "서바이벌", "몰려오는 괴물을 혼자 막아요 · 물결마다 능력을 하나 골라요", random_token=True)
    if me is None:
        return
    while True:
        a = random.choice([x for x in BRAWLER_TYPES if x not in ("heist_safe", "sandbag", "random")]) if me == "random" else me
        _ux_recent(a)
        run, w = _sv_play(screen, font, kc, a)
        n = run["floor"] - 1
        if n == 0 and not run["aug"]:
            _bs_music("menu")
            return
        rec = _sv_rec()
        best = n > int(rec.get("best", 0) or 0)
        if best:
            rec["best"] = n
        rec["kill"] = int(rec.get("kill", 0) or 0) + w._rd["sv"]["kill"]
        dust = 6 * n + (20 if best else 0)
        _mi_data()["dust"] += dust
        _ml_gain(a, 15 + 9 * n)
        _mi_add("chars", arch=a)
        _mi_add("play")
        _ac_check()
        _pg_save()
        if not _sv_result(screen, run, w, best, dust):
            return


_sv_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _sv_pgclean_prev(s)
    r = s.get("surv") if isinstance(s.get("surv"), dict) else {}
    out["surv"] = {k: _bk_int(r.get(k), 0, 10 ** 7, 0) for k in ("best", "kill", "duo") if r.get(k)}
    return out
