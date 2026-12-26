# -*- coding: utf-8 -*-
"""유준스타즈 공용 2.5D 글래스 UI 도구.
모든 조각은 (크기·색) 별로 한 번만 만들어 캐시 → 폰에서도 매 프레임은 blit 몇 번이면 끝.
캐시는 개수가 아니라 메모리(바이트) 기준으로 오래 안 쓴 것부터 버린다."""
import collections
import colorsys
import io
import math
import os
import pygame

_C = collections.OrderedDict()
_CAP = 44 * 1024 * 1024
_USED = [0]
INK = (15, 20, 40)                    # 기본 유리 색 (짙은 남색)


def _get(k):
    s = _C.get(k)
    if s is not None:
        _C.move_to_end(k)
    return s


def _put(k, v):
    n = v.get_width() * v.get_height() * 4
    while _C and _USED[0] + n > _CAP:
        _, o = _C.popitem(last=False)
        _USED[0] -= o.get_width() * o.get_height() * 4
    _C[k] = v
    _USED[0] += n
    return v


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _lum(c, k):
    return tuple(max(0, min(255, int(x * k))) for x in c[:3])


def rounded_mask(w, h, r):
    k = ("mask", w, h, r)
    s = _get(k)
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
    s = _get(k)
    if s is None:
        W, H = w + spread * 2, h + spread * 2
        d = 8
        a = pygame.Surface((max(4, W // d), max(4, H // d)), pygame.SRCALPHA)
        pygame.draw.rect(a, (0, 0, 0, alpha), (spread // d, spread // d, max(1, w // d), max(1, h // d)), border_radius=max(1, r // d))
        s = _put(k, pygame.transform.smoothscale(pygame.transform.smoothscale(a, (max(2, a.get_width() // 2), max(2, a.get_height() // 2))), (W, H)))
    return s


def _outline(w, h, r, t):
    """둥근 테두리 모양 (흰색, 안쪽 비움)"""
    S = 2
    b = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    pygame.draw.rect(b, (255, 255, 255, 255), b.get_rect(), t * S, border_radius=r * S)
    return pygame.transform.smoothscale(b, (w, h))


def _dream(c):
    """어떤 색이든 밤하늘 팔레트(남보라)에 어울리게 살짝 섞는다"""
    c = tuple(int(x) for x in c[:3])
    mx, mn = max(c), min(c)
    if mx - mn < 30:                                               # 무채색 → 남보라 유리
        k = max(0.6, min(1.7, sum(c) / 190.0))
        return (int(46 * k), int(46 * k), min(255, int(108 * k)))
    return _mix(c, (108, 92, 232), 0.20)


def _hgrad(w, h, a, b):
    g = pygame.Surface((32, 1), pygame.SRCALPHA)
    for x in range(32):
        g.set_at((x, 0), _mix(a, b, x / 31.0) + (255,))
    return pygame.transform.smoothscale(g, (w, h))


def _pastel(c):
    """버튼 그라데이션 양 끝색 (왼쪽 밝게 → 오른쪽은 이웃 색상)"""
    r, g, b = c
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    out = []
    for dh, ds, dv in ((-0.045, 0.94, 1.30), (0.075, 1.0, 1.06)):
        x = colorsys.hsv_to_rgb((h + dh) % 1.0, min(1.0, s * ds), min(1.0, v * dv + 0.04))
        out.append(tuple(int(i * 255) for i in x))
    return out


def slab(w, h, tint=(40, 52, 92), alpha=168, r=22, lip=7, edge=(255, 255, 255), glow=None, solid=False):
    """밤하늘 유리판: 진한 색(버튼)은 파스텔 그라데이션, 옅은 색(패널)은 반투명 남보라 유리. (w, h+lip) 크기 서피스"""
    w, h, r, lip = int(w), int(h), int(r), int(lip)
    k = ("slab", w, h, tuple(tint[:3]), alpha, r, lip, edge, glow, solid)
    s = _get(k)
    if s is not None:
        return s
    tint = _dream(tint)
    vivid = max(tint) >= 128
    r = int(r * 1.3)
    if vivid and h <= 130 and w >= h * 1.6:
        r = h // 2                                                 # 알약 버튼
    r = max(0, min(r, w // 2, h // 2))
    lip2 = max(0, min(lip, 4))
    s = pygame.Surface((w, h + lip), pygame.SRCALPHA)
    m = rounded_mask(w, h, r)
    if lip2 > 0:                                                   # 얇고 부드러운 아래 두께
        side = pygame.Surface((w, h), pygame.SRCALPHA)
        side.fill(_lum(tint, 0.42) + (150 if vivid else 90,))
        side.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(side, (0, lip2))
    if vivid:
        c0, c1 = _pastel(tint)
        body = _hgrad(w, h, c0, c1)
        body.blit(_vgrad(w, max(4, h // 2), (255, 255, 255, 62), (255, 255, 255, 0)), (0, 0))
        body.blit(_vgrad(w, max(4, h // 3), (20, 10, 70, 0), (20, 10, 70, 56)), (0, h - max(4, h // 3)))
        body.fill((255, 255, 255, min(245, alpha + 14)), special_flags=pygame.BLEND_RGBA_MULT)
    else:
        a = min(232, alpha + 12)
        body = _vgrad(w, h, _mix(tint, (150, 140, 255), 0.22) + (a - 14,), _lum(tint, 0.82) + (a + 8,))
        body.blit(_vgrad(w, max(6, int(h * 0.34)), (200, 196, 255, 30), (200, 196, 255, 0)), (0, 0))
    body.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    if lip2 > 0:                                                   # 몸통 자리는 두께 색을 비운다
        hole = pygame.Surface((w, h), pygame.SRCALPHA)
        hole.fill((255, 255, 255, 255))
        hole.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        s.subsurface((0, 0, w, h)).blit(hole, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    s.blit(body, (0, 0))
    ec = _mix(tint, (215, 208, 255), 0.72)
    rim = _outline(w, h, r, 2 if h >= 30 else 1)
    rim.blit(_vgrad(w, h, ec + (225 if vivid else 170,), ec + (60,)), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    s.blit(rim, (0, 0))
    if glow:
        gl = _outline(w, h, r, 3)
        gl.fill(tuple(glow[:3]) + (240,), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(gl, (0, 0))
    return _put(k, s)


def orb(d, col):
    """아이콘이 올라가는 빛나는 동그라미 (후광 포함, 크기 d*1.5)"""
    k = ("orb", d, tuple(col[:3]))
    s = _get(k)
    if s is None:
        D = d * 3 // 2
        o = (D - d) // 2
        s = pygame.Surface((D, D), pygame.SRCALPHA)
        c0, c1 = _pastel(_mix(col[:3], (130, 110, 255), 0.10))
        halo = pygame.Surface((48, 48), pygame.SRCALPHA)
        for i in range(16, 0, -1):
            pygame.draw.circle(halo, c0 + (int(5 + 60 * (1 - i / 16.0)),), (24, 24), 10 + i * 14 // 16)
        s.blit(pygame.transform.smoothscale(halo, (D, D)), (0, 0))
        body = _hgrad(d, d, c0, c1)
        body = pygame.transform.smoothscale(pygame.transform.rotate(body, -45), (int(d * 1.42), int(d * 1.42)))
        cut = body.subsurface(((body.get_width() - d) // 2, (body.get_height() - d) // 2, d, d)).copy()
        cut.blit(_vgrad(d, d // 2, (255, 255, 255, 90), (255, 255, 255, 0)), (0, 0))
        cut.blit(rounded_mask(d, d, d // 2), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(cut, (o, o))
        rim = _outline(d, d, d // 2, 2)
        rim.blit(_vgrad(d, d, (255, 255, 255, 210), (255, 255, 255, 60)), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(rim, (o, o))
        _put(k, s)
    return s


def outline(surf, col, rc, width=2, border_radius=0):
    """slab 과 같은 둥글기의 테두리"""
    rc = pygame.Rect(rc)
    r = int(border_radius * 1.3)
    if max(col[:3]) >= 128 and rc.h <= 130 and rc.w >= rc.h * 1.6:
        r = rc.h // 2
    return pygame.draw.rect(surf, col, rc, width, border_radius=max(0, min(r, rc.w // 2, rc.h // 2)))


def _auto_lip(h):
    return 2 if h < 26 else 3 if h < 44 else 5 if h < 90 else 7


def rect(surf, col, rc, width=0, border_radius=0, lip=None, alpha=None, glow=None, sh=False, **kw):
    """pygame.draw.rect 와 같은 모양으로 부르면 2.5D 유리판으로 그려 준다 (작은 조각·얇은 막대·외곽선은 원래대로)"""
    rc = pygame.Rect(rc)
    if width or border_radius <= 0 or rc.w < 30 or rc.h < 18:
        return pygame.draw.rect(surf, col, rc, width, border_radius=border_radius, **kw)
    a = alpha if alpha is not None else (col[3] if len(col) > 3 else 222)
    if a >= 250:
        a = 226
    q = tuple(min(255, (int(c) + 3) // 6 * 6) for c in col[:3])      # 색이 부드럽게 변할 때 조각이 끝없이 생기지 않게
    if False:                       # 무채색 어두운 판은 남색 유리로 통일
        b = max(0.5, sum(q) / 126.0)
        q = (int(28 * b), int(36 * b), int(70 * b))
    lp = _auto_lip(rc.h) if lip is None else lip
    r = int(max(0, border_radius))
    if sh:
        surf.blit(shadow(rc.w, rc.h, min(r, rc.h // 2)), (rc.x - 22, rc.y - 22 + 12))
    surf.blit(slab(rc.w, rc.h, q, a, r, lp, (255, 255, 255), glow), rc.topleft)
    return rc


def panel(surf, rc, tint=(30, 40, 74), alpha=176, r=26, lip=8, edge=(255, 255, 255), glow=None, sh=True):
    rc = pygame.Rect(rc)
    if sh:
        surf.blit(shadow(rc.w, rc.h, r), (rc.x - 22, rc.y - 22 + 14))
    surf.blit(slab(rc.w, rc.h, tint, alpha, r, lip, edge, glow), rc.topleft)


def button(surf, rc, tint=(52, 84, 190), pressed=0.0, enabled=True, r=20, lip=9, glow=None, alpha=226):
    """눌리면 두께만큼 내려가는 입체 버튼. 반환: 글자를 얹을 사각형"""
    rc = pygame.Rect(rc)
    if not enabled:
        tint, alpha = (62, 66, 80), 150
    p = max(0.0, min(1.0, float(pressed)))
    dn = int(round((lip - 2) * p))
    surf.blit(shadow(rc.w, rc.h, r, 18, 96), (rc.x - 18, rc.y - 18 + 12 - dn // 2))
    surf.blit(slab(rc.w, rc.h, tint, alpha, r, max(2, lip - dn), (255, 255, 255), glow), (rc.x, rc.y + dn))
    return rc.move(0, dn)


def chip(surf, rc, col, r=18):
    """아이콘이 올라가는 진한 색 입체 칩"""
    rc = pygame.Rect(rc)
    k = ("chip", rc.w, rc.h, tuple(col[:3]), r)
    s = _get(k)
    if s is None:
        w, h = rc.size
        s = pygame.Surface((w, h + 6), pygame.SRCALPHA)
        m = rounded_mask(w, h, r)
        for i in range(6, 0, -1):
            sd = pygame.Surface((w, h), pygame.SRCALPHA)
            sd.fill(_lum(col, 0.45) + (255,))
            sd.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            s.blit(sd, (0, i))
        b = _vgrad(w, h, _mix(col, (255, 255, 255), 0.30) + (255,), _lum(col, 0.84) + (255,))
        b.blit(_vgrad(w, h // 2, (255, 255, 255, 80), (255, 255, 255, 0)), (0, 0))
        b.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(b, (0, 0))
        rim = _outline(w, h, r, 2)
        rim.blit(_vgrad(w, h, (255, 255, 255, 190), (255, 255, 255, 40)), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(rim, (0, 0))
        _put(k, s)
    surf.blit(s, rc.topleft)


def disc(d, col, alpha=200, lip=6, glow=None):
    """둥근 2.5D 유리 버튼 (d, d+lip)"""
    k = ("disc", d, tuple(col[:3]), alpha, lip, glow)
    s = _get(k)
    if s is None:
        s = _put(k, slab(d, d, col, alpha, d // 2, lip, (255, 255, 255), glow).copy())
    return s


_BGC = {}
BG_BYTES = {}                          # PC 단일 파일 버전은 여기에 그림을 넣어 준다


def _bg_source():
    try:
        d = BG_BYTES.get(0)
        if d is not None:
            return pygame.image.load(io.BytesIO(d), "b.jpg")
        return pygame.image.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "bg", "b0.jpg"))
    except Exception as e:
        print("bg load fail", e)
        return None


def backdrop(W, H, hue=0):
    """메뉴 배경: 밤하늘 풍경(3D 렌더). 글자가 읽히게 살짝 눌러 준다. 한 번만 만든다"""
    k = (W, H)
    s = _BGC.get(k)
    if s is not None:
        return s
    img = _bg_source()
    if img is not None:
        sc = max(W / float(img.get_width()), H / float(img.get_height()))
        img = pygame.transform.smoothscale(img.convert_alpha() if pygame.display.get_surface() else img,
                                           (int(img.get_width() * sc + 0.5), int(img.get_height() * sc + 0.5)))
        s = pygame.Surface((W, H))
        s.blit(img, ((W - img.get_width()) // 2, (H - img.get_height()) // 2))
    else:
        s = pygame.Surface((W, H))
        s.blit(_vgrad(W, H, (16, 20, 72, 255), (112, 78, 184, 255)), (0, 0))
    s.blit(_vgrad(W, H, (8, 8, 40, 70), (12, 8, 48, 112)), (0, 0))
    try:
        s = s.convert()
    except Exception:
        pass
    _BGC[k] = s
    return s


def toggle(surf, x, y, on, t=None, w=92, h=48, col=(46, 204, 128)):
    """스위치. t = 0~1 (움직이는 중간값, 없으면 on 값)"""
    t = (1.0 if on else 0.0) if t is None else t
    c = _mix((70, 76, 98), col, t)
    q = int(t * 12)
    k = ("tg", w, h, q, col)
    s = _get(k)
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


def blurred(surf, rc=None, k=14, dark=0.55):
    """지금 화면을 흐리게 복사 (패널 뒤 배경용). 열 때 한 번만 부르면 됨"""
    r = surf.get_rect() if rc is None else pygame.Rect(rc).clip(surf.get_rect())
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


def bar(surf, rc, ratio, col=(90, 200, 255), back=(16, 20, 36), r=None, rtl=False, rim=(255, 255, 255)):
    """입체 게이지"""
    rc = pygame.Rect(rc)
    r = rc.h // 2 if r is None else r
    ratio = max(0.0, min(1.0, ratio))
    pygame.draw.rect(surf, _lum(back, 0.5), rc.move(0, 3), border_radius=r)
    pygame.draw.rect(surf, back, rc, border_radius=r)
    fw = int((rc.w - 4) * ratio)
    if fw > 3:
        f = pygame.Rect(rc.x + 2 if not rtl else rc.right - 2 - fw, rc.y + 2, fw, rc.h - 4)
        pygame.draw.rect(surf, _lum(col, 0.62), f, border_radius=min(r, f.w // 2))
        pygame.draw.rect(surf, col, (f.x, f.y, f.w, max(2, int(f.h * 0.72))), border_radius=min(r, f.w // 2))
        if f.w > 8 and f.h > 6:
            pygame.draw.rect(surf, _mix(col, (255, 255, 255), 0.55), (f.x + 3, f.y + 1, f.w - 6, max(1, f.h // 4)), border_radius=2)
    pygame.draw.rect(surf, rim, rc, 1 if rc.h < 24 else 2, border_radius=r)


def clear():
    _C.clear()
    _USED[0] = 0
