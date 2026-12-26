# ======================= V84 티어표 화면 새로 (폰 가로 화면 기준) =======================
# - 버전 칩 줄이 화면 밖으로 넘치던 것 → ◀ 버전 ▶ 한 칸으로
# - 칩마다 예상 승률 숫자, 같은 티어 안은 승률 높은 순
# - 역할 필터(원거리·근접·서포트), 티어별 인원 수
# - 브롤러 누르면 아래 카드에 모드별 티어·승률을 칸으로 나눠 크게 (한 줄에 우겨넣어 글자가 줄던 것 해결)
_TL_ROLE_TABS = [("all", "모든 역할", (170, 180, 220)), ("rng", "원거리", (49, 130, 246)),
                 ("mel", "근접", (240, 82, 82)), ("sup", "서포트", (0, 196, 113))]
_TL_MODE_TABS = [("all", "전체"), ("knockout", "녹아웃"), ("gemgrab", "젬그랩"), ("hotzone", "핫존"), ("heist", "하이스트"), ("boss", "보스사냥")]


def _tl_role(a):
    try:
        return _PK_ROLE.get(ARCHETYPE_ROLE.get(a, ""), "rng")
    except Exception:
        return "rng"


def _tl_rect(surf, col, rc, width=0, border_radius=0):
    """티어표의 판도 다른 화면과 같은 밤하늘 유리로"""
    if not width:
        return GLASSUI.rect(surf, col, rc, border_radius=border_radius)
    if width >= 3:                                  # 고른 칸만 빛 테두리
        return GLASSUI.outline(surf, (214, 204, 255), rc, 2, border_radius)


def _tl_wr(a, mi):
    st = (globals().get("_TL_STATS") or {}).get(a)
    if not st or mi >= len(st):
        return None
    return st[mi]


