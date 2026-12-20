def play_roulette_animation(screen, font):
    """경쟁전 모드 추첨: 토스 스타일 슬롯 카드"""
    clock = pygame.time.Clock()
    ui = _ui_for_screen()
    ui.enter()
    modes = ["heist", "gemgrab", "knockout", "hotzone", "boss"]
    names = {"heist": "하이스트", "gemgrab": "젬 그랩", "knockout": "녹아웃", "hotzone": "핫 존", "boss": "보스 사냥"}
    descs = {"heist": "상대 금고를 먼저 부숴요", "gemgrab": "보석 10개를 모아 버텨요", "knockout": "한 명도 안 남기면 승리", "hotzone": "구역을 오래 차지해요", "boss": "보스 막타를 노려요"}
    cols = {"heist": (240, 82, 82), "gemgrab": (160, 100, 255), "knockout": (255, 150, 60), "hotzone": (0, 196, 113), "boss": (200, 60, 60)}
    target = random.choice(modes)
    total = 1.8
    t = 0.0
    cw, ch, gap = 300, 300, 20
    x0 = WIDTH // 2 - (cw * 5 + gap * 4) // 2
    while t < total + 0.9:
        dt = clock.tick(60) / 1000.0
        t += dt
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
        if t < total:
            spd = 0.06 + (t / total) ** 2 * 0.35
            cur = int(t / spd) % len(modes)
            if t > total - 0.4:
                cur = modes.index(target)
        else:
            cur = modes.index(target)
        ui.update_mouse()
        ui.background(screen)
        ttl = "모드를 고르는 중" if t < total else "이번 판은"
        ui.text(screen, ttl, (WIDTH // 2, 150), 60, (255, 255, 255), center=True, shadow=False)
        ui.text(screen, "경쟁전 · 평지 맵", (WIDTH // 2, 232), 28, (139, 149, 161), center=True, bold=False, shadow=False)
        for i, m in enumerate(modes):
            on = i == cur
            k = 1.0
            if t >= total and on:
                k = 1.0 + 0.08 * math.sin(min(1.0, (t - total) / 0.35) * math.pi)
            r = pygame.Rect(x0 + i * (cw + gap), 360, cw, ch)
            if on:
                r = r.inflate(int(cw * (k - 1) + 16), int(ch * (k - 1) + 16))
            fade = 255 if (on or t < total) else 90
            s = pygame.Surface(r.size, pygame.SRCALPHA)
            pygame.draw.rect(s, (*(cols[m] if on else (44, 46, 56)), 255), s.get_rect(), border_radius=32)
            ft = _ui_font_big(52).render(names[m], True, (255, 255, 255))
            s.blit(ft, (32, r.h - 150))
            fd = pygame.font.SysFont("malgungothic", 24).render(descs[m], True, (255, 255, 255) if on else (139, 149, 161))
            s.blit(fd, (34, r.h - 80))
            pygame.draw.circle(s, (255, 255, 255, 230 if on else 60), (56, 60), 22)
            s.set_alpha(fade)
            screen.blit(s, r.topleft)
        pygame.display.flip()
    if target == "boss":
        globals()["_BOSS_NEXT"] = True
        target = "hotzone"
    return target, "평지", generate_empty_map()


def _play_roulette_old(screen, font):
