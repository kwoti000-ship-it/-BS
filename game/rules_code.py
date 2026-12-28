# ======================= V111: 변칙전 (매판 규칙 2개가 바뀌는 3대3) =======================
# 규칙은 양 팀 모두에게 똑같이 적용. 온라인/랭킹전에는 안 쓰임 (_RL 은 변칙전 메뉴에서만 켜짐)
_RL = [None]                # 다음에 만드는 월드에 붙일 규칙 목록 (변칙전이 아니면 None)
_RL_ME = [None]             # 3대3 에서 내가 고른 캐릭터
# id: (이름, 설명, 색, 그림, 탑 능력, 같이 못 나오는 묶음)
_RL_SET = {
    "giant": ("거인국", "모두 몸집이 크고 체력 +60%", (180, 130, 90), "giant", {"giant": 1}, "hp"),
    "glass": ("한 방 승부", "모든 피해가 2배", (240, 130, 210), "glass", {}, "dmg"),
    "spam": ("스킬 난사", "스킬 쿨타임이 3분의 1", (150, 120, 250), "focus", {}, "cd"),
    "speed": ("초고속", "모두 1.4배 빠르게 움직임", (90, 190, 250), "swift", {}, "spd"),
    "vamp": ("흡혈귀 파티", "준 피해의 30%를 회복", (206, 50, 84), "vamp", {"vamp": 3}, "heal"),
    "blades": ("칼날 폭풍", "모두 회전 칼날 4개", (200, 206, 226), "blades", {"blades": 3}, "aura"),
    "drone": ("드론 전쟁", "모두 드론 2대를 데리고 나옴", (90, 220, 220), "drone", {"drone": 2}, "aura"),
    "bolt": ("번개 축제", "평타 4번 맞힐 때마다 번개 사슬", (240, 210, 70), "bolt", {"bolt": 2}, "aura"),
    "split": ("탄막 잔치", "평타마다 양옆으로 탄이 더 나감", (250, 190, 70), "split", {"split": 2}, "shot"),
    "sniper": ("저격 대회", "평타 사거리 +60%", (110, 160, 230), "reach", {}, "shot"),
    "phoenix": ("불사조", "모두 라운드마다 한 번 부활", (255, 150, 60), "revive", {"revive": 1}, "life"),
    "boom": ("폭탄 유언", "쓰러지면 주변 적에게 폭발", (240, 100, 60), "burn", {}, "life"),
    "orbs": ("오브 소나기", "맵 곳곳에 오브가 쏟아짐", (90, 210, 130), "vital", {}, "map"),
    "meteor": ("운석 비", "빨간 원을 피하세요. 누구든 맞음", (230, 90, 60), "hunter", {}, "map"),
    "swap": ("자리 바꾸기", "15초마다 모두의 위치가 뒤섞임", (190, 110, 240), "combo", {}, "map"),
    "hyper": ("하이퍼 타임", "하이퍼차지가 저절로 빠르게 참", (180, 90, 255), "berserk", {}, "cd"),
}


def _rl_draw2(avoid=()):
    ids = [k for k in _RL_SET if k not in avoid]
    random.shuffle(ids)
    a = ids[0]
    b = next(k for k in ids[1:] if _RL_SET[k][5] != _RL_SET[a][5])
    return [a, b]


def _rl_archs(w, team, pool):
    """3대3 팀 뽑기: 내가 고른 캐릭터는 다른 자리에 안 나오게"""
    me = _RL_ME[0]
    if me is not None and me in pool:
        pool.remove(me)
    out = [pool.pop() for _ in range(3)]
    if me is not None and team == 0:
        out[1] = me
    return out


def _rl_lane(team, lane_arch):
    """내 자리는 가운데 줄"""
    me = _RL_ME[0]
    if me is not None and team == 0 and me in lane_arch:
        i = lane_arch.index(me)
        lane_arch[i], lane_arch[1] = lane_arch[1], lane_arch[i]
    return lane_arch