def _tier_screen(screen, font):
    import time as _t
    import math as _m
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    t0 = _t.time()
    snaps = _tl_snapshots()
    tm = globals().get("_TL_MODE") or {}
    mode_snaps = {}
    for mk, md in tm.items():
        d = {}
        for tk, ts in md.items():
            for a in ts.split():
                d[a] = tk
        mode_snaps[mk] = d
    modes = [m for m in _TL_MODE_TABS if m[0] == "all" or m[0] in mode_snaps]
    sel_m, sel_v, sel_r, sel_b = 0, 0, 0, None
    W, H = WIDTH, HEIGHT
    # ---- 배치 ----
    mtab_w = 210
    mx0 = W // 2 - (mtab_w * len(modes) + 12 * (len(modes) - 1)) // 2
    mrects = [pygame.Rect(mx0 + i * (mtab_w + 12), 118, mtab_w, 58) for i in range(len(modes))]
    rrects = [pygame.Rect(60 + i * 178, 190, 166, 50) for i in range(len(_TL_ROLE_TABS))]
    vprev = pygame.Rect(W - 60 - 560, 190, 70, 50)
    vnext = pygame.Rect(W - 60 - 70, 190, 70, 50)
    vlab = pygame.Rect(vprev.right + 10, 190, vnext.x - vprev.right - 20, 50)
    panel = pygame.Rect(60, 254, W - 120, H - 254 - 236)
    info = pygame.Rect(60, panel.bottom + 10, W - 120, 132)
    back = pygame.Rect(W // 2 - 140, H - 84, 280, 70)
    f_chip = _ui_font_big(27)
    f_wr = _ui_font_big(22)
    f_tier = _ui_font_big(58)
    f_desc = _ui_font_big(21)
    f_cnt = _ui_font_big(19)
    f_name = _ui_font_big(38)
    f_box = _ui_font_big(24)
    f_boxt = _ui_font_big(34)
    f_hist = _ui_font_big(23)
    order_idx = {t: i for i, t in enumerate(_TL_ORDER)}
    tgt = cur = 0.0
    drag = None
    chip_rects = []
    total_h = 0
    while True:
        dt = clk.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_y):
                    return
                if ev.key == pygame.K_LEFT and sel_m == 0:
                    sel_v = min(len(snaps) - 1, sel_v + 1)
                elif ev.key == pygame.K_RIGHT and sel_m == 0:
                    sel_v = max(0, sel_v - 1)
                elif ev.key == pygame.K_DOWN:
                    tgt += 110
                elif ev.key == pygame.K_UP:
                    tgt -= 110
                elif ev.key == pygame.K_TAB:
                    sel_m = (sel_m + 1) % len(modes); tgt = cur = 0.0
            elif ev.type == pygame.MOUSEWHEEL:
                tgt -= ev.y * 110
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) in (4, 5):
                tgt += -110 if ev.button == 4 else 110
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    ui.press("tl_back")
                    return
                hit = False
                for i, r in enumerate(mrects):
                    if r.collidepoint(ev.pos):
                        sel_m, tgt, cur, hit = i, 0.0, 0.0, True
                for i, r in enumerate(rrects):
                    if r.collidepoint(ev.pos):
                        sel_r, tgt, cur, hit = i, 0.0, 0.0, True
                if sel_m == 0 and vprev.collidepoint(ev.pos):
                    sel_v, hit = min(len(snaps) - 1, sel_v + 1), True
                if sel_m == 0 and vnext.collidepoint(ev.pos):
                    sel_v, hit = max(0, sel_v - 1), True
                if not hit and panel.collidepoint(ev.pos):
                    drag = [ev.pos[1], tgt, ev.pos, False]
            elif ev.type == pygame.MOUSEMOTION and drag is not None:
                if abs(ev.pos[1] - drag[0]) > 14:
                    drag[3] = True
                if drag[3]:
                    tgt = drag[1] - (ev.pos[1] - drag[0])
                    cur = tgt
            elif ev.type == pygame.MOUSEBUTTONUP:
                if drag is not None and not drag[3]:
                    for r, a in chip_rects:
                        if r.collidepoint(drag[2]):
                            sel_b = None if sel_b == a else a
                            break
                drag = None
        maxs = max(0, total_h - (panel.h - 20))
        tgt = max(0.0, min(float(maxs), tgt))
        cur += (tgt - cur) * min(1.0, dt * 14.0)
        now = _t.time() - t0
        ui.update_mouse()
        ui.background(screen)
        ui.title(screen, "1대1 티어표", (W // 2, 4), 70)
        # 데이터 출처 한 줄
        if sel_m == 0:
            sub = "v%d · %s" % (snaps[sel_v][0], snaps[sel_v][1])
        else:
            sub = "%s · 1대1 AI 시뮬 실측 · 칩 숫자 = 평균 상대 예상 승률" % modes[sel_m][1]
        ui.text(screen, sub, (W // 2, 84), 24, (190, 215, 255), center=True, shadow=False)
        # 모드 탭
        for i, r in enumerate(mrects):
            on = (i == sel_m)
            _tl_rect(screen, (40, 110, 90) if on else (24, 44, 52), r, border_radius=16)
            _tl_rect(screen, (120, 255, 200) if on else (70, 120, 120), r, 3 if on else 2, border_radius=16)
            ui.text(screen, modes[i][1], (r.centerx, r.y + 11), 30, (235, 255, 245) if on else (160, 200, 200), center=True, shadow=False)
        # 역할 필터
        for i, r in enumerate(rrects):
            on = (i == sel_r)
            rc = _TL_ROLE_TABS[i][2]
            _tl_rect(screen, (rc[0] // 3 + 20, rc[1] // 3 + 20, rc[2] // 3 + 30) if on else (26, 30, 52), r, border_radius=14)
            _tl_rect(screen, rc if on else (70, 80, 120), r, 3 if on else 2, border_radius=14)
            if i > 0:
                pygame.draw.circle(screen, rc, (r.x + 24, r.centery), 8)
            ui.text(screen, _TL_ROLE_TABS[i][1], (r.centerx + (10 if i > 0 else 0), r.y + 10), 25, (240, 245, 255) if on else (165, 175, 210), center=True, shadow=False)
        # 버전 (전체 탭에서만)
        if sel_m == 0:
            for r, s, ok in ((vprev, "◀", sel_v + 1 < len(snaps)), (vnext, "▶", sel_v > 0)):
                _tl_rect(screen, (50, 62, 120) if ok else (28, 32, 56), r, border_radius=14)
                _tl_rect(screen, (150, 170, 255) if ok else (60, 66, 100), r, 2, border_radius=14)
                ui.text(screen, s, (r.centerx, r.y + 9), 28, (240, 240, 255) if ok else (90, 95, 130), center=True, shadow=False)
            _tl_rect(screen, (34, 40, 80), vlab, border_radius=14)
            _tl_rect(screen, (255, 220, 120), vlab, 2, border_radius=14)
            lab = ("v%d · 현재" % snaps[0][0]) if sel_v == 0 else ("v%d (%d단계 전)" % (snaps[sel_v][0], sel_v))
            ui.text(screen, lab, (vlab.centerx, vlab.y + 10), 26, (255, 240, 200), center=True, shadow=False)
        else:
            ui.text(screen, "모드별 티어는 현재 버전만", (W - 60 - 280, 200), 24, (150, 165, 210), center=True, shadow=False)
        ui.panel(screen, panel)
        # 표시할 티어 데이터
        if sel_m == 0:
            snap = snaps[sel_v][2]
            prev = snaps[sel_v + 1][2] if sel_v + 1 < len(snaps) else None
            show_wr = sel_v == 0
        else:
            snap = mode_snaps.get(modes[sel_m][0], {})
            prev = None
            show_wr = True
        role_key = _TL_ROLE_TABS[sel_r][0]
        screen.set_clip(panel.inflate(-6, -10))
        y = panel.y + 12 - int(cur)
        chip_rects = []
        lab_w = 176
        area_x = panel.x + lab_w + 26
        area_w = panel.w - lab_w - 26 - 30
        for ti, tier in enumerate(_TL_ORDER):
            members = [a for a in BRAWLER_TYPES if snap.get(a) == tier and (role_key == "all" or _tl_role(a) == role_key)]
            if show_wr:
                members.sort(key=lambda a: (-(_tl_wr(a, sel_m) or 0), _tl_name(a)))
            else:
                members.sort(key=lambda a: _tl_name(a))
            lines, line, lw = [], [], 0
            for a in members:
                op = prev.get(a) if prev is not None else None
                isnew = prev is not None and a in prev and prev.get(a) is None
                wr = _tl_wr(a, sel_m) if show_wr else None
                w = 26 + f_chip.size(_tl_name(a))[0] + 14
                if wr is not None:
                    w += f_wr.size("%d%%" % wr)[0] + 16
                if isnew:
                    w += 56
                elif op is not None and op != tier:
                    w += 24
                if lw + w > area_w and line:
                    lines.append(line); line, lw = [], 0
                line.append((a, w, wr, op, isnew)); lw += w + 10
            if line:
                lines.append(line)
            rh = max(118, len(lines) * 58 + 18)
            fade = max(0.0, min(1.0, (now - ti * 0.06) * 4.0))
            if y + rh > panel.y and y < panel.bottom and fade > 0:
                col = _TL_COL[tier]
                lab = pygame.Rect(panel.x + 14, y, lab_w, rh - 10)
                _tl_rect(screen, col, lab, border_radius=18)
                ts = f_tier.render(tier, True, (20, 20, 30))
                ds = f_desc.render("%s · %d명" % (_TL_DESC[tier], len(members)), True, (40, 40, 55))
                th = ts.get_height() - 8 + ds.get_height()
                ty = lab.centery - th // 2
                screen.blit(ts, (lab.centerx - ts.get_width() // 2, ty))
                screen.blit(ds, (lab.centerx - ds.get_width() // 2, ty + ts.get_height() - 8))
                if not members:
                    es = f_desc.render("이 역할은 없음", True, (110, 120, 160))
                    screen.blit(es, (area_x, y + 40))
                for li, ln in enumerate(lines):
                    cx = area_x
                    for a, w, wr, op, isnew in ln:
                        r = pygame.Rect(cx, y + 8 + li * 58, w, 48)
                        mv = 0
                        if op is not None and op != tier:
                            mv = 1 if order_idx[tier] < order_idx[op] else -1
                        sel = a == sel_b
                        _tl_rect(screen, (84, 96, 176) if sel else (40, 48, 92), r, border_radius=12)
                        edge = (255, 255, 255) if sel else ((90, 230, 140) if mv > 0 else ((255, 110, 110) if mv < 0 else (66, 78, 140)))
                        _tl_rect(screen, edge, r, 3 if sel else 2, border_radius=12)
                        rc = dict((k, c) for k, _l, c in _TL_ROLE_TABS).get(_tl_role(a), (170, 180, 220))
                        pygame.draw.circle(screen, rc, (r.x + 13, r.centery), 6)
                        txt = f_chip.render(_tl_name(a), True, (242, 246, 255))
                        screen.blit(txt, (r.x + 26, r.centery - txt.get_height() // 2))
                        xr = r.x + 26 + txt.get_width() + 10
                        if wr is not None:
                            wc = (120, 240, 160) if wr >= 60 else ((255, 225, 120) if wr >= 45 else (255, 140, 140))
                            ws = f_wr.render("%d%%" % wr, True, wc)
                            wb = pygame.Rect(xr, r.centery - 15, ws.get_width() + 12, 30)
                            _tl_rect(screen, (24, 28, 58), wb, border_radius=9)
                            screen.blit(ws, (wb.x + 6, wb.centery - ws.get_height() // 2))
                            xr = wb.right + 6
                        if isnew:
                            nr = pygame.Rect(r.right - 54, r.y + 9, 46, r.h - 18)
                            _tl_rect(screen, (255, 196, 0), nr, border_radius=8)
                            ns = f_cnt.render("NEW", True, (40, 20, 0))
                            screen.blit(ns, (nr.centerx - ns.get_width() // 2, nr.centery - ns.get_height() // 2))
                        elif mv:
                            bx, by = r.right - 15, r.centery
                            bob = int(2 * (0.5 + 0.5 * _m.sin(now * 6)))
                            if mv > 0:
                                pygame.draw.polygon(screen, (90, 235, 140), [(bx - 7, by + 6), (bx + 7, by + 6), (bx, by - 7 - bob)])
                            else:
                                pygame.draw.polygon(screen, (255, 110, 110), [(bx - 7, by - 6), (bx + 7, by - 6), (bx, by + 7 + bob)])
                        chip_rects.append((r, a))
                        cx += w + 10
            y += rh
        total_h = int(y + int(cur) - (panel.y + 12)) + 10
        screen.set_clip(None)
        if maxs > 0:
            view_h = panel.h - 20
            bh = max(50, int(view_h * view_h / max(1, total_h)))
            by2 = panel.y + 10 + int((view_h - bh) * (cur / maxs))
            _tl_rect(screen, (60, 72, 130), (panel.right - 12, panel.y + 10, 6, view_h), border_radius=3)
            _tl_rect(screen, (150, 175, 255), (panel.right - 12, by2, 6, bh), border_radius=3)
        # ---- 선택한 브롤러 카드 ----
        _tl_rect(screen, (24, 30, 62), info, border_radius=18)
        _tl_rect(screen, (110, 130, 210), info, 2, border_radius=18)
        if sel_b is None:
            s = f_box.render("브롤러를 누르면 모드별 티어 · 예상 승률 · 티어 변동 기록이 여기 나와요", True, (150, 170, 220))
            screen.blit(s, (info.centerx - s.get_width() // 2, info.centery - s.get_height() // 2))
        else:
            nm = f_name.render(_tl_name(sel_b), True, (255, 245, 215))
            if nm.get_width() > 520:
                nm = pygame.transform.smoothscale(nm, (520, max(10, int(nm.get_height() * 520 / nm.get_width()))))
            screen.blit(nm, (info.x + 24, info.y + 14))
            ot = snaps[0][2].get(sel_b, "B")
            owr = _tl_wr(sel_b, 0)
            badge = pygame.Rect(info.x + 24, info.y + 70, 120, 46)
            _tl_rect(screen, _TL_COL.get(ot, (200, 200, 200)), badge, border_radius=12)
            bs = f_box.render("전체 %s" % ot, True, (20, 20, 30))
            screen.blit(bs, (badge.centerx - bs.get_width() // 2, badge.centery - bs.get_height() // 2))
            if owr is not None:
                ws = f_box.render("예상 승률 %d%%" % owr, True, (220, 235, 255))
                screen.blit(ws, (badge.right + 14, badge.centery - ws.get_height() // 2))
            # 모드별 칸
            bx0 = info.x + 600
            bw = (info.right - 24 - bx0 - 4 * 10) // 5
            for k, (mk, mn) in enumerate(_TL_MODE_TABS[1:]):
                r = pygame.Rect(bx0 + k * (bw + 10), info.y + 12, bw, 74)
                mt = mode_snaps.get(mk, {}).get(sel_b)
                _tl_rect(screen, (34, 40, 80), r, border_radius=12)
                _tl_rect(screen, _TL_COL.get(mt, (90, 100, 150)), r, 2, border_radius=12)
                ms = f_cnt.render(mn, True, (170, 185, 230))
                screen.blit(ms, (r.centerx - ms.get_width() // 2, r.y + 4))
                tt = f_boxt.render(mt or "-", True, _TL_COL.get(mt, (150, 150, 170)))
                wrk = _tl_wr(sel_b, k + 1)
                ws = f_wr.render(("%d%%" % wrk) if wrk is not None else "", True, (230, 235, 255))
                tw = tt.get_width() + 8 + ws.get_width()
                screen.blit(tt, (r.centerx - tw // 2, r.y + 26))
                screen.blit(ws, (r.centerx - tw // 2 + tt.get_width() + 8, r.y + 26 + tt.get_height() - ws.get_height() - 4))
            # 변동 기록
            hist = []
            for i in range(len(snaps) - 1, -1, -1):
                tv = snaps[i][2].get(sel_b)
                if tv is None:
                    continue
                if not hist or hist[-1][1] != tv:
                    hist.append(("v%d" % snaps[i][0], tv))
            path = "기록  " + "  →  ".join("%s %s" % (a, b) for a, b in hist[-7:])
            hs = f_hist.render(path, True, (200, 210, 245))
            maxw = info.right - 24 - bx0
            if hs.get_width() > maxw:
                hs = pygame.transform.smoothscale(hs, (maxw, max(10, int(hs.get_height() * maxw / hs.get_width()))))
            screen.blit(hs, (bx0, info.y + 96))
        ui.button(screen, back, "돌아가기", "tl_back", (60, 140, 170), size=38)
        ui.draw_toasts(screen)
        pygame.display.flip()
