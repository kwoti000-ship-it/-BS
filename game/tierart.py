# -*- coding: utf-8 -*-
"""V97 티어 아이콘 · 핀 · 티어 카드 그림.

크게(2~4배) 한 번 그려 두고 줄여 쓰는 방식이라 가장자리가 매끄럽고, 매 프레임엔 캐시한 그림을 붙이고
가벼운 움직임(빛 · 반짝임 · 흔들림)만 얹는다. 난수를 쓰지 않아 온라인 동기화에 영향이 없다.
"""
import io
import math
import os
import pygame

PI = math.pi
TAU = math.pi * 2
INK = (26, 16, 40)
WHITE = (255, 255, 255)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lite(c, t=0.45):
    return mix(c, WHITE, t)


def dark(c, t=0.45):
    return mix(c, (8, 6, 24), t)


# ------------------------------------------------------------------ 공통 도구
_MASK_CACHE = {}


def vgrad(size, stops):
    """세로 그라데이션. stops = [(위치 0~1, 색), ...]"""
    w, h = size
    col = pygame.Surface((1, len(stops) * 32), pygame.SRCALPHA)
    n = col.get_height()
    for y in range(n):
        f = y / max(1, n - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= f <= p1:
                col.set_at((0, y), (*mix(c0, c1, (f - p0) / max(1e-6, p1 - p0)), 255))
                break
        else:
            col.set_at((0, y), (*(stops[-1][1] if f > stops[-1][0] else stops[0][1]), 255))
    return pygame.transform.smoothscale(col, (max(1, w), max(1, h)))


def gpoly(surf, pts, stops):
    """그라데이션으로 채운 다각형"""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, y0 = int(min(xs)) - 1, int(min(ys)) - 1
    w, h = int(max(xs)) - x0 + 2, int(max(ys)) - y0 + 2
    g = vgrad((w, h), stops)
    m = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(m, (255, 255, 255, 255), [(px - x0, py - y0) for px, py in pts])
    g.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surf.blit(g, (x0, y0))


def gellipse(surf, rect, stops):
    rect = pygame.Rect(rect)
    g = vgrad(rect.size, stops)
    m = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.ellipse(m, (255, 255, 255, 255), m.get_rect())
    g.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surf.blit(g, rect.topleft)


def silhouette(surf, color):
    s = surf.copy()
    s.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
    s.fill((*color, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return s


def outlined(surf, layers):
    """그림 둘레에 테두리 겹치기. layers = [(두께px, 색), ...] 바깥 것부터 (두께는 그림에서부터의 거리)."""
    out = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    for d, col in layers:
        sil = silhouette(surf, col)
        for k in range(24):
            a = k * TAU / 24
            out.blit(sil, (int(round(math.cos(a) * d)), int(round(math.sin(a) * d))))
    out.blit(surf, (0, 0))
    return out


def star_pts(cx, cy, ro, ri, rot=-PI / 2, n=5):
    return [(cx + math.cos(rot + i * PI / n) * (ro if i % 2 == 0 else ri),
             cy + math.sin(rot + i * PI / n) * (ro if i % 2 == 0 else ri)) for i in range(n * 2)]


def sparkle(surf, x, y, r, col=(255, 255, 255, 255)):
    if r < 1:
        return
    q = r * 0.22
    pygame.draw.polygon(surf, col, [(x, y - r), (x + q, y - q), (x + r, y), (x + q, y + q),
                                    (x, y + r), (x - q, y + q), (x - r, y), (x - q, y - q)])


def heart_pts(cx, cy, r, n=48):
    pts = []
    for k in range(n):
        a = TAU * k / n
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * r / 17.0, cy - y * r / 17.0))
    return pts


def flame_pts(cx, cy, r, sway=0.0):
    pts = [(cx - r * 0.72, cy + r * 0.25), (cx - r * 0.58, cy - r * 0.3), (cx - r * 0.34, cy - r * 0.08),
           (cx + r * sway - r * 0.02, cy - r), (cx + r * 0.3, cy - r * 0.34), (cx + r * 0.56, cy - r * 0.6),
           (cx + r * 0.74, cy + r * 0.18)]
    for k in range(1, 12):
        a = k * PI / 12
        pts.append((cx + math.cos(a) * r * 0.75, cy + r * 0.2 + math.sin(a) * r * 0.7))
    return pts


# ================================================================== 티어 아이콘
# 단계마다 바깥 실루엣 자체가 달라진다: 방패 → 날개방패 → 월계 → 수정 → 보석 → 날개 → 왕관 → 뿔검 → 불꽃 → 성광 → 프리즘 → 유준스타
_EM_U = 110                       # 원본에서 r=1 의 픽셀 수
_EM_HALF = 2.05                   # 원본 반폭 (r 단위)
_EM_SRC = {}
_EM_SIZED = {}
TIER_COLS = [(196, 122, 74), (186, 200, 224), (240, 180, 40), (52, 214, 196), (72, 156, 255), (178, 84, 255),
             (240, 52, 92), (255, 122, 30), (255, 70, 168), (60, 232, 178), (176, 150, 255), (255, 214, 64)]


EM_BYTES = {}          # 단일 파일(PC) 빌드가 PNG 바이트를 넣어 줌


def _em_load(ti):
    """tools/render_emblems.py 로 3D 렌더한 문장 (±_EM_HALF·r 범위)"""
    try:
        data = EM_BYTES.get(ti)
        if data is not None:
            return pygame.image.load(io.BytesIO(data), "t.png")
        here = os.path.dirname(os.path.abspath(__file__))
        return pygame.image.load(os.path.join(here, "assets", "tier", "t%d.png" % ti))
    except Exception as e:
        print("emblem load fail", ti, e)
        c = pygame.Surface((256, 256), pygame.SRCALPHA)
        pygame.draw.circle(c, TIER_COLS[ti] if ti >= 0 else (120, 130, 165), (128, 128), 80)
        return c


def emblem_base(ti, r):
    ti = max(-1, min(len(TIER_COLS) - 1, int(ti)))
    r = max(6, int(r))
    k = (ti, r)
    s = _EM_SIZED.get(k)
    if s is None:
        src = _EM_SRC.get(ti)
        if src is None:
            src = _EM_SRC[ti] = _em_load(ti)
        d = max(4, int(r * _EM_HALF * 2))
        if len(_EM_SIZED) > 90:
            _EM_SIZED.clear()
        s = pygame.transform.smoothscale(src, (d, d))
        if pygame.display.get_surface() is not None:
            s = s.convert_alpha()
        _EM_SIZED[k] = s
    return s


_GLOW = {}


def glow(col, rad, alpha):
    rad = max(4, int(rad))
    if rad > 12:
        rad = rad // 4 * 4
    alpha = max(0, min(255, int(alpha) // 16 * 16))
    k = (col, rad, alpha)
    s = _GLOW.get(k)
    if s is None:
        sm = pygame.Surface((48, 48), pygame.SRCALPHA)
        for i in range(24, 0, -1):
            pygame.draw.circle(sm, (*col, int(alpha * (1 - i / 25.0) ** 1.4)), (24, 24), i)
        if len(_GLOW) > 500:
            _GLOW.clear()
        s = _GLOW[k] = pygame.transform.smoothscale(sm, (rad * 2, rad * 2))
    return s


def draw_emblem(screen, cx, cy, r, ti, t=0.0):
    ti = max(-1, min(len(TIER_COLS) - 1, int(ti)))
    col = TIER_COLS[ti]
    base = emblem_base(ti, r)
    r = max(6, int(r))
    if ti >= 2:                                                    # 불길한 기운 (높을수록 넓고 진하게)
        g = glow(col, r * (1.55 + ti * 0.05), 34 + ti * 7 + 12 * math.sin(t * 2.4))
        screen.blit(g, g.get_rect(center=(cx, cy)))
    bob = math.sin(t * 1.6) * r * 0.022 if ti >= 8 else 0.0
    screen.blit(base, base.get_rect(center=(cx, cy + bob)))
    if ti >= 6 and r >= 20:                                        # 피어오르는 불티
        for k in range(min(14, ti * 2 - 6)):
            ph = (t * (0.28 + (k % 4) * 0.06) + k * 0.618) % 1.0
            x = cx + math.sin(k * 2.39 + ti) * r * 1.45 + math.sin(t * 2 + k) * r * 0.1
            y = cy + r * (1.45 - ph * 3.0)
            rad = r * (0.028 + (k % 3) * 0.012) * (1 - ph)
            e = glow(lite(col, 0.25), rad * 4.5, 230 * (1 - ph))
            screen.blit(e, e.get_rect(center=(x, y)))


# ================================================================== 핀 (스티커)
_PU = 4                                           # 원본 배율 (좌표는 -64..64)
_PS = 128 * _PU
_PIN_SRC = {}
_PIN_SIZED = {}


def _P(x, y):
    return (int(_PS / 2 + x * _PU), int(_PS / 2 + y * _PU))


def _R(x, y, w, h):
    return pygame.Rect(_P(x, y), (max(1, int(w * _PU)), max(1, int(h * _PU))))


def _L(c, col, a, b, w):
    pygame.draw.line(c, col, _P(*a), _P(*b), int(w * _PU))
    for p in (a, b):
        pygame.draw.circle(c, col, _P(*p), int(w * _PU / 2))


def _C(c, col, x, y, r, w=0):
    pygame.draw.circle(c, col, _P(x, y), int(r * _PU), int(w * _PU))


def _E(c, col, x, y, w, h, wd=0):
    pygame.draw.ellipse(c, col, _R(x, y, w, h), int(wd * _PU))


def _G(c, x, y, w, h, stops):
    gellipse(c, _R(x, y, w, h), stops)


def _POLY(c, col, pts, edge=0, ec=INK):
    q = [_P(*p) for p in pts]
    pygame.draw.polygon(c, col, q)
    if edge:
        pygame.draw.lines(c, ec, True, q, int(edge * _PU))
        for p in q:
            pygame.draw.circle(c, ec, p, int(edge * _PU / 2))


def _curve(c, col, pts, w):
    """점 3개를 지나는 부드러운 선"""
    (x0, y0), (x1, y1), (x2, y2) = pts
    prev = (x0, y0)
    for i in range(1, 13):
        t = i / 12.0
        q = ((1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2)
        _L(c, col, prev, q, w)
        prev = q


SKIN = {"yellow": ((255, 238, 120), (255, 196, 40), (226, 130, 14)),
        "red": ((255, 150, 110), (240, 64, 58), (168, 20, 44)),
        "blue": ((196, 232, 255), (112, 176, 255), (60, 98, 214)),
        "pink": ((255, 214, 224), (255, 134, 170), (214, 62, 122)),
        "purple": ((228, 200, 255), (164, 112, 240), (92, 50, 176)),
        "bone": ((255, 255, 250), (222, 224, 232), (150, 154, 180))}


def _head(c, skin):
    hi, mid, lo = SKIN[skin]
    _C(c, INK, 0, 2, 47)
    _G(c, -43.5, -41.5, 87, 87, [(0, hi), (0.45, mid), (1, lo)])
    s = pygame.Surface(c.get_size(), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (255, 255, 255, 120), _R(-30, -38, 40, 17))
    c.blit(s, (0, 0))


def _eye_dot(c, x, y, r=8.5):
    _E(c, INK, x - r * 0.8, y - r, r * 1.6, r * 2.05)
    _C(c, WHITE, x + r * 0.25, y - r * 0.4, r * 0.34)


def _eye_arc(c, x, y, up=True):
    _curve(c, INK, [(x - 10, y + (4 if up else -3)), (x, y + (-10 if up else 9)), (x + 10, y + (4 if up else -3))], 5.5)


def _mouth_open(c, x, y, w, h, teeth=True):
    pts = [(x - w / 2, y), (x + w / 2, y)]
    for k in range(1, 13):
        a = k * PI / 12
        pts.append((x + math.cos(a) * w / 2, y + math.sin(a) * h))
    _POLY(c, (112, 24, 44), pts)
    _E(c, (255, 112, 130), x - w * 0.27, y + h * 0.52, w * 0.54, h * 0.44)
    if teeth:
        _POLY(c, WHITE, [(x - w * 0.42, y), (x + w * 0.42, y), (x + w * 0.34, y + h * 0.24), (x - w * 0.34, y + h * 0.24)])
    pygame.draw.lines(c, INK, True, [_P(*p) for p in pts], int(4 * _PU))


def _blush(c, y=12, x=29):
    s = pygame.Surface(c.get_size(), pygame.SRCALPHA)
    for sg in (-1, 1):
        pygame.draw.ellipse(s, (255, 84, 110, 130), _R(sg * x - 9, y - 5, 18, 11))
    c.blit(s, (0, 0))


def _tear(c, x, y, r, col=(96, 188, 255)):
    pts = [(x, y - r * 1.9)]
    for k in range(13):
        a = -0.35 + k * (PI + 0.7) / 12
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    _POLY(c, col, pts, 2.5)
    _C(c, WHITE, x - r * 0.3, y - r * 0.1, r * 0.3)


def _heart(c, x, y, r, col=(255, 58, 108)):
    pygame.draw.polygon(c, INK, [_P(*p) for p in heart_pts(x, y, r * 1.22)])
    pygame.draw.polygon(c, col, [_P(*p) for p in heart_pts(x, y, r)])
    _E(c, (255, 190, 205), x - r * 0.62, y - r * 0.52, r * 0.42, r * 0.28)


def _text(c, txt, size, y, col, edge=INK, x=0):
    try:
        import dynui
        f = dynui.font(int(size * _PU), True)
    except Exception:
        f = pygame.font.Font(None, int(size * _PU * 1.3))
    a = f.render(txt, True, edge)
    b = f.render(txt, True, col)
    pos = _P(x, y)
    for k in range(20):
        an = k * TAU / 20
        c.blit(a, a.get_rect(center=(pos[0] + int(math.cos(an) * 5 * _PU), pos[1] + int(math.sin(an) * 5 * _PU))))
    c.blit(b, b.get_rect(center=pos))


def _burst(c, outer, inner_col, n=14, ro=56, ri=42):
    pts = [(math.cos(i * PI / n - PI / 2) * (ro if i % 2 == 0 else ri), math.sin(i * PI / n - PI / 2) * (ro if i % 2 == 0 else ri) * 0.82) for i in range(n * 2)]
    _POLY(c, outer, pts, 4)
    _POLY(c, inner_col, [(x * 0.76, y * 0.76) for x, y in pts])


def _thumb(c, down=False):
    h = pygame.Surface(c.get_size(), pygame.SRCALPHA)
    skin = [(0, (255, 232, 130)), (1, (240, 160, 30))] if not down else [(0, (255, 190, 160)), (1, (214, 80, 62))]

    def rr(x, y, w, ht, rad):
        g = vgrad(_R(x, y, w, ht).size, skin)
        m = pygame.Surface(g.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), m.get_rect(), border_radius=int(rad * _PU))
        g.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        pygame.draw.rect(h, INK, _R(x - 3.5, y - 3.5, w + 7, ht + 7), border_radius=int((rad + 3.5) * _PU))
        h.blit(g, _P(x, y))

    rr(-22, -46, 25, 54, 12)
    rr(-24, -8, 58, 50, 12)
    for j in range(4):
        rr(8, -8 + j * 12.6, 36 - j * 2, 12, 6)
    pygame.draw.rect(h, INK, _R(-50, -6, 25, 52), border_radius=int(9 * _PU))
    pygame.draw.rect(h, (70, 126, 250) if not down else (120, 90, 200), _R(-46.5, -2.5, 18, 45), border_radius=int(6 * _PU))
    _C(h, WHITE, -37.5, 32, 4)
    pygame.draw.line(h, (255, 255, 236), _P(-16, -38), _P(-16, -14), int(5 * _PU))
    if down:
        h = pygame.transform.flip(h, False, True)
    c.blit(h, (0, 0))


def _build_pin(i):
    """핀 i (0~22) 의 정지 그림"""
    c = pygame.Surface((_PS, _PS), pygame.SRCALPHA)
    if i in (0, 1):
        _thumb(c, i == 1)
    elif i == 2:                                           # 하트
        _heart(c, 0, 2, 46)
        _E(c, WHITE, -30, -27, 17, 11)
    elif i == 3:                                           # ㅋㅋ
        _head(c, "yellow")
        for sg in (-1, 1):
            _L(c, INK, (sg * 27, -20), (sg * 11, -12), 5.5)
            _L(c, INK, (sg * 11, -12), (sg * 27, -4), 5.5)
        _mouth_open(c, 0, 5, 52, 31)
        for sg in (-1, 1):
            _tear(c, sg * 42, -2, 8)
        _text(c, "ㅋㅋ", 26, -44, (255, 255, 255), x=26)
    elif i == 4:                                           # ㅠㅠ
        _head(c, "blue")
        for sg in (-1, 1):
            pygame.draw.rect(c, (60, 150, 255), _R(sg * 17 - 8, -8, 16, 46), border_radius=int(7 * _PU))
            pygame.draw.rect(c, (170, 220, 255), _R(sg * 17 - 4, -4, 4, 36), border_radius=int(2 * _PU))
            _L(c, INK, (sg * 28, -12), (sg * 6, -12), 6)
            _L(c, INK, (sg * 17, -12), (sg * 17, -1), 6)
        _curve(c, INK, [(-12, 27), (0, 13), (12, 27)], 5.5)
    elif i == 5:                                           # 빡침
        _head(c, "red")
        for sg in (-1, 1):
            _L(c, INK, (sg * 33, -23), (sg * 8, -10), 8)
            _eye_dot(c, sg * 17, 0, 7)
        pygame.draw.rect(c, INK, _R(-23, 13, 46, 21), border_radius=int(8 * _PU))
        pygame.draw.rect(c, WHITE, _R(-19.5, 16.5, 39, 14), border_radius=int(5 * _PU))
        for x in (-10, 0, 10):
            _L(c, INK, (x, 16), (x, 30), 2.5)
        for a in range(4):
            an = a * PI / 2 + PI / 4
            _curve(c, (150, 0, 24), [(31 + math.cos(an - 0.5) * 14, -33 + math.sin(an - 0.5) * 14), (31 + math.cos(an) * 3, -33 + math.sin(an) * 3),
                                     (31 + math.cos(an + 0.5) * 14, -33 + math.sin(an + 0.5) * 14)], 5)
    elif i == 6:                                           # GG
        _burst(c, (60, 140, 255), (110, 200, 255))
        _text(c, "GG", 58, 2, (255, 255, 255), (16, 34, 100))
        _POLY(c, (255, 222, 70), [(-15, -30), (-19, -52), (-7, -42), (0, -57), (7, -42), (19, -52), (15, -30)], 3.5)
    elif i == 7:                                           # 활짝
        _head(c, "yellow")
        for sg in (-1, 1):
            _eye_arc(c, sg * 17, -10)
        _mouth_open(c, 0, 6, 50, 29)
        _blush(c)
    elif i == 8:                                           # 윙크
        _head(c, "yellow")
        _eye_dot(c, -17, -10, 10)
        _eye_arc(c, 17, -9)
        _curve(c, INK, [(-21, 11), (0, 33), (21, 9)], 5.5)
        _G(c, -1, 18, 17, 20, [(0, (255, 130, 150)), (1, (226, 60, 100))])
        _E(c, INK, -1, 18, 17, 20, 2.5)
        _blush(c)
        _POLY(c, (255, 236, 90), [(x, y) for x, y in star_pts(38, -32, 17, 7.5)], 3)
    elif i == 9:                                           # 멘붕
        _head(c, "blue")
        for sg in (-1, 1):
            _C(c, WHITE, sg * 18, -7, 13)
            _C(c, INK, sg * 18, -7, 13, 3.5)
            prev = (sg * 18, -7)
            for k in range(1, 30):
                a = k * 0.42 * sg
                q = (sg * 18 + math.cos(a) * k * 0.33, -7 + math.sin(a) * k * 0.33)
                _L(c, INK, prev, q, 2.6)
                prev = q
        pts = [(-20 + k * 5, 23 + (4 if k % 2 else -4)) for k in range(9)]
        for a, b in zip(pts, pts[1:]):
            _L(c, INK, a, b, 4.5)
        _tear(c, 36, -26, 8)
    elif i == 10:                                          # 쿨
        _head(c, "yellow")
        _L(c, INK, (-42, -14), (42, -14), 5)
        for sg in (-1, 1):
            _POLY(c, (24, 22, 40), [(sg * 4, -18), (sg * 36, -18), (sg * 32, 0), (sg * 20, 6), (sg * 9, 0)], 3.5)
            _L(c, (130, 200, 255), (sg * 13 - 6, -10), (sg * 13 + 1, -14), 3.5)
        _curve(c, INK, [(-14, 22), (6, 33), (22, 16)], 5.5)
    elif i == 11:                                          # 졸림
        _head(c, "purple")
        for sg in (-1, 1):
            _eye_arc(c, sg * 17, -6, False)
        _E(c, INK, -8, 15, 16, 18)
        _G(c, 14, 18, 24, 24, [(0, (230, 248, 255)), (1, (130, 196, 255))])
        _C(c, INK, 26, 30, 12, 2.5)
        _text(c, "Z", 30, -38, (255, 255, 255), x=30)
        _text(c, "z", 22, -52, (255, 255, 255), x=47)
    elif i == 12:                                          # 사랑
        _head(c, "pink")
        for sg in (-1, 1):
            _heart(c, sg * 19, -9, 15)
        _mouth_open(c, 0, 12, 36, 21, False)
        _blush(c, 14, 31)
    elif i == 13:                                          # 놀람
        _head(c, "yellow")
        for sg in (-1, 1):
            _curve(c, INK, [(sg * 29, -27), (sg * 18, -37), (sg * 8, -29)], 4.5)
            _C(c, WHITE, sg * 17, -9, 13)
            _C(c, INK, sg * 17, -9, 13, 3.5)
            _C(c, INK, sg * 17, -9, 5)
        _E(c, INK, -13, 10, 26, 31)
        _E(c, (255, 112, 130), -8, 26, 16, 12)
        _text(c, "!", 40, -38, (255, 96, 96), x=43)
    elif i == 14:                                          # 분노
        for sg in (-1, 1):
            _POLY(c, (255, 230, 200), [(sg * 22, -34), (sg * 46, -56), (sg * 42, -22)], 4)
        _head(c, "red")
        for sg in (-1, 1):
            _L(c, INK, (sg * 34, -25), (sg * 5, -8), 8.5)
            _E(c, (255, 240, 90), sg * 17 - 9, -8, 18, 15)
            _C(c, INK, sg * 16, -1, 4.5)
        pts = [(-24, 31), (-18, 14), (18, 14), (24, 31)]
        _POLY(c, (112, 14, 30), pts, 4)
        for x in (-12, 0, 12):
            _POLY(c, WHITE, [(x - 6, 15), (x + 6, 15), (x, 24)])
    elif i == 15:                                          # 눈물
        _head(c, "blue")
        for sg in (-1, 1):
            _C(c, INK, sg * 18, -4, 13)
            _C(c, WHITE, sg * 18 - 4, -9, 5)
            _C(c, WHITE, sg * 18 + 4, 1, 3)
            _curve(c, INK, [(sg * 31, -18), (sg * 20, -28), (sg * 7, -27)], 4.5)
            _tear(c, sg * 27, 22, 9)
        _curve(c, INK, [(-9, 27), (0, 19), (9, 27)], 4.5)
    elif i == 16:                                          # 우쭐
        _head(c, "yellow")
        for sg in (-1, 1):
            _L(c, INK, (sg * 28, -9), (sg * 7, -9), 6)
            _C(c, INK, sg * 17 + 4, -5, 5)
        _L(c, INK, (-30, -24), (-8, -19), 5)
        _curve(c, INK, [(8, -28), (20, -36), (31, -24)], 5)
        _curve(c, INK, [(-15, 22), (8, 29), (23, 11)], 5.5)
        _blush(c)
        for sg, x, y in ((1, -44, -40), (1, 45, 30)):
            sparkle(c, *_P(x, y), 14 * _PU, (255, 255, 255, 255))
    elif i == 17:                                          # 별눈
        _head(c, "yellow")
        for sg in (-1, 1):
            _POLY(c, (255, 90, 60), [(x, y) for x, y in star_pts(sg * 18, -9, 16, 7)], 3.5)
        _mouth_open(c, 0, 11, 44, 27)
    elif i == 18:                                          # 해골
        _C(c, INK, 0, -5, 45)
        pygame.draw.rect(c, INK, _R(-27, 14, 54, 35), border_radius=int(14 * _PU))
        pygame.draw.rect(c, (206, 208, 222), _R(-23, 14, 46, 31), border_radius=int(11 * _PU))
        _G(c, -41, -46, 82, 76, [(0, (255, 255, 252)), (1, (206, 208, 222))])
        for sg in (-1, 1):
            _E(c, INK, sg * 18 - 13, -16, 26, 29)
            _C(c, (255, 66, 80), sg * 17, -1, 5)
            _C(c, (255, 200, 200), sg * 17 - 1, -3, 1.8)
        _POLY(c, INK, [(0, 10), (-6, 21), (6, 21)])
        for x in (-11, 0, 11):
            _L(c, INK, (x, 30), (x, 43), 3.5)
    elif i == 19:                                          # 왕관
        _head(c, "yellow")
        for sg in (-1, 1):
            _eye_arc(c, sg * 16, -3)
        _curve(c, INK, [(-17, 16), (0, 32), (17, 16)], 5.5)
        _blush(c, 14)
        _POLY(c, (255, 196, 30), [(-32, -26), (-42, -60), (-17, -44), (0, -64), (17, -44), (42, -60), (32, -26)], 4.5)
        _POLY(c, (255, 232, 110), [(-27, -40), (-19, -38), (0, -54), (19, -38), (27, -40), (26, -33), (-26, -33)])
        for x, col in ((0, (255, 70, 100)), (-18, (70, 180, 255)), (18, (100, 230, 150))):
            _C(c, col, x, -32, 4.5)
    elif i == 20:                                          # 불타오른다
        gpoly(c, [_P(*p) for p in flame_pts(0, -4, 58, 0.1)], [(0, (255, 90, 30)), (1, (255, 180, 30))])
        pygame.draw.lines(c, INK, True, [_P(*p) for p in flame_pts(0, -4, 58, 0.1)], int(4 * _PU))
        gpoly(c, [_P(*p) for p in flame_pts(0, 9, 40, -0.1)], [(0, (255, 214, 50)), (1, (255, 246, 170))])
        for sg in (-1, 1):
            _L(c, INK, (sg * 25, 1), (sg * 7, 10), 7)
            _eye_dot(c, sg * 13, 18, 6.5)
        _mouth_open(c, 0, 29, 24, 14, False)
    elif i == 21:                                          # ㅇㅈ
        _C(c, INK, 0, 0, 51)
        _C(c, (240, 56, 96), 0, 0, 47)
        _C(c, (255, 214, 224), 0, 0, 39, 3.5)
        _text(c, "ㅇㅈ", 40, -2, (255, 255, 255), (130, 10, 46))
        _POLY(c, (255, 224, 80), [(x, y) for x, y in star_pts(0, 27, 9, 4)])
        c2 = pygame.transform.rotate(c, 10)
        c = pygame.Surface((_PS, _PS), pygame.SRCALPHA)
        c.blit(c2, c2.get_rect(center=(_PS // 2, _PS // 2)))
    else:                                                  # ㄱㄱ
        _POLY(c, (50, 214, 130), [(-52, -28), (22, -28), (22, -46), (60, 0), (22, 46), (22, 28), (-52, 28)], 5)
        _POLY(c, (150, 244, 190), [(-46, -22), (28, -22), (28, -31), (42, -14), (-46, -14)])
        _text(c, "ㄱㄱ", 40, 4, (255, 255, 255), (10, 84, 52), x=-10)
        for y in (-42, 42):
            _L(c, WHITE, (-48, y), (-20, y), 5)
    return c


def _build_tier_pin(ti):
    c = pygame.Surface((_PS, _PS), pygame.SRCALPHA)
    col = TIER_COLS[ti]
    _C(c, (8, 6, 12), 0, 0, 62)
    _C(c, dark(col, 0.35), 0, 0, 59)
    _C(c, (14, 11, 20), 0, 0, 55)
    g = glow(col, 50 * _PU, 150)
    c.blit(g, g.get_rect(center=_P(0, 0)))
    em = emblem_base(ti, 30 * _PU)
    c.blit(em, em.get_rect(center=_P(0, 0)))
    return c


PIN_BYTES = {}                        # PC 단일 파일 버전은 여기에 그림을 넣어 준다


def _pin_3d(i):
    """tools/render_pins.py 로 3D 렌더한 핀 (없으면 None → 예전 벡터 그림)"""
    try:
        d = PIN_BYTES.get(i)
        if d is not None:
            return pygame.image.load(io.BytesIO(d), "p.png")
        return pygame.image.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "pin", "p%d.png" % i))
    except Exception:
        return None


def pin_base(i, s):
    """스티커(흰 테두리 + 진한 외곽선) 처리까지 끝난 핀. s = 화면에 그릴 크기"""
    s = max(8, int(s))
    k = (i, s)
    out = _PIN_SIZED.get(k)
    if out is None:
        src = _PIN_SRC.get(i)
        if src is None and i < 23:
            im = _pin_3d(i)
            if im is not None:
                src = _PIN_SRC[i] = pygame.transform.smoothscale(im, (_PS // 2, _PS // 2))
        if src is None and i >= 23:                          # 티어 핀: 원판 없이 문장만 크게
            c = pygame.Surface((_PS // 2, _PS // 2), pygame.SRCALPHA)
            em = emblem_base(min(len(TIER_COLS) - 1, i - 23), int(_PS * 0.115))
            c.blit(em, em.get_rect(center=(_PS // 4, _PS // 4)))
            src = _PIN_SRC[i] = c
        if src is None:
            art = _build_tier_pin(min(len(TIER_COLS) - 1, i - 23)) if i >= 23 else _build_pin(i)
            fit = pygame.Surface((_PS, _PS), pygame.SRCALPHA)
            sm = pygame.transform.smoothscale(art, (int(_PS * 0.87), int(_PS * 0.87)))
            fit.blit(sm, sm.get_rect(center=(_PS // 2, _PS // 2)))
            st = fit if i >= 23 else outlined(fit, [(8 * _PU, INK), (6 * _PU, WHITE)])
            src = _PIN_SRC[i] = pygame.transform.smoothscale(st, (_PS // 2, _PS // 2))
        if len(_PIN_SIZED) > 120:
            _PIN_SIZED.clear()
        d = int(s * 1.1)
        out = _PIN_SIZED[k] = pygame.transform.smoothscale(src, (d, d))
    return out


# 움직임: 0 흔들, 1 통통, 2 두근, 3 부들, 4 둥실
_MOVE = {0: 0, 1: 0, 2: 2, 3: 1, 4: 4, 5: 3, 6: 2, 7: 1, 8: 0, 9: 3, 10: 0, 11: 4, 12: 2, 13: 1, 14: 3, 15: 4,
         16: 0, 17: 2, 18: 3, 19: 4, 20: 3, 21: 2, 22: 1}


def render_pin(i, s, t):
    """시간 t 의 핀 그림 (가운데 정렬해서 붙이면 됨)"""
    base = pin_base(i, s)
    mv = _MOVE.get(i, 4)
    ang, sc, dx, dy = 0.0, 1.0, 0.0, 0.0
    if mv == 0:
        ang = 7 * math.sin(t * 6.0)
    elif mv == 1:
        h = abs(math.sin(t * 6.5))
        dy, sc = -h * s * 0.06, 0.96 + h * 0.05
    elif mv == 2:
        sc = 1.0 + 0.1 * max(0.0, math.sin(t * 8.0)) ** 2
    elif mv == 3:
        dx, ang = math.sin(t * 38) * s * 0.022, 3 * math.sin(t * 29)
    else:
        dy, ang = math.sin(t * 3.4) * s * 0.04, 3 * math.sin(t * 2.3)
    pad = int(s * 1.3) + 4
    out = pygame.Surface((pad, pad), pygame.SRCALPHA)
    im = pygame.transform.rotozoom(base, ang, sc) if (abs(ang) > 0.05 or abs(sc - 1) > 0.002) else base
    out.blit(im, im.get_rect(center=(pad / 2 + dx, pad / 2 + dy)))
    if i in (2, 6, 12, 17, 19, 21):                      # 반짝임
        for k in range(2):
            ph = (t * 1.2 + k * 0.43) % 1.0
            a = k * 2.6 + 0.7 + int(t * 1.2 + k * 0.43) * 2.1
            sparkle(out, pad / 2 + math.cos(a) * s * 0.4, pad / 2 + math.sin(a) * s * 0.4, s * 0.11 * math.sin(ph * PI), (255, 255, 220, 255))
    return out


# ================================================================== 티어 카드
_CARD = {}
CARD_PAD = 36
PLATE = 0.775                    # 이름판이 시작하는 높이


def card_pts(w, h, ti):
    c = int(min(w, h) * 0.045)
    return [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)]


def _rnd(i, k=0):
    """고정 난수 (게임 난수를 건드리지 않음)"""
    return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0


CARD_BYTES = {}          # 단일 파일(PC) 빌드가 JPG 바이트를 넣어 줌
_BG_SRC = {}


def _bg_load(ti):
    """tools/render_cards.py 로 3D 렌더한 배경"""
    s = _BG_SRC.get(ti)
    if s is None:
        try:
            data = CARD_BYTES.get(ti)
            if data is not None:
                s = pygame.image.load(io.BytesIO(data), "c.jpg")
            else:
                here = os.path.dirname(os.path.abspath(__file__))
                s = pygame.image.load(os.path.join(here, "assets", "card", "c%d.jpg" % ti))
        except Exception as e:
            print("card load fail", ti, e)
            s = pygame.Surface((60, 50))
            s.fill(dark(TIER_COLS[ti], 0.7))
        _BG_SRC[ti] = s
    return s


def _scene(ti, W, H):
    """배경을 비율 유지해 꽉 채우고(이름판 위쪽 기준) 가장자리를 어둡게"""
    src = _bg_load(ti)
    hz = int(H * PLATE) + 2
    k = max(W / src.get_width(), hz / src.get_height())
    sw, sh = int(src.get_width() * k) + 1, int(src.get_height() * k) + 1
    big = pygame.Surface((sw, sh))
    pygame.transform.smoothscale(src.convert(big), (sw, sh), big)
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    s.blit(big, ((W - sw) // 2, int((hz - sh) * 0.6)), None)
    v = pygame.Surface((24, 24), pygame.SRCALPHA)          # 가장자리를 어둡게
    for y in range(24):
        for x in range(24):
            d = math.hypot((x - 11.5) / 12.0, (y - 9.5) / 13.0)
            v.set_at((x, y), (0, 0, 0, int(max(0.0, min(1.0, (d - 0.55) * 1.5)) * 200)))
    s.blit(pygame.transform.smoothscale(v, (W, H)), (0, 0))
    return s


_GRUNGE = []


def _grunge(size):
    """쇠에 낀 때 · 긁힘 (곱하기용)"""
    if _GRUNGE:
        return pygame.transform.smoothscale(_GRUNGE[0], size)
    w, h = 480, 400
    out = pygame.Surface((w, h))
    out.fill((255, 255, 255))
    for cell, lo, seed in ((24, 150, 3), (8, 185, 5), (3, 200, 9)):
        sw, sh = max(2, w // cell), max(2, h // cell)
        n = pygame.Surface((sw, sh))
        for y in range(sh):
            for x in range(sw):
                v = int(lo + (255 - lo) * min(1.0, _rnd(x * 7 + y * 131, seed) * 1.5))
                n.set_at((x, y), (v, v, v))
        out.blit(pygame.transform.smoothscale(n, (w, h)), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    for i in range(90):
        x, y = _rnd(i, 11) * w, _rnd(i, 12) * h
        a, ln = _rnd(i, 13) * PI, 8 + _rnd(i, 14) * 40
        pygame.draw.line(out, (120, 120, 120), (x, y), (x + math.cos(a) * ln * 0.5, y + math.sin(a) * ln * 0.5), 1)
    _GRUNGE.append(out)
    return pygame.transform.smoothscale(out, size)


def card_base(w, h, ti, team_col, ss=1):
    """티어 카드 (캐시). 카드보다 사방 CARD_PAD 만큼 크게 돌려준다."""
    k = (w, h, ti, team_col)
    s = _CARD.get(k)
    if s is not None:
        return s
    col = TIER_COLS[ti]
    W, H, D = w * ss, h * ss, CARD_PAD * ss
    big = pygame.Surface((W + D * 2, H + D * 2), pygame.SRCALPHA)
    pts = [(x + D, y + D) for x, y in card_pts(W, H, ti)]
    sh = pygame.Surface(big.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(sh, (0, 0, 0, 170), [(x + 14, y + 20) for x, y in pts])
    big.blit(sh, (0, 0))
    bw = int(min(W, H) * (0.034 + ti * 0.0012))
    metal = [(0, lite(col, 0.55)), (0.18, col), (0.45, dark(col, 0.6)), (0.62, dark(col, 0.05)), (0.82, dark(col, 0.55)), (1, col)]
    gpoly(big, pts, metal)
    pygame.draw.polygon(big, (6, 3, 10), pts, max(3, bw // 5))
    ix, iy, iw, ih = D + bw, D + bw, W - bw * 2, H - bw * 2
    scene = _scene(ti, iw, ih)
    plate = pygame.Surface((iw, ih), pygame.SRCALPHA)
    gpoly(plate, [(0, ih * PLATE), (iw, ih * PLATE), (iw, ih), (0, ih)], [(0, (22, 16, 26)), (1, (3, 2, 6))])
    scene.blit(plate, (0, 0))
    pygame.draw.line(scene, team_col, (0, ih * PLATE), (iw, ih * PLATE), max(3, H // 90))
    pygame.draw.line(scene, dark(col, 0.2), (0, ih * PLATE - H // 80), (iw, ih * PLATE - H // 80), max(2, H // 200))
    big.blit(scene, (ix, iy))
    pygame.draw.rect(big, (6, 3, 10), (ix - 3, iy - 3, iw + 6, ih + 6), max(3, bw // 5))
    pygame.draw.rect(big, lite(col, 0.35), (ix - bw // 3, iy - bw // 3, iw + bw // 3 * 2, ih + bw // 3 * 2), max(1, bw // 12))

    def spike(x, y, ang, ln, half, stops=None):
        ux, uy = math.cos(ang), math.sin(ang)
        q = [(x - uy * half, y + ux * half), (x + ux * ln, y + uy * ln), (x + uy * half, y - ux * half), (x - ux * half, y - uy * half)]
        gpoly(big, q, stops or metal)
        pygame.draw.polygon(big, (6, 3, 10), q, max(2, ss * 2))

    u = min(W, H)
    corners = ((D, D, -0.75 * PI), (D + W, D, -0.25 * PI), (D + W, D + H, 0.25 * PI), (D, D + H, 0.75 * PI))
    for x, y, a in corners:                                # 모서리: 티어가 높을수록 긴 가시가 늘어남
        spike(x, y, a, u * (0.055 + ti * 0.004), u * 0.035)
        if ti >= 2:
            for da in (-0.62, 0.62):
                spike(x, y, a + da, u * (0.04 + ti * 0.0035), u * 0.022)
        if ti >= 5:
            for da in (-1.25, 1.25):
                spike(x - math.cos(a) * u * 0.02, y - math.sin(a) * u * 0.02, a + da, u * (0.05 + ti * 0.004), u * 0.016)
        r = u * (0.028 + ti * 0.0008)
        for gk, c_ in ((1.0, (6, 3, 10)), (0.74, dark(col, 0.25)), (0.4, dark(col, 0.55))):
            pygame.draw.polygon(big, c_, [(x, y - r * gk), (x + r * gk, y), (x, y + r * gk), (x - r * gk, y)])
        pygame.draw.polygon(big, lite(col, 0.35), [(x, y - r * 0.4), (x, y), (x - r * 0.4, y)])
    if ti >= 4:                                            # 윗변·옆변 톱날
        n = 7 + ti // 2
        for i in range(1, n):
            f = i / n
            if abs(f - 0.82) > 0.14:                       # 문장 자리는 비움
                spike(D + W * f, D + 2, -PI / 2, u * (0.022 + 0.014 * (i % 2) + ti * 0.0014), u * 0.014)
    if ti >= 6:
        for f in (0.3, 0.5, 0.68):
            spike(D + 2, D + H * f, PI, u * (0.03 + ti * 0.002), u * 0.022)
            spike(D + W - 2, D + H * f, 0, u * (0.03 + ti * 0.002), u * 0.022)
    gr = _grunge(big.get_size())                           # 테두리에만 질감 (그림 안쪽은 제외)
    gr.fill((255, 255, 255), (ix, iy, iw, ih))
    big.blit(gr, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    s = pygame.transform.smoothscale(big, (w + CARD_PAD * 2, h + CARD_PAD * 2))
    if pygame.display.get_surface() is not None:
        s = s.convert_alpha()
    if len(_CARD) > 24:
        _CARD.clear()
    _CARD[k] = s
    return s


# ------------------------------------------------------------------ 캐릭터 초상 (체력바 · 이름표 없이 크게)
def upscale(surf, maxw, maxh):
    """작은 캐릭터 그림을 잘라낸 뒤 윤곽을 살려 크게 늘림"""
    box = surf.get_bounding_rect(min_alpha=40)
    if box.w < 2 or box.h < 2:
        return surf
    art = surf.subsurface(box).copy()
    for n in range(3):
        if n >= 2 and art.get_width() >= maxw and art.get_height() >= maxh:
            break
        art = pygame.transform.scale2x(art)
    k = min(maxw / art.get_width(), maxh / art.get_height())
    return pygame.transform.smoothscale(art, (max(1, int(art.get_width() * k)), max(1, int(art.get_height() * k))))
