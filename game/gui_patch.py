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
