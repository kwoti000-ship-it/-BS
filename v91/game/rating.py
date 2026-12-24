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
TIERS = [  # (이름, 시작 레이팅, 색) — 12단계, 위로 갈수록 간격·장식·격이 확 달라진다
    ("브론즈", 0, (176, 112, 70)),
    ("실버", 700, (196, 202, 218)),
    ("골드", 900, (255, 200, 60)),
    ("플래티넘", 1100, (70, 220, 200)),
    ("다이아", 1350, (90, 170, 255)),
    ("마스터", 1650, (200, 90, 255)),
    ("그랜드마스터", 2000, (255, 70, 100)),
    ("챌린저", 2400, (255, 140, 40)),
    ("레전드", 2900, (255, 85, 190)),
    ("신화", 3500, (120, 255, 230)),
    ("초월", 4300, (240, 220, 255)),
    ("유준스타", 5300, (255, 230, 110)),
]
_ROMAN = {1: "I", 2: "II", 3: "III"}


def tier_of(r):
    i = 0
    for k, (n, lo, c) in enumerate(TIERS):
        if r >= lo:
            i = k
    return i


def tier_hi(ti):
    return TIERS[ti + 1][1] if ti + 1 < len(TIERS) else None


def div_of(r):
    """(티어 인덱스, 디비전 1~3 (1이 가장 높음) 또는 None, 디비전 하한, 디비전 상한 또는 None)"""
    ti = tier_of(r)
    lo = TIERS[ti][1]
    hi = tier_hi(ti)
    if hi is None:
        return ti, None, lo, None
    w = (hi - lo) / 3.0
    k = min(2, int((r - lo) / w))          # 0,1,2 (낮음→높음)
    return ti, 3 - k, int(round(lo + k * w)), int(round(lo + (k + 1) * w))


def tier_label(r):
    ti, dv, _lo, _hi = div_of(r)
    return TIERS[ti][0] + ("" if dv is None else " " + _ROMAN[dv])


def next_label(r):
    """다음 디비전/티어 이름과 그 시작 점수 (최고 티어면 None)"""
    ti, dv, lo, hi = div_of(r)
    if hi is None:
        return None
    if dv == 1:
        nt = TIERS[ti + 1]
        return nt[0] + ("" if ti + 1 >= len(TIERS) - 1 else " III"), hi
    return TIERS[ti][0] + " " + _ROMAN[dv - 1], hi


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
        d.setdefault("log", [])
        d.setdefault("best_streak", max(0, d["streak"]))
        _np = 23 + len(TIERS)
        d["pins"] = [x for x in d.get("pins", []) if isinstance(x, int) and 0 <= x < _np]
        if isinstance(d.get("slots"), list):
            d["slots"] = [x if (isinstance(x, int) and (x == -1 or 0 <= x < _np)) else i for i, x in enumerate(d["slots"])]   # -1 = 현재 티어 핀 (예전엔 None 으로 지워져 슬롯이 통째로 기본값으로 돌아갔음)
        d["best_ti"] = min(int(d.get("best_ti", 0)), len(TIERS) - 1)
        if not d.get("pid"):
            import random as _r
            d["pid"] = "%04X" % _r.randrange(65536)
        return d
    except Exception:
        import random as _r
        return {"rating": START, "games": 0, "w": 0, "l": 0, "d": 0, "streak": 0, "hist": [START], "peak": START,
                "log": [], "best_streak": 0, "pid": "%04X" % _r.randrange(65536)}


def reset():
    """게임의 모든 저장 데이터 삭제: 티어·전적·핀·리더보드(경기 기록)·픽 설정 (되돌릴 수 없음)"""
    import random as _r
    for fn in ("rating.json", "pick_prefs.json", "game_stats.db", "game_stats.db-wal", "game_stats.db-shm"):
        try:
            os.remove(os.path.join(_DIR, fn))
        except Exception:
            pass
    try:
        open(os.path.join(_DIR, "reset.flag"), "w").close()      # 다음 실행 때 기본 기록을 다시 깔지 않게
    except Exception:
        pass
    try:
        import sys as _s
        for _m in list(_s.modules.values()):
            if hasattr(_m, "_ensure_schema") and hasattr(_m, "STATS_DB_PATH"):
                try:
                    if os.path.exists(_m.STATS_DB_PATH):
                        os.remove(_m.STATS_DB_PATH)
                except Exception:
                    pass
                _m._ensure_schema()
                for _c in ("_DR_PERF_CACHE", "_DR_CTR_CACHE"):
                    if isinstance(getattr(_m, _c, None), dict):
                        getattr(_m, _c).clear()
    except Exception:
        pass
    nd = {"rating": START, "games": 0, "w": 0, "l": 0, "d": 0, "streak": 0, "hist": [START], "peak": START,
          "log": [], "best_streak": 0, "pid": "%04X" % _r.randrange(65536), "pins": [], "best_ti": 0}
    save(nd)
    return nd


