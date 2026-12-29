# ======================= V131: 내가 보스 — 레이드 보스를 직접 움직여 AI 도전자 셋씩 막아 내기 =======================
# 보스 몸은 레이드 것 그대로. 이동·평타·Q·E·대시 입력이 보스 공격으로 바뀜
_IM_K = {       # Q · E · 대시: (이름, 공격, 쿨타임, 아이콘)
    "golem": (("내리찍기", "_pt_slam", 5.5, "attack"), ("돌진", "_pt_charge", 6.0, "move"), ("불고리", "_pt_rings", 11.0, "trap")),
    "queen": (("나선 탄", "_pt_spiral", 6.5, "attack"), ("십자 광선", "_pt_cross", 7.0, "trap"), ("탄막 벽", "_pt_wall", 12.0, "attack")),
    "lord": (("그림자 베기", "_pt_blink", 5.0, "move"), ("낫 세례", "_pt_scythe", 6.0, "attack"), ("죽음의 원", "_pt_safe", 14.0, "trap")),
    "kraken": (("촉수", "_pt_tent", 5.5, "attack"), ("거품 폭탄", "_pt_bubble", 6.0, "trap"), ("소용돌이", "_pt_pool", 12.0, "cc")),
    "clock": (("시곗바늘", "_pt_hand", 6.0, "attack"), ("메아리", "_pt_echo", 6.5, "trap"), ("네 칸 폭발", "_pt_quad", 13.0, "trap")),
}
_IM_UP = {
    "hp": ("두꺼운 껍질", "최대 체력 +20%, 체력 30% 회복", (90, 200, 120)),
    "dm": ("무거운 주먹", "모든 피해 +20%", (235, 90, 80)),
    "cd": ("끓는 피", "스킬 쿨타임 -18%", (90, 150, 255)),
    "sp": ("가벼운 발", "이동 속도 +22%", (255, 200, 80)),
    "at": ("덤 한 발", "평타 탄 +1", (220, 120, 255)),
    "eat": ("포식", "도전자를 쓰러뜨릴 때마다 체력 6% 회복", (255, 130, 160)),
}
_IM_ON = [None]


def _im_rec():
    d = _pg_load().get("imb")
    if not isinstance(d, dict):
        d = _pg_load()["imb"] = {}
    return d


_im_icons_prev = _bs_icons_for


def _bs_icons_for(arch, *a, **k):
    if _IM_ON[0] and arch == "tank":
        s = _IM_K[_IM_ON[0]]
        return {"q": s[0][3], "e": s[1][3], "f": s[2][3]}
    return _im_icons_prev(arch, *a, **k)


