# -*- coding: utf-8 -*-
"""유준스타즈 공용 2.5D 글래스 UI 도구.
모든 조각은 (크기·색) 별로 한 번만 만들어 캐시 → 폰에서도 매 프레임은 blit 몇 번이면 끝."""
import math
import pygame

_C = {}
_CAP = 420


def _put(k, v):
    if len(_C) > _CAP:
        for x in list(_C)[:_CAP // 3]:
            _C.pop(x, None)
    _C[k] = v
    return v


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _lum(c, k):
    return tuple(max(0, min(255, int(x * k))) for x in c[:3])


def rounded_mask(w, h, r):
    k = ("mask", w, h, r)
    s = _C.get(k)
    if s is None:
        S = 2
        b = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        pygame.draw.rect(b, (255, 255, 255, 255), b.get_rect(), border_radius=r * S)
        s = _put(k, pygame.transform.smoothscale(b, (w, h)))
    return s


def _vgrad(w, h, top, bot):
    """세로 그라데이션 (RGBA 4개 값)"""
    g = pygame.Surface((1, 32), pygame.SRCALPHA)
    for y in range(32):
        t = y / 31.0
        g.set_at((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(4)))
    return pygame.transform.smoothscale(g, (w, h))


def shadow(w, h, r, spread=22, alpha=120):
    """부드러운 그림자 (둘레 spread 만큼 여백 포함)"""
    k = ("sh", w, h, r, spread, alpha)
    s = _C.get(k)
    if s is None:
        W, H = w + spread * 2, h + spread * 2
        d = 8
        a = pygame.Surface((max(4, W // d), max(4, H // d)), pygame.SRCALPHA)
        pygame.draw.rect(a, (0, 0, 0, alpha), (spread // d, spread // d, max(1, w // d), max(1, h // d)), border_radius=max(1, r // d))
        s = _put(k, pygame.transform.smoothscale(pygame.transform.smoothscale(a, (max(2, a.get_width() // 2), max(2, a.get_height() // 2))), (W, H)))
    return s


def slab(w, h, tint=(40, 52, 92), alpha=168, r=22, lip=7, edge=(255, 255, 255), glow=None, solid=False):
    """2.5D 유리판: 두께(lip) + 세로 그라데이션 + 윗면 하이라이트 + 테두리. (w, h+lip) 크기 서피스"""
    w, h = int(w), int(h)
    k = ("slab", w, h, tuple(tint[:3]), alpha, r, lip, edge, glow, solid)
    s = _C.get(k)
    if s is not None:
        return s
    r = min(r, w // 2, h // 2)
    s = pygame.Surface((w, h + lip), pygame.SRCALPHA)
    m = rounded_mask(w, h, r)
    if lip > 0:                                                    # 아래쪽 두께
        side = pygame.Surface((w, h), pygame.SRCALPHA)
        side.fill(_lum(tint, 0.42) + (min(255, alpha + 60),))
        side.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        for i in range(lip, 0, -max(1, lip // 4)):
            s.blit(side, (0, i))
    top = _mix(tint, (255, 255, 255), 0.26) + (min(255, alpha + 14),)
    bot = _lum(tint, 0.72) + (min(255, alpha + 34),)
    body = _vgrad(w, h, top, bot)
    sh = pygame.Surface((w, h), pygame.SRCALPHA)                    # 비스듬한 광택
    pygame.draw.polygon(sh, (255, 255, 255, 20), [(0, 0), (int(w * 0.62), 0), (int(w * 0.34), h), (0, h)])
    pygame.draw.polygon(sh, (255, 255, 255, 14), [(int(w * 0.70), 0), (int(w * 0.80), 0), (int(w * 0.52), h), (int(w * 0.42), h)])
    body.blit(sh, (0, 0))
    hl = _vgrad(w, max(6, h // 3), (255, 255, 255, 52), (255, 255, 255, 0))
    body.blit(hl, (0, 0))
    body.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    if lip > 0:                                                    # 몸통이 두께 위에 정확히 얹히게 비워 두고 그림
        hole = pygame.Surface((w, h), pygame.SRCALPHA)
        hole.fill((255, 255, 255, 255))
        hole.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        part = s.subsurface((0, 0, w, h))
        part.blit(hole, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    s.blit(body, (0, 0))
    pygame.draw.rect(s, tuple(edge) + (96,), (0, 0, w, h), 2, border_radius=r)
    if w > r * 2 + 8:
        pygame.draw.line(s, (255, 255, 255, 170), (r, 1), (w - r, 1), 2)
    if glow:
        pygame.draw.rect(s, tuple(glow) + (210,), (1, 1, w - 2, h - 2), 3, border_radius=r)
    return _put(k, s)


def panel(surf, rect, tint=(30, 40, 74), alpha=176, r=26, lip=8, edge=(255, 255, 255), glow=None, sh=True):
    rect = pygame.Rect(rect)
    if sh:
        surf.blit(shadow(rect.w, rect.h, r), (rect.x - 22, rect.y - 22 + 14))
    surf.blit(slab(rect.w, rect.h, tint, alpha, r, lip, edge, glow), rect.topleft)


def button(surf, rect, tint=(52, 84, 190), pressed=0.0, enabled=True, r=20, lip=9, glow=None, alpha=226):
    """눌리면 두께만큼 내려가는 입체 버튼. 반환: 글자를 얹을 사각형"""
    rect = pygame.Rect(rect)
    if not enabled:
        tint, alpha = (62, 66, 80), 150
    p = max(0.0, min(1.0, float(pressed)))
    dn = int(round((lip - 2) * p))
    surf.blit(shadow(rect.w, rect.h, r, 18, 96), (rect.x - 18, rect.y - 18 + 12 - dn // 2))
    surf.blit(slab(rect.w, rect.h, tint, alpha, r, max(2, lip - dn), (255, 255, 255), glow), (rect.x, rect.y + dn))
    return rect.move(0, dn)


def toggle(surf, x, y, on, t=None, w=92, h=48, col=(46, 204, 128)):
    """스위치. t = 0~1 (움직이는 중간값, 없으면 on 값)"""
    t = (1.0 if on else 0.0) if t is None else t
    c = _mix((70, 76, 98), col, t)
    q = int(t * 12)
    k = ("tg", w, h, q, col)
    s = _C.get(k)
    if s is None:
        s = pygame.Surface((w, h + 4), pygame.SRCALPHA)
        pygame.draw.rect(s, _lum(c, 0.45) + (255,), (0, 4, w, h), border_radius=h // 2)
        pygame.draw.rect(s, c + (255,), (0, 0, w, h), border_radius=h // 2)
        pygame.draw.rect(s, (255, 255, 255, 60), (4, 3, w - 8, h // 3), border_radius=h // 6)
        kx = int(h / 2 + (w - h) * (q / 12.0))
        pygame.draw.circle(s, (0, 0, 0, 90), (kx, h // 2 + 4), h // 2 - 4)
        pygame.draw.circle(s, (245, 248, 255), (kx, h // 2), h // 2 - 5)
        pygame.draw.circle(s, (255, 255, 255), (kx - 3, h // 2 - 5), h // 6)
        _put(k, s)
    surf.blit(s, (x, y))


def blurred(surf, rect=None, k=14, dark=0.55):
    """지금 화면을 흐리게 복사 (패널 뒤 배경용). 열 때 한 번만 부르면 됨"""
    r = surf.get_rect() if rect is None else pygame.Rect(rect).clip(surf.get_rect())
    if r.w < 4 or r.h < 4:
        return None
    try:
        src = surf.subsurface(r)
        a = pygame.transform.smoothscale(src, (max(2, r.w // k), max(2, r.h // k)))
        a = pygame.transform.smoothscale(a, (max(2, r.w // (k * 2)), max(2, r.h // (k * 2))))
        b = pygame.transform.smoothscale(a, r.size)
    except Exception:
        b = pygame.Surface(r.size)
        b.fill((14, 18, 34))
    if dark < 1.0:
        d = pygame.Surface(r.size)
        d.fill((int(255 * dark),) * 3)
        b.blit(d, (0, 0), special_flags=pygame.BLEND_MULT)
    return b


def bar(surf, rect, ratio, col=(90, 200, 255), back=(16, 20, 36), r=None):
    """입체 게이지"""
    rect = pygame.Rect(rect)
    r = rect.h // 2 if r is None else r
    ratio = max(0.0, min(1.0, ratio))
    pygame.draw.rect(surf, _lum(back, 0.6), rect.move(0, 2), border_radius=r)
    pygame.draw.rect(surf, back, rect, border_radius=r)
    fw = int((rect.w - 4) * ratio)
    if fw > 3:
        f = pygame.Rect(rect.x + 2, rect.y + 2, fw, rect.h - 4)
        pygame.draw.rect(surf, _lum(col, 0.62), f, border_radius=min(r, f.w // 2))
        pygame.draw.rect(surf, col, (f.x, f.y, f.w, max(2, int(f.h * 0.72))), border_radius=min(r, f.w // 2))
        if f.w > 8 and f.h > 6:
            pygame.draw.rect(surf, _mix(col, (255, 255, 255), 0.55), (f.x + 3, f.y + 1, f.w - 6, max(1, f.h // 4)), border_radius=2)
    pygame.draw.rect(surf, (255, 255, 255), rect, 1, border_radius=r)


def clear():
    _C.clear()
