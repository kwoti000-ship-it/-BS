# ---- 통일된 브롤러 선택 화면 (토스 스타일 카드 그리드) ----
_PK_TABS = [("전체", None), ("원거리", "rng"), ("근접", "mel"), ("탱/서폿", "sup")]
_PK_ROLE = {"assassin": "mel", "fighter": "mel", "tank": "sup", "support": "sup", "controller": "rng", "marksman": "rng", "artillery": "rng", "thrower": "rng"}


def _bs_pick(screen, title, sub="", exclude=()):
    import time as _t
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    arch = [a for a in BRAWLER_TYPES if a not in exclude]
    tab = 0
    cols = 6
    gap = 16
    top = 250
    area = pygame.Rect(60, top, WIDTH - 120, HEIGHT - top - 40)
    cw = (area.w - gap * (cols - 1)) // cols
    ch = 112
    tgt = cur = 0.0
    drag = None
    picked = None
    pick_t = 0.0
    back = pygame.Rect(60, 40, 170, 70)
    rnd = pygame.Rect(WIDTH - 230, 40, 170, 70)
    trect = [pygame.Rect(WIDTH // 2 - 2 * 210 + i * 210 + 5, 160, 200, 62) for i in range(len(_PK_TABS))]
    f_nm = _ui_font_big(30)
    f_rl = _ui_font_big(20)
    while True:
        dt = clk.tick(60) / 1000.0
        want = _PK_TABS[tab][1]
        lst = [a for a in arch if want is None or _PK_ROLE.get(ARCHETYPE_ROLE.get(a, ""), "rng") == want]
        rows = (len(lst) + cols - 1) // cols
        maxs = max(0, rows * (ch + gap) - area.h)
        rects = []
        for i, a in enumerate(lst):
            r, c = divmod(i, cols)
            rects.append((pygame.Rect(area.x + c * (cw + gap), area.y + r * (ch + gap) - int(cur), cw, ch), a))
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                return None
            if ev.type == pygame.MOUSEWHEEL:
                tgt -= ev.y * 120
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and picked is None:
                if back.collidepoint(ev.pos):
                    return None
                if rnd.collidepoint(ev.pos):
                    picked, pick_t = random.choice(lst or arch), _t.time()
                    continue
                for i, r in enumerate(trect):
                    if r.collidepoint(ev.pos):
                        tab = i; tgt = cur = 0.0; ui.enter()
                if area.collidepoint(ev.pos):
                    drag = [ev.pos[1], tgt, ev.pos, False]
            elif ev.type == pygame.MOUSEMOTION and drag is not None:
                if abs(ev.pos[1] - drag[0]) > 16:
                    drag[3] = True
                if drag[3]:
                    tgt = cur = drag[1] - (ev.pos[1] - drag[0])
            elif ev.type == pygame.MOUSEBUTTONUP:
                if drag is not None and not drag[3] and picked is None:
                    for r, a in rects:
                        if r.collidepoint(drag[2]) and area.collidepoint(drag[2]):
                            picked, pick_t = a, _t.time()
                drag = None
        if picked is not None and _t.time() - pick_t > 0.22:
            return picked
        tgt = max(0.0, min(float(maxs), tgt))
        cur += (tgt - cur) * min(1.0, dt * 16.0)
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, title, (WIDTH // 2, 48), 52, (255, 255, 255), center=True, shadow=False)
        if sub:
            ui.text(screen, sub, (WIDTH // 2, 112), 26, (139, 149, 161), center=True, bold=False, shadow=False)
        ui.button(screen, back, "← 뒤로", "pk_back", (52, 54, 66), size=30)
        ui.button(screen, rnd, "랜덤", "pk_rnd", (49, 130, 246), size=30)
        for i, r in enumerate(trect):
            on = i == tab
            pygame.draw.rect(screen, (49, 130, 246) if on else (44, 46, 56), r, border_radius=31)
            ui.text(screen, _PK_TABS[i][0], (r.centerx, r.y + 15), 28, (255, 255, 255) if on else (176, 184, 193), center=True, shadow=False)
        screen.set_clip(area)
        now = _t.time() - ui.state_t0
        for i, (r, a) in enumerate(rects):
            if r.bottom < area.y or r.y > area.bottom:
                continue
            k = max(0.0, min(1.0, (now - i * 0.012) * 5.0))
            k = 1 - (1 - k) ** 3
            rr = r.move(0, int((1 - k) * 30))
            if picked == a:
                s = 1.0 + 0.08 * math.sin(min(1.0, (_t.time() - pick_t) / 0.22) * math.pi)
                rr = rr.inflate(int(rr.w * (s - 1)), int(rr.h * (s - 1)))
            _hv = rr.collidepoint(ui._mouse)
            pygame.draw.rect(screen, (49, 130, 246) if picked == a else ((52, 55, 66) if _hv else (38, 40, 49)), rr, border_radius=22)
            _rc = {'rng': (49, 130, 246), 'mel': (240, 82, 82), 'sup': (0, 196, 113)}[_PK_ROLE.get(ARCHETYPE_ROLE.get(a, ''), 'rng')]
            pygame.draw.circle(screen, _rc if picked != a else (255, 255, 255), (rr.right - 26, rr.y + 26), 7)
            nm = _tl_name(a)
            ts = f_nm.render(nm, True, (255, 255, 255))
            if ts.get_width() > rr.w - 24:
                ts = pygame.transform.smoothscale(ts, (rr.w - 24, int(ts.get_height() * (rr.w - 24) / ts.get_width())))
            screen.blit(ts, (rr.x + 18, rr.y + 22))
            rl = {"rng": "원거리", "mel": "근접", "sup": "탱/서폿"}[_PK_ROLE.get(ARCHETYPE_ROLE.get(a, ""), "rng")]
            screen.blit(f_rl.render(rl, True, (139, 149, 161)), (rr.x + 18, rr.y + 70))
        screen.set_clip(None)
        ui.draw_toasts(screen)
        pygame.display.flip()


def select_practice_pair(screen, font):
    a = _bs_pick(screen, "1대1 연습장", "내가 플레이할 브롤러를 골라요")
    if a is None:
        return None
    b = _bs_pick(screen, "1대1 연습장", "상대 브롤러를 골라요 · 내 브롤러: " + _tl_name(a))
    if b is None:
        return None
    return (a, b)


def select_training_brawler(screen, font):
    return _bs_pick(screen, "훈련장", "샌드백을 때릴 브롤러를 골라요")


def _select_practice_pair_old(screen, font):
