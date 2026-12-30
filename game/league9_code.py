# ================ V148: AI 리그 기록실 — 선수 순위 · 팀 순위 · 팀 도감 ================
_LGR_R = pygame.Rect(WIDTH - 262, 104, 204, 62)


def _lgr_players():
    """[(팀, 자리, 기록)] MVP → 처치 → 승 순서"""
    P = _lg_rec().get("pl") or {}
    out = []
    for i, t in enumerate(_LG_T):
        for j in range(3):
            v = P.get("%s%d" % (t[1], j))
            if v and v[0]:
                out.append((i, j, v))
    return sorted(out, key=lambda q: (-q[2][4], -q[2][2], -q[2][1], q[2][3], q[0]))


def _lgr_teams():
    r = _lg_rec()
    E, C, P = r.get("elo") or {}, r.get("cup") or {}, r.get("pl") or {}
    out = []
    for i, t in enumerate(_LG_T):
        v = P.get(t[1] + "0") or [0, 0]
        out.append((i, int(E.get(t[1], 1000)), int(C.get(t[1], 0) or 0), v[0], v[1]))
    return sorted(out, key=lambda q: (-q[1], -q[2], q[0]))


def _lgr_room(screen):
    ui = _ui_for_screen()
    ui.enter()
    clk, bt = pygame.time.Clock(), _LgBtns()
    tab, pg, sel = "team", 0, None
    TM, PL = _lgr_teams(), _lgr_players()
    sel = TM[0][0]
    TB = [("team", "팀 도감"), ("pl", "선수 순위"), ("hf", "명예의 전당")]
    while True:
        clk.tick(60)
        now = _bs_time.time()
        N = max(1, (len(_lg_rec().get("hf") or []) + 4) // 5) if tab == "hf" else max(1, (len(TM if tab == "team" else PL) + (9 if tab == "team" else 7)) // (10 if tab == "team" else 8))
        pg = min(pg, N - 1)
        rows = [pygame.Rect(64, 176 + i * 80, 860, 74) for i in range(10)]
        for k, v in _lg_events(bt):
            if k == "btn":
                if v in ("quit", "ok"):
                    return
                if v in ("team", "pl", "hf"):
                    tab, pg = v, 0
                elif v == "nx":
                    pg = (pg + 1) % N
                elif v == "pv":
                    pg = (pg - 1) % N
                _sfx("tick", 0.8)
            elif k == "down" and tab == "team":
                for r, q in zip(rows, TM[pg * 10:pg * 10 + 10]):
                    if r.collidepoint(v):
                        sel = q[0]
                        _sfx("pick", 0.8)
        ui.update_mouse()
        ui.background(screen)
        _lg_t(screen, "AI 리그 기록실", (WIDTH // 2, 26), 64)
        if tab == "team":
            _lg_t(screen, "리그 점수 순", (74, 128), 26, (255, 232, 150), al="l")
            for i, (r, q) in enumerate(zip(rows, TM[pg * 10:pg * 10 + 10])):
                t, e, c, n, w = q
                pygame.draw.rect(screen, (30, 40, 84) if t == sel else (13, 16, 36), r, border_radius=20)
                if t == sel:
                    pygame.draw.rect(screen, _LG_T[t][2], r, 3, border_radius=20)
                _lg_t(screen, str(pg * 10 + i + 1), (r.x + 44, r.y + 14), 34, (255, 226, 120) if pg == 0 and i < 3 else (190, 198, 226))
                g = _lg_logo(t, 66)
                screen.blit(g, g.get_rect(center=(r.x + 116, r.centery)))
                _lg_t(screen, _LG_T[t][0], (r.x + 164, r.y + 14), 32, al="l", mw=290)
                _lg_t(screen, "%d점" % e, (r.x + 570, r.y + 16), 30, (160, 240, 190) if e > 1000 else (255, 170, 160) if e < 1000 else (220, 226, 246))
                _lg_t(screen, "%d승 %d패" % (w, n - w) if n else "아직 안 봄", (r.x + 720, r.y + 20), 24, (190, 198, 226), sh=False)
                if c:
                    _lg_t(screen, "우승 %d" % c, (r.right - 14, r.y + 20), 24, (255, 226, 120), al="r")
            _lgr_team(screen, sel, now)
        elif tab == "hf":
            _lghf_draw(screen, pg)
        else:
            bx = pygame.Rect(64, 140, WIDTH - 128, 830)
            _lg_box(screen, bx)
            if not PL:
                _lg_t(screen, "아직 본 경기가 없어요. 경기를 보면 선수 기록이 쌓입니다", (bx.centerx, bx.centery - 20), 36)
            X = [bx.x + 60, bx.x + 700, bx.x + 900, bx.x + 1080, bx.x + 1260, bx.x + 1440, bx.x + 1640]
            for x, h in zip(X, ("순위", "MVP", "경기", "승률", "처치", "쓰러짐", "경기당 처치")):
                _lg_t(screen, h, (x, bx.y + 14), 25, (255, 232, 150))
            for i, (t, j, v) in enumerate(PL[pg * 8:pg * 8 + 8]):
                y = bx.y + 62 + i * 95
                if i % 2 == 0:
                    pygame.draw.rect(screen, (22, 27, 56), (bx.x + 12, y, bx.w - 24, 88), border_radius=20)
                _lg_t(screen, str(pg * 8 + i + 1), (X[0], y + 20), 38, (255, 226, 120) if pg == 0 and i < 3 else (190, 198, 226))
                g = _lg_logo(t, 76)
                screen.blit(g, g.get_rect(center=(bx.x + 150, y + 44)))
                _lg_t(screen, _LG_T[t][6][j], (bx.x + 206, y + 8), 36, al="l", mw=360)
                _lg_t(screen, "%s   %s" % (_LG_T[t][0], _LGB_TRAIT[_lgb_trait(t, j)][0]), (bx.x + 206, y + 54), 22, (180, 190, 220), al="l", sh=False)
                for x, s in zip(X[1:], (str(v[4]), str(v[0]), "%d%%" % round(100 * v[1] / v[0]), str(v[2]), str(v[3]), "%.1f" % (v[2] / v[0]))):
                    _lg_t(screen, s, (x, y + 22), 34)
        bt.draw(screen, ui, [("quit", "뒤로", False)] + [(k, s, tab == k) for k, s in TB] + ([("pv", "이전", False), ("nx", "다음  %d / %d" % (pg + 1, N), False)] if N > 1 else []))
        pygame.display.flip()


def _lgr_team(sc, t, now):
    """팀 소개: 색깔 · 선수 셋의 성격과 장기 캐릭터 · 만난 적 있는 상대 전적"""
    nm, tag, col, _, ds, fav, pl = _LG_T[t]
    bx = pygame.Rect(944, 140, 972, 846)
    pygame.draw.rect(sc, tuple(int(c * 0.26) for c in col), bx, border_radius=34)
    pygame.draw.rect(sc, col, bx, 3, border_radius=34)
    g = _lg_logo(t, 190)
    sc.blit(g, g.get_rect(center=(bx.x + 126, bx.y + 116 + int(5 * math.sin(now * 2)))))
    _lg_t(sc, nm, (bx.x + 240, bx.y + 22), 56, al="l", mw=700)
    _lg_t(sc, ds, (bx.x + 240, bx.y + 100), 30, (232, 236, 250), al="l", mw=700)
    p = _lgh_plan(t)
    _lg_t(sc, "대표 작전  %s: %s" % (_LG_PLAN[p][0], _LG_PLAN[p][1]), (bx.x + 240, bx.y + 150), 27, (255, 232, 150), al="l", mw=700)
    for j in range(3):
        r = pygame.Rect(bx.x + 22, bx.y + 226 + j * 176, bx.w - 44, 164)
        pygame.draw.rect(sc, (13, 16, 36), r, border_radius=26)
        T = _LGB_TRAIT[_lgb_trait(t, j)]
        _lg_t(sc, pl[j], (r.x + 24, r.y + 10), 40, al="l", mw=250)
        _lg_t(sc, T[0], (r.x + 24, r.y + 64), 26, tuple(min(255, c + 70) for c in col), al="l")
        v = _lgc_pl(t, j)
        _lg_t(sc, "%d경기 %d킬 MVP %d" % (v[0], v[2], v[4]) if v[0] else "기록 없음", (r.x + 24, r.y + 110), 23, (180, 190, 220), al="l", sh=False)
        for i, a in enumerate(_lg_sig(t, j)[:4]):
            x = r.x + 356 + i * 152
            f = _lg_face(a, 96)
            sc.blit(f, f.get_rect(midbottom=(x, r.y + 116)))
            _lg_t(sc, _lg_nm(a), (x, r.y + 120), 21, (226, 232, 250), mw=140, sh=False)
    V = _lg_rec().get("vs") or {}
    L = []
    for k, q in V.items():
        a, b = k[:3], k[4:]
        if tag in (a, b):
            o = b if a == tag else a
            x, y = q if a == tag else q[::-1]
            L.append((x + y, x, y, next((u[0] for u in _LG_T if u[1] == o), o)))
    L.sort(reverse=True)
    _lg_t(sc, "상대 전적   " + ("    ".join("%s %d:%d" % (o, x, y) for _, x, y, o in L[:3]) if L else "아직 없음"), (bx.x + 30, bx.bottom - 70), 27, (226, 232, 250), al="l", mw=bx.w - 60)