def save(d):
    try:
        _tmp = _PATH + ".tmp"
        with open(_tmp, "w", encoding="utf-8") as f:           # 쓰다 꺼져도 기존 파일이 안 깨지게 임시 파일 → 교체
            json.dump(d, f)
            f.flush()
            try:
                os.fsync(f.fileno())
            except Exception:
                pass
        os.replace(_tmp, _PATH)
    except Exception:
        try:
            with open(_PATH, "w", encoding="utf-8") as f:
                json.dump(d, f)
        except Exception:
            pass


PIN_EXTRA = list(range(7, 23))      # 랜덤으로 얻는 핀 id (티어 핀 제외)


def owned_pins():
    d = load()
    return list(d.get("pins", [])), tier_of(d["rating"])


TIER_SLOT = -1          # 슬롯 값 -1 = "현재 티어 핀"


def pin_slots():
    d = load()
    sl = d.get("slots")
    if not isinstance(sl, list) or len(sl) != 7:
        sl = [0, 1, 2, 3, 4, 5, 6]
    have = set(range(7)) | set(d.get("pins", []))
    cur = 23 + tier_of(d["rating"])
    out = []
    for i, v in enumerate(sl):
        if not isinstance(v, int):
            v = i
        if v == TIER_SLOT or v >= 23:
            out.append(cur)
        elif v in have:
            out.append(v)
        else:
            out.append(0)
    return out, sl


def set_slot(idx, val):
    d = load()
    sl = d.get("slots")
    if not isinstance(sl, list) or len(sl) != 7:
        sl = [0, 1, 2, 3, 4, 5, 6]
    sl[idx] = val
    d["slots"] = sl
    save(d)