def _rl_apply(w, p):
    """선수 하나에 규칙 적용 (릴레이·부활로 새로 나온 선수도)"""
    p._rl_ok = True
    if p.archetype in ("heist_safe", "sandbag") or getattr(p, "is_boss", False) or not _tw_main(p):
        return
    aug = {}
    for r in w._rl:
        aug.update(_RL_SET[r][4])
    hp = p.hp / max(1.0, p.max_hp)
    _tw_apply(p, aug)
    p.hp = p.max_hp * hp
    if "glass" in w._rl:
        p._tw_dm *= 2.0
    if "speed" in w._rl:
        p._orb_sp = getattr(p, "_orb_sp", 1.0) * 1.4
    if "sniper" in w._rl:
        p._orb_rg = getattr(p, "_orb_rg", 1.0) * 1.6
    if "spam" in w._rl:
        for s in {id(x): x for x in (getattr(p, "skill_q", None), getattr(p, "skill_e", None), getattr(p, "skill", None)) if x is not None}.values():
            if getattr(s, "cooldown", 0):
                s.cooldown = max(0.8, s.cooldown * 0.34)


_rl_init_prev = World.__init__


def _rl_init(self, *a, **k):
    _rl_init_prev(self, *a, **k)
    if _RL[0]:
        self._rl = list(_RL[0])
        self._tw_on = True
        self._rl_t0 = _bs_time.time()


World.__init__ = _rl_init


def _rl_tick(w, dt):
    t = w.time
    for p in list(w.players):
        if not p.__dict__.get("_rl_ok"):
            _rl_apply(w, p)
    if w.__dict__.get("_rl_round") != w.round:                                   # 라운드가 바뀌면 부활·운석·자리 바꾸기 초기화
        w._rl_round = w.round
        w._rl_met = []
        w._rl_next = t + 3.0
        w._rl_swap = t + 15.0
        for p in w.players:
            if p.__dict__.get("_tw", {}).get("revive"):
                p._tw_rev = 1
    R = w._rl
    if "hyper" in R:
        for p in w.players:
            if p.alive and hasattr(p, "hyper_charge") and not getattr(p, "hyper_charge_active", False):
                mx = float(getattr(p, "hyper_charge_max", 100.0) or 100.0)
                p.hyper_charge = min(mx, p.hyper_charge + mx * dt / 14.0)
    if "orbs" in R and t >= w.__dict__.get("_rl_orb", 2.0) and hasattr(w, "powerups"):
        w._rl_orb = t + 1.3
        if len(w.powerups) < 14:
            w.spawn_powerup()
    if "meteor" in R:
        if t >= w._rl_next:
            w._rl_next = t + random.uniform(0.7, 1.3)
            L = [p for p in w.players if p.alive and _tw_main(p)]
            q = random.choice(L).pos + vec2(random.uniform(-190, 190), random.uniform(-190, 190)) if L and random.random() < 0.6 \
                else vec2(random.uniform(90, WIDTH - 90), random.uniform(90, HEIGHT - 90))
            w._rl_met.append([vec2(q), t + 1.25, 105.0])
        for m in list(w._rl_met):
            if t >= m[1]:
                w._rl_met.remove(m)
                for p in list(w.players):
                    if p.alive and _tw_main(p) and (p.pos - m[0]).length() < m[2] + p.radius * 0.5:
                        p.take_damage(_rd_base(p) * 0.22, None)
                w.skill_fx.append([vec2(m[0]), 0.0, m[2], (255, 120, 50), 0.4])
                _nfx(w, "ring", vec2(m[0]), 0.4, r0=20, r1=m[2] + 30, c=(255, 170, 80))
                _sfx("boom", 0.7, m[0], w)
    if "swap" in R:
        if t >= w._rl_swap:
            w._rl_swap = t + 15.0
            L = [p for p in w.players if p.alive and _tw_main(p)]
            pos = [vec2(p.pos) for p in L]
            if len(L) > 1:
                k = random.randrange(1, len(L))
                for p, q in zip(L, pos[k:] + pos[:k]):
                    _nfx(w, "ring", vec2(p.pos), 0.5, r0=70, r1=10, c=(200, 130, 255))
                    p.pos = vec2(q)
                    p.shield_until = max(getattr(p, "shield_until", 0.0), t + 0.5)
                    if hasattr(p, "path"):
                        p.path = []
                _sfx("dash", 1.0)


