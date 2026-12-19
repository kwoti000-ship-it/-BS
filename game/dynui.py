# -*- coding: utf-8 -*-
"""동적 GUI 도우미: 움직이는 배경, 눌림/호버 애니메이션 버튼, 카드, 화면 전환(슬라이드+페이드), 토스트."""
import math
import time
import pygame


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
        bg = pygame.Surface((W, H))
        for y in range(H):
            k = y / H
            pygame.draw.line(bg, (int(23 + 4 * k), int(23 + 4 * k), int(28 + 6 * k)), (0, y), (W, y))
        self.bg_s = bg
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

    def background(self, screen):
        t = time.time() - self.t0
        screen.blit(self.bg_s, (0, 0))
        for g, i in self.glows:
            x = self.W * (0.5 + 0.42 * math.sin(t * (0.13 + 0.05 * i) + i * 1.9))
            y = self.H * (0.5 + 0.38 * math.cos(t * (0.11 + 0.04 * i) + i * 2.7))
            screen.blit(g, (x - g.get_width() / 2, y - g.get_height() / 2))
        # 떠다니는 빛 입자 (깊이별 속도 차이 = 패럴랙스)
        mx, my = self._mouse
        px = (mx / max(1, self.W) - 0.5) if mx >= 0 else 0.0
        py = (my / max(1, self.H) - 0.5) if my >= 0 else 0.0
        self.tilt[0] += (px - self.tilt[0]) * 0.06
        self.tilt[1] += (py - self.tilt[1]) * 0.06
        for p in self.parts:
            d = p[3]
            x = ((p[0] + t * p[2] * 0.35) % 1.0) * self.W - self.tilt[0] * d * 26
            y = ((p[1] - t * p[2]) % 1.0) * self.H - self.tilt[1] * d * 26
            tw = 0.55 + 0.45 * math.sin(t * 1.7 + p[4])
            spr = self._dotspr(d, p[5])
            spr.set_alpha(int(255 * tw))
            screen.blit(spr, (x - spr.get_width() / 2, y - spr.get_height() / 2))
        # 마우스(손가락) 따라다니는 스포트라이트
        if False:
            screen.blit(self.spot, (mx - self.spot.get_width() / 2, my - self.spot.get_height() / 2))

    def title(self, surf, s, center, size=84, col=(255, 220, 120)):
        """토스 스타일: 굵은 흰 글씨가 부드럽게 떠오름."""
        e = ease_out((time.time() - self.state_t0) / 0.35)
        f = font(int(size * 0.82))
        t = f.render(s, True, (255, 255, 255))
        t.set_alpha(int(255 * e))
        surf.blit(t, (center[0] - t.get_width() // 2, center[1] + int((1 - e) * 18)))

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
        rect = pygame.Rect(rect)
        h = self._h(key, rect, enabled)
        now = time.time()
        f0 = self.first.setdefault(key, now + 0.0)
        # 등장: 키 해시로 시차를 둬서 차례차례 튀어나옴
        delay = (abs(hash(key)) % 5) * 0.05
        ap = ease_back((now - self.state_t0 - delay) / 0.42)
        ap = max(0.0, min(1.12, ap))
        if self.state_t0 > f0:
            self.first[key] = f0 = self.state_t0
        rect = rect.copy()
        rect.y += int((1 - min(1.0, ap)) * 30)
        pt = time.time() - self.prs.get(key, -9)
        pulse = 0.0
        if pt < 0.28:
            pulse = math.sin(pt / 0.28 * math.pi) * 0.07
        grow = int(rect.w * (0.02 * h - pulse) / 2), int(rect.h * (0.04 * h - pulse) / 2)
        r = rect.inflate(grow[0] * 2, grow[1] * 2)
        if ap < 1.0:
            r = r.inflate(int(-r.w * 0.18 * (1 - ap)), int(-r.h * 0.18 * (1 - ap)))
        base = col if enabled else (44, 46, 56)
        if enabled and sum(base) < 200:
            base = tuple(min(255, c + 30) for c in base)
        lit = tuple(min(255, int(c + 40 * h)) for c in base)
        bd = border or tuple(min(255, c + 90) for c in base)
        if not enabled:
            bd = (70, 74, 100)
        _rad = min(28, r.h // 2)
        pygame.draw.rect(surf, lit, r, border_radius=_rad)
        if False:       # 지나가는 빛줄기
            sp = ((now * 0.45 + (abs(hash(key)) % 9) * 0.37) % 2.4) - 0.7
            if -0.2 < sp < 1.2 or h > 0.05:
                sx = r.x + int((sp if h < 0.05 else (now * 1.6) % 1.4 - 0.2) * r.w)
                sh_w = max(10, r.w // 9)
                ks = (sh_w, r.h)
                spr = self._pc.get(ks)
                if spr is None:
                    spr = pygame.Surface((sh_w, r.h - 14), pygame.SRCALPHA)
                    for k in range(sh_w):
                        pygame.draw.line(spr, (255, 255, 255, int(46 * math.sin(k / sh_w * math.pi))), (k, 0), (k, r.h - 15))
                    self._pc[ks] = spr
                old = surf.get_clip()
                surf.set_clip(pygame.Rect(r.x + 10, r.y, r.w - 20, r.h).clip(old))
                surf.blit(spr, (sx, r.y + 7))
                surf.set_clip(old)
        f = font(size)
        t = f.render(label, True, (255, 255, 255) if enabled else (140, 144, 170))
        if t.get_width() > r.w - 24:
            f = font(max(18, int(size * (r.w - 24) / t.get_width())))
            t = f.render(label, True, (255, 255, 255) if enabled else (140, 144, 170))
        cy = r.centery - (10 if sub else 0)
        surf.blit(t, (r.centerx - t.get_width() // 2, cy - t.get_height() // 2))
        if sub:
            sf = font(max(16, size // 2 - 2), False)
            st = sf.render(sub, True, (205, 215, 245))
            surf.blit(st, (r.centerx - st.get_width() // 2, r.centery + size // 2 - 2))
        return r

    def card(self, surf, rect, label, key, accent=(49, 130, 246), sub=None, idx=0):
        """토스 스타일 카드: 아이콘 칩 + 큰 제목 + 회색 설명, 스프링 눌림, 차례로 떠오르는 등장."""
        rect = pygame.Rect(rect)
        h = self._h(key, rect)
        now = time.time()
        e = ease_back((now - self.state_t0 - idx * 0.035) / 0.45)
        e = max(0.0, min(1.1, e))
        pt = now - self.prs.get(key, -9)
        sq = 0.0
        if pt < 0.35:
            sq = math.sin(min(1.0, pt / 0.35) * math.pi) * 0.06 * (1 - pt / 0.35)
        sc = (0.86 + 0.14 * min(1.0, e)) * (1 + 0.025 * h - sq)
        r = rect.inflate(int(rect.w * (sc - 1)), int(rect.h * (sc - 1)))
        r.y += int((1 - min(1.0, e)) * 40) - int(4 * h)
        if e <= 0.01:
            return r
        sh = pygame.Surface((r.w + 24, r.h + 24), pygame.SRCALPHA)
        pygame.draw.rect(sh, (0, 0, 0, int(60 + 50 * h)), sh.get_rect().inflate(-10, -6).move(0, 8), border_radius=30)
        surf.blit(sh, (r.x - 12, r.y - 8))
        bg = (int(38 + 12 * h), int(40 + 12 * h), int(49 + 14 * h))
        pygame.draw.rect(surf, bg, r, border_radius=26)
        isz = min(64, r.h - 40)
        ic = pygame.Rect(r.x + 22, r.y + 22, isz, isz)
        pygame.draw.rect(surf, accent, ic, border_radius=18)
        f_i = font(int(isz * 0.5))
        it = f_i.render(label[:1], True, (255, 255, 255))
        surf.blit(it, (ic.centerx - it.get_width() // 2, ic.centery - it.get_height() // 2))
        f = font(38)
        t = f.render(label, True, (255, 255, 255))
        if t.get_width() > r.w - 44:
            t = pygame.transform.smoothscale(t, (r.w - 44, int(t.get_height() * (r.w - 44) / t.get_width())))
        surf.blit(t, (r.x + 22, ic.bottom + 12))
        if sub:
            sf = font(24, False)
            st = sf.render(sub, True, (139, 149, 161))
            if st.get_width() > r.w - 44:
                st = pygame.transform.smoothscale(st, (r.w - 44, int(st.get_height() * (r.w - 44) / st.get_width())))
            surf.blit(st, (r.x + 22, ic.bottom + 12 + t.get_height() + 2))
        return r

    def panel(self, surf, rect, col=(32, 33, 40, 240), border=(32, 33, 40)):
        rect = pygame.Rect(rect)
        k = (rect.size, tuple(col), tuple(border))
        s = self._pc.get(k)
        if s is None:
            if len(self._pc) > 24:
                self._pc.clear()
            s = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(s, (32, 33, 40, 240), s.get_rect(), border_radius=28)
            self._pc[k] = s
        surf.blit(s, rect.topleft)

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
        pygame.draw.rect(surf, col, r, border_radius=20)
        surf.blit(t, (r.x + 14, r.centery - t.get_height() // 2))

    # ----- 토스트 -----
    def toast(self, text, col=(255, 130, 130)):
        self.toasts.append((text, col, time.time()))

    def draw_ripples(self, screen):
        now = time.time()
        self.rip = [r for r in self.rip if now - r[2] < 0.55]
        for x, y, t0 in self.rip:
            k = (now - t0) / 0.55
            rad = int(20 + 150 * ease_out(k))
            s = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 255, int(150 * (1 - k))), (rad + 4, rad + 4), rad, 4)
            screen.blit(s, (x - rad - 4, y - rad - 4))

    def draw_toasts(self, screen):
        self.draw_ripples(screen)
        now = time.time()
        self.toasts = [x for x in self.toasts if now - x[2] < 3.2]
        for i, (text, col, t0) in enumerate(self.toasts[-3:]):
            a = ease_out((now - t0) / 0.2) * (1 - ease_out((now - t0 - 2.6) / 0.6))
            f = font(30)
            t = f.render(text, True, (255, 255, 255))
            r = pygame.Rect(0, 0, t.get_width() + 56, 58)
            r.center = (self.W // 2, self.H - 70 - i * 70 + int((1 - a) * 30))
            s = pygame.Surface(r.size, pygame.SRCALPHA)
            pygame.draw.rect(s, (*col, int(220 * a)), s.get_rect(), border_radius=29)
            t.set_alpha(int(255 * a))
            s.blit(t, (28, 29 - t.get_height() // 2))
            screen.blit(s, r.topleft)
