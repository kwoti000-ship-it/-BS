# ======================= V95: 2.5D 맵 그리기 =======================
_MAP_THEME = {                     # 모드별 색: 바닥 둘, 벽 윗면, 벽 앞면, 모서리 빛
    None: ((12, 17, 31), (16, 22, 40), (60, 76, 116), (29, 37, 62), (128, 156, 220)),
    "knockout": ((20, 17, 29), (25, 21, 36), (104, 80, 92), (54, 40, 50), (214, 168, 160)),
    "gemgrab": ((18, 14, 36), (23, 18, 45), (88, 70, 138), (45, 35, 78), (184, 154, 248)),
    "hotzone": ((10, 22, 29), (13, 28, 36), (52, 98, 106), (26, 52, 59), (128, 214, 214)),
    "heist": ((18, 19, 27), (23, 25, 35), (110, 95, 64), (58, 49, 32), (226, 198, 126)),
    "yujunball": ((14, 45, 32), (17, 53, 37), (66, 82, 128), (32, 40, 68), (150, 180, 240)),
}
_WALL_D = 13                       # 벽 앞면 높이(픽셀). 벽 자리(칸)는 그대로라 판정과 그림이 어긋나지 않음


def _mp_paint(self, x0=0, y0=0, x1=None, y1=None):
    """칸 범위를 다시 그림 (바닥 → 그림자 → 부쉬 → 엄폐물 → 벽 순서)"""
    s = self._cache
    x1 = MAP_W - 1 if x1 is None else min(MAP_W - 1, x1)
    y1 = MAP_H - 1 if y1 is None else min(MAP_H - 1, y1)
    x0, y0 = max(0, x0), max(0, y0)
    fa, fb, top, front, edge = _MAP_THEME.get(self.mode) or _MAP_THEME[None]
    g, T = self.grid, TILE
    old = s.get_clip()
    s.set_clip(pygame.Rect(x0 * T, y0 * T, (x1 - x0 + 1) * T, (y1 - y0 + 1) * T))
    X = range(max(0, x0 - 1), min(MAP_W - 1, x1 + 1) + 1)
    Y = range(max(0, y0 - 1), min(MAP_H - 1, y1 + 1) + 1)
    pitch = self.mode == "yujunball"
    for y in Y:
        for x in X:
            if g[y][x] == 1:
                continue
            r = (x * T, y * T, T, T)
            pygame.draw.rect(s, (fa if (x // 2) % 2 else fb) if pitch else (fb if (x + y) % 2 == 0 else fa), r)
            if not pitch:                                                    # 타일 모서리 살짝 밝게/어둡게 → 판처럼 보임
                c = fb if (x + y) % 2 == 0 else fa
                pygame.draw.line(s, tuple(v + 6 for v in c), (r[0], r[1]), (r[0] + T - 1, r[1]))
                pygame.draw.line(s, tuple(int(v * 0.72) for v in c), (r[0], r[1] + T - 1), (r[0] + T - 1, r[1] + T - 1))
    sh = _MAP_SH.get("s")
    if sh is None:                                                           # 벽 아래쪽 바닥에 지는 부드러운 그림자
        sh = _MAP_SH["s"] = pygame.Surface((T, 22), pygame.SRCALPHA)
        for i in range(22):
            pygame.draw.line(sh, (0, 0, 0, int(120 * (1 - i / 22.0) ** 1.4)), (0, i), (T, i))
        _MAP_SH["l"] = pygame.transform.smoothscale(pygame.transform.rotate(sh, 90), (12, T))
    for y in Y:
        for x in X:
            if g[y][x] == 1:
                continue
            if y > 0 and g[y - 1][x] == 1:
                s.blit(sh, (x * T, y * T))
            if x > 0 and g[y][x - 1] == 1:
                s.blit(_MAP_SH["l"], (x * T, y * T))
    for y in Y:                                                              # 부쉬: 아래 어두운 덩어리 + 위 밝은 잎
        for x in X:
            if (x, y) not in self.bushes or g[y][x] == 1:
                continue
            rng = random.Random(x * 131 + y * 977)
            bx, by = x * T, y * T
            pygame.draw.rect(s, (9, 42, 26), (bx - 1, by + 4, T + 2, T), border_radius=12)
            for i in range(5):
                pygame.draw.circle(s, (17, 78, 42), (bx + rng.randint(6, T - 6), by + rng.randint(12, T - 6)), rng.randint(11, 14))
            for i in range(5):
                cx, cy, cr = bx + rng.randint(7, T - 7), by + rng.randint(6, T - 14), rng.randint(8, 11)
                pygame.draw.circle(s, (28, 112, 58), (cx, cy), cr)
                pygame.draw.circle(s, (48, 146, 78), (cx - 2, cy - 3), max(3, cr - 5))
            for i in range(3):
                pygame.draw.circle(s, (104, 196, 118), (bx + rng.randint(9, T - 9), by + rng.randint(5, T - 18)), 2)
    for (x, y) in self.covers:
        if x in X and y in Y:
            r = pygame.Rect(x * T + 4, y * T + 4, T - 8, T - 8)
            pygame.draw.rect(s, (64, 48, 28), r.move(0, 4), border_radius=5)
            pygame.draw.rect(s, (120, 94, 58), r, border_radius=5)
            pygame.draw.rect(s, (176, 142, 92), r, 2, border_radius=5)
    lo = tuple(int(c * 0.80) for c in top)
    hi = tuple(min(255, int(c * 1.18) + 6) for c in top)
    for y in Y:                                                              # 벽: 윗면 + 아래가 뚫려 있으면 앞면
        for x in X:
            if g[y][x] != 1:
                continue
            bx, by = x * T, y * T
            up, dn = y == 0 or g[y - 1][x] == 1, y == MAP_H - 1 or g[y + 1][x] == 1
            lf, rt = x == 0 or g[y][x - 1] == 1, x == MAP_W - 1 or g[y][x + 1] == 1
            pygame.draw.rect(s, top, (bx, by, T, T))
            pygame.draw.rect(s, lo, (bx, by, T, T), 1)
            pygame.draw.rect(s, hi, (bx + 7, by + 6, T - 14, (T if dn else T - _WALL_D) - 13), 1, border_radius=4)
            if not dn:
                fy = by + T - _WALL_D
                pygame.draw.rect(s, front, (bx, fy, T, _WALL_D))
                pygame.draw.rect(s, tuple(int(c * 0.62) for c in front), (bx, by + T - 3, T, 3))
                pygame.draw.line(s, edge, (bx, fy), (bx + T - 1, fy), 1)
                if x % 2:
                    pygame.draw.line(s, tuple(int(c * 0.7) for c in front), (bx, fy + 1), (bx, by + T - 1), 2)
            if not up:
                pygame.draw.line(s, edge, (bx, by), (bx + T - 1, by), 2)
            if not lf:
                pygame.draw.line(s, tuple(int(c * 0.86) for c in edge), (bx, by), (bx, by + T - 1), 2)
            if not rt:
                pygame.draw.line(s, tuple(int(c * 0.42) for c in edge), (bx + T - 1, by), (bx + T - 1, by + T - 1), 2)
    s.set_clip(old)


_MAP_SH = {}


def _mp_bake(self):
    s = pygame.Surface((MAP_W * TILE, MAP_H * TILE))
    self._cache = s
    s.fill((8, 11, 22))
    _mp_paint(self)
    try:
        self._cache = s.convert()
    except Exception:
        pass


def _mp_repaint(self, gx, gy):
    """벽 하나가 생기거나 없어졌을 때 그 둘레만 다시 그림"""
    if self._cache is not None:
        _mp_paint(self, gx - 1, gy - 1, gx + 1, gy + 1)


GridMap._bake = _mp_bake
GridMap.repaint = _mp_repaint


# ======================= V95: 경기 화면 HUD 를 2.5D 글래스로 =======================
def _bs_panel(w, h, col=(14, 18, 32), alpha=205, border=None, r=None):
    """HUD 유리판. border 를 주면 그 색으로 테두리가 빛남"""
    tint = (24, 32, 66) if max(col) < 60 else tuple(col)
    return GLASSUI.slab(w, h, tint, min(214, alpha), h // 2 if r is None else r, 4 if h > 30 else 3, (255, 255, 255), tuple(border) if border and border != (255, 255, 255) else None)


def _bs_bar(self, x, y, w, h, ratio, col, label, rtl=False):
    GLASSUI.bar(self.screen, (x, y, w, h), ratio, tuple(col), (16, 21, 44), None, rtl)
    f = self.get_font(int(h * 0.62), True)
    self.blit_text_with_outline(label, (x + w // 2, y + h // 2 - f.get_height() // 2), (255, 255, 255), font=f, center=True)


def _hud_ko(s):
    """스킬 이름에서 괄호 앞 한글만"""
    s = s.split("(")[0].strip() or s
    return s


_HUD_TILE = {}


def _hud_tile(bs, kind):
    """스킬 칸 바탕: ready / wait"""
    k = (bs, kind)
    s = _HUD_TILE.get(k)
    if s is None:
        s = _HUD_TILE[k] = GLASSUI.slab(bs, bs, (46, 76, 150) if kind == "ready" else (26, 30, 52), 232, max(8, bs // 5), 5, (255, 255, 255), (120, 255, 150) if kind == "ready" else None)
    return s


def _ui95_player_huds(self, plist):
    sc, t = self.screen, self.time
    k = 1.5 if TOUCHUI.ANDROID else 1.0
    bs, gp = int(46 * k), int(9 * k)
    hr = int(23 * k)
    pad = int(11 * k)
    row = bs * 3 + gp * 3 + hr * 2
    pw = row + pad * 2
    ph = int(114 * k)
    cx = WIDTH // 2
    y0 = HEIGHT - ph - int(6 * k)
    for p in plist:
        if len(plist) == 1:
            x0 = cx - pw // 2
        elif self.is_3p:
            x0 = cx - pw // 2 + (0, 1, 0)[p.team] * (pw + int(12 * k)) - (pw + int(12 * k) if p.team == 0 else 0)
        else:
            x0 = cx - pw - int(7 * k) if p.team == 0 else cx + int(7 * k)
        mir = p.team == 1
        tc = (100, 180, 255) if p.team == 0 else ((255, 110, 110) if p.team == 1 else (120, 230, 120))
        sc.blit(GLASSUI.slab(pw, ph, (22, 30, 62), 196, int(18 * k), int(5 * k), (255, 255, 255)), (x0, y0))
        pygame.draw.rect(sc, tc, (x0 + int(16 * k), y0 + 1, pw - int(32 * k), max(2, int(2 * k))), border_radius=2)
        # 이름 · 체력 숫자
        nf, hf = self.get_font(int(15 * k), True), self.get_font(int(13 * k), True)
        hs = self.get_cached_text("%d / %d" % (max(0, int(p.hp)), int(p.max_hp)), (214, 226, 255), hf)
        nm = self.get_cached_text(fit_text_to_width(nf, BRAWLER_KO_NAME.get(p.archetype, p.archetype), pw - pad * 2 - hs.get_width() - 8), (255, 255, 255), nf)
        ny = y0 + int(5 * k)
        if mir:
            sc.blit(nm, (x0 + pw - pad - nm.get_width(), ny))
            sc.blit(hs, (x0 + pad, ny + (nm.get_height() - hs.get_height()) // 2 + 1))
        else:
            sc.blit(nm, (x0 + pad, ny))
            sc.blit(hs, (x0 + pw - pad - hs.get_width(), ny + (nm.get_height() - hs.get_height()) // 2 + 1))
        ratio = max(0.0, min(1.0, getattr(p, "display_hp", p.hp) / max(1.0, p.max_hp)))
        hc = (92, 226, 120) if p.hp > p.max_hp * 0.5 else (255, 200, 80) if p.hp > p.max_hp * 0.25 else (255, 92, 92)
        by = y0 + int(27 * k)
        GLASSUI.bar(sc, (x0 + pad, by, row, int(12 * k)), ratio, hc, (14, 18, 38), None, mir, (170, 190, 240))
        if p.archetype == "gojo":                                             # 주력 게이지
            r2 = max(0.0, min(1.0, getattr(p, "cursed_energy", 0.0) / max(1.0, getattr(p, "cursed_energy_max", 100.0))))
            c2 = (200, 120, 255) if getattr(p, "gojo_awakened", False) else (140, 220, 255) if getattr(p, "infinity_active", False) else (90, 140, 200)
            fw = int(row * r2)
            pygame.draw.rect(sc, (12, 16, 34), (x0 + pad, by + int(14 * k), row, max(3, int(4 * k))), border_radius=2)
            if fw > 1:
                pygame.draw.rect(sc, c2, (x0 + pad if not mir else x0 + pad + row - fw, by + int(14 * k), fw, max(3, int(4 * k))), border_radius=2)
        elif p.archetype == "grenadier":                                      # 보호막 남은 시간
            rm = max(0.0, getattr(p, "grenadier_p_buff_until", 0.0) - t)
            on = getattr(p, "grenadier_p_buff_active", False) and rm > 0
            v = min(1.0, rm / 5.0) if on else min(1.0, (t - getattr(p, "grenadier_p_last_damaged_at", 0.0)) / 5.0)
            pygame.draw.rect(sc, (12, 16, 34), (x0 + pad, by + int(14 * k), row, max(3, int(4 * k))), border_radius=2)
            pygame.draw.rect(sc, (120, 255, 200) if on else (90, 130, 120), (x0 + pad, by + int(14 * k), max(1, int(row * v)), max(3, int(4 * k))), border_radius=2)
        # 스킬 칸
        ty = y0 + int(47 * k)
        S = [("Q", getattr(p, "skill_q", None)), ("E", getattr(p, "skill_e", None)), ("DASH", None)]
        if mir:
            S.reverse()
        x = x0 + pad + (hr * 2 + gp if mir else 0)
        kinds = {}
        try:
            kinds = _bs_icons_for(p.archetype)
        except Exception:
            pass
        names = BRAWLER_SKILL_NAMES.get(p.archetype) or {}
        ball = _yb_on(self) and getattr(self, "yb", None) is not None and self.yb["own"] is p
        if ball:                                                              # 공을 들면 슛 하나만
            w3 = bs * 3 + gp * 2
            pygame.draw.rect(sc, (24, 74, 52), (x, ty, w3, bs), border_radius=int(9 * k))
            pygame.draw.rect(sc, (120, 240, 160), (x, ty, w3, bs), 2, border_radius=int(9 * k))
            try:
                TOUCHUI.draw_icon(sc, "kick", x + bs // 2 + int(4 * k), ty + bs // 2, int(bs * 0.27))
            except Exception:
                pass
            for j, tx in enumerate(("슛", "끌어서 조준 · 놓으면 슛" if (TOUCHUI.ANDROID or TOUCHUI.OVERLAY) else "좌클릭 조준 · 놓으면 슛")):
                f2 = self.get_font(int((17 if j == 0 else 9.5) * k), True)
                sc.blit(self.get_cached_text(fit_text_to_width(f2, tx, w3 - bs - int(6 * k)), (255, 255, 255) if j == 0 else (190, 240, 208), f2), (x + bs + int(4 * k), ty + int((4 if j == 0 else 27) * k)))
            x += (bs + gp) * 3
            S = []
        for lab, sk in S:
            ra = p.blink_ready_at if lab == "DASH" else getattr(sk, "ready_at", 0.0)
            cd = max(0.0, ra - t)
            if ball and lab != "DASH":
                cd = 0.0
            sc.blit(_hud_tile(bs, "ready" if cd <= 0 else "wait"), (x, ty))
            kind = "kick" if ball and lab != "DASH" else kinds.get("q" if lab == "Q" else "e" if lab == "E" else "f", "move" if lab == "DASH" else "attack")
            if cd <= 0:
                try:
                    TOUCHUI.draw_icon(sc, kind, x + bs // 2, ty + int(bs * 0.50), int(bs * 0.27))
                except Exception:
                    pass
            if cd > 0:
                tot = max(1.0, (getattr(sk, "cooldown", 0) or getattr(sk, "cd", 0) or 10.0) if sk is not None else 14.0)
                fr = max(0.0, min(1.0, cd / max(tot, cd)))
                hh = int((bs - 4) * fr)
                if hh > 2:                                                    # 남은 만큼 위에서 덮음
                    cv = self.get_cached_surface(bs - 4, hh)
                    cv.fill((6, 8, 20, 170))
                    sc.blit(cv, (x + 2, ty + 2))
                if lab != "DASH" and t - max(getattr(p, "_jc_fl", -9.0), getattr(p, "_jc_dt", -9.0) - 0.7) < 0.16:      # 맞히거나 스쳐 피해서 쿨타임이 줄어든 순간 반짝
                    pygame.draw.rect(sc, (130, 255, 220), (x - 1, ty - 1, bs + 2, bs + 2), max(2, int(3 * k)), border_radius=int(10 * k))
                ct = "%.1f" % cd if cd < 10 else "%d" % int(cd)
                f = self.get_font(int(18 * k), True)
                self.blit_text_with_outline(ct, (x + bs // 2, ty + bs // 2 - f.get_height() // 2), (255, 232, 140), font=f, center=True)
            tag = self.get_cached_text("점멸" if lab == "DASH" else lab, (255, 244, 170) if cd <= 0 else (150, 160, 196), self.get_font(int(10 * k), True))
            sc.blit(tag, (x + int(4 * k), ty + 1))
            nmx = "슛" if ball and lab != "DASH" else _hud_ko(names.get(lab, ""))
            if nmx:
                f2 = self.get_font(int(9.5 * k), True)
                ns = self.get_cached_text(fit_text_to_width(f2, nmx, bs + gp - 1), (190, 202, 236), f2)
                sc.blit(ns, (x + bs // 2 - ns.get_width() // 2, ty + bs + int(5 * k)))
            x += bs + gp
        # 하이퍼차지 게이지
        hx = x0 + pad + hr if mir else x0 + pw - pad - hr
        hy = ty + bs // 2
        hv = min(1.0, p.hyper_charge / max(1.0, p.hyper_charge_max))
        act = p.hyper_charge_active and t < p.hyper_charge_until
        pygame.draw.circle(sc, (10, 6, 24), (hx, hy + int(3 * k)), hr)
        pygame.draw.circle(sc, (30, 18, 56), (hx, hy), hr)
        if act or hv >= 1.0:
            fl = 0.5 + 0.5 * _msin(t * 10)
            pygame.draw.circle(sc, (int(120 + 60 * fl), int(50 + 40 * fl), 230), (hx, hy), hr - int(4 * k))
        elif hv > 0:
            n = max(2, int(26 * hv))
            pts = [(hx + math.cos(-math.pi / 2 + math.tau * hv * i / n) * (hr - 3 * k), hy + math.sin(-math.pi / 2 + math.tau * hv * i / n) * (hr - 3 * k)) for i in range(n + 1)]
            pygame.draw.lines(sc, (196, 120, 255), False, pts, max(3, int(4 * k)))
        pygame.draw.circle(sc, (170, 110, 250), (hx, hy), hr, max(1, int(1.5 * k)))
        f = self.get_font(int((11 if act else 13) * k), True)
        self.blit_text_with_outline("하이퍼" if act else "%d%%" % int(hv * 100), (hx, hy - f.get_height() // 2), (255, 255, 255) if act else (214, 170, 255), font=f, center=True)


# ---- 라운드·경기 끝 화면 ----
def _ui95_my_team(self):
    """이 화면을 보는 사람의 팀 (한 기기에서 여럿이 하면 None → P1/P2 로 표시)"""
    if getattr(self, "_online", False):
        return {"wasd": 0, "arrows": 1, "gvbn": 2}.get(getattr(self, "cam_control", None) or "wasd", 0)
    tm = {p.team for p in getattr(self, "humans", []) or []}
    return next(iter(tm)) if len(tm) == 1 else None


def _ui95_round_over(self):
    w = self.round_winner
    mt = _ui95_my_team(self)
    msg = "무승부!" if w not in (0, 1, 2) else ("라운드 승리!" if w == mt else "라운드 패배") if mt is not None else "P%d 라운드 승리!" % (w + 1)
    col = {0: (110, 190, 255), 1: (255, 120, 115), 2: (130, 236, 130)}.get(w, (230, 230, 240))
    sc = self.screen
    a = max(0.0, self.time - self.round_end_time)
    e = 1 - (1 - min(1.0, a / 0.25)) ** 3 if a < 5 else 1.0
    pw, ph = 860, 196
    x, y = WIDTH // 2 - pw // 2, int(HEIGHT * 0.36) - int((1 - e) * 60)
    GLASSUI.panel(sc, (x, y, pw, ph), (24, 32, 68), 214, 34, 10, glow=col)
    f = _ui_font_big(74)
    s = f.render(msg, True, col)
    d = f.render(msg, True, tuple(int(c * 0.28) for c in col))
    for i in (6, 4, 2):
        sc.blit(d, (WIDTH // 2 - s.get_width() // 2, y + 22 + i))
    sc.blit(s, (WIDTH // 2 - s.get_width() // 2, y + 22))
    h = _ui_font_big(26).render("잠시 후 다음 라운드가 시작돼요" if self.is_competitive else "다음 라운드를 준비해요", True, (176, 190, 230))
    sc.blit(h, (WIDTH // 2 - h.get_width() // 2, y + ph - 52))


def _ui95_match_over(self):
    sc = self.screen
    c = self.__dict__.get("_mo_surf")
    if c is None:                                                             # 경기 장면을 한 번만 흐리게 떠서 뒤에 깔아 둠
        c = self._mo_surf = GLASSUI.blurred(sc, None, 16, 0.42)
    sc.blit(c, (0, 0))
    w = self.match_winner
    mt = _ui95_my_team(self)
    msg = "무승부!" if w not in (0, 1, 2) else ("승리!" if w == mt else "패배") if mt is not None else "P%d 최종 승리!" % (w + 1)
    TC = {0: (110, 190, 255), 1: (255, 120, 115), 2: (130, 236, 130)}
    col = TC.get(w, (230, 230, 240))
    f = _ui_font_big(92)
    lose = mt is not None and w in (0, 1, 2) and w != mt
    s, d = f.render(msg, True, (255, 150, 145) if lose else (255, 232, 130)), f.render(msg, True, (90, 22, 30) if lose else (96, 60, 10))
    for i in (8, 6, 4, 2):
        sc.blit(d, (WIDTH // 2 - s.get_width() // 2, 70 + i))
    sc.blit(s, (WIDTH // 2 - s.get_width() // 2, 70))
    lines = [x for x in self.generate_competitive_stats()]
    blocks, cur = [], None
    for ln in lines:
        m = next((i for i in range(3) if ("P%d" % (i + 1)) in ln), None)
        if m is not None:
            cur = [m, []]
            blocks.append(cur)
        elif cur is not None and ln.strip() and "---" not in ln:
            cur[1].append(ln.strip())
    n = max(1, len(blocks))
    pw, ph, gp = 560, 360, 40
    x = WIDTH // 2 - (pw * n + gp * (n - 1)) // 2
    y = 250
    for tm, rows in blocks:
        GLASSUI.panel(sc, (x, y, pw, ph), (24, 32, 68), 206, 30, 10, glow=TC[tm] if tm == w else None)
        t1 = _ui_font_big(44).render("P%d" % (tm + 1) + (" 나" if tm == mt else ""), True, TC[tm])
        sc.blit(t1, (x + 34, y + 22))
        t2 = _ui_font_big(30).render("%d승" % self.rounds_won.get(tm, 0) if self.mode != "yujunball" else "%d골" % self.rounds_won.get(tm, 0), True, (255, 232, 150))
        sc.blit(t2, (x + pw - 34 - t2.get_width(), y + 32))
        yy = y + 96
        for r in rows[:5]:
            a, _, b = r.partition(":")
            ta = _ui_font_big(26).render(a.strip(), True, (170, 184, 224))
            tb = _ui_font_big(30).render(b.strip(), True, (255, 255, 255))
            GLASSUI.rect(sc, (34, 44, 88), (x + 24, yy, pw - 48, 48), border_radius=14, lip=3)
            sc.blit(ta, (x + 42, yy + 24 - ta.get_height() // 2))
            sc.blit(tb, (x + pw - 42 - tb.get_width(), yy + 24 - tb.get_height() // 2))
            yy += 58
        x += pw + gp
    if not TOUCHUI.ANDROID:
        h = _ui_font_big(26).render("[R] 다시 하기   ·   [BACKSPACE] 메뉴로", True, (190, 202, 236))
        sc.blit(h, (WIDTH // 2 - h.get_width() // 2, HEIGHT - 90))
