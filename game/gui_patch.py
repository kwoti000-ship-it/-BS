# 밤하늘 GUI: 옛 색으로 남아 있던 종료 확인창 · 선픽 동전 화면
rep('            overlay_bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)\n            overlay_bg.fill((23, 23, 28, 245))\n            screen.blit(overlay_bg, (0, 0))\n',
    '            screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))\n')
_a = src.index('                            screen.fill((0, 0, 0))\n                            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)\n                            dim.fill((0, 0, 0, 200))')
_b = src.index('                            pygame.display.flip()\n', _a)
src = src[:_a] + '''                            _yr, _nr = _quit_dialog(screen)
                            if c_ev.type == pygame.MOUSEBUTTONDOWN:
                                if _yr.collidepoint(c_ev.pos):
                                    yn_running, yn_yes = False, True
                                elif _nr.collidepoint(c_ev.pos):
                                    yn_running = False
''' + src[_b:]
rep("_REMATCH = [None]\n", '''def _quit_dialog(screen):
    """흰 라벤더 유리 카드 + 알약 버튼 둘. (종료, 취소) 사각형을 돌려준다"""
    screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))
    p = pygame.Rect(0, 0, 640, 300)
    p.center = (WIDTH // 2, HEIGHT // 2)
    screen.blit(GLASSUI.shadow(p.w, p.h, 40), (p.x - 22, p.y - 8))
    m = GLASSUI.rounded_mask(p.w, p.h, 40)
    card = GLASSUI._vgrad(p.w, p.h, (250, 247, 255, 250), (218, 208, 250, 250))
    card.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    screen.blit(card, p.topleft)
    f1 = _ui_font_big(40)
    t = f1.render("게임을 종료할까요?", True, (52, 40, 110))
    screen.blit(t, (p.centerx - t.get_width() // 2, p.y + 62))
    yr = pygame.Rect(p.x + 46, p.bottom - 116, 264, 76)
    nr = pygame.Rect(p.right - 310, p.bottom - 116, 264, 76)
    f2 = _ui_font_big(30)
    for r, col, lab in ((yr, (236, 90, 150), "종료  (Enter)"), (nr, (70, 140, 250), "취소  (ESC)")):
        GLASSUI.button(screen, r, col, lip=5)
        t = f2.render(lab, True, (255, 255, 255))
        screen.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
    return yr, nr


_REMATCH = [None]
''')