_rl_up_prev = World.update


def _rl_update(self, dt):
    if self.__dict__.get("_rl") and self.state == "playing":
        _rl_tick(self, dt)
    return _rl_up_prev(self, dt)


World.update = _rl_update
_rl_die_prev = Player.die


def _rl_die(self, attacker):
    r = _rl_die_prev(self, attacker)
    w = self.world
    if "boom" in (w.__dict__.get("_rl") or ()) and not self.alive and _tw_main(self):
        c = vec2(self.pos)
        w.skill_fx.append([c, 0.0, 190.0, (255, 140, 60), 0.45])
        _nfx(w, "ring", c, 0.5, r0=20, r1=210, c=(255, 190, 90))
        _sfx("boom", 0.9, c, w)
        for e in _tw_foes(self):
            if (e.pos - c).length() < 190 + e.radius * 0.5:
                _tw_hit(self, e, _rd_base(e) * 0.35)
    return r


Player.die = _rl_die
_rl_nfx_prev = _nfx_draw


def _nfx_draw(w):
    if w.__dict__.get("_rl_met"):                                                # 운석: 채워지는 빨간 원 → 떨어지는 돌
        sc, t = w.screen, w.time
        for q, at, r in w._rl_met:
            u = max(0.0, min(1.0, 1.0 - (at - t) / 1.25))
            c = (int(q.x), int(q.y))
            pygame.draw.circle(sc, (120, 30, 24), c, int(r * u), max(1, min(int(r * u), 18)) if u > 0.05 else 1)
            pygame.draw.circle(sc, (255, 90, 60), c, int(r), 4)
            if u > 0.55:
                k = (1.0 - u) / 0.45
                x, y = c[0] + int(160 * k), c[1] - int(520 * k)
                pygame.draw.line(sc, (255, 180, 80), (x + 34, y - 110), (x, y), 16)
                pygame.draw.circle(sc, (90, 60, 56), (x, y), 26)
                pygame.draw.circle(sc, (255, 150, 60), (x, y), 26, 5)
    _rl_nfx_prev(w)


# ---- 규칙 카드 뽑기 화면 ----
def _rl_card(ui, sc, r, k, now, hv=0.0):
    nm, ds, col, ic, _a, _g = _RL_SET[k]
    sc.blit(GLASSUI.slab(r.w, r.h, tuple(int(c * 0.5) for c in col), 232, 40, 8, glow=col if hv > 0.5 else None), r.topleft)
    o = GLASSUI.orb(150, col)
    c = (r.centerx, r.y + 130 + int(math.sin(now * 2 + r.x) * 4))
    sc.blit(o, o.get_rect(center=c))
    _tw_icon(sc, ic, c, 54)
    ui.text(sc, nm, (r.centerx, r.y + 232), 54, (255, 255, 255), center=True)
    ui.text(sc, ds, (r.centerx, r.y + 312), 28, (232, 236, 252), center=True, bold=False)


