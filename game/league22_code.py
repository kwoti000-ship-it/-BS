# ================ V155: 미니맵 — 확대된 화면 밖에서 무슨 일이 벌어지는지 ================
_LGMM = pygame.Rect(WIDTH - 292, HEIGHT - 300, 268, int(268 * HEIGHT / WIDTH))
_lgmm_prev = _LgText.draw


def _lgmm_bg(w):
    b = w.__dict__.get("_lgmm")
    if b is None:                                                                  # 벽 그림은 판마다 한 번만
        k = _LGMM.w / float(WIDTH)
        b = pygame.Surface(_LGMM.size, pygame.SRCALPHA)
        pygame.draw.rect(b, (10, 13, 30, 205), b.get_rect(), border_radius=12)
        for gx in range(int(WIDTH // TILE) + 1):
            for gy in range(int(HEIGHT // TILE) + 1):
                try:
                    if w.grid.blocked(gx, gy):
                        pygame.draw.rect(b, (84, 94, 138, 220), (gx * TILE * k, gy * TILE * k, TILE * k + 1, TILE * k + 1))
                except Exception:
                    pass
        pygame.draw.rect(b, (110, 122, 176), b.get_rect(), 2, border_radius=12)
        w._lgmm = b
    return b


def _lgmm_draw(self, sc, w, r, m):
    _lgmm_prev(self, sc, w, r, m)
    if r.w > WIDTH * 0.86 or _LG_SET["hud"] == 0:
        return
    k, ox, oy = _LGMM.w / float(WIDTH), _LGMM.x, _LGMM.y
    sc.blit(_lgmm_bg(w), _LGMM)
    P = lambda v: (int(ox + max(4, min(WIDTH - 4, v[0])) * k), int(oy + max(4, min(HEIGHT - 4, v[1])) * k))
    if w.mode == "hotzone":
        pygame.draw.circle(sc, (255, 214, 110), P((WIDTH / 2, HEIGHT / 2)), int(200 * k), 2)
    if w.mode == "default" and w.time >= w.gas_start:
        g = int(w.gas_radius * k)
        if 6 < g < _LGMM.h // 2:
            pygame.draw.circle(sc, (120, 230, 120), P((WIDTH / 2, HEIGHT / 2)), g, 2)
    if w.mode == "yujunball" and w.yb is not None:
        pygame.draw.circle(sc, (255, 255, 255), P(w.yb["pos"]), 5)
    pygame.draw.rect(sc, (235, 240, 255), (ox + r.x * k, oy + r.y * k, r.w * k, r.h * k), 2)
    for p in w.players:
        g = p.__dict__.get("_lg")
        if not g:
            continue
        x, y = P(p.pos)
        c = _LG_T[m["t"][g[0]]][2]
        if p.alive:
            pygame.draw.circle(sc, (8, 10, 24), (x, y), 9)
            pygame.draw.circle(sc, c, (x, y), 7)
            if getattr(p, "gems_count", 0) and w.mode == "gemgrab":
                pygame.draw.circle(sc, (236, 120, 255), (x, y), 10, 2)
        elif w.mode == "default":
            for a in (-1, 1):
                pygame.draw.line(sc, tuple(int(v * 0.6) for v in c), (x - 5, y - 5 * a), (x + 5, y + 5 * a), 3)


_LgText.draw = _lgmm_draw
