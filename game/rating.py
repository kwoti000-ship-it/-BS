# -*- coding: utf-8 -*-
"""체스 레이팅 감성의 Elo 레이팅 + 동적 결과 화면."""
import os, json, math, time
import pygame

try:
    import touchui as _tu
    _DIR = _tu.data_dir()
except Exception:
    _DIR = os.path.dirname(os.path.abspath(__file__))
_PATH = os.path.join(_DIR, "rating.json")

START = 1000
TIERS = [  # (이름, 시작 레이팅, 색)
    ("브론즈", 0, (176, 112, 70)),
    ("실버", 900, (190, 196, 210)),
    ("골드", 1100, (255, 205, 80)),
    ("플래티넘", 1300, (90, 220, 210)),
    ("다이아", 1500, (110, 160, 255)),
    ("마스터", 1700, (190, 110, 255)),
    ("그랜드마스터", 1900, (255, 100, 120)),
]


def tier_of(r):
    i = 0
    for k, (n, lo, c) in enumerate(TIERS):
        if r >= lo:
            i = k
    return i


def load():
    try:
        with open(_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        d.setdefault("rating", START)
        d.setdefault("games", 0)
        d.setdefault("w", 0); d.setdefault("l", 0); d.setdefault("d", 0)
        d.setdefault("streak", 0)
        d.setdefault("hist", [START])
        d.setdefault("peak", d["rating"])
        return d
    except Exception:
        return {"rating": START, "games": 0, "w": 0, "l": 0, "d": 0, "streak": 0, "hist": [START], "peak": START}


def save(d):
    try:
        with open(_PATH, "w", encoding="utf-8") as f:
            json.dump(d, f)
    except Exception:
        pass


def my_rating():
    return load()["rating"]


def expected(a, b):
    return 1.0 / (1.0 + 10 ** ((b - a) / 400.0))


def apply(result, opp_rating=None, rated=True):
    """result: 1 승 / 0 패 / 0.5 무. 반환: 결과 화면용 dict."""
    d = load()
    old = d["rating"]
    opp = opp_rating if opp_rating is not None else old
    K = 40 if d["games"] < 10 else 24
    delta = int(round(K * (result - expected(old, opp)))) if rated else 0
    if rated and result == 1 and delta < 1:
        delta = 1
    if rated and result == 0 and delta > -1:
        delta = -1
    new = max(100, old + delta)
    if rated:
        d["rating"] = new
        d["games"] += 1
        if result == 1:
            d["w"] += 1; d["streak"] = d["streak"] + 1 if d["streak"] > 0 else 1
        elif result == 0:
            d["l"] += 1; d["streak"] = d["streak"] - 1 if d["streak"] < 0 else -1
        else:
            d["d"] += 1; d["streak"] = 0
        d["hist"] = (d["hist"] + [new])[-14:]
        d["peak"] = max(d["peak"], new)
        save(d)
    return {"old": old, "new": new if rated else old, "delta": delta, "result": result, "opp": opp, "rated": rated,
            "games": d["games"], "w": d["w"], "l": d["l"], "d": d["d"], "streak": d["streak"], "hist": list(d["hist"]),
            "peak": d["peak"], "provisional": d["games"] <= 10, "t0": time.time()}


# ----------------------------------------------------------------------------
# 그리기
# ----------------------------------------------------------------------------
def _e(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _bk(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


_FC = {}


def _f(size, bold=True):
    k = (size, bold)
    f = _FC.get(k)
    if f is None:
        try:
            f = pygame.font.SysFont("malgungothic", size, bold=bold)
        except Exception:
            f = pygame.font.Font(None, size)
        _FC[k] = f
    return f


def _txt(s, text, size, col, pos, center=True, bold=True, alpha=255, shadow=True):
    f = _f(size, bold)
    t = f.render(text, True, col)
    x, y = pos
    if center:
        x -= t.get_width() // 2
    if shadow:
        sh = f.render(text, True, (0, 0, 0))
        sh.set_alpha(int(alpha * 0.7))
        s.blit(sh, (x + 3, y + 4))
    if alpha < 255:
        t.set_alpha(int(alpha))
    s.blit(t, (x, y))
    return t.get_width()


_conf = []


def _confetti(W, H, win):
    import random
    rr = random.Random(int(time.time() * 10))
    cols = [(255, 215, 90), (255, 120, 150), (110, 200, 255), (140, 255, 170), (200, 140, 255)]
    for _ in range(90):
        _conf.append([rr.uniform(0, W), rr.uniform(-H * 0.4, -20), rr.uniform(-60, 60), rr.uniform(160, 420),
                      rr.uniform(8, 16), rr.choice(cols), rr.uniform(0, 6.28), rr.uniform(-6, 6)])


def draw_result(screen, res, bg=None):
    """결과 화면 한 프레임. 반환: 애니메이션 진행 시간(초)."""
    W, H = screen.get_size()
    t = time.time() - res["t0"]
    if bg is not None:
        screen.blit(bg, (0, 0))
    ov = pygame.Surface((W, H), pygame.SRCALPHA)
    ov.fill((6, 8, 20, int(225 * _e(t / 0.5))))
    screen.blit(ov, (0, 0))
    win = res["result"] == 1
    lose = res["result"] == 0
    main_col = (120, 235, 140) if win else ((255, 105, 105) if lose else (230, 230, 150))
    head = "승리" if win else ("패배" if lose else "무승부")
    if res.get("started_conf") is None:
        res["started_conf"] = True
        if win:
            _confetti(W, H, True)

    cx = W // 2
    # 상단 배너 (튕기며 등장)
    bs = _bk(t / 0.55)
    bw, bh = int(760 * bs), int(150 * bs)
    if bw > 20:
        r = pygame.Rect(0, 0, bw, bh)
        r.center = (cx, 150)
        s = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (*[int(c * 0.28) for c in main_col], 235), s.get_rect(), border_radius=40)
        pygame.draw.rect(s, (*main_col, 255), s.get_rect(), 5, border_radius=40)
        screen.blit(s, r)
        _txt(screen, head, int(100 * min(1, bs)), main_col, (cx, 150 - int(72 * min(1, bs))))
    if not res["rated"]:
        _txt(screen, "연습전 · 레이팅 미반영", 30, (180, 190, 220), (cx, 245), alpha=255 * _e((t - 0.4) / 0.4))

    # 레이팅 숫자 카운트 업/다운
    k = _e((t - 0.7) / 1.7)
    cur = res["old"] + (res["new"] - res["old"]) * k
    ti = tier_of(cur)
    tn, tlo, tcol = TIERS[ti]
    a_num = _e((t - 0.5) / 0.3)
    panel = pygame.Rect(0, 0, 900, 560)
    panel.center = (cx, 640)
    py = int((1 - _e((t - 0.35) / 0.5)) * 80)
    s = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(s, (18, 22, 48, 235), s.get_rect(), border_radius=36)
    pygame.draw.rect(s, (90, 110, 190, 255), s.get_rect(), 3, border_radius=36)
    s.set_alpha(int(255 * _e((t - 0.35) / 0.4)))
    screen.blit(s, panel.move(0, py))
    oy = panel.y + py
    if t > 0.5:
        _txt(screen, "레이팅", 30, (170, 185, 230), (cx, oy + 22), bold=False, alpha=255 * a_num)
        shown = int(round(cur))
        wob = 1.0 + (0.06 * math.sin((t - 0.7) * 30) * (1 - k) if k < 1 else 0)
        _txt(screen, str(shown), int(130 * wob), tcol, (cx, oy + 56), alpha=255 * a_num)
        # 증감 칩 (카운트 끝날 즈음 팝)
        dk = _bk((t - 1.9) / 0.45)
        if dk > 0 and res["rated"]:
            d = res["delta"]
            txt = ("+%d" % d) if d > 0 else (("%d" % d) if d < 0 else "±0")
            c = (110, 235, 140) if d > 0 else ((255, 110, 110) if d < 0 else (220, 220, 150))
            cw = int(190 * min(1.1, dk))
            rr = pygame.Rect(0, 0, cw, int(64 * min(1.1, dk)))
            rr.center = (cx + 270, oy + 130)
            pygame.draw.rect(screen, tuple(int(v * 0.25) for v in c), rr, border_radius=30)
            pygame.draw.rect(screen, c, rr, 4, border_radius=30)
            if dk > 0.6:
                _txt(screen, txt, 44, c, (rr.centerx, rr.centery - 26))
        # 티어 + 진행바
        nxt = TIERS[ti + 1] if ti + 1 < len(TIERS) else None
        label = tn + (" (배치)" if res["provisional"] and res["rated"] else "")
        _txt(screen, label, 44, tcol, (cx, oy + 212))
        bx, by, bw2, bh2 = cx - 340, oy + 286, 680, 26
        pygame.draw.rect(screen, (40, 46, 84), (bx, by, bw2, bh2), border_radius=13)
        if nxt:
            frac = (cur - tlo) / max(1, nxt[1] - tlo)
        else:
            frac = 1.0
        frac = max(0.0, min(1.0, frac))
        fw = max(8, int(bw2 * frac))
        pygame.draw.rect(screen, tcol, (bx, by, fw, bh2), border_radius=13)
        shine = 0.5 + 0.5 * math.sin(time.time() * 3)
        pygame.draw.rect(screen, tuple(min(255, int(v + 50 * shine)) for v in tcol), (bx, by, fw, bh2 // 2), border_radius=13)
        pygame.draw.rect(screen, (140, 155, 220), (bx, by, bw2, bh2), 2, border_radius=13)
        if nxt:
            _txt(screen, "%s까지 %d" % (nxt[0], max(0, nxt[1] - int(round(cur)))), 26, (175, 190, 235), (cx, by + 34), bold=False)
        else:
            _txt(screen, "최고 티어!", 26, (255, 215, 120), (cx, by + 34), bold=False)
        # 승급/강등 알림
        old_t, new_t = tier_of(res["old"]), tier_of(res["new"])
        if res["rated"] and old_t != new_t and k >= 1:
            up = new_t > old_t
            pk = _bk((t - 2.4) / 0.5)
            _txt(screen, ("승급! " if up else "강등 ") + TIERS[new_t][0], int(52 * min(1.1, pk)),
                 (255, 225, 110) if up else (255, 140, 120), (cx, oy + 168 - int(20 * math.sin(time.time() * 4))), alpha=255 * min(1, pk))
        # 미니 그래프 (선이 왼쪽에서 오른쪽으로 그려짐)
        gx, gy, gw, gh = panel.x + 60, oy + 380, 780, 110
        h = res["hist"][-12:]
        if len(h) >= 2:
            lo, hi = min(h) - 10, max(h) + 10
            pts = [(gx + gw * i / (len(h) - 1), gy + gh - gh * (v - lo) / max(1, hi - lo)) for i, v in enumerate(h)]
            prog = _e((t - 1.0) / 1.4) * (len(pts) - 1)
            n = int(prog)
            draw_pts = pts[:n + 1]
            if n < len(pts) - 1:
                fr = prog - n
                a, b = pts[n], pts[n + 1]
                draw_pts = draw_pts + [(a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr)]
            pygame.draw.line(screen, (60, 70, 120), (gx, gy + gh), (gx + gw, gy + gh), 2)
            if len(draw_pts) >= 2:
                pygame.draw.lines(screen, main_col, False, draw_pts, 5)
            for p in draw_pts:
                pygame.draw.circle(screen, (255, 255, 255), (int(p[0]), int(p[1])), 6)
                pygame.draw.circle(screen, main_col, (int(p[0]), int(p[1])), 4)
        # 전적 / 연승
        sk = res["streak"]
        stt = ("%d연승" % sk) if sk >= 2 else (("%d연패" % -sk) if sk <= -2 else "")
        line = "%d전  %d승 %d패 %d무   최고 %d" % (res["games"], res["w"], res["l"], res["d"], res["peak"])
        _txt(screen, line, 28, (190, 200, 235), (cx, oy + 500), bold=False, alpha=255 * _e((t - 1.6) / 0.4))
        if stt:
            fl = 0.5 + 0.5 * math.sin(time.time() * 6)
            _txt(screen, stt, 40, (255, int(150 + 80 * fl), 80) if sk > 0 else (150, 170, 255), (cx + 330, oy + 20), alpha=255 * _e((t - 1.8) / 0.4))
    # 색종이
    if _conf:
        dt = 1 / 60.0
        for c in _conf:
            c[0] += c[2] * dt; c[1] += c[3] * dt; c[6] += c[7] * dt
            c[2] *= 0.995
        _conf[:] = [c for c in _conf if c[1] < H + 30]
        for c in _conf:
            w = max(2, int(abs(math.cos(c[6])) * c[4]))
            pygame.draw.rect(screen, c[5], (int(c[0]), int(c[1]), w, int(c[4] * 0.7)))
    return t


def show_blocking(screen, res, secs=7.0):
    """오프라인 용: 결과 화면을 secs 초(또는 클릭/키) 동안 보여준다."""
    bg = screen.copy()
    clk = pygame.time.Clock()
    res["t0"] = time.time()
    _conf.clear()
    while time.time() - res["t0"] < secs:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return
            if (ev.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN, pygame.FINGERDOWN)) and time.time() - res["t0"] > 1.2:
                return
        draw_result(screen, res, bg)
        _txt(screen, "아무 곳이나 눌러서 계속", 28, (150, 165, 210), (screen.get_width() // 2, screen.get_height() - 60), bold=False)
        pygame.display.flip()
        clk.tick(60)
