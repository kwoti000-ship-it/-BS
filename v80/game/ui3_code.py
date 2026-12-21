def _draw_drafter_fairy(screen, rec, phase, picker, fx_pulse):
    """토스 스타일 추천 카드 패널 (큰 글씨 · 캐릭터 없이 깔끔하게)"""
    import time as _t
    pw = _DR_PANEL_W
    px = WIDTH - 36 - pw
    py = 148
    ph = HEIGHT - 44 - py
    pygame.draw.rect(screen, (32, 33, 40), (px, py, pw, ph), border_radius=28)
    turn = picker if phase >= 3 else (0 if phase == 0 else 1)
    is_ban = phase < 3
    f = _ui_font_big
    head = "밴 추천" if is_ban else "픽 추천"
    hc = (240, 82, 82) if is_ban else (49, 130, 246)
    t1 = f(40).render(head, True, (255, 255, 255))
    screen.blit(t1, (px + 28, py + 24))
    chip = pygame.Rect(px + 40 + t1.get_width(), py + 32, 84, 40)
    pygame.draw.rect(screen, (49, 130, 246) if turn == 0 else (255, 150, 60), chip, border_radius=20)
    ct = f(24).render("P%d" % (turn + 1), True, (255, 255, 255))
    screen.blit(ct, (chip.centerx - ct.get_width() // 2, chip.centery - ct.get_height() // 2))
    mt = pygame.font.SysFont("malgungothic", 24).render(_DR_MODE_KO.get(rec.get("mode_key"), "경쟁전"), True, (139, 149, 161))
    screen.blit(mt, (px + 30, py + 84))
    items = rec.get("bans") if is_ban else [(a, r) for a, r, _s in rec.get("picks", [])]
    y = py + 132
    for i, it in enumerate(items[:3]):
        a, role = it[0], it[1]
        card = pygame.Rect(px + 20, y, pw - 40, 118)
        k = 0.5 + 0.5 * math.sin(fx_pulse * 3 + i)
        pygame.draw.rect(screen, (44, 46, 56) if i else (int(44 + 8 * k), int(46 + 10 * k), int(60 + 16 * k)), card, border_radius=22)
        rk = pygame.Rect(card.x + 18, card.y + 22, 46, 46)
        pygame.draw.rect(screen, hc if i == 0 else (70, 74, 88), rk, border_radius=14)
        n_ = f(26).render(str(i + 1), True, (255, 255, 255))
        screen.blit(n_, (rk.centerx - n_.get_width() // 2, rk.centery - n_.get_height() // 2))
        nm = f(32).render(_tl_name(a), True, (255, 255, 255))
        if nm.get_width() > card.w - 110:
            nm = pygame.transform.smoothscale(nm, (card.w - 110, int(nm.get_height() * (card.w - 110) / nm.get_width())))
        screen.blit(nm, (card.x + 82, card.y + 14))
        sub = "%s · %s티어" % (_DR_ROLE_KO.get(role, "만능형"), _dr_tier_of(a))
        ps = _dr_perf_str(a, rec.get("mode_key"))
        s1 = pygame.font.SysFont("malgungothic", 22).render(sub, True, (176, 184, 193))
        screen.blit(s1, (card.x + 82, card.y + 58))
        if ps:
            s2 = pygame.font.SysFont("malgungothic", 20).render(ps, True, (110, 200, 150))
            screen.blit(s2, (card.x + 82, card.y + 86))
        y += 132
    tip = rec.get("tip") or ""
    if tip:
        tf = pygame.font.SysFont("malgungothic", 24)
        words, line, lines = tip.split(" "), "", []
        for w_ in words:
            if tf.size(line + " " + w_)[0] > pw - 64 and line:
                lines.append(line); line = w_
            else:
                line = (line + " " + w_).strip()
        lines.append(line)
        box = pygame.Rect(px + 20, y + 6, pw - 40, 30 + 34 * len(lines[:5]))
        pygame.draw.rect(screen, (38, 52, 80), box, border_radius=20)
        for j, ln in enumerate(lines[:5]):
            screen.blit(tf.render(ln, True, (210, 225, 255)), (box.x + 22, box.y + 16 + j * 34))
    cts = rec.get("counters") or []
    if cts and not is_ban and y + 220 < py + ph:
        cy = py + ph - 120
        screen.blit(pygame.font.SysFont("malgungothic", 22, bold=True).render("상대 카운터 후보", True, (139, 149, 161)), (px + 30, cy))
        xx = px + 28
        for a in cts[:4]:
            s = pygame.font.SysFont("malgungothic", 22, bold=True).render(_tl_name(a), True, (255, 255, 255))
            r = pygame.Rect(xx, cy + 36, s.get_width() + 28, 44)
            if r.right > px + pw - 20:
                break
            pygame.draw.rect(screen, (52, 55, 66), r, border_radius=22)
            screen.blit(s, (r.x + 14, r.centery - s.get_height() // 2))
            xx = r.right + 8


def _draw_drafter_fairy_old(screen, rec, phase, picker, fx_pulse):