def pin_slot_screen(screen):
    """핀 슬롯 지정: 위 7칸 슬롯을 누르고 아래 가진 핀을 누르면 들어간다."""
    import netplay as _np
    W, H = screen.get_size()
    sel = 0
    clk = pygame.time.Clock()
    bg = screen.copy()
    while True:
        cur_ti = tier_of(load()["rating"])
        ex, _ = owned_pins()
        owned = list(range(7)) + sorted(p for p in ex if 7 <= p < 23) + [TIER_SLOT]
        _, raw = pin_slots()
        shown, _r2 = pin_slots()
        sz, gap = 130, 18
        sx0 = W // 2 - (7 * sz + 6 * gap) // 2
        slot_r = [pygame.Rect(sx0 + i * (sz + gap), 170, sz, sz) for i in range(7)]
        cols = 10
        gs, gg = 112, 14
        gx0 = W // 2 - (cols * gs + (cols - 1) * gg) // 2
        grid = [(pid, pygame.Rect(gx0 + (n % cols) * (gs + gg), 420 + (n // cols) * (gs + gg), gs, gs)) for n, pid in enumerate(owned)]
        done = pygame.Rect(W // 2 - 150, H - 110, 300, 76)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                return
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if done.collidepoint(ev.pos):
                    return
                for i, rc in enumerate(slot_r):
                    if rc.collidepoint(ev.pos):
                        sel = i
                for pid, rc in grid:
                    if rc.collidepoint(ev.pos):
                        set_slot(sel, pid)
                        sel = (sel + 1) % 7
        t = time.time()
        screen.blit(bg, (0, 0))
        ov = pygame.Surface((W, H), pygame.SRCALPHA); ov.fill((6, 8, 22, 235)); screen.blit(ov, (0, 0))
        _txt(screen, "핀 슬롯", 64, (255, 226, 130), (W // 2, 50))
        _txt(screen, "슬롯을 고르고 아래 핀을 누르세요 · 티어 핀은 현재 티어만", 26, (180, 190, 225), (W // 2, 126), bold=False)
        for i, rc in enumerate(slot_r):
            on = i == sel
            pygame.draw.rect(screen, (30, 38, 84), rc, border_radius=26)
            pygame.draw.rect(screen, (255, 220, 120) if on else (120, 140, 200), rc, 5 if on else 3, border_radius=26)
            _np.draw_pin_icon(screen, shown[i], rc.centerx, rc.centery, 96, t=t)
            _txt(screen, str(i + 1), 22, (200, 210, 240), (rc.x + 18, rc.y + 6), shadow=False)
        _txt(screen, "가진 핀 %d개" % len(owned), 28, (200, 210, 240), (W // 2, 372))
        for pid, rc in grid:
            used = pid in raw or (pid == TIER_SLOT and any(v == TIER_SLOT or v >= 23 for v in raw))
            pygame.draw.rect(screen, (22, 28, 64), rc, border_radius=20)
            pygame.draw.rect(screen, (110, 230, 160) if used else (80, 95, 150), rc, 3, border_radius=20)
            _np.draw_pin_icon(screen, 23 + cur_ti if pid == TIER_SLOT else pid, rc.centerx, rc.centery - 6, 76, t=t)
            nm = "현재 티어" if pid == TIER_SLOT else _np.PINS[pid]
            _txt(screen, nm, 17, (200, 210, 240), (rc.centerx, rc.bottom - 24), bold=False, shadow=False)
        pygame.draw.rect(screen, (60, 140, 170), done, border_radius=24)
        pygame.draw.rect(screen, (170, 225, 245), done, 3, border_radius=24)
        _txt(screen, "완료", 38, (255, 255, 255), (done.centerx, done.y + 14), shadow=False)
        pygame.display.flip()
        clk.tick(60)


def award_pin(d):
    have = set(d.get("pins", []))
    left = [i for i in PIN_EXTRA if i not in have]
    if not left:
        return None
    import random as _r
    p = _r.choice(left)
    d["pins"] = sorted(have | {p})
    return p


def my_rating():
    return load()["rating"]


def expected(a, b):
    return 1.0 / (1.0 + 10 ** ((b - a) / 400.0))


def begin_match(opp=None):
    """판 시작 때 호출. 앱을 강제로 꺼서 도망가면 다음 실행 때 패배로 처리된다."""
    d = load()
    d["pending"] = {"opp": opp if opp is not None else d["rating"], "t": time.time()}
    save(d)


def settle_pending():
    """이전에 비정상 종료된 판이 있으면 패배(이탈)로 반영. 반영했으면 결과 dict, 아니면 None."""
    d = load()
    p = d.get("pending")
    if not p:
        return None
    return apply(0.0, p.get("opp"), True, reason="이전 경기 도중 종료", penalty=4)


def clear_pending():
    d = load()
    if d.pop("pending", None) is not None:
        save(d)


def apply(result, opp_rating=None, rated=True, reason=None, penalty=0, mode="온라인"):
    """result: 1 승 / 0 패 / 0.5 무. 반환: 결과 화면용 dict."""
    d = load()
    old = d["rating"]
    opp = opp_rating if opp_rating is not None else old
    if d["games"] < 10:
        K = 40                                       # 배치 판
    elif old >= 1900:
        K = 20
    elif old >= 1100:
        K = 24
    else:
        K = 28
    base = K * (result - expected(old, opp))
    bonus = 0
    if result == 1 and d["streak"] >= 2:
        bonus = min(6, d["streak"] - 1)              # 3연승부터 +2 .. 최대 +6
    if result == 0 and old < 1100 and d["games"] >= 10:
        base *= 0.75                                 # 낮은 티어는 패배 감점 완화
    delta = int(round(base)) + bonus - (penalty if result == 0 else 0)
    protected = False
    if result == 0 and d.get("protect", 0) > 0 and rated:
        delta = int(delta / 2)                       # 승급 직후 2판은 강등 보호(감점 절반)
        d["protect"] -= 1
        protected = True
    if not rated:
        delta = 0
    if rated and result == 1 and delta < 2:
        delta = 2
    if rated and result == 0 and delta > -1:
        delta = -1
    new = max(100, old + delta)
    promoted = rated and tier_of(new) > tier_of(old)
    if rated:
        d["rating"] = new
        d["games"] += 1
        if result == 1:
            d["w"] += 1; d["streak"] = d["streak"] + 1 if d["streak"] > 0 else 1
        elif result == 0:
            d["l"] += 1; d["streak"] = d["streak"] - 1 if d["streak"] < 0 else -1
        else:
            d["d"] += 1; d["streak"] = 0
        if promoted:
            d["protect"] = 2
        d["best_streak"] = max(d.get("best_streak", 0), d["streak"])
        d["hist"] = (d["hist"] + [new])[-30:]
        d["peak"] = max(d["peak"], new)
        d["log"] = (d.get("log", []) + [{"r": result, "d": new - old, "opp": int(opp), "m": mode, "t": int(time.time()), "why": reason or ""}])[-30:]
    d.pop("pending", None)
    d["best_ti"] = max(int(d.get("best_ti", 0)), tier_of(d["rating"]))
    new_pin = award_pin(d)
    save(d)
    return {"new_pin": new_pin, "old": old, "new": new if rated else old, "delta": delta, "result": result, "opp": opp, "rated": rated,
            "games": d["games"], "w": d["w"], "l": d["l"], "d": d["d"], "streak": d["streak"], "hist": list(d["hist"]),
            "peak": d["peak"], "provisional": d["games"] <= 10, "t0": time.time(), "reason": reason, "bonus": bonus,
            "protected": protected}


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
    elif res.get("reason"):
        _txt(screen, str(res["reason"]), 30, (255, 215, 130), (cx, 245), alpha=255 * _e((t - 0.4) / 0.4))
    elif res.get("protected"):
        _txt(screen, "승급 보호 — 감점이 절반이에요", 30, (150, 220, 255), (cx, 245), alpha=255 * _e((t - 0.4) / 0.4))
    elif res.get("bonus"):
        _txt(screen, "연승 보너스 +%d" % res["bonus"], 30, (255, 190, 110), (cx, 245), alpha=255 * _e((t - 0.4) / 0.4))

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
        label = tier_label(cur) + (" (배치)" if res["provisional"] and res["rated"] else "")
        _txt(screen, label, 44, tcol, (cx + 36, oy + 212))
        draw_emblem(screen, cx - 14 - _f(44).size(label)[0] // 2 - 6, oy + 236, 34, ti, time.time())
        bx, by, bw2, bh2 = cx - 340, oy + 286, 680, 26
        pygame.draw.rect(screen, (40, 46, 84), (bx, by, bw2, bh2), border_radius=13)
        _ti_, _dv_, _dlo, _dhi = div_of(cur)
        if _dhi:
            frac = (cur - _dlo) / max(1, _dhi - _dlo)
        else:
            frac = 1.0
        frac = max(0.0, min(1.0, frac))
        fw = max(8, int(bw2 * frac))
        pygame.draw.rect(screen, tcol, (bx, by, fw, bh2), border_radius=13)
        shine = 0.5 + 0.5 * math.sin(time.time() * 3)
        pygame.draw.rect(screen, tuple(min(255, int(v + 50 * shine)) for v in tcol), (bx, by, fw, bh2 // 2), border_radius=13)
        pygame.draw.rect(screen, (140, 155, 220), (bx, by, bw2, bh2), 2, border_radius=13)
        _nl = next_label(cur)
        if _nl:
            _txt(screen, "%s까지 %d" % (_nl[0], max(0, _nl[1] - int(round(cur)))), 26, (175, 190, 235), (cx, by + 34), bold=False)
        else:
            _txt(screen, "최고 티어!", 26, (255, 215, 120), (cx, by + 34), bold=False)
        # 승급/강등 알림
        old_t, new_t = res["old"], res["new"]
        if res["rated"] and tier_label(old_t) != tier_label(new_t) and k >= 1:
            up = new_t > old_t
            pk = _bk((t - 2.4) / 0.5)
            _txt(screen, ("승급! " if up else "강등 ") + tier_label(new_t), int(52 * min(1.1, pk)),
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
    if res.get("new_pin") is not None and t > 1.2:
        try:
            import netplay as _np
            a = _e((t - 1.2) / 0.5)
            cyp = H - 120
            box = pygame.Surface((520, 120), pygame.SRCALPHA)
            pygame.draw.rect(box, (20, 26, 60, int(230 * a)), box.get_rect(), border_radius=26)
            pygame.draw.rect(box, (255, 220, 120, int(255 * a)), box.get_rect(), 4, border_radius=26)
            screen.blit(box, (cx - 260, cyp - 60))
            _np.draw_pin_icon(screen, res["new_pin"], cx - 190, cyp, int(92 * (0.6 + 0.4 * a)))
            _txt(screen, "새 핀 획득!", 38, (255, 226, 130), (cx + 40, cyp - 16), alpha=int(255 * a))
            _txt(screen, _np.PINS[res["new_pin"]], 28, (210, 220, 245), (cx + 40, cyp + 24), alpha=int(255 * a))
        except Exception:
            pass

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


# ----------------------------------------------------------------------------
# 티어 엠블럼 / 전적 화면
# ----------------------------------------------------------------------------
def _hex_pts(cx, cy, r, rot=0.0, n=6):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def _star_pts(cx, cy, ro, ri, rot, n=5):
    out = []
    for q in range(n * 2):
        rr = ro if q % 2 == 0 else ri
        an = rot + q * math.pi / n
        out.append((cx + math.cos(an) * rr, cy + math.sin(an) * rr))
    return out


def tier_color(ti, t=0.0):
    """높은 티어는 색이 흐르는 무지개빛"""
    col = TIERS[ti][2]
    if ti >= 17:
        import colorsys
        k = min(1.0, (ti - 16) / 10.0)
        rgb = colorsys.hsv_to_rgb((t * 0.16 + ti * 0.061) % 1.0, 0.55 - 0.2 * k, 1.0)
        mix = 0.55 + 0.45 * k
        col = tuple(int(col[i] * (1 - mix) + rgb[i] * 255 * mix) for i in range(3))
    return col


def draw_emblem(screen, cx, cy, r, ti, t=0.0):
    """티어마다 색·문양이 다르고, 높을수록 장식(날개·왕관·보석·광선·후광)이 늘어나는 엠블럼."""
    col = tier_color(ti, t)
    _mo = ti
    ti = int(round(ti * 26.0 / max(1, len(TIERS) - 1)))      # 12단계를 장식 단계(0~26)에 넓게 펼쳐서 티어마다 격차가 확실히
    n = 27
    dark = tuple(int(c * 0.30) for c in col)
    lite = tuple(min(255, int(c + (255 - c) * 0.6)) for c in col)
    glow = 0.5 + 0.5 * math.sin(t * 3 + ti)
    sides = min(12, 5 + ti // 3)
    rot = -math.pi / 2 + (math.pi / sides if sides % 2 == 0 else 0)
    # 후광
    if ti >= 2:
        gr = int(r * (1.25 + 0.05 * ti + 0.1 * glow))
        gs = pygame.Surface((gr * 2 + 4, gr * 2 + 4), pygame.SRCALPHA)
        for k in range(5, 0, -1):
            pygame.draw.circle(gs, (*col, int((14 + 2.2 * ti) / k)), (gr + 2, gr + 2), int(gr * k / 5))
        screen.blit(gs, gs.get_rect(center=(cx, cy)))
    # 광선 (12+)
    if ti >= 12:
        cnt = 8 + (ti - 12)
        for k in range(min(cnt, 24)):
            a0 = t * (0.5 + 0.02 * ti) + k * 2 * math.pi / min(cnt, 24)
            l0, l1 = r * 1.15, r * (1.55 + 0.04 * ti + 0.2 * glow)
            pygame.draw.line(screen, lite, (cx + math.cos(a0) * l0, cy + math.sin(a0) * l0), (cx + math.cos(a0) * l1, cy + math.sin(a0) * l1), 2 if ti < 20 else 3)
    # 날개: 4+ 한 쌍, 14+ 두 쌍, 21+ 세 쌍
    def wing(sg, scale, yoff):
        pts = [(cx + sg * r * 0.8, cy - r * (0.1 + yoff)), (cx + sg * r * (1.2 + 0.7 * scale), cy - r * (0.9 * scale + yoff)),
               (cx + sg * r * (1.0 + 0.5 * scale), cy - r * (0.1 - 0.1 * scale + yoff)), (cx + sg * r * (1.45 + 0.55 * scale), cy + r * (0.55 * scale - yoff)),
               (cx + sg * r * 0.8, cy + r * (0.5 - yoff))]
        pygame.draw.polygon(screen, dark, pts)
        pygame.draw.polygon(screen, col, pts, 2)
    pairs = 0 if ti < 4 else (1 if ti < 14 else (2 if ti < 21 else 3))
    for pi_ in range(pairs):
        for sg in (-1, 1):
            wing(sg, max(0.4, 0.62 + 0.012 * ti - 0.1 * pi_), 0.34 * pi_)
    # 왕관 뿔: 9+ 3개, 14+ 5개, 20+ 7개
    if ti >= 9:
        cnt = 3 if ti < 14 else (5 if ti < 20 else 7)
        for j in range(cnt):
            dx = (j - (cnt - 1) / 2.0) * r * (0.55 if cnt == 3 else (0.4 if cnt == 5 else 0.3))
            hgt = 1.25 + 0.012 * ti + (0.14 if j % 2 == 0 else 0)
            pygame.draw.polygon(screen, col, [(cx + dx - r * 0.14, cy - r * 0.78), (cx + dx + r * 0.14, cy - r * 0.78), (cx + dx, cy - r * hgt)])
    # 본체
    pygame.draw.polygon(screen, (8, 10, 22), _hex_pts(cx, cy, r * 1.1, rot, sides))
    pygame.draw.polygon(screen, dark, _hex_pts(cx, cy, r, rot, sides))
    pygame.draw.polygon(screen, col, _hex_pts(cx, cy, r * 0.86, rot, sides))
    pygame.draw.polygon(screen, lite, _hex_pts(cx, cy - r * 0.04, r * 0.62, rot, sides))
    pygame.draw.polygon(screen, col, _hex_pts(cx, cy, r * 0.5, rot, sides))
    if ti >= 5:
        pygame.draw.polygon(screen, (255, 255, 255), _hex_pts(cx, cy, r * 0.68, rot + math.pi / sides, sides), 2)
    # 가운데 문양: 티어마다 다름 (별 / 마름모 / 십자 / 번개 / 초승달 ...)
    motif = _mo % 5
    mc = (255, 255, 255)
    if motif == 0:
        pygame.draw.polygon(screen, mc, _star_pts(cx, cy, r * 0.34, r * 0.15, -math.pi / 2))
    elif motif == 1:
        pygame.draw.polygon(screen, mc, [(cx, cy - r * 0.34), (cx + r * 0.24, cy), (cx, cy + r * 0.34), (cx - r * 0.24, cy)])
    elif motif == 2:
        pygame.draw.rect(screen, mc, (cx - r * 0.1, cy - r * 0.32, r * 0.2, r * 0.64))
        pygame.draw.rect(screen, mc, (cx - r * 0.32, cy - r * 0.1, r * 0.64, r * 0.2))
    elif motif == 3:
        pygame.draw.polygon(screen, mc, [(cx + r * 0.1, cy - r * 0.36), (cx - r * 0.2, cy + r * 0.04), (cx - r * 0.02, cy + r * 0.04), (cx - r * 0.1, cy + r * 0.36), (cx + r * 0.2, cy - r * 0.06), (cx + r * 0.02, cy - r * 0.06)])
    else:
        pygame.draw.circle(screen, mc, (int(cx), int(cy)), int(r * 0.28))
        pygame.draw.circle(screen, col, (int(cx + r * 0.1), int(cy - r * 0.04)), int(r * 0.24))
    # 별: 티어 구간별 개수 (최대 5)
    stars = 1 + ti // 6
    for k in range(min(stars, 5)):
        sx = cx + (k - (min(stars, 5) - 1) / 2.0) * r * 0.28
        pygame.draw.polygon(screen, (255, 255, 120), _star_pts(sx, cy + r * 0.5, r * 0.1, r * 0.045, -math.pi / 2))
    # 공전 보석 (8+)
    if ti >= 8:
        g = min(12, ti - 6)
        for k in range(g):
            a0 = t * 1.4 + k * 2 * math.pi / g
            gx, gy = cx + math.cos(a0) * r * 1.38, cy + math.sin(a0) * r * 0.62
            pygame.draw.circle(screen, (255, 255, 255), (int(gx), int(gy)), max(2, int(r * 0.09)))
            pygame.draw.circle(screen, col, (int(gx), int(gy)), max(2, int(r * 0.06)))
    # 상위: 이중 궤도 링 (20+)
    if ti >= 20:
        for q, rad in enumerate((1.75, 2.0)):
            pygame.draw.ellipse(screen, lite, pygame.Rect(cx - r * rad, cy - r * rad * 0.35, r * rad * 2, r * rad * 0.7), 1)
    sh = (t * 0.8) % 1.6 - 0.3                            # 지나가는 빛
    if 0 <= sh <= 1:
        x0 = cx - r + 2 * r * sh
        pygame.draw.line(screen, (255, 255, 255), (x0 - r * 0.2, cy + r * 0.6), (x0 + r * 0.2, cy - r * 0.6), max(2, int(r * 0.12)))


def pid_text():
    return "#" + str(load().get("pid", "0000"))


def stats_screen(screen):
    """내 전적 / 플레이어 카드 / 티어표"""
    clk = pygame.time.Clock()
    d = load()
    W, H = screen.get_size()
    t0 = time.time()
    scroll = 0.0
    tgt = 0.0
    back = pygame.Rect(W // 2 - 140, H - 96, 280, 66)
    rst = pygame.Rect(40, H - 96, 300, 66)
    pslot = pygame.Rect(360, H - 96, 300, 66)
    confirm = [False]
    yes_r = pygame.Rect(W // 2 - 270, H // 2 + 20, 250, 80)
    no_r = pygame.Rect(W // 2 + 20, H // 2 + 20, 250, 80)
    row_h = 86
    lad_rect = pygame.Rect(W - 760, 150, 720, H - 290)
    max_s = max(0, len(TIERS) * row_h - lad_rect.h + 20)
    my_t = tier_of(d["rating"])
    tgt = scroll = max(0, min(max_s, (len(TIERS) - 1 - my_t) * row_h - lad_rect.h // 2 + row_h))   # 내 티어가 가운데 오게
    drag = None
    press0 = None
    while True:
        dt = clk.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_t):
                    return
                if ev.key == pygame.K_DOWN: tgt += 100
                if ev.key == pygame.K_UP: tgt -= 100
            elif ev.type == pygame.MOUSEWHEEL:
                tgt -= ev.y * 90
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) in (4, 5):
                tgt += -90 if ev.button == 4 else 90
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and confirm[0]:
                if yes_r.collidepoint(ev.pos):
                    d = reset()
                    t0 = time.time(); my_t = tier_of(d["rating"]); max_s = max(0, len(TIERS) * row_h - lad_rect.h + 20)
                    tgt = scroll = max(0, min(max_s, (len(TIERS) - 1 - my_t) * row_h - lad_rect.h // 2 + row_h))
                    confirm[0] = False
                elif no_r.collidepoint(ev.pos):
                    confirm[0] = False
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if rst.collidepoint(ev.pos):
                    confirm[0] = True
                    continue
                if pslot.collidepoint(ev.pos):
                    try:
                        pin_slot_screen(screen)
                    except Exception:
                        pass
                    continue
                if back.collidepoint(ev.pos):
                    return
                if lad_rect.collidepoint(ev.pos):
                    drag = (ev.pos[1], tgt)
                    press0 = (ev.pos[0], ev.pos[1], scroll)
            elif ev.type == pygame.MOUSEMOTION and drag is not None:
                tgt = drag[1] - (ev.pos[1] - drag[0]); scroll = tgt
            elif ev.type == pygame.MOUSEBUTTONUP:
                if press0 is not None and abs(ev.pos[1] - press0[1]) < 14 and abs(ev.pos[0] - press0[0]) < 14 and lad_rect.collidepoint(ev.pos):
                    k = int((ev.pos[1] - lad_rect.y - 10 + press0[2]) // row_h)
                    ti_sel = len(TIERS) - 1 - k
                    if 0 <= ti_sel < len(TIERS):
                        try:
                            import netplay as _np
                            _np.preview_matchup(screen, ti_sel)
                        except Exception:
                            pass
                press0 = None
                drag = None
        tgt = max(0.0, min(float(max_s), tgt))
        scroll += (tgt - scroll) * min(1.0, dt * 14)
        now = time.time() - t0
        screen.fill((10, 13, 28))
        for yy in range(0, H, 6):
            pygame.draw.rect(screen, (10 + yy * 14 // H, 13 + yy * 12 // H, 28 + yy * 22 // H), (0, yy, W, 6))
        _txt(screen, "내 전적", 76, (255, 225, 120), (W // 2, 26))
        r = d["rating"]
        ti = tier_of(r)
        tcol = tier_color(ti, time.time())
        # ---------- 플레이어 카드 ----------
        k = _e(now / 0.5)
        card = pygame.Rect(40, 150, 1080, 420)
        card.y += int((1 - k) * 60)
        cs = pygame.Surface(card.size, pygame.SRCALPHA)
        for j in range(card.h):
            c = j / card.h
            pygame.draw.line(cs, (int(tcol[0] * 0.30 * (1 - c) + 14), int(tcol[1] * 0.30 * (1 - c) + 16), int(tcol[2] * 0.30 * (1 - c) + 36), 245), (0, j), (card.w, j))
        m = pygame.Surface(card.size, pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), m.get_rect(), border_radius=34)
        cs.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        cs.set_alpha(int(255 * k))
        screen.blit(cs, card)
        pygame.draw.rect(screen, tcol, card, 4, border_radius=34)
        draw_emblem(screen, card.x + 190, card.y + 200, 96, ti, time.time())
        _txt(screen, "플레이어 " + pid_text(), 40, (235, 240, 255), (card.x + 420, card.y + 26), center=False)
        _txt(screen, tier_label(r), 66, tcol, (card.x + 420, card.y + 76), center=False)
        _txt(screen, "%d 점" % r, 54, (255, 255, 255), (card.x + 420, card.y + 156), center=False)
        _ti_, _dv_, dlo, dhi = div_of(r)
        bx, by, bw, bh = card.x + 420, card.y + 238, 600, 24
        pygame.draw.rect(screen, (30, 36, 70), (bx, by, bw, bh), border_radius=12)
        fr = 1.0 if not dhi else max(0.0, min(1.0, (r - dlo) / max(1, dhi - dlo)))
        pygame.draw.rect(screen, tcol, (bx, by, max(8, int(bw * fr * _e((now - 0.2) / 0.8))), bh), border_radius=12)
        pygame.draw.rect(screen, (140, 155, 220), (bx, by, bw, bh), 2, border_radius=12)
        nl = next_label(r)
        _txt(screen, ("%s까지 %d점" % (nl[0], max(0, nl[1] - r))) if nl else "최고 티어!", 26, (175, 190, 235), (bx, by + 32), center=False, bold=False)
        games = d["games"]
        wr = (100.0 * d["w"] / games) if games else 0.0
        stats = [("전적", "%d전 %d승 %d패" % (games, d["w"], d["l"])), ("승률", "%.1f%%" % wr),
                 ("최고 점수", str(d["peak"])), ("최고 연승", str(max(0, d.get("best_streak", 0))))]
        for i, (a, b) in enumerate(stats):
            sx = card.x + 40 + i * 255
            pygame.draw.rect(screen, (16, 20, 44), (sx, card.y + 330, 235, 76), border_radius=16)
            pygame.draw.rect(screen, (70, 85, 150), (sx, card.y + 330, 235, 76), 2, border_radius=16)
            _txt(screen, a, 22, (150, 165, 215), (sx + 117, card.y + 336), bold=False, shadow=False)
            _txt(screen, b, 28, (255, 255, 255), (sx + 117, card.y + 366), shadow=False)
        # ---------- 레이팅 그래프 ----------
        gp = pygame.Rect(40, 600, 1080, 190)
        pygame.draw.rect(screen, (16, 20, 44), gp, border_radius=22)
        pygame.draw.rect(screen, (70, 85, 150), gp, 2, border_radius=22)
        _txt(screen, "최근 레이팅 변화", 24, (170, 185, 230), (gp.x + 22, gp.y + 10), center=False, bold=False, shadow=False)
        h = d["hist"][-30:]
        if len(h) >= 2:
            lo, hi = min(h) - 12, max(h) + 12
            gx, gy, gw, gh = gp.x + 30, gp.y + 50, gp.w - 60, gp.h - 70
            pts = [(gx + gw * i / (len(h) - 1), gy + gh - gh * (v - lo) / max(1, hi - lo)) for i, v in enumerate(h)]
            n = max(2, int(len(pts) * _e((now - 0.3) / 1.0)))
            pygame.draw.lines(screen, tcol, False, pts[:n], 4)
            for p in pts[:n]:
                pygame.draw.circle(screen, (255, 255, 255), (int(p[0]), int(p[1])), 5)
            _txt(screen, str(max(h)), 20, (150, 230, 160), (pts[h.index(max(h))][0], pts[h.index(max(h))][1] - 30), bold=False, shadow=False)
        else:
            _txt(screen, "아직 경기 기록이 없어요", 28, (130, 145, 190), (gp.centerx, gp.centery - 12), bold=False)
        # ---------- 최근 경기 ----------
        rp = pygame.Rect(40, 806, 1080, H - 806 - 120)
        pygame.draw.rect(screen, (16, 20, 44), rp, border_radius=22)
        pygame.draw.rect(screen, (70, 85, 150), rp, 2, border_radius=22)
        log = list(reversed(d.get("log", [])))[:max(1, (rp.h - 20) // 38)]
        if not log:
            _txt(screen, "최근 경기가 여기에 표시돼요", 26, (130, 145, 190), (rp.centerx, rp.centery - 14), bold=False)
        for i, e in enumerate(log):
            yy = rp.y + 12 + i * 38
            rc = (110, 235, 140) if e["r"] == 1 else ((255, 110, 110) if e["r"] == 0 else (230, 230, 150))
            pygame.draw.rect(screen, tuple(int(c * 0.3) for c in rc), (rp.x + 20, yy, 78, 30), border_radius=15)
            _txt(screen, "승" if e["r"] == 1 else ("패" if e["r"] == 0 else "무"), 22, rc, (rp.x + 59, yy + 1), shadow=False)
            _txt(screen, "%+d" % e["d"], 24, rc, (rp.x + 120, yy), center=False, shadow=False)
            _txt(screen, "상대 %d" % e["opp"], 22, (190, 200, 235), (rp.x + 230, yy + 2), center=False, bold=False, shadow=False)
            _txt(screen, (e.get("m") or "") + ((" · " + e["why"]) if e.get("why") else ""), 22, (150, 165, 215), (rp.x + 420, yy + 2), center=False, bold=False, shadow=False)
        # ---------- 티어표 ----------
        _txt(screen, "전체 티어 · 점수 구간", 34, (235, 240, 255), (lad_rect.centerx, 108))
        screen.set_clip(lad_rect)
        for i in range(len(TIERS) - 1, -1, -1):          # 위가 최상위
            yy = lad_rect.y + 10 + (len(TIERS) - 1 - i) * row_h - int(scroll)
            if yy + row_h < lad_rect.y or yy > lad_rect.bottom:
                continue
            name, lo, _c0 = TIERS[i]
            col = tier_color(i, time.time())
            hi = tier_hi(i)
            me = (i == my_t)
            rr = pygame.Rect(lad_rect.x + 6, yy, lad_rect.w - 12, row_h - 10)
            pygame.draw.rect(screen, tuple(int(c * 0.35) for c in col) if me else (18, 22, 48), rr, border_radius=18)
            pygame.draw.rect(screen, col if me else (60, 72, 130), rr, 4 if me else 2, border_radius=18)
            draw_emblem(screen, rr.x + 52, rr.centery + 2, 24, i, time.time())
            _txt(screen, name, 36, col, (rr.x + 120, rr.y + 8), center=False)
            rng = ("%d ~ %d" % (lo, hi - 1)) if hi else ("%d ~" % lo)
            _txt(screen, rng, 28, (205, 215, 245), (rr.right - 22 - _f(28).size(rng)[0], rr.y + 14), center=False, bold=False, shadow=False)
            if hi:
                w3 = (hi - lo) / 3.0
                _txt(screen, "III %d · II %d · I %d" % (lo, int(lo + w3), int(lo + 2 * w3)), 20, (140, 155, 205), (rr.x + 122, rr.y + 48), center=False, bold=False, shadow=False)
            if me:
                _txt(screen, "현재", 24, (255, 225, 120), (rr.right - 68, rr.y + 46), shadow=False)
            else:
                _txt(screen, "눌러서 체험 ▶", 20, (150, 165, 215), (rr.right - 90, rr.y + 48), bold=False, shadow=False)
        screen.set_clip(None)
        pygame.draw.rect(screen, (60, 72, 130), (lad_rect.right + 6, lad_rect.y, 5, lad_rect.h), border_radius=3) if False else None
        pr = pygame.Rect(0, 0, 280, 66); pr.center = back.center
        pygame.draw.rect(screen, (60, 140, 170), pr, border_radius=22)
        pygame.draw.rect(screen, (170, 225, 245), pr, 3, border_radius=22)
        _txt(screen, "돌아가기", 36, (255, 255, 255), (pr.centerx, pr.y + 8), shadow=False)
        pygame.draw.rect(screen, (150, 50, 60), rst, border_radius=22)
        pygame.draw.rect(screen, (255, 160, 170), rst, 3, border_radius=22)
        _txt(screen, "데이터 초기화", 32, (255, 255, 255), (rst.centerx, rst.y + 9), shadow=False)
        pygame.draw.rect(screen, (70, 60, 150), pslot, border_radius=22)
        pygame.draw.rect(screen, (190, 175, 255), pslot, 3, border_radius=22)
        _txt(screen, "핀 슬롯", 34, (255, 255, 255), (pslot.centerx, pslot.y + 9), shadow=False)
        if confirm[0]:
            ov = pygame.Surface((W, H), pygame.SRCALPHA); ov.fill((0, 0, 0, 190)); screen.blit(ov, (0, 0))
            bx_ = pygame.Rect(W // 2 - 360, H // 2 - 200, 720, 380)
            pygame.draw.rect(screen, (24, 28, 56), bx_, border_radius=30)
            pygame.draw.rect(screen, (255, 120, 130), bx_, 4, border_radius=30)
            _txt(screen, "모든 데이터를 지울까요?", 48, (255, 225, 120), (W // 2, bx_.y + 36))
            _txt(screen, "티어·전적·핀·리더보드 기록이 전부 사라지고 되돌릴 수 없어요", 26, (210, 220, 250), (W // 2, bx_.y + 120), bold=False)
            pygame.draw.rect(screen, (170, 55, 65), yes_r, border_radius=22); pygame.draw.rect(screen, (255, 160, 170), yes_r, 3, border_radius=22)
            _txt(screen, "전부 삭제", 38, (255, 255, 255), (yes_r.centerx, yes_r.y + 18), shadow=False)
            pygame.draw.rect(screen, (50, 90, 150), no_r, border_radius=22); pygame.draw.rect(screen, (160, 200, 255), no_r, 3, border_radius=22)
            _txt(screen, "취소", 38, (255, 255, 255), (no_r.centerx, no_r.y + 18), shadow=False)
        pygame.display.flip()
