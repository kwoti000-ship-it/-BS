# ======================= V126: 레이드 보스 · 서바이벌 괴물 3D 그림 (tools/render_bosses.py) =======================
_ZB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero")
_ZB = {}
_zb_art_prev, _zb_draw_prev = _rd_art, _sv_draw


def _zb_load(n):
    if n not in _ZB:
        try:
            _ZB[n] = pygame.image.load(os.path.join(_ZB_DIR, "zb_%s.png" % n)).convert_alpha()
        except Exception:
            _ZB[n] = None
    return _ZB[n]


def _rd_art(kind, ph=0):
    """3D 그림이 있으면 그것을, 없으면 예전 그림을 씀"""
    if (kind, ph, "3d") not in _RD_ART:
        im = _zb_load("%s_%d" % (kind, ph))
        _RD_ART[(kind, ph, "3d")] = im is not None
        if im is not None:
            im = _RD_ART[(kind, ph)] = pygame.transform.smoothscale(im, (220, 230))
            h = im.copy()
            h.fill((110, 110, 110, 0), special_flags=pygame.BLEND_RGBA_ADD)
            _RD_ART[(kind, ph, "hit")] = h
    return _RD_ART[(kind, ph)] if _RD_ART[(kind, ph, "3d")] else _zb_art_prev(kind, ph)


_ZB_SZ = {"slime": 2.7, "bat": 4.4, "eye": 2.9, "bull": 3.0, "bomb": 2.9, "king": 2.6}


def _zb_mob(k, r, q, st):
    """괴물 그림: 눌림 단계 q(-2~2), 상태 st('' 보통, 'hit' 맞음, 'hot' 터지기 직전)"""
    key = (k, r, q, st)
    im = _ZB.get(key)
    if im is None:
        src = _zb_load(k)
        if src is None:
            return None
        w = r * _ZB_SZ[k]
        h = w * src.get_height() / src.get_width()
        im = pygame.transform.smoothscale(src, (max(4, int(w * (1 + q * 0.045))), max(4, int(h * (1 - q * 0.055)))))
        if st:
            im.fill((150, 150, 150, 0) if st == "hit" else (150, 20, 0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        _ZB[key] = im
    return im


def _sv_draw(w, p, sf):
    if not p.alive:
        return
    k, t, r = p._svk, w.time, p.radius
    hit = getattr(p, "hit_flash_until", 0.0) > t or t - getattr(p, "_tw_ht", -9.0) < 0.06
    ph = t * 7 + p._svb * 5
    q = int(round(math.sin(ph) * 2)) if k in ("slime", "king", "bat") else int(round(math.sin(ph) * 0.9))
    im = _zb_mob(k, r, q, "hit" if hit else "hot" if p.__dict__.get("_svx") and int(t * 14) % 2 else "")
    if im is None:
        return _zb_draw_prev(w, p, sf)
    x, y = int(p.pos.x), int(p.pos.y)
    pygame.draw.ellipse(sf, (10, 12, 20), (x - r, y + r * 0.62, r * 2, r * 0.6))
    air = r * (0.5 + 0.22 * math.sin(ph * 0.8)) if k in ("bat", "eye") and not getattr(p, "_flat", False) else 0
    sf.blit(im, (x - im.get_width() // 2, int(y + r * 1.0 - im.get_height() - air)))
    if p.hp < p.max_hp:
        bw = int(max(36, r * 2))
        yy = int(y + r - im.get_height() - air - 12)
        pygame.draw.rect(sf, (20, 20, 30), (x - bw // 2 - 1, yy - 1, bw + 2, 8))
        pygame.draw.rect(sf, (255, 96, 96), (x - bw // 2, yy, int(bw * max(0.0, p.hp / p.max_hp)), 6))
