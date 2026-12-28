# -*- coding: utf-8 -*-
"""동적 GUI 도우미: 움직이는 배경, 눌림/호버 애니메이션 버튼, 카드, 화면 전환(슬라이드+페이드), 토스트."""
import math
import time
import pygame
import glassui as G


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


_FONTS = {}


def font(size, bold=True):
    k = (size, bold)
    f = _FONTS.get(k)
    if f is None:
        try:
            f = pygame.font.SysFont("malgungothic", size, bold=bold)
        except Exception:
            f = pygame.font.Font(None, size)
        _FONTS[k] = f
    return f


def _glow(radius, color):
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    steps = 14
    for i in range(steps, 0, -1):
        r = int(radius * i / steps)
        a = int(34 * (1 - i / steps) ** 1.6 + 2)
        pygame.draw.circle(s, (*color, a), (radius, radius), r)
    return s


# ---- 메뉴 아이콘 (직접 그린 벡터 아이콘, 흰색) ----
def _ic(surf, name, r, t=0.0):
    W_ = (255, 255, 255)
    cx, cy, s = r.centerx, r.centery, r.w / 64.0
    P = lambda x, y: (cx + x * s, cy + y * s)
    L = lambda a, b, w=5: pygame.draw.line(surf, W_, P(*a), P(*b), max(2, int(w * s)))
    C = lambda x, y, rr, w=0: pygame.draw.circle(surf, W_, P(x, y), max(1, int(rr * s)), max(0, int(w * s)) if w else 0)
    if name == "online":                       # 지구본
        C(0, 0, 20, 4); pygame.draw.ellipse(surf, W_, pygame.Rect(cx - 9 * s, cy - 20 * s, 18 * s, 40 * s), max(2, int(3 * s))); L((-20, 0), (20, 0), 3)
        pygame.draw.circle(surf, (0, 230, 120), P(14, -14), int(6 * s))
    elif name == "m_random":                   # 주사위
        pygame.draw.rect(surf, W_, pygame.Rect(cx - 19 * s, cy - 19 * s, 38 * s, 38 * s), border_radius=max(2, int(8 * s)))
        for x, y in ((-9, -9), (9, -9), (0, 0), (-9, 9), (9, 9)):
            pygame.draw.circle(surf, (90, 70, 190), P(x, y), max(1, int(4 * s)))
    elif name == "m_knockout":                 # 해골
        C(0, -4, 19); pygame.draw.rect(surf, W_, pygame.Rect(cx - 10 * s, cy + 8 * s, 20 * s, 13 * s), border_radius=max(1, int(3 * s)))
        for x in (-8, 8):
            pygame.draw.circle(surf, (60, 40, 70), P(x, -3), max(1, int(6 * s)))
        for x in (-4, 4):
            pygame.draw.line(surf, (60, 40, 70), P(x, 13), P(x, 21), max(1, int(2.5 * s)))
        pygame.draw.polygon(surf, (60, 40, 70), [P(0, 3), P(-3, 8), P(3, 8)])
    elif name == "m_gemgrab":                  # 보석
        pygame.draw.polygon(surf, W_, [P(-12, -18), P(12, -18), P(22, -5), P(0, 21), P(-22, -5)])
        for a, b in (((-22, -5), (22, -5)), ((-12, -18), (-7, -5)), ((12, -18), (7, -5)), ((-7, -5), (0, 21)), ((7, -5), (0, 21))):
            pygame.draw.line(surf, (150, 80, 220), P(*a), P(*b), max(1, int(2.5 * s)))
    elif name == "m_hotzone":                  # 점령 구역 + 깃발
        pygame.draw.ellipse(surf, W_, pygame.Rect(cx - 22 * s, cy + 5 * s, 44 * s, 17 * s), max(2, int(4 * s)))
        L((-3, 14), (-3, -21), 4); pygame.draw.polygon(surf, W_, [P(-1, -21), P(19, -13), P(-1, -4)])
    elif name == "m_heist":                    # 금고
        pygame.draw.rect(surf, W_, pygame.Rect(cx - 20 * s, cy - 19 * s, 40 * s, 36 * s), border_radius=max(2, int(6 * s)))
        pygame.draw.circle(surf, (190, 60, 70), P(0, -1), max(2, int(10 * s)), max(1, int(3 * s)))
        for k in range(3):
            q = k * 2.094 - 1.57
            pygame.draw.line(surf, (190, 60, 70), P(0, -1), P(math.cos(q) * 13, -1 + math.sin(q) * 13), max(1, int(3 * s)))
        for x in (-13, 13):
            L((x, 16), (x, 21), 6)
    elif name == "m_boss":                     # 뿔 달린 보스
        pygame.draw.polygon(surf, W_, [P(-15, -6), P(-23, -22), P(-6, -14), P(6, -14), P(23, -22), P(15, -6), P(16, 8), P(0, 21), P(-16, 8)])
        for x in (-1, 1):
            pygame.draw.polygon(surf, (150, 30, 50), [P(x * 3, 1), P(x * 12, -5), P(x * 10, 4)])
        for x in (-5, 0, 5):
            pygame.draw.polygon(surf, (150, 30, 50), [P(x - 2.4, 9), P(x + 2.4, 9), P(x, 14)])
    elif name == "m_yujunball":                # 축구공
        C(0, 0, 21)
        for k in range(6):
            q = k * 1.2566 - 1.57
            x, y, rr = (0, 0, 7.5) if k == 5 else (math.cos(q) * 18, math.sin(q) * 18, 6)
            pygame.draw.polygon(surf, (30, 60, 90), [P(x + math.cos(q2) * rr, y + math.sin(q2) * rr) for q2 in [j * 1.2566 - 1.57 for j in range(5)]])
        pygame.draw.circle(surf, W_, P(0, 0), max(2, int(22 * s)), max(1, int(3 * s)))
    elif name in ("m_mirror", "m_mirror3", "m_mirror5"):      # 마주 본 둘
        for x in (-1, 1):
            C(x * 13, -9, 7.5); pygame.draw.polygon(surf, W_, [P(x * 13 - 9, 17), P(x * 13 + 9, 17), P(x * 13 + 6, 1), P(x * 13 - 6, 1)])
        for y in (-18, -8, 2, 12):
            L((0, y), (0, y + 5), 2.5)
    elif name in ("m_default", "m_free"):      # 엇갈린 칼
        return _ic(surf, "swords", r, t)
    elif name == "tower":                      # 탑 + 깃발
        for i, w_ in enumerate((38, 30, 22)):
            pygame.draw.rect(surf, W_, (P(-w_ / 2, 12 - i * 13)[0], P(0, 12 - i * 13)[1], w_ * s, 11 * s), border_radius=max(1, int(3 * s)))
        L((0, -14), (0, -28), 3)
        pygame.draw.polygon(surf, W_, [P(1, -28), P(14, -23), P(1, -18)])
    elif name == "trophy":                     # 트로피
        pygame.draw.polygon(surf, W_, [P(-14, -18), P(14, -18), P(10, 2), P(-10, 2)])
        pygame.draw.arc(surf, W_, pygame.Rect(cx - 22 * s, cy - 16 * s, 14 * s, 14 * s), 1.6, 4.7, max(2, int(4 * s)))
        pygame.draw.arc(surf, W_, pygame.Rect(cx + 8 * s, cy - 16 * s, 14 * s, 14 * s), -1.6, 1.6, max(2, int(4 * s)))
        L((0, 2), (0, 12), 5); pygame.draw.rect(surf, W_, pygame.Rect(cx - 11 * s, cy + 12 * s, 22 * s, 6 * s), border_radius=2)
    elif name == "swords":                     # 엇갈린 칼
        for sg in (-1, 1):
            L((-17 * sg, -17), (13 * sg, 13), 5); L((7 * sg, 17), (17 * sg, 7), 4)
    elif name == "team":                       # 사람 셋
        for x, k in ((-16, 0.8), (16, 0.8), (0, 1.0)):
            C(x, -8 * k, 7 * k); pygame.draw.ellipse(surf, W_, pygame.Rect(cx + (x - 11 * k) * s, cy + 2 * s, 22 * k * s, 16 * k * s))
    elif name == "target":                     # 과녁
        C(0, 0, 20, 4); C(0, 0, 11, 4); C(0, 0, 4)
    elif name == "dumbbell":                   # 덤벨
        L((-14, 0), (14, 0), 5)
        for x in (-18, 18):
            pygame.draw.rect(surf, W_, pygame.Rect(cx + (x - 4) * s, cy - 13 * s, 8 * s, 26 * s), border_radius=3)
    elif name == "three":                      # 삼각 대결
        for a in range(3):
            ang = -1.5708 + a * 2.094
            C(math.cos(ang) * 14, math.sin(ang) * 14, 7)
        pygame.draw.polygon(surf, W_, [P(0, -14), P(12, 7), P(-12, 7)], max(2, int(3 * s)))
    elif name == "sandbag":                    # 샌드백
        L((0, -22), (0, -14), 3); pygame.draw.rect(surf, W_, pygame.Rect(cx - 11 * s, cy - 14 * s, 22 * s, 34 * s), border_radius=int(9 * s))
    elif name == "chart":                      # 막대 그래프
        for i, hh in enumerate((14, 24, 34)):
            pygame.draw.rect(surf, W_, pygame.Rect(cx + (-18 + i * 13) * s, cy + (17 - hh) * s, 9 * s, hh * s), border_radius=2)
    elif name == "pad":                        # 게임패드
        pygame.draw.rect(surf, W_, pygame.Rect(cx - 22 * s, cy - 11 * s, 44 * s, 22 * s), border_radius=int(11 * s))
        bg = (0, 0, 0, 0)
        pygame.draw.line(surf, (40, 40, 60), P(-14, 0), P(-6, 0), max(2, int(3 * s))); pygame.draw.line(surf, (40, 40, 60), P(-10, -4), P(-10, 4), max(2, int(3 * s)))
        pygame.draw.circle(surf, (40, 40, 60), P(9, -2), max(1, int(2.5 * s))); pygame.draw.circle(surf, (40, 40, 60), P(15, 3), max(1, int(2.5 * s)))
    elif name == "gear":                       # 톱니
        for k in range(8):
            a = k * 0.785 + t * 0.6
            L((math.cos(a) * 12, math.sin(a) * 12), (math.cos(a) * 21, math.sin(a) * 21), 6)
        C(0, 0, 14); pygame.draw.circle(surf, (0, 0, 0, 0), P(0, 0), 0)
    elif name == "doc":                        # 문서
        pygame.draw.rect(surf, W_, pygame.Rect(cx - 14 * s, cy - 19 * s, 28 * s, 38 * s), max(2, int(4 * s)), border_radius=4)
        for y in (-8, 0, 8):
            L((-8, y), (8, y), 3)
    elif name == "card":                       # 플레이어 카드
        pygame.draw.rect(surf, W_, pygame.Rect(cx - 20 * s, cy - 14 * s, 40 * s, 28 * s), max(2, int(4 * s)), border_radius=5)
        C(-8, -2, 5); L((3, -4), (13, -4), 3); L((3, 4), (11, 4), 3)
    elif name == "tier":                       # 계단 + 별
        for i in range(3):
            pygame.draw.rect(surf, W_, pygame.Rect(cx + (-20 + i * 14) * s, cy + (6 - i * 9) * s, 13 * s, (14 + i * 9) * s), border_radius=2)
        star = [P(math.cos(-1.5708 + k * 0.6283) * (7 if k % 2 == 0 else 3) + 14, math.sin(-1.5708 + k * 0.6283) * (7 if k % 2 == 0 else 3) - 18) for k in range(10)]
        pygame.draw.polygon(surf, (255, 230, 120), star)
    else:
        return False
    return True


