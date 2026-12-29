# ======================= V136: 새로 생긴 것 — 업데이트 뒤 한 번 뜨는 소개 화면. 누르면 바로 해 볼 수 있음 =======================
_NW_VER = 142
_NW = [         # (이름, 설명, 색, 그림, 실행)
    ("모험", "여섯 세계 18단계와 악몽", (50, 165, 110), "mob:ghost", "adv"),
    ("오늘의 모험", "날마다 바뀌는 캐릭터와 규칙", (230, 130, 40), "mob:king", "daily"),
    ("내가 보스", "보스가 되어 도전자 막기", (130, 80, 230), "boss:lord", "im"),
    ("컵 대회", "캐릭터 셋으로 8강 토너먼트", (225, 170, 60), "cup", "cup"),
    ("온라인 보스 대결", "협동 레이드 방에서 골라요", (70, 90, 235), "boss:clock", None),
    ("겉모습", "별가루로 사는 캐릭터 색", (230, 110, 180), "skin", "skin"),
    ("AI 리그 중계", "AI 팀끼리 겨루는 3대3 대회", (214, 60, 80), "boss:kraken", "league"),
    ("신캐 장단이", "박자에 맞춰 치면 두 배", (220, 80, 80), "hero:samul", "h:samul"),
    ("신캐 연돌이", "연과 연줄로 싸움", (60, 160, 220), "hero:kite", "h:kite"),
    ("새 보스 눈보라 설인", "멈춰야 할 때 멈추세요", (90, 150, 230), "boss:yeti", "raid"),
]


def _nw_pic(sc, k, c, now):
    a, _, b = k.partition(":")
    im = None
    if a == "hero":
        im = _hero(b, 170)
    elif a == "boss":
        im = _RD_ART.get((b, "nw"))
        if im is None:
            im = _RD_ART[(b, "nw")] = pygame.transform.smoothscale(_rd_art(b, 0), (178, 186))
    elif a == "mob":
        im = _zb_mob(b, 150 / _ZB_SZ[b], 0, "")
    elif a == "cup":
        _cupm_cup(sc, c[0], c[1] - 4, 78, (255, 206, 80))
    elif a == "skin":
        s = ("gold", "ice", "holo", "neon", "lava", "candy")[int(now * 0.9) % 6]
        im = _sn_img(_hero("owl", 160), ("nw", "owl"), s, now)
    if im is not None:
        sc.blit(im, im.get_rect(center=(int(c[0]), int(c[1] + 5 * math.sin(now * 2 + c[0])))))


def _nw_go(screen, font, kc, k):
    if k == "adv":
        run_adventure(screen, font, kc)
    elif k == "daily":
        _dy_run(screen, font, kc)
    elif k == "im":
        run_im(screen, font, kc)
    elif k == "cup":
        run_cup(screen, font, kc)
    elif k == "league":
        run_league(screen, font, kc)
    elif k == "raid":
        run_raid(screen, font, kc)
    elif k == "skin":
        _mi_screen(screen, font)
    elif k and k.startswith("h:"):                                                 # 신캐: 모험 1-1 에서 바로 써 봄
        _av_monster(screen, font, kc, 0, k[2:])
    _bs_music("menu")


def run_news(screen, font, kc=None):
    kc = kc or load_key_config()
    _pg_load()["news"] = _NW_VER
    _pg_save()
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(WIDTH // 2 - 210, 946, 420, 100)
    R = [pygame.Rect(54 + (i % 5) * 378, 186 + (i // 5) * 376, 360, 358) for i in range(len(_NW))]
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        now = _bs_time.time()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN):
                return
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and now - t0 > 0.4:
                if back.collidepoint(ev.pos):
                    return
                for q, r in zip(_NW, R):
                    if r.collidepoint(ev.pos):
                        if q[4] is None:
                            ui.toast("온라인 방을 만들 때 '협동 레이드'를 고르고 '보스 대결'을 누르세요", (255, 220, 110))
                        else:
                            _sfx("pick", 0.9)
                            _nw_go(screen, font, kc, q[4])
                            ui.enter()
                            clk.tick()
                        break
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "새로 생긴 것", (WIDTH // 2, 30), 78, (255, 228, 120), center=True)
        ui.text(screen, "누르면 바로 해 볼 수 있어요", (WIDTH // 2, 126), 30, (206, 214, 240), center=True, bold=False)
        for i, ((nm, ds, col, pic, _), r) in enumerate(zip(_NW, R)):
            hv = ui._h("nw%d" % i, r)
            q = r.move(0, int(-8 * hv))
            screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(v * 0.55) for v in col), 230, 40, 7, glow=col if hv > 0.5 else None), q.topleft)
            _nw_pic(screen, pic, (q.centerx, q.y + 122), now)
            ui.text(screen, nm, (q.centerx, q.y + 226), 40 if len(nm) < 9 else 35, (255, 255, 255), center=True)
            ui.text(screen, ds, (q.centerx, q.y + 288), 25, (236, 240, 252), center=True, bold=False)
        ui.button(screen, back, "메인으로", "nw_b", (49, 130, 246), size=42)
        ui.draw_toasts(screen)
        pygame.display.flip()


_NW_R = pygame.Rect(812, 142, 300, 56)
_nw_menu_prev, _nw_hit_prev = _draw_main_menu, _lobby_hit


def _draw_main_menu(screen, two_players):
    r = _nw_menu_prev(screen, two_players)
    ui = _MENU_UI[0]
    if ui is not None and not _outdated():
        nw = _pg_load().get("news") != _NW_VER
        ui.button(screen, _NW_R, "새로 생긴 것 보기", "nw_m", (230, 130, 40) if nw else (60, 62, 100), size=26)
        if nw:
            pygame.draw.circle(screen, (255, 80, 90), (_NW_R.right - 10, _NW_R.y + 8), 10)
    return r


def _lobby_hit(pos):
    if not _outdated() and _NW_R.collidepoint(pos):
        return pygame.K_F9
    return _nw_hit_prev(pos)


_nw_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _nw_pgclean_prev(s)
    out["news"] = _bk_int(s.get("news"), 0, 9999, 0)
    return out
