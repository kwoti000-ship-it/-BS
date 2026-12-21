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
        cols = palette or [(70, 110, 255), (160, 80, 255), (40, 200, 190), (255, 110, 150)]
        self.glows = [(_glow(380, c), i) for i, c in enumerate(cols)]
        bg = pygame.Surface((W, H))
        for y in range(H):
            k = y / H
            pygame.draw.line(bg, (int(10 + 14 * k), int(13 + 12 * k), int(30 + 22 * k)), (0, y), (W, y))
        self.bg_s = bg
        self.stage = None
        self._mouse = (-1, -1)

    # ----- 배경 -----
    def background(self, screen):
        t = time.time() - self.t0
        screen.blit(self.bg_s, (0, 0))
        for g, i in self.glows:
            x = self.W * (0.5 + 0.42 * math.sin(t * (0.13 + 0.05 * i) + i * 1.9))
            y = self.H * (0.5 + 0.38 * math.cos(t * (0.11 + 0.04 * i) + i * 2.7))
            screen.blit(g, (x - g.get_width() / 2, y - g.get_height() / 2))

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
        pt = time.time() - self.prs.get(key, -9)
        pulse = 0.0
        if pt < 0.28:
            pulse = math.sin(pt / 0.28 * math.pi) * 0.06
        grow = int(rect.w * (0.035 * h - pulse) / 2), int(rect.h * (0.07 * h - pulse) / 2)
        r = rect.inflate(grow[0] * 2, grow[1] * 2)
        base = col if enabled else (44, 46, 62)
        lit = tuple(min(255, int(c + 40 * h)) for c in base)
        bd = border or tuple(min(255, c + 90) for c in base)
        if not enabled:
            bd = (70, 74, 100)
        sh = pygame.Rect(r.x + 4, r.y + 8, r.w, r.h)
        pygame.draw.rect(surf, (0, 0, 0, 90), sh, border_radius=22)
        pygame.draw.rect(surf, lit, r, border_radius=22)
        top = pygame.Rect(r.x + 3, r.y + 3, r.w - 6, r.h // 2)
        pygame.draw.rect(surf, tuple(min(255, c + 18) for c in lit), top, border_top_left_radius=19, border_top_right_radius=19)
        pygame.draw.rect(surf, bd, r, 3, border_radius=22)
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

    def panel(self, surf, rect, col=(24, 30, 62, 215), border=(110, 130, 210)):
        rect = pygame.Rect(rect)
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(s, col, s.get_rect(), border_radius=22)
        pygame.draw.rect(s, (*border, 255), s.get_rect(), 2, border_radius=22)
        surf.blit(s, rect.topleft)

    def text(self, surf, s, pos, size=32, col=(255, 255, 255), center=False, bold=True, shadow=True):
        f = font(size, bold)
        t = f.render(s, True, col)
        x, y = pos
        if center:
            x -= t.get_width() // 2
        if shadow:
            sh = f.render(s, True, (0, 0, 0))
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

    def draw_toasts(self, screen):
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