def _rl_screen(screen, mode_name):
    """반환: 규칙 목록 / None (뒤로)"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    pick = _rl_draw2()
    t0 = _bs_time.time()
    left = 2
    snd = [-1, False]
    back = pygame.Rect(60, 40, 170, 70)
    R = [pygame.Rect(WIDTH // 2 - 540 + i * 560, 250, 520, 400) for i in range(2)]
    go = pygame.Rect(WIDTH // 2 - 300, 740, 600, 120)
    re_ = pygame.Rect(WIDTH // 2 - 200, 890, 400, 80)
    ids = list(_RL_SET)
    while True:
        clk.tick(60)
        now = _bs_time.time()
        u = now - t0
        done = u > 1.5
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            hit = None
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                hit = "go" if ev.key in (pygame.K_RETURN, pygame.K_SPACE) else "re" if ev.key == pygame.K_r else None
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                hit = "go" if go.collidepoint(ev.pos) else "re" if re_.collidepoint(ev.pos) else None
            if hit == "go" and done:
                return pick
            if hit == "re" and done and left > 0:
                left -= 1
                pick = _rl_draw2(pick)
                t0 = now
                u, done = 0.0, False
                snd = [-1, False]
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "rl_back", (52, 54, 66), size=30)
        ui.text(screen, "이번 판 규칙", (WIDTH // 2, 50), 72, (255, 255, 255), center=True)
        ui.text(screen, mode_name + "  ·  양 팀 모두에게 똑같이 적용돼요", (WIDTH // 2, 150), 28, (196, 204, 230), center=True, bold=False)
        for i in range(2):
            stop = 0.9 + 0.6 * i
            if u >= stop:
                k = pick[i]
                e = min(1.0, (u - stop) / 0.2)
                r = R[i].move(0, int(-26 * math.sin(e * math.pi)))
            else:
                n = int((u / stop) ** 0.7 * 16)
                k = ids[(n * 5 + i * 7) % len(ids)]
                r = R[i]
                if i == (0 if u < 0.9 else 1) and n != snd[0]:
                    snd[0] = n
                    _sfx("tick", 0.6)
            _rl_card(ui, screen, r, k, now, 1.0 if u >= stop else 0.0)
        if done and not snd[1]:
            snd[1] = True
            _sfx("step_ok", 1.0)
        ui.button(screen, go, "시작", "rl_go", (49, 130, 246), enabled=done, size=52)
        ui.button(screen, re_, "다시 뽑기 (%d번 남음)" % left, "rl_re", (74, 78, 104), enabled=done and left > 0, size=30)
        pygame.display.flip()


_rl_draw_prev = World.draw


def _rl_draw(self, *a, **k):
    r = _rl_draw_prev(self, *a, **k)
    R = self.__dict__.get("_rl")
    if not R or self.state == "match_over":
        return r
    try:
        sc = getattr(self, "_real_screen", None) or self.screen
        if getattr(self, "_online", False) and self.time < 2.4:                   # 온라인: 시작할 때 규칙 카드를 잠깐 크게 보여 줌
            ui = _ui_for_screen()
            e = min(1.0, self.time / 0.25, (2.4 - self.time) / 0.4)
            for i, q in enumerate(R):
                rc = pygame.Rect(WIDTH // 2 - 540 + i * 560, int(290 - 40 * (1 - e)), 520, 400)
                if e > 0.05:
                    _rl_card(ui, sc, rc, q, _bs_time.time(), 1.0)
        z = 1.3 if TOUCHUI.ANDROID else 1.0
        f = _ui_font_big(int(20 * z))
        x, y = int(18 * z), int(170 * z)
        d = int(38 * z)
        for i, q in enumerate(R):                                                # 왼쪽에 규칙 이름표
            c = self.__dict__.setdefault("_rl_tag", {}).get(q)
            if c is None:
                nm, _ds, col, ic, _a, _g = _RL_SET[q]
                t = f.render(nm, True, (255, 255, 255))
                c = pygame.Surface((d + t.get_width() + int(24 * z), d + 4), pygame.SRCALPHA)
                pygame.draw.rect(c, (16, 20, 44, 190), c.get_rect(), border_radius=d // 2)
                o = GLASSUI.orb(d - 4, col)
                m = (d // 2 + 2, d // 2 + 2)
                c.blit(o, o.get_rect(center=m))
                _tw_icon(c, ic, m, d * 0.34)
                c.blit(t, (d + int(10 * z), (d + 4 - t.get_height()) // 2))
                self._rl_tag[q] = c
            sc.blit(c, (x, y + i * (d + 10)))
        if "swap" in R and 0 < getattr(self, "_rl_swap", 99.0) - self.time < 3.0:
            self.blit_text_with_outline("%d초 뒤 자리 바꾸기" % math.ceil(self._rl_swap - self.time), (WIDTH // 2, int(HEIGHT * 0.2)), (220, 160, 255), font=_ui_font_big(int(40 * z)), center=True)
    except Exception:
        pass
    return r


World.draw = _rl_draw
