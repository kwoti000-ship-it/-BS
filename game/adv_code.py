# ======================= V128: 모험 — 다섯 세계 15단계. 새 괴물 다섯 =======================
_SV_KIND.update({
    "shroom": ("독버섯", 1.5, 62, 23, (70, 180, 165)),
    "crab": ("집게", 1.7, 120, 24, (240, 96, 60)),
    "ghost": ("유령", 0.9, 104, 20, (190, 210, 255)),
    "crystal": ("수정벌레", 1.6, 88, 23, (190, 120, 255)),
    "cog": ("태엽병", 1.8, 66, 23, (214, 160, 80)),
    "snowman": ("눈사람", 1.7, 46, 24, (190, 216, 250)),
    "penguin": ("펭귄", 1.4, 16, 22, (90, 120, 200)),
})
_ZB_SZ.update({"shroom": 2.9, "crab": 3.9, "ghost": 3.0, "crystal": 2.9, "cog": 3.1, "snowman": 3.2, "penguin": 2.7})
_av_wave_prev, _av_tick_prev = _sv_wave, _sv_tick


def _sv_wave(n, R):
    """서바이벌 7번째 물결부터 새 괴물도 섞임"""
    L = _av_wave_prev(n, R)
    new = [k for m, k in ((7, "shroom"), (9, "crab"), (11, "ghost"), (13, "crystal"), (15, "cog"), (17, "penguin"), (19, "snowman")) if n >= m]
    return [R.choice(new) if new and k != "king" and R.random() < 0.38 else k for k in L]


def _sv_tick(w, dt):
    t = w.time
    r = w._rd
    dm = r["sv"].get("dm") or (1.0 + 0.055 * r["sv"]["n"]) * 1.09 ** max(0, r["sv"]["n"] - 10)
    for p in list(w.players):
        k = p.__dict__.get("_svk")
        if k not in ("shroom", "crab", "ghost", "crystal", "cog", "snowman", "penguin") or not p.alive or t < getattr(p, "frozen_until", 0.0):
            continue
        h = _sv_near(w, p.pos)
        if h is None:
            break
        L = (h.pos - p.pos).length()
        if t >= p._svt:
            if k == "shroom" and L < 700:                                          # 내가 선 자리에 포자
                p._svt, p._svw = t + 3.6, t + 0.5
                _rd_tele(w, "circle", h.pos, 1.0, 0.15 * dm, r=108)
            elif k == "crab":                                                      # 웅크림: 피해 85% 막음
                p._svt = t + 5.0
                p._svw = t + 1.3
                p._svh = t + 1.3
            elif k == "ghost":                                                     # 사라져서 안 맞고 빨라짐
                p._svt = t + 3.4
                p._svh = t + 1.3
            elif k == "cog" and L < 760:                                           # 네 방향 탄이 조금씩 돌아감
                p._svt, p._svw = t + 1.9, t + 0.35
                p._sva = p.__dict__.get("_sva", 0.0) + 27.0
                for i in range(4):
                    d = vec2(1, 0).rotate(p._sva + 90 * i)
                    b = _rd_shot(w, d, 270, 0.085 * dm, r=10, pos=p.pos + d * 28, life=3.2, col=(255, 190, 90))
                    b.owner = p
            elif k == "snowman" and L < 900:                                       # 눈덩이 셋을 내 앞뒤로 던짐
                p._svt, p._svw = t + 2.6, t + 0.4
                for z in (0.0, 0.42, 0.84):
                    _rd_tele(w, "circle", h.pos + h.vel * z, 0.95 + 0.12 * z, 0.13 * dm, r=74)
        if k == "penguin":                                                         # 배로 미끄러짐: 벽에 튕길 때마다 나를 겨눔
            g = p.__dict__.get("_svpd")
            if g is None:
                g = (h.pos - p.pos) / max(1.0, L)
            sp = 330.0 * (0.5 if t < getattr(p, "slow_until", 0.0) else 1.0) * p._svs / 16.0
            q = p.pos + g * (sp * dt)
            if not (72 < q.x < WIDTH - 72 and 72 < q.y < HEIGHT - 72):
                q = vec2(max(73, min(WIDTH - 73, q.x)), max(73, min(HEIGHT - 73, q.y)))
                g = ((h.pos - q) / max(1.0, (h.pos - q).length())).rotate(random.uniform(-24, 24))
                _nfx(w, "ring", vec2(q), 0.3, r0=6, r1=50, c=(200, 230, 255))
            p.pos, p._svpd = q, vec2(g)
        if k == "crab" and t >= p._svw:                                            # 옆으로 비껴 걸음
            v = (h.pos - p.pos) / max(1.0, L)
            q = p.pos + vec2(-v.y, v.x) * (math.sin(t * 2.2 + p._svb * 9) * 150 * dt)
            p.pos = vec2(max(70, min(WIDTH - 70, q.x)), max(70, min(HEIGHT - 70, q.y)))
        elif k == "ghost" and t < p.__dict__.get("_svh", 0.0) and L > 60:
            p.pos = p.pos + (h.pos - p.pos) / max(1.0, L) * (90 * dt)
    _av_tick_prev(w, dt)