# ── 로비 배치 새로 짜기: 왼쪽 메뉴 · 가운데 캐릭터 · 오른쪽 대전 버튼 · 아래 모드 ──
rep("\ndef main():\n", '''
_LB_SIDE = ["티어표", "리더보드", "패치노트", "설정"]
_LB_BIG = {"랭킹전": (0, 250), "온라인 1대1": (274, 190), "경쟁전": (488, 170)}


def _menu_rects():
    labs = [c[1] for c in _MENU_CARDS]
    bottom = [l for l in labs if l not in _LB_SIDE and l not in _LB_BIG and l != "내 전적"]
    bw = min(186, (WIDTH - 700) // max(1, len(bottom)))
    bx = 40 + (WIDTH - 600 - 40 - bw * len(bottom)) // 2
    out = []
    for l in labs:
        if l == "내 전적":
            out.append(pygame.Rect(36, 30, 470, 150))
        elif l in _LB_SIDE:
            out.append(pygame.Rect(36, 222 + _LB_SIDE.index(l) * 158, 156, 144))
        elif l in _LB_BIG:
            y, h = _LB_BIG[l]
            out.append(pygame.Rect(WIDTH - 576, 338 + y, 530, h))
        else:
            out.append(pygame.Rect(bx + bottom.index(l) * bw, HEIGHT - 196, bw - 10, 172))
    return out


def _draw_main_menu(screen, two_players):
    import time as _t
    import math as _m
    import dynui as _dy
    import glassui as _g
    import rating as _rk
    ui = _MENU_UI[0]
    if ui is None or ui.W != WIDTH:
        ui = _MENU_UI[0] = _dy.DynUI(WIDTH, HEIGHT)
    ui.update_mouse()
    ui.background(screen)
    now = _t.time()
    icons = {"온라인 1대1": "online", "랭킹전": "trophy", "경쟁전": "swords", "1대1 듀얼": "swords", "기본 3v3": "team", "연습 모드": "target",
             "1대1 연습장": "dumbbell", "3인용": "three", "훈련장": "sandbag", "리더보드": "chart", "2P 토글": "pad", "설정": "gear",
             "패치노트": "doc", "티어표": "tier"}
    ui.text(screen, "유준스타즈", (WIDTH // 2, 36), 76, (255, 255, 255), center=True)
    # 가운데 캐릭터
    cx, fy = (192 + WIDTH - 576) // 2, HEIGHT - 260
    ring = ui._dot.get("stage")
    if ring is None:
        ring = ui._dot["stage"] = pygame.Surface((640, 150), pygame.SRCALPHA)
        for i in range(8):
            pygame.draw.ellipse(ring, (150, 130, 255, 16 + i * 7), (i * 30, i * 7, 640 - i * 60, 150 - i * 14))
        pygame.draw.ellipse(ring, (225, 214, 255, 200), (110, 34, 420, 84), 4)
    screen.blit(ring, (cx - 320, fy - 75))
    try:                                              # 내 티어 문장이 무대 위에 크게 떠 있다
        ti = _rk.tier_of(_rk.my_rating()) if _rk.placed() else -1
        _rk.draw_emblem(screen, cx, int(fy - 250 + _m.sin(now * 1.8) * 12), 128, ti, now)
    except Exception:
        pass
    for idx, ((k, lab, sub, col), r) in enumerate(zip(_MENU_CARDS, _menu_rects())):
        hv = ui._h(str(k), r)
        pt = now - ui.prs.get(str(k), -9)
        dn = int(8 * _m.sin(min(1.0, pt / 0.22) * _m.pi)) if pt < 0.22 else 0
        r = r.move(0, dn - int(3 * hv))
        if lab == "내 전적":
            screen.blit(_g.slab(r.w, r.h, (38, 36, 100), 190, 34, 0), r.topleft)
            try:
                rt = _rk.my_rating()
                placed = _rk.placed()
                _rk.draw_emblem(screen, r.x + 82, r.centery, 46, _rk.tier_of(rt) if placed else -1, now)
                name = _rk.tier_label(rt) if placed else "배치고사 %d/%d" % (_rk.load()["games"], _rk.PLACEMENT)
                line = "%d점" % rt if placed else "랭킹전 10판 후 티어 결정"
            except Exception:
                name, line = "내 전적", sub
            ui.text(screen, name, (r.x + 164, r.y + 34), 40, (255, 255, 255))
            ui.text(screen, line, (r.x + 164, r.y + 90), 25, (206, 200, 246), bold=False)
        elif lab in _LB_BIG:
            tint = {"랭킹전": (240, 92, 130), "온라인 1대1": (90, 110, 250), "경쟁전": (150, 92, 235)}[lab]
            screen.blit(_g.slab(r.w, r.h, tint, 236, 48, 6, glow=(255, 236, 255) if hv > 0.5 else None), r.topleft)
            d = min(108, r.h - 60)
            o = _g.orb(d, tint)
            screen.blit(o, o.get_rect(center=(r.x + 40 + d // 2, r.centery)))
            box = pygame.Rect(0, 0, int(d * 0.76), int(d * 0.76))
            box.center = (r.x + 40 + d // 2, r.centery)
            _dy._ic(screen, icons[lab], box, now)
            size = 66 if lab == "랭킹전" else 50
            ui.text(screen, lab, (r.x + 180, r.centery - size // 2 - 24), size, (255, 255, 255))
            ui.text(screen, sub, (r.x + 182, r.centery + size // 2 - 8), 24, (246, 236, 255), bold=False)
        else:
            d = 92 if lab in _LB_SIDE else 100
            c = (r.centerx, r.y + d // 2 + 6)
            if k == pygame.K_3:
                col = (60, 190, 120) if two_players else col
                lab = "2P " + ("ON" if two_players else "OFF")
            o = _g.orb(d, col[:3])
            screen.blit(o, o.get_rect(center=c))
            box = pygame.Rect(0, 0, int(d * 0.74), int(d * 0.74))
            box.center = c
            _dy._ic(screen, icons.get(lab, "pad"), box, now)
            ui.text(screen, lab, (r.centerx, r.y + d + 16), 28, (255, 255, 255), center=True)
    _draw_update_popup(screen, ui)
    ui.draw_toasts(screen)


def main():
''')
