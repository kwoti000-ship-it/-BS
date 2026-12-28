# ======================= V121: 보스 러시 — 레이드 보스 다섯을 잇달아. 이길 때마다 팀 전체가 능력 하나 =======================
_RS_STAGES = 5


def _rs_scale(i):
    """(체력, 피해, 피해 천장) 배율: 능력이 쌓이는 만큼 보스도 단단해짐"""
    return 0.55 + 0.27 * i, 0.95 + 0.25 * i, 1.0 + 0.12 * i


def _rs_fight_mod(run):
    def mod(w, h, B):
        i = run["floor"] - 1
        hp, dm, cap = _rs_scale(i)
        B.max_hp = B.hp = 80000.0 * hp
        w._rd["dm"] = dm
        w._rd["cap"] = cap
        w._rd["lives"] = run["lives"]
        w._rd["rush"] = i + 1
        for p in w._rd_party:
            _tw_apply(p, run["aug"])
    return mod


_rs_strip_prev = _tw_foe_strip


def _tw_foe_strip(ui, sc, run, r):
    if not run.get("rush"):
        return _rs_strip_prev(ui, sc, run, r)
    ui.panel(sc, r)
    ui.text(sc, "다음 보스", (r.x + 40, r.y + 34), 40, (255, 255, 255))
    ui.text(sc, "팀 목숨 %d" % run["lives"], (r.x + 42, r.y + 98), 30, (150, 255, 190), bold=False)
    for j, k in enumerate(run["order"]):
        c = (r.x + 350 + j * 270, r.y + 78)
        past, now = j < run["floor"] - 1, j == run["floor"] - 1
        im = _RD_ART.get((k, "rs", past))
        if im is None:
            im = pygame.transform.smoothscale(_rd_art(k, 0), (134, 140)).copy()
            if past:
                im.set_alpha(70)
            _RD_ART[(k, "rs", past)] = im
        if now:
            pygame.draw.circle(sc, _RD_BOSS[k][2], (c[0], c[1] + 4), 78, 5)
        sc.blit(im, im.get_rect(center=c))
        ui.text(sc, "이김" if past else _RD_BOSS[k][0], (c[0], r.y + 142), 24, (150, 255, 190) if past else (255, 226, 130) if now else (190, 198, 226), center=True)


def _rs_result(screen, run, tm, best):
    """반환 True = 다시"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    _bs_music("menu")
    n = run["floor"] - 1
    clear = n >= _RS_STAGES
    pan = pygame.Rect(WIDTH // 2 - 780, 210, 1560, 620)
    a, b = pygame.Rect(WIDTH // 2 - 430, 880, 410, 110), pygame.Rect(WIDTH // 2 + 20, 880, 410, 110)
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
        ui.text(screen, "보스 러시 성공!" if clear else "보스 %d마리를 쓰러뜨렸어요" % n, (WIDTH // 2, 70), 80, (255, 226, 120) if clear else (255, 255, 255), center=True)
        ui.panel(screen, pan)
        for j, k in enumerate(run["order"]):
            c = (pan.x + 170 + j * 305, pan.y + 180)
            im = _RD_ART.get((k, "rs", j >= n))
            if im is None:
                im = pygame.transform.smoothscale(_rd_art(k, 0), (134, 140)).copy()
                if j >= n:
                    im.set_alpha(70)
                _RD_ART[(k, "rs", j >= n)] = im
            screen.blit(im, im.get_rect(center=c))
            ui.text(screen, _RD_BOSS[k][0], (c[0], pan.y + 268), 27, (255, 255, 255) if j < n else (150, 158, 190), center=True)
            ui.text(screen, "이김" if j < n else "-", (c[0], pan.y + 306), 25, (150, 255, 190) if j < n else (150, 158, 190), center=True)
        ui.text(screen, "걸린 시간 %d:%02d" % (tm // 60, tm % 60) + ("   ·   최고 기록!" if best else ""), (WIDTH // 2, pan.y + 372), 40, (255, 232, 150), center=True)
        x = WIDTH // 2 - 42 * (len(run["aug"]) - 1)
        for k, q in run["aug"].items():
            bd = _tw_badge(k, 64)
            screen.blit(bd, bd.get_rect(center=(x, pan.y + 474)))
            ui.text(screen, _TW_AUG[k][0] + (" %d" % q if q > 1 else ""), (x, pan.y + 516), 20, (220, 226, 246), center=True, bold=False)
            x += 84
        ui.text(screen, "별가루 +%d" % run["dust"], (WIDTH // 2, pan.y + 560), 30, (255, 232, 150), center=True)
        ui.button(screen, a, "다시 도전", "rs_again", (49, 130, 246), size=40)
        ui.button(screen, b, "나가기", "rs_quit", (52, 54, 66), size=40)
        pygame.display.flip()


def run_rush(screen, font, kc):
    me = _bs_pick(screen, "보스 러시", "보스 다섯과 잇달아 싸워요 · 이길 때마다 팀 모두가 능력을 하나 얻어요", random_token=True)
    if me is None:
        return
    while True:
        a = random.choice([x for x in BRAWLER_TYPES if x not in ("heist_safe", "sandbag", "random")]) if me == "random" else me
        _ux_recent(a)
        order = list(_RD_BOSS)
        random.shuffle(order)
        run = {"rush": True, "me": a, "seed": random.randrange(1, 10 ** 6), "floor": 1, "aug": {}, "hp": 1.0, "salt": 0, "reroll": 2, "lives": 5, "order": order[:_RS_STAGES], "dust": 0, "gun": False, "mates": None}
        tm = 0.0
        while run["floor"] <= _RS_STAGES:
            k = _tw_pick(screen, run)
            if k is None:
                break
            run["aug"][k] = run["aug"].get(k, 0) + 1
            res, t, tb = _rd_fight(screen, font, kc, a, run["order"][run["floor"] - 1], "norm", run)
            tm += t
            if res != "win":
                break
            run["floor"] += 1
            run["salt"] = 0
            run["lives"] = min(6, run["left"] + 1)
            run["dust"] += 12
        n = run["floor"] - 1
        clear = n >= _RS_STAGES
        run["dust"] += 80 if clear else 0
        rec = _rd_rec()
        best = n > int(rec.get("rs", 0) or 0) or (clear and (not rec.get("rst") or tm < rec["rst"]))
        rec["rs"] = max(int(rec.get("rs", 0) or 0), n)
        if clear and (not rec.get("rst") or tm < rec["rst"]):
            rec["rst"] = int(tm)
        if not rec["rs"]:
            rec.pop("rs")
        _mi_data()["dust"] += run["dust"]
        _ml_gain(a, 25 + 25 * n)
        _mi_add("chars", arch=a)
        _mi_add("play")
        if clear:
            _mi_add("win")
        _ac_check()
        _pg_save()
        if n == 0 and tm < 1.0:                                                  # 시작 전에 그만둠
            _bs_music("menu")
            return
        if not _rs_result(screen, run, int(tm), best):
            return


_rs_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _rs_pgclean_prev(s)
    r = s.get("raid") if isinstance(s.get("raid"), dict) else {}
    if r.get("rs"):
        out["raid"]["rs"] = _bk_int(r.get("rs"), 1, _RS_STAGES, 1)
    if r.get("rst"):
        out["raid"]["rst"] = _bk_int(r.get("rst"), 1, 99999, 1)
    return out