_av_take_prev = Player.take_damage


def _av_take(self, dmg, attacker=None, *a, **k):
    if "_svk" in self.__dict__ and self.world.time < self.__dict__.get("_svh", 0.0):
        if self._svk == "ghost":
            return 0.0
        dmg = dmg * 0.15
    return _av_take_prev(self, dmg, attacker, *a, **k)


Player.take_damage = _av_take
_av_kill_prev = World.on_kill


def _av_on_kill(self, attacker, victim):
    r = _av_kill_prev(self, attacker, victim)
    if self.__dict__.get("_sv") and victim.__dict__.get("_svk") == "crystal" and not victim.__dict__.get("_svkid"):
        s = self._rd["sv"]
        for sg in (-1, 1):                                                          # 둘로 쪼개짐
            q = _sv_spawn(self, "crystal", max(1, s["n"] - 3), victim.pos + vec2(sg * 40, 10))
            q._svkid = True
            q.radius = 15
            q.max_hp = q.hp = victim.max_hp * 0.35
            q._svs *= 1.5
    return r


World.on_kill = _av_on_kill
_av_draw_prev = _sv_draw


def _sv_draw(w, p, sf):
    k, t = p._svk, w.time
    if k == "ghost" and p.alive and t < p.__dict__.get("_svh", 0.0):
        im = _zb_mob(k, p.radius, 0, "")
        if im is not None:
            c = _ZB.get("ghost_fade", {}).get(p.radius)
            if c is None:
                c = im.copy()
                c.fill((255, 255, 255, 70), special_flags=pygame.BLEND_RGBA_MULT)
                _ZB.setdefault("ghost_fade", {})[p.radius] = c
            sf.blit(c, (int(p.pos.x) - c.get_width() // 2, int(p.pos.y + p.radius - c.get_height() - 10)))
            return
    _av_draw_prev(w, p, sf)
    if k == "crab" and p.alive and t < p.__dict__.get("_svh", 0.0):
        pygame.draw.circle(sf, (255, 220, 190), p.pos, int(p.radius * 1.7), 4)


# ---------------- 단계 ----------------
_AV_W = [("별빛 숲", "forest", (70, 170, 100)), ("수정 광산", "mine", (150, 100, 235)), ("잠긴 바다", "sea", (50, 165, 185)), ("달밤 묘지", "grave", (120, 140, 190)), ("태엽 시계탑", "tower", (225, 165, 70)), ("눈보라 설산", "snow", (120, 180, 240))]
_AV = [        # (세기, 별 셋 시간(초), 물결들) / 보스 단계는 (세기, 시간, "boss", 보스)
    (1, 30, [{"slime": 4}, {"slime": 5, "bat": 2}]),
    (2, 45, [{"slime": 4, "bat": 3}, {"shroom": 2, "slime": 4}, {"bat": 6}]),
    (3, 45, [{"slime": 6}, {"king": 1, "bat": 3}]),
    (3, 38, [{"crystal": 3}, {"crystal": 3, "bat": 4}]),
    (4, 55, [{"crystal": 4}, {"bull": 2, "crystal": 2}, {"bomb": 4, "bat": 4}]),
    (0.30, 80, "boss", "golem"),
    (5, 55, [{"crab": 4}, {"crab": 3, "eye": 3}, {"crab": 5}]),
    (6, 65, [{"eye": 5}, {"crab": 4, "bomb": 4}, {"bull": 3, "crab": 3}]),
    (0.38, 90, "boss", "kraken"),
    (7, 80, [{"ghost": 5}, {"ghost": 4, "shroom": 3}, {"ghost": 6, "bat": 3}]),
    (8, 90, [{"ghost": 5, "eye": 3}, {"bull": 4}, {"ghost": 6, "bomb": 4}]),
    (0.46, 95, "boss", "lord"),
    (9, 70, [{"cog": 3}, {"cog": 3, "bat": 6}, {"cog": 4, "bull": 2}]),
    (9, 120, [{"cog": 3, "ghost": 4}, {"crystal": 4, "crab": 3}, {"king": 2, "cog": 2}]),
    (0.60, 110, "boss", "clock"),
    (10, 80, [{"penguin": 4}, {"penguin": 3, "bat": 6}, {"penguin": 6}]),
    (10, 100, [{"snowman": 2, "penguin": 1}, {"snowman": 2, "crystal": 3}, {"king": 1, "snowman": 1, "penguin": 2}]),
    (0.64, 125, "boss", "yeti"),
]


def _av_rec():
    d = _pg_load().get("adv")
    if not isinstance(d, dict):
        d = _pg_load()["adv"] = {}
    return d


_AV_NM = 14                 # 이 단계(5-3)를 깨면 악몽이 열림
_AV_N = [False]            # 악몽 난이도를 고른 상태


def _av_key(i, n=None):
    return ("n" if (_AV_N[0] if n is None else n) else "") + str(i)


def _av_stars(i, n=None):
    return bin(int(_av_rec().get(_av_key(i, n), 0) or 0) & 7).count("1")


def _av_total(n=None):
    return sum(_av_stars(i, n) for i in range(len(_AV)))


def _av_open(i, n=None):
    n = _AV_N[0] if n is None else n
    if n and not _av_stars(_AV_NM, False):
        return False
    return i == 0 or _av_stars(i - 1, n) > 0


def _av_name(i):
    return "%d-%d" % (i // 3 + 1, i % 3 + 1)


def _av_boss_mod(i):
    def mod(w, h, B):
        s = _AV[i][0]
        B.max_hp = B.hp = (360000.0 * s - 30000.0) * (1.6 if _AV_N[0] else 1.0)
        w._rd.update(dm=(0.62 + 0.55 * s) * (1.35 if _AV_N[0] else 1.0), lives=4)
        w._adv = True
    return mod


def _av_monster(screen, font, kc, i, me, spec=None):
    """괴물 단계 한 판. 반환 (결과, 걸린 시간, 가장 낮았던 체력 비율)"""
    lv, _, waves = spec["stage"] if spec else _AV[i]
    title = spec["title"] if spec else "%s  %s%s" % (_av_name(i), _AV_W[i // 3][0], " · 악몽" if _AV_N[0] else "")
    w, h = _sv_world(screen, font, kc, me)
    w._adv = spec["floor"] if spec else _AV_W[i // 3][1]
    s = w._rd["sv"]
    s["n"], s["dm"] = lv, 0.85 + 0.05 * lv
    _dy_begin(w, h, spec["rules"] if spec else ("night",) if _AV_N[0] else ())
    W, wi = [[k for k, n in q.items() for _ in range(n)] for q in waves], 0
    for q in W:
        random.shuffle(q)
    s["q"], s["next"], s["t0"] = W[0], w.time + 1.2, w.time
    clk = pygame.time.Clock()
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    _bs_music("night" if w._adv in ("sea", "grave", "tower") else "adv")
    low, end, T0, wt = 1.0, None, w.time, w.time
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
                        return "quit", w.time - T0, low
                    clk.tick()
                    break
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_r, -1):
                    continue
                w.handle_event(ev)
            n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1
            for _ in range(n):
                w.update(dt / n * (0.4 if end is not None else 1.0))
            if w.state in ("round_over", "match_over"):
                w.state = "playing"
            w.remaining = max(w.remaining, 60.0)
            now = _bs_time.time()
            low = min(low, max(0.0, h.hp) / max(1.0, h.max_hp))
            if end is None:
                if not h.alive:
                    end = ("lose", now, w.time - T0)
                    _sfx("lose", 1.0)
                elif not s["q"] and not any(p.team == 1 and p.alive for p in w.players):
                    wi += 1
                    if wi >= len(W):
                        end = ("win", now, w.time - T0)
                        _sfx("win", 1.0)
                    else:
                        s["q"], s["next"], wt = W[wi], w.time + 1.0, w.time
                        if "leech" not in w._dyr:
                            h.hp = min(h.max_hp, h.hp + h.max_hp * 0.2)
            screen.fill((0, 0, 0))
            w.draw()
            _dy_draw(screen, w, h)
            ui = _ui_for_screen()
            left = len(s["q"]) + sum(1 for p in w.players if p.team == 1 and p.alive)
            ui.text(screen, title, (WIDTH // 2, 118), 42, (255, 255, 255), center=True)
            ui.text(screen, "물결 %d/%d  ·  남은 괴물 %d  ·  %d초" % (min(wi + 1, len(W)), len(W), left, (end[2] if end else w.time - T0)), (WIDTH // 2, 170), 28, (255, 226, 140), center=True, bold=False)
            if w.time - wt < 1.4 and end is None:
                ui.text(screen, "%d번째 물결" % (wi + 1), (WIDTH // 2, int(HEIGHT * 0.32)), 96, (255, 255, 255), center=True)
            if end is not None:
                ui.text(screen, "단계 성공!" if end[0] == "win" else "쓰러졌어요", (WIDTH // 2, int(HEIGHT * 0.40)), 110, (255, 228, 120) if end[0] == "win" else (255, 150, 140), center=True)
            pygame.display.flip()
            if end is not None and now - end[1] > 1.5:
                return end[0], end[2], low
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()


_av_set_prev = _fl_set


def _fl_set(w, n):
    a = w.__dict__.get("_adv")
    return _av_set_prev(w, a if isinstance(a, str) else n)


def _av_star(sc, x, y, r, on):
    pts = [(x + math.cos(-math.pi / 2 + q * math.pi / 5) * (r if q % 2 == 0 else r * 0.46), y + math.sin(-math.pi / 2 + q * math.pi / 5) * (r if q % 2 == 0 else r * 0.46)) for q in range(10)]
    pygame.draw.polygon(sc, (120, 74, 10) if on else (24, 28, 52), [(a, b + max(2, r * 0.14)) for a, b in pts])
    pygame.draw.polygon(sc, (255, 214, 80) if on else (62, 70, 108), pts)
    if on:
        pygame.draw.polygon(sc, (255, 244, 190), pts, max(1, int(r * 0.1)))


def _av_lim(i):
    return int(_AV[i][1] * (1.4 if _AV_N[0] else 1))


def _av_goals(i):
    return ("단계 성공", "%d초 안에 성공" % _av_lim(i), "한 번도 안 쓰러지기" if len(_AV[i]) == 4 else "체력 절반 아래로 안 떨어지기")


def _av_pic(sc, i, c, r):
    """단계 그림: 보스 또는 대표 괴물"""
    if len(_AV[i]) == 4:
        k = _AV[i][3]
        im = _RD_ART.get((k, "av", r))
        if im is None:
            im = _RD_ART[(k, "av", r)] = pygame.transform.smoothscale(_rd_art(k, 0), (int(r * 2.1), int(r * 2.2)))
        sc.blit(im, im.get_rect(center=c))
        return
    ks = list(_AV[i][2][-1]) if i % 3 else list(_AV[i][2][0])
    k = "king" if "king" in ks else ks[0]
    im = _zb_mob(k, r / _ZB_SZ[k] * 1.55, 0, "")
    if im is not None:
        sc.blit(im, im.get_rect(center=c))


def _av_map(screen, sel):
    """단계 고르기 화면. 반환: 단계 번호 / None"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    cw = 300
    col = [pygame.Rect(54 + i * (cw + 14), 170, cw, 560) for i in range(len(_AV_W))]
    N = [(col[i // 3].centerx + (-60, 62, -10)[i % 3], 318 + (i % 3) * 158) for i in range(len(_AV))]
    bg = []
    for i, r in enumerate(col):
        s = pygame.Surface(r.size, pygame.SRCALPHA)
        im = _fl_img(_AV_W[i][1])
        if im is not None:
            s.blit(im, (0, 0), (810, 260, r.w, r.h))
            s.fill((70, 70, 70, 0), special_flags=pygame.BLEND_RGBA_ADD)
        else:
            s.fill(_AV_W[i][2])
        m = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), m.get_rect(), border_radius=34)
        s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        bg.append(s)
    go = pygame.Rect(WIDTH - 474, 820, 420, 130)
    nb, db = pygame.Rect(260, 40, 210, 70), pygame.Rect(1330, 40, 330, 70)
    while True:
        clk.tick(60)
        now = _bs_time.time()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return sel
                j = sel + (ev.key in (pygame.K_RIGHT, pygame.K_DOWN)) - (ev.key in (pygame.K_LEFT, pygame.K_UP))
                if j != sel and 0 <= j < len(_AV) and _av_open(j):
                    sel = j
                    _sfx("tick", 0.8)
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                if go.collidepoint(ev.pos):
                    return sel
                if db.collidepoint(ev.pos):
                    return "daily"
                if nb.collidepoint(ev.pos):
                    if not _av_stars(_AV_NM, False):
                        ui.toast("5-3 단계를 깨면 악몽이 열려요")
                    else:
                        _AV_N[0] = not _AV_N[0]
                        sel = next((i for i in range(len(_AV)) if _av_open(i) and not _av_stars(i)), 0)
                        _sfx("tick", 0.8)
                for i, c in enumerate(N):
                    if (ev.pos[0] - c[0]) ** 2 + (ev.pos[1] - c[1]) ** 2 < 78 ** 2:
                        if not _av_open(i):
                            ui.toast("%s 단계를 먼저 깨세요" % _av_name(i - 1))
                        else:
                            sel = i
                            _sfx("tick", 0.8)
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "av_back", (52, 54, 66), size=30)
        ui.text(screen, "악몽 모험" if _AV_N[0] else "모험", (WIDTH // 2, 36), 66, (255, 170, 190) if _AV_N[0] else (255, 255, 255), center=True)
        ui.button(screen, nb, "보통으로" if _AV_N[0] else "악몽", "av_n", (150, 40, 80) if _av_stars(_AV_NM, False) else (52, 54, 66), size=30)
        ui.button(screen, db, "오늘의 모험 " + ("완료" if _dy_done() else "!"), "av_d", (52, 54, 66) if _dy_done() else (230, 130, 40), size=30)
        _av_star(screen, WIDTH - 250, 84, 26, True)
        ui.text(screen, "%d / %d" % (_av_total(), 3 * len(_AV)), (WIDTH - 212, 58), 42, (255, 232, 150))
        for i, r in enumerate(col):
            screen.blit(bg[i], r.topleft)
            pygame.draw.rect(screen, _AV_W[i][2], r, 4, border_radius=34)
            ui.text(screen, "%d. %s" % (i + 1, _AV_W[i][0]), (r.centerx, r.y + 24), 32, (255, 255, 255), center=True)
            if not _av_open(i * 3):
                v = pygame.Surface(r.size, pygame.SRCALPHA)
                pygame.draw.rect(v, (6, 8, 20, 150), v.get_rect(), border_radius=34)
                screen.blit(v, r.topleft)
        for i in range(len(_AV) - 1):                                                       # 길
            a, b = vec2(N[i]), vec2(N[i + 1])
            if i % 3 == 2:
                continue
            for q in range(1, 8):
                p = a.lerp(b, q / 8.0)
                pygame.draw.circle(screen, (255, 240, 190) if _av_open(i + 1) else (70, 78, 110), p, 6)
        for i, c in enumerate(N):
            op, st = _av_open(i), _av_stars(i)
            R = 62 + (4 * math.sin(now * 4) if i == sel else 0)
            pygame.draw.circle(screen, (10, 12, 28), (c[0], c[1] + 6), R + 5)
            pygame.draw.circle(screen, (255, 226, 120) if i == sel else (236, 240, 255) if op else (70, 78, 110), c, R + 5)
            pygame.draw.circle(screen, tuple(int(v * (0.55 if op else 0.2)) for v in _AV_W[i // 3][2]), c, R - 2)
            if op:
                _av_pic(screen, i, (c[0], c[1] - 6), 50)
            else:
                pygame.draw.rect(screen, (130, 140, 176), (c[0] - 20, c[1] - 6, 40, 32), border_radius=7)
                pygame.draw.arc(screen, (130, 140, 176), (c[0] - 15, c[1] - 30, 30, 42), 0, math.pi, 7)
            ui.text(screen, _av_name(i), (c[0] - 74, c[1] - 74), 28, (255, 255, 255), center=True)
            for q in range(3):
                if op:
                    _av_star(screen, c[0] - 34 + q * 34, c[1] + R - 2 + (6 if q == 1 else 0), 17, q < st)
        pan = pygame.Rect(54, 756, 1430, 270)
        ui.panel(screen, pan)
        done = int(_av_rec().get(_av_key(sel), 0) or 0)
        boss = len(_AV[sel]) == 4
        ui.text(screen, "%s  %s" % (_av_name(sel), "보스 " + _RD_BOSS[_AV[sel][3]][0] if boss else _AV_W[sel // 3][0]), (pan.x + 40, pan.y + 26), 46, (255, 255, 255))
        if boss:
            ui.text(screen, "AI 팀원 둘과 함께 싸워요  ·  팀 목숨 4", (pan.x + 42, pan.y + 96), 27, (196, 206, 236), bold=False)
        else:
            x = pan.x + 74
            ks = []
            for q in _AV[sel][2]:
                ks += [k for k in q if k not in ks]
            for k in ks:
                im = _zb_mob(k, 66 / _ZB_SZ[k], 0, "")
                if im is not None:
                    screen.blit(im, im.get_rect(center=(x, pan.y + 140)))
                ui.text(screen, _SV_KIND[k][0], (x, pan.y + 186), 23, (226, 232, 250), center=True)
                x += 124
        for q, g in enumerate(_av_goals(sel)):
            _av_star(screen, pan.x + 860, pan.y + 62 + q * 72, 24, bool(done >> q & 1))
            ui.text(screen, g, (pan.x + 900, pan.y + 42 + q * 72), 32, (255, 240, 190) if done >> q & 1 else (214, 222, 246))
        ui.button(screen, go, "캐릭터 고르기", "av_go", (49, 130, 246), size=44)
        ui.text(screen, "새 별 하나마다 별가루 15", (go.centerx, go.bottom + 20), 25, (255, 232, 150), center=True, bold=False)
        ui.draw_toasts(screen)
        _mi_strip(screen)
        pygame.display.flip()


def _av_result(screen, i, me, win, tm, got, new):
    """반환 'next' / 'again' / 'map'"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    _bs_music("menu")
    pan = pygame.Rect(WIDTH // 2 - 620, 240, 1240, 540)
    nx = win and i + 1 < len(_AV)
    B = [("next", "다음 단계")] * nx + [("again", "다시 하기"), ("map", "지도로")]
    R = [pygame.Rect(WIDTH // 2 - (len(B) * 400 - 20) // 2 + j * 400, 860, 380, 110) for j in range(len(B))]
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        now = _bs_time.time() - t0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and now > 0.4:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return "map"
                if ev.key == pygame.K_r:
                    return "again"
                if ev.key == pygame.K_RETURN:
                    return B[0][0]
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and now > 0.4:
                for (k, _), r in zip(B, R):
                    if r.collidepoint(ev.pos):
                        return k
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "%s 성공!" % _av_name(i) if win else "아쉬워요", (WIDTH // 2, 80), 96, (255, 228, 120) if win else (255, 170, 160), center=True)
        ui.panel(screen, pan)
        f = _hero(me, 330) or _v100_face(me, 220, False)
        screen.blit(f, f.get_rect(midbottom=(pan.x + 220, pan.y + 460)))
        for q, g in enumerate(_av_goals(i)):
            on = bool(got >> q & 1)
            u = max(0.0, min(1.0, (now - 0.35 - q * 0.35) * 4)) if on else 1.0
            y = pan.y + 110 + q * 110
            if on and u > 0:
                _av_star(screen, pan.x + 480, y, 44 + 40 * (1 - u), True)
            else:
                _av_star(screen, pan.x + 480, y, 44, False)
            ui.text(screen, g, (pan.x + 560, y - 26), 42, (255, 240, 190) if on else (150, 160, 196))
        ui.text(screen, "%d초" % tm + ("   ·   새 별 %d개, 별가루 +%d" % (new, new * 15) if new else ""), (pan.x + 440, pan.y + 440), 32, (214, 222, 246), bold=False)
        for (k, s), r in zip(B, R):
            ui.button(screen, r, s, "av_r" + k, (49, 130, 246) if k == B[0][0] else (52, 54, 66), size=40)
        pygame.display.flip()


def run_adventure(screen, font, kc):
    sel = next((i for i in range(len(_AV)) if _av_open(i) and not _av_stars(i)), 0)
    me = None
    while True:
        if me is None:
            sel = _av_map(screen, sel)
            if sel is None:
                _AV_N[0] = False
                return
            if sel == "daily":
                sel = 0
                _dy_run(screen, font, kc)
                continue
            me = _bs_pick(screen, "%s  %s" % ("악몽" if _AV_N[0] else "모험", _av_name(sel)), " · ".join(_av_goals(sel)), random_token=True)
            if me is None:
                continue
        a = random.choice([x for x in BRAWLER_TYPES if x not in ("heist_safe", "sandbag", "random")]) if me == "random" else me
        _ux_recent(a)
        if len(_AV[sel]) == 4:
            run = {"adv": sel}
            res, tm, died = _rd_fight(screen, font, kc, a, _AV[sel][3], "easy", run)
            ok3 = not run.get("died")
        else:
            res, tm, low = _av_monster(screen, font, kc, sel, a)
            ok3 = low >= 0.5
        if res == "quit":
            me = None
            _bs_music("menu")
            continue
        win = res == "win"
        got = (1 | (2 if tm <= _av_lim(sel) else 0) | (4 if ok3 else 0)) if win else 0
        rec = _av_rec()
        old = int(rec.get(_av_key(sel), 0) or 0)
        new = bin(got & ~old).count("1")
        if got:
            rec[_av_key(sel)] = old | got
        _mi_data()["dust"] += new * 15
        _ml_gain(a, 40 if win else 12)
        _mi_add("chars", arch=a)
        _mi_add("play")
        if win:
            _mi_add("win")
        _ac_check()
        _pg_save()
        k = _av_result(screen, sel, a, win, tm, got, new)
        if k == "next":
            sel += 1
        if k != "again":
            me = me if k == "next" else None


_av_mod_prev = _rs_fight_mod


def _rs_fight_mod(run):
    return _av_boss_mod(run["adv"]) if "adv" in run else _av_mod_prev(run)


_av_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _av_pgclean_prev(s)
    r = s.get("adv") if isinstance(s.get("adv"), dict) else {}
    out["adv"] = {k: _bk_int(r.get(k), 0, 7, 0) for i in range(len(_AV)) for k in (str(i), "n%d" % i) if r.get(k)}
    return out


def _rd_menu_card(ui, sc, r, lab, k, now):
    """메인 화면 오른쪽 위의 작은 카드 셋 (탑 · 레이드 · 모험)"""
    import dynui as _dy
    tint = {"도전의 탑": (240, 150, 50), "레이드": (225, 70, 90), "모험": (50, 165, 110)}[lab]
    hv = ui._h(str(k), r)
    sc.blit(GLASSUI.slab(r.w, r.h, tint, 236, 38, 6, glow=(255, 236, 255) if hv > 0.5 else None), r.topleft)
    c = (r.centerx, r.y + 58)
    if lab == "모험":
        im = _zb_load("slime")
        if im is not None:
            g = _ZB.get("menu_sl") or _ZB.setdefault("menu_sl", pygame.transform.smoothscale(im, (92, int(92 * im.get_height() / im.get_width()))))
            sc.blit(g, g.get_rect(center=(c[0], c[1] + int(4 * math.sin(now * 3)))))
    else:
        o = GLASSUI.orb(80, tint)
        sc.blit(o, o.get_rect(center=c))
        b = pygame.Rect(0, 0, 58, 58)
        b.center = c
        _dy._ic(sc, "tower" if lab == "도전의 탑" else "m_boss", b, now)
    ui.text(sc, lab, (r.centerx, r.y + 102), 33, (255, 255, 255), center=True)
    if lab == "도전의 탑":
        n = _tw_rec()["best"]
        s = "최고 %d층" % n if n else "능력 쌓기"
    elif lab == "레이드":
        n = int(_rd_rec().get("n", 0) or 0)
        s = "%d번 성공" % n if n else "보스 사냥"
    else:
        s = "오늘의 모험!" if not _dy_done() and int(now) % 6 < 3 else "별 %d / %d" % (_av_total(False), 3 * len(_AV))
    ui.text(sc, s, (r.centerx, r.y + 144), 24, (255, 244, 226), center=True, bold=False)