_ORBS = ((0.035, 0.30, 7, (255, 140, 200)), (0.965, 0.22, 9, (130, 200, 255)), (0.06, 0.86, 10, (170, 140, 255)),
         (0.94, 0.80, 6, (255, 196, 130)), (0.72, 0.07, 5, (150, 235, 255)), (0.30, 0.94, 6, (255, 150, 190)))


def _dark(c):
    return tuple(int(x * 0.34) for x in c[:3])


class DynUI:
    def __init__(self, W, H, palette=None):
        self.W, self.H = W, H
        self.t0 = time.time()
        self.state_t0 = time.time()
        self.hov = {}                 # key -> 0..1 (호버)
        self.prs = {}                 # key -> 눌림 애니 시작 시각
        self.toasts = []              # (text, color, t0)
        cols = palette or [(49, 130, 246), (49, 90, 200), (60, 110, 230), (49, 130, 246)]
        self.glows = [(_glow(300, c).convert_alpha(), i) for i, c in enumerate(cols[:3])]
        self.spot = _glow(210, (255, 255, 255)).convert_alpha()
        self.spot.set_alpha(70)
        import random as _r
        rr = _r.Random(7)
        self.parts = []
        self.glows = self.glows[:1]
        for g, _i in self.glows:
            g.set_alpha(110)
        self._dot = {}
        self.first = {}               # key -> 처음 보인 시각 (등장 애니)
        self._tc = {}                 # 텍스트 렌더 캐시
        self._pc = {}                 # 패널 캐시
        self.rip = []                 # 눌림 물결 (x, y, t0, col)
        self.tilt = [0.0, 0.0]
        self.bg_s = G.backdrop(W, H)
        self.stage = None
        self._mouse = (-1, -1)

    # ----- 배경 -----
    def _dotspr(self, r, col):
        k = (int(r), col)
        d = self._dot.get(k)
        if d is None:
            R = int(r) * 3
            d = pygame.Surface((R * 2, R * 2), pygame.SRCALPHA)
            pygame.draw.circle(d, (*col, 40), (R, R), R)
            pygame.draw.circle(d, (*col, 90), (R, R), max(2, R * 2 // 3))
            pygame.draw.circle(d, (255, 255, 255, 200), (R, R), max(1, int(r) // 2 + 1))
            self._dot[k] = d
        return d

    on_bg = None            # 배경을 그릴 때 부르는 함수 (긴 폰의 양옆 채우기)

    def background(self, screen):
        t = time.time() - self.t0
        W, H = self.W, self.H
        screen.blit(self.bg_s, (0, 0))
        if self.on_bg is not None:
            self.on_bg(self)
        for i, (fx, fy, r, col) in enumerate(_ORBS):              # 둥둥 떠다니는 빛 구슬
            d = self._dotspr(r, col)
            x = W * fx + math.sin(t * (0.21 + i * 0.017) + i * 2.1) * 30
            y = H * fy + math.cos(t * (0.33 + i * 0.013) + i) * 22
            screen.blit(d, (x - d.get_width() / 2, y - d.get_height() / 2))
        for i in range(14):                                        # 반짝이는 별
            a = math.sin(t * (1.1 + (i % 5) * 0.23) + i * 1.7)
            if a > 0.2:
                x, y = (i * 0.618 + 0.07) % 1.0 * W, (i * 0.377 + 0.03) % 0.42 * H
                n = int(2 + 5 * a)
                pygame.draw.line(screen, (225, 220, 255), (x - n, y), (x + n, y), 1)
                pygame.draw.line(screen, (225, 220, 255), (x, y - n), (x, y + n), 1)

    def title(self, surf, s, center, size=84, col=(255, 220, 120)):
        """굵은 흰 글씨 + 아래로 두꺼운 그림자(2.5D)가 부드럽게 떠오름."""
        e = ease_out((time.time() - self.state_t0) / 0.35)
        k = ("title", s, int(size * 0.82))
        o = self._tc.get(k)
        if o is None:
            f = font(k[2])
            t, d = f.render(s, True, (255, 255, 255)), f.render(s, True, (44, 66, 150))
            o = pygame.Surface((t.get_width() + 4, t.get_height() + 8), pygame.SRCALPHA)
            for i in range(6, 0, -1):
                o.blit(d, (2, i))
            o.blit(t, (2, 0))
            self._tc[k] = o
        o.set_alpha(int(255 * e))
        surf.blit(o, (center[0] - o.get_width() // 2, center[1] + int((1 - e) * 18)))

    # ----- 화면 전환 -----
    def enter(self):
        self.state_t0 = time.time()

    def stage_begin(self, screen):
        if self.stage is None or self.stage.get_size() != screen.get_size():
            self.stage = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self.stage.fill((0, 0, 0, 0))
        return self.stage

    def stage_end(self, screen):
        e = ease_out((time.time() - self.state_t0) / 0.28)
        self.stage.set_alpha(int(255 * (0.25 + 0.75 * e)))
        screen.blit(self.stage, (0, int((1 - e) * 36)))

    # ----- 입력 상태 -----
    def update_mouse(self):
        try:
            self._mouse = pygame.mouse.get_pos()
        except Exception:
            self._mouse = (-1, -1)

    def press(self, key):
        self.prs[key] = time.time()
        self.rip.append((self._mouse[0], self._mouse[1], time.time()))

    def _h(self, key, rect, enabled=True):
        over = enabled and rect.collidepoint(self._mouse)
        cur = self.hov.get(key, 0.0)
        cur += ((1.0 if over else 0.0) - cur) * 0.28
        self.hov[key] = cur
        return cur

    # ----- 위젯 -----
    def button(self, surf, rect, label, key, col=(52, 70, 150), border=None, enabled=True, size=40, sub=None):
        """2.5D 유리 버튼: 올리면 살짝 떠오르고, 누르면 두께만큼 눌림. (크기를 안 바꿔서 조각을 다시 안 만듦)"""
        rect = pygame.Rect(rect)
        h = self._h(key, rect, enabled)
        now = time.time()
        delay = (abs(hash(key)) % 5) * 0.03
        ap = max(0.0, min(1.0, ease_out((now - self.state_t0 - delay) / 0.30)))
        pt = now - self.prs.get(key, -9)
        dn = math.sin(min(1.0, pt / 0.26) * math.pi) if pt < 0.26 else 0.0
        lip = 5 if rect.h < 56 else 7 if rect.h < 100 else 9
        r = rect.move(0, int((1 - ap) * 26) - int(round(3 * h)))
        base = tuple(col[:3]) if enabled else (44, 48, 66)
        if enabled and sum(base) < 200:
            base = tuple(min(255, int(c * 1.05) + 14) for c in base)
        if h > 0.5 and enabled:
            base = tuple(min(255, c + 16) for c in base)
        r = G.button(surf, r, base, dn, enabled, min(26, r.h // 2), lip, border[:3] if border and enabled and sum(border[:3]) > 560 else None, 232)
        f = font(size)
        tc = (255, 255, 255) if enabled else (140, 144, 170)
        t = self._lab(label, size, tc)
        if t.get_width() > r.w - 24:
            size = max(18, int(size * (r.w - 24) / t.get_width()))
            t = self._lab(label, size, tc)
        sh = self._lab(label, size, _dark(base))
        cy = r.centery - (max(10, size // 3) if sub else 0)
        surf.blit(sh, (r.centerx - t.get_width() // 2, cy - t.get_height() // 2 + 2))
        surf.blit(t, (r.centerx - t.get_width() // 2, cy - t.get_height() // 2))
        if sub:
            st = self._lab(sub, max(16, size // 2 - 2), (214, 224, 250), False)
            if st.get_width() > r.w - 20:
                st = pygame.transform.smoothscale(st, (r.w - 20, int(st.get_height() * (r.w - 20) / st.get_width())))
            surf.blit(st, (r.centerx - st.get_width() // 2, min(r.bottom - st.get_height() - 4, r.centery + size // 2 - 4)))
        return r

    def _lab(self, s, size, col, bold=True):
        k = (s, size, tuple(col), bold)
        t = self._tc.get(k)
        if t is None:
            if len(self._tc) > 400:
                self._tc.clear()
            t = self._tc[k] = font(size, bold).render(s, True, col)
        return t

    def card(self, surf, rect, label, key, accent=(49, 130, 246), sub=None, idx=0, icon=None):
        """둥근 유리 타일: 빛나는 동그라미 아이콘 + 이름 + 설명. 올리면 떠오르고 누르면 눌림."""
        rect = pygame.Rect(rect)
        h = self._h(key, rect)
        now = time.time()
        e = max(0.0, min(1.0, ease_out((now - self.state_t0 - idx * 0.025) / 0.34)))
        if e <= 0.01:
            return rect
        pt = now - self.prs.get(key, -9)
        dn = math.sin(min(1.0, pt / 0.28) * math.pi) if pt < 0.28 else 0.0
        r = rect.move(0, int((1 - e) * 44) - int(round(5 * h)) + int(6 * dn))
        surf.blit(G.slab(r.w, r.h, (38, 36, 100), 150 if h <= 0.5 else 196, 30, 0,
                         glow=(196, 182, 255) if h > 0.5 else None), r.topleft)
        tall = r.h >= 170
        d = max(40, min(96, r.h - 108)) if tall else min(66, r.h - 24)
        bob = int(math.sin((now - self.t0) * 2.0 + idx * 0.8) * (2 + 2 * h))
        cx = r.centerx if tall else r.x + 18 + d // 2
        cy = (r.y + 12 + d // 2 if tall else r.centery) + bob
        o = G.orb(d, accent[:3])
        surf.blit(o, (cx - o.get_width() // 2, cy - o.get_height() // 2))
        box = pygame.Rect(0, 0, int(d * 0.76), int(d * 0.76))
        box.center = (cx, cy)
        if not (icon and _ic(surf, icon, box, now - self.t0)):
            it = self._lab(label[:1], int(d * 0.46), (255, 255, 255))
            surf.blit(it, (cx - it.get_width() // 2, cy - it.get_height() // 2))
        tx = r.x + 14 if tall else r.x + d + 34
        room = r.right - 14 - tx
        t = self._lab(label, 34, (255, 255, 255))
        if t.get_width() > room:
            t = pygame.transform.smoothscale(t, (room, int(t.get_height() * room / t.get_width())))
        ty = r.y + d + 20 if tall else r.centery - t.get_height() // 2 - (15 if sub else 0)
        surf.blit(t, (r.centerx - t.get_width() // 2 if tall else tx, ty))
        if sub:
            st = self._lab(sub, 21, (206, 200, 246), False)
            if st.get_width() > room:
                st = pygame.transform.smoothscale(st, (room, int(st.get_height() * room / st.get_width())))
            surf.blit(st, (r.centerx - st.get_width() // 2 if tall else tx, min(ty + t.get_height() - 4, r.bottom - st.get_height() - 5)))
        return r

    def panel(self, surf, rect, col=(32, 33, 40, 240), border=(32, 33, 40)):
        rect = pygame.Rect(rect)
        c = tuple(col[:3])
        tint = (30, 38, 74) if max(c) - min(c) < 26 else tuple(int(a * 0.55 + b * 0.45) for a, b in zip(c, (30, 38, 74)))      # 무채색 패널은 남색 유리로
        G.panel(surf, rect, tint, 188, 26, 8, sh=rect.w < 1500)

    def text(self, surf, s, pos, size=32, col=(255, 255, 255), center=False, bold=True, shadow=True):
        f = font(size, bold)
        ck = (s, size, tuple(col), bold)
        t = self._tc.get(ck)
        if t is None:
            if len(self._tc) > 400:
                self._tc.clear()
            t = f.render(s, True, col)
            self._tc[ck] = t
        x, y = pos
        if center:
            x -= t.get_width() // 2
        if shadow:
            sk = (s, size, None, bold)
            sh = self._tc.get(sk)
            if sh is None:
                sh = self._tc[sk] = f.render(s, True, (0, 0, 0))
            surf.blit(sh, (x + 2, y + 2))
        surf.blit(t, (x, y))
        return t.get_width()

    def badge(self, surf, center, text, col):
        f = font(26)
        t = f.render(text, True, (255, 255, 255))
        r = pygame.Rect(0, 0, t.get_width() + 28, 40)
        r.center = center
        G.rect(surf, col, r, border_radius=20, lip=3)
        surf.blit(t, (r.x + 14, r.centery - t.get_height() // 2))

    # ----- 토스트 -----
    def toast(self, text, col=(255, 130, 130)):
        self.toasts.append((text, col, time.time()))

    def draw_ripples(self, screen):
        now = time.time()
        self.rip = [r for r in self.rip if now - r[2] < 0.3]
        for x, y, t0 in self.rip:
            step = min(5, int((now - t0) / 0.05))
            k = ("rip", step)
            s = self._dot.get(k)
            if s is None:
                rad = 16 + step * 13
                s = self._dot[k] = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(s, (214, 204, 255, 170 - step * 30), (rad + 4, rad + 4), rad, 3)
            screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))

    toast_y = 0            # 0 이면 화면 맨 아래

    def draw_toasts(self, screen):
        self.draw_ripples(screen)
        now = time.time()
        self.toasts = [x for x in self.toasts if now - x[2] < 3.2]
        for i, (text, col, t0) in enumerate(self.toasts[-3:]):
            a = ease_out((now - t0) / 0.2) * (1 - ease_out((now - t0 - 2.6) / 0.6))
            f = font(30)
            t = f.render(text, True, (255, 255, 255))
            r = pygame.Rect(0, 0, t.get_width() + 56, 58)
            r.center = (self.W // 2, (self.toast_y or self.H - 70) - i * 70 + int((1 - a) * 30))
            s = G.slab(r.w, r.h, tuple(int(c * 0.62) for c in col[:3]), 226, 28, 6)
            s.set_alpha(int(255 * a))
            screen.blit(s, r.topleft)
            s.set_alpha(255)
            t.set_alpha(int(255 * a))
            screen.blit(t, (r.x + 28, r.y + 29 - t.get_height() // 2))