def _im_team(w, n):
    """n번째 도전자 셋"""
    r = w._rd
    pool = [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random", "tank", "sans", "saitama")]
    x = WIDTH * 0.12 if r["pos"].x > WIDTH / 2 else WIDTH * 0.88
    k = 3 + (n > 5) + (n > 10)
    L = []
    for i, a in enumerate(random.sample(pool, k)):
        q = w.create_player(_tl_name(a), 0, vec2(x, HEIGHT / 2 + (i - (k - 1) / 2.0) * 180), a, is_human=False, loadout=random_loadout_for_brawler(a))
        q.lane, q.control = 0, None
        q._tw, q._tw_dm = {}, 0.37 * 1.19 ** (n - 1)
        q.shield_until = w.time + 1.5
        q._bs_force_pro = True
        L.append(q)
        _nfx(w, "ring", vec2(q.pos), 0.6, r0=10, r1=140, c=(130, 230, 255))
    w.players[:] = L + [p for p in w.players if p is r["boss"]]
    w._rd_party = L
    for b in w.bullets:
        b.alive = False
    r["bk"], r["ev"], r["tg"], r["mv"] = {}, [], [], None
    r["back"] = []
    r["dm"] = w._im["dm"] * 0.86 ** (n - 1)
    w._im["n"], w._im["t"] = n, w.time
    r["msg"] = ("%d번째 도전자들!" % n, w.time)


def _im_wire(w, B, kind):
    """보스 몸의 이동·평타·스킬 입력을 보스 공격으로 바꿈"""
    s = _IM_K[kind]
    for sk, q in ((B.skill_q, s[0]), (B.skill_e, s[1])):
        sk.cooldown, sk.ready_at = q[2], 0.0

    def move(dt, grid, mv):
        r = w._rd
        if mv.length_squared() > 0.01 and r["mv"] is None:
            r["pos"] = r["pos"] + mv.normalize() * (170.0 * w._im["sp"] * dt)

    def cast(j):
        def f(t, d=None):
            m, r = w._im, w._rd
            sk = (B.skill_q, B.skill_e)[j] if j < 2 else None
            if (t < sk.ready_at if sk else t < m["d"]) or r["mv"] is not None:
                return False
            if d is not None and d.length_squared() > 0:
                m["aim"] = d.normalize()
            if j == 2 and r["ph"] < 1:
                if t - m.get("tip", -9) > 1.5 and not w.__dict__.get("_rd_net"):
                    m["tip"] = t
                    r["msg"] = ("체력이 66% 아래면 쓸 수 있어요", t)
                return False
            q = _IM_K[r["kind"]][j]
            globals()[q[1]](w, B, r["ph"])
            if sk:
                sk.ready_at = t + q[2] * m["cd"]
            else:
                m["d"] = t + q[2] * m["cd"]
            _sfx("ske" if j else "skq", 0.8)
            return True
        return f
    B.move, B.fire, B.blink = move, lambda t, d: _im_shoot(w, B, t, d), cast(2)
    B.cast_skill_q, B.cast_skill_e = cast(0), cast(1)


def _im_world(screen, font, kc, kind, sim=False):
    w, h, B = _rd_world(screen, font, kc, "ranger", kind, "norm", sim=sim)
    w._im = {"n": 1, "t": w.time, "dm": 1.35, "cd": 1.0, "sp": 1.0, "at": 0, "eat": 0, "sh": 0.0, "d": 0.0, "aim": vec2(-1, 0), "kill": 0}
    w._rd["lives"] = 0
    w._rd["next"] = 1e12
    B.max_hp = B.hp = 70000.0
    B.is_human, B.control = True, "wasd"
    w.humans, w.human = [B], B
    w.is_duel_mode = False
    _im_wire(w, B, kind)
    _im_team(w, 1)
    return w, B


def _im_shoot(w, B, t, d):
    m, k = w._im, w._rd["kind"]
    if t < m["sh"] or d.length_squared() == 0 or w._rd["mv"] is not None:
        return
    d = d.normalize()
    m["aim"] = d
    n, gap, sp, dm, rr, cd = {"golem": (3, 15, 470, 0.085, 15, 0.75), "queen": (5, 11, 430, 0.05, 10, 0.6), "lord": (2, 9, 640, 0.095, 12, 0.6), "kraken": (1, 14, 430, 0.17, 24, 0.75), "clock": (2, 7, 760, 0.07, 10, 0.45), "yeti": (3, 12, 450, 0.08, 16, 0.7)}[k]
    n += m["at"]
    m["sh"] = t + cd
    for i in range(n):
        _rd_shot(w, d.rotate((i - (n - 1) / 2.0) * gap), sp, dm, r=rr, life=2.2)
    _sfx("shot4", 0.6)


_im_target_prev = _rd_target


def _rd_target(w):
    """내가 보스일 때는 노린 방향에서 가장 가까운 상대"""
    m = w.__dict__.get("_im")
    if m is None:
        return _im_target_prev(w)
    c = w._rd["pos"]
    L = _rd_team(w)
    return min(L, key=lambda p: (p.pos - c).length() * (1.6 - (p.pos - c).normalize().dot(m["aim"]) if (p.pos - c).length_squared() > 1 else 1)) if L else None


def _im_pick(screen, w, ui, R0):
    """팀 하나를 막을 때마다 강화 하나"""
    ks = R0.sample(list(_IM_UP), 3)
    clk = pygame.time.Clock()
    bg = GLASSUI.blurred(screen, None, 14, 0.4)
    R = [pygame.Rect(WIDTH // 2 - 660 + i * 450, 340, 420, 400) for i in range(3)]
    TOUCHUI.in_match = False
    TOUCHUI.release_all()
    t0 = _bs_time.time()
    try:
        while True:
            clk.tick(60)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                j = None
                if ev.type == pygame.KEYDOWN and pygame.K_1 <= ev.key <= pygame.K_3:
                    j = ev.key - pygame.K_1
                if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and _bs_time.time() - t0 > 0.35:
                    j = next((i for i, r in enumerate(R) if r.collidepoint(ev.pos)), None)
                if j is not None:
                    _sfx("pick", 0.9)
                    return ks[j]
            ui.update_mouse()
            screen.blit(bg, (0, 0))
            ui.text(screen, "%d팀을 막았어요!" % w._im["n"], (WIDTH // 2, 130), 84, (255, 228, 120), center=True)
            ui.text(screen, "강화 하나를 골라요", (WIDTH // 2, 240), 36, (226, 232, 250), center=True, bold=False)
            for i, (k, r) in enumerate(zip(ks, R)):
                nm, ds, col = _IM_UP[k]
                hv = ui._h("im%d" % i, r)
                q = r.move(0, int(-10 * hv))
                screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(c * 0.55) for c in col), 235, 44, 8, glow=col if hv > 0.5 else None), q.topleft)
                o = GLASSUI.orb(150, col)
                screen.blit(o, o.get_rect(center=(q.centerx, q.y + 120)))
                b = pygame.Rect(0, 0, 100, 100)
                b.center = (q.centerx, q.y + 120)
                TOUCHUI.draw_icon(screen, {"hp": "shield", "dm": "attack", "cd": "buff", "sp": "move", "at": "aoe", "eat": "heal"}[k], b.centerx, b.centery, 40)
                ui.text(screen, nm, (q.centerx, q.y + 220), 44, (255, 255, 255), center=True)
                for j, s in enumerate(ds.split(", ")):
                    ui.text(screen, s, (q.centerx, q.y + 290 + j * 38), 28, (240, 242, 252), center=True, bold=False)
            pygame.display.flip()
    finally:
        TOUCHUI.in_match = True
        TOUCHUI.release_all()


def _im_apply(w, k):
    m, B = w._im, w._rd["boss"]
    if k == "hp":
        B.max_hp *= 1.2
        B.hp = min(B.max_hp, B.hp + B.max_hp * 0.3)
    elif k == "dm":
        m["dm"] *= 1.2
    elif k == "cd":
        m["cd"] *= 0.82
    elif k == "sp":
        m["sp"] *= 1.22
    elif k == "at":
        m["at"] += 1
    else:
        m["eat"] += 1


def _im_next(w, k):
    """다음 팀: 체력 25% 회복 + 고른 강화"""
    B = w._rd["boss"]
    B.hp = min(B.max_hp, B.hp + B.max_hp * 0.25)
    if k:
        _im_apply(w, k)
    _im_team(w, w._im["n"] + 1)


_im_kill_prev = World.on_kill


def _im_on_kill(self, attacker, victim):
    r = _im_kill_prev(self, attacker, victim)
    m = self.__dict__.get("_im")
    if m is not None and victim in self._rd_party:
        m["kill"] += 1
        B = self._rd["boss"]
        if m["eat"] and B.alive:
            B.hp = min(B.max_hp, B.hp + B.max_hp * 0.06 * m["eat"])
    return r


World.on_kill = _im_on_kill


def _im_fight(screen, font, kc, kind):
    """반환: 막은 팀 수, 쓰러뜨린 수 / None(그만두기)"""
    w, B = _im_world(screen, font, kc, kind)
    R0 = random.Random()
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    nm0 = BRAWLER_SKILL_NAMES["tank"]
    BRAWLER_SKILL_NAMES["tank"] = dict(nm0, Q=_IM_K[kind][0][0], E=_IM_K[kind][1][0], DASH=_IM_K[kind][2][0])
    ko0 = BRAWLER_KO_NAME["tank"]
    BRAWLER_KO_NAME["tank"] = _RD_BOSS[kind][0]
    _IM_ON[0] = kind
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    _bs_music("clutch")
    _sfx("vs", 1.0)
    t0, end, won = _bs_time.time(), None, None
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
                        return None
                    clk.tick()
                    break
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_r, -1):
                    continue
                w.handle_event(ev)
            n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1
            for _ in range(n):
                w.update(dt / n * (0.35 if end is not None or won is not None else 1.0))
            if w.state in ("round_over", "match_over"):
                w.state = "playing"
            w.remaining = max(w.remaining, 60.0)
            w.time_in_round = min(w.time_in_round, 100.0)
            now = _bs_time.time()
            if end is None and won is None:
                if not B.alive:
                    end = now
                    _sfx("lose", 1.0)
                elif not any(p.alive for p in w._rd_party):
                    won = now
                    _sfx("win", 1.0)
            screen.fill((0, 0, 0))
            w.draw()
            _im_hud(screen, w, now, t0)
            if end is not None:
                ui.text(screen, "보스가 쓰러졌다!", (WIDTH // 2, int(HEIGHT * 0.40)), 110, (255, 150, 140), center=True)
            pygame.display.flip()
            if won is not None and now - won > 1.0:
                won = None
                _im_next(w, _im_pick(screen, w, ui, R0))
                clk.tick()
            if end is not None and now - end > 1.8:
                return w._im["n"] - 1, w._im["kill"]
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()
        BRAWLER_SKILL_NAMES["tank"] = nm0
        BRAWLER_KO_NAME["tank"] = ko0
        _IM_ON[0] = None


def _im_hud(sc, w, now, t0):
    ui = _ui_for_screen()
    r, m = w._rd, w._im
    B = r["boss"]
    rc = pygame.Rect(WIDTH // 2 - 430, 132, 860, 34)
    ui.text(sc, "%s (나)  ·  %d번째 팀" % (B.name, m["n"]), (rc.x, rc.y - 44), 32, (255, 255, 255))
    ui.text(sc, "%d%%" % max(0, math.ceil(B.hp * 100.0 / B.max_hp)), (rc.right - 70, rc.y - 44), 32, (255, 226, 140))
    GLASSUI.bar(sc, rc, max(0.0, B.hp / B.max_hp), _RD_BOSS[r["kind"]][2])
    for f in (0.33, 0.66):
        x = rc.x + int(rc.w * f)
        pygame.draw.line(sc, (255, 255, 255), (x, rc.y + 3), (x, rc.bottom - 4), 3)
    s = _IM_K[r["kind"]][2]
    lf = m["d"] - w.time
    ui.text(sc, "%s: %s" % (s[0], "잠김" if r["ph"] < 1 else "%d초" % math.ceil(lf) if lf > 0 else "준비됨"), (rc.right + 22, rc.y), 28, (170, 180, 214) if r["ph"] < 1 or lf > 0 else (150, 255, 190))
    q = r["msg"]
    if q is not None and w.time - q[1] < 1.8:
        ui.text(sc, q[0], (WIDTH // 2, int(HEIGHT * 0.27)), 70, (255, 226, 120), center=True)
    if now - t0 < 5:
        ui.text(sc, "평타와 Q · E · 대시가 보스 공격이 돼요. 다칠수록 더 세져요", (WIDTH // 2, int(HEIGHT * 0.76)), 34, (236, 240, 255), center=True)


def _im_home(screen, res=None):
    """보스 고르기 (res: 방금 결과)"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    ks = list(_RD_BOSS)
    R = [pygame.Rect(WIDTH // 2 - 936 + i * 313, 290, 305, 640) for i in range(len(ks))]
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if pygame.K_1 <= ev.key < pygame.K_1 + len(ks):
                    return ks[ev.key - pygame.K_1]
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and _bs_time.time() - t0 > 0.35:
                if back.collidepoint(ev.pos):
                    return None
                for k, r in zip(ks, R):
                    if r.collidepoint(ev.pos):
                        return k
        ui.update_mouse()
        ui.background(screen)
        now = _bs_time.time()
        ui.button(screen, back, "← 뒤로", "im_b", (52, 54, 66), size=30)
        ui.text(screen, "내가 보스", (WIDTH // 2, 36), 80, (255, 255, 255), center=True)
        ui.text(screen, res or "보스가 되어 도전자 셋씩 막아 내요. 한 팀을 막을 때마다 강해져요", (WIDTH // 2, 158), 40 if res else 32, (255, 228, 120) if res else (206, 214, 240), center=True, bold=bool(res))
        rec = _im_rec()
        for i, (k, r) in enumerate(zip(ks, R)):
            nm, _, col = _RD_BOSS[k]
            hv = ui._h("imb" + k, r)
            q = r.move(0, int(-8 * hv))
            screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(c * 0.42) for c in col), 226, 44, 8, glow=col if hv > 0.5 else None), q.topleft)
            im = _RD_ART.get((k, "imb"))
            if im is None:
                im = _RD_ART[(k, "imb")] = pygame.transform.smoothscale(_rd_art(k, 2), (292, 305))
            screen.blit(im, im.get_rect(center=(q.centerx, q.y + 200 + int(math.sin(now * 1.8 + i) * 8))))
            ui.text(screen, nm, (q.centerx, q.y + 382), 38, (255, 255, 255), center=True)
            for j, s in enumerate(_IM_K[k]):
                ui.text(screen, ("Q  ", "E  ", "대시  ")[j] + s[0], (q.centerx, q.y + 444 + j * 38), 27, (228, 232, 250), center=True, bold=False)
            n = int(rec.get(k, 0) or 0)
            ui.text(screen, "최고 %d팀" % n if n else "아직 기록 없음", (q.centerx, q.y + 576), 28, (255, 230, 140) if n else (170, 180, 214), center=True)
        _mi_strip(screen)
        pygame.display.flip()


def run_im(screen, font, kc):
    msg = None
    while True:
        k = _im_home(screen, msg)
        if k is None:
            return
        q = _im_fight(screen, font, kc, k)
        _bs_music("menu")
        if q is None:
            msg = None
            continue
        n, kill = q
        rec = _im_rec()
        dust = min(10, n) * 15
        best = n > int(rec.get(k, 0) or 0)
        if best:
            rec[k] = n
        _mi_data()["dust"] += dust
        _mi_add("play")
        if n:
            _mi_add("win")
        _ac_check()
        _pg_save()
        msg = "%s%d팀을 막고 %d명을 쓰러뜨렸어요%s" % ("새 기록! " if best else "", n, kill, "  ·  별가루 +%d" % dust if dust else "")


_im_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _im_pgclean_prev(s)
    r = s.get("imb") if isinstance(s.get("imb"), dict) else {}
    out["imb"] = {k: _bk_int(r.get(k), 0, 999, 0) for k in _RD_BOSS if r.get(k)}
    return out
