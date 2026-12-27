# -*- coding: utf-8 -*-
"""
안드로이드용 shim: 화면 스케일, 한글 폰트, 터치 조이스틱/스킬 버튼, 뒤로가기 키 매핑.
brawl.py 는 PC 키보드 게임이라, 원본 코드를 거의 안 건드리고 pygame 쪽을 가로채서 터치를 키 입력처럼 보이게 한다.
"""
import os
os.environ["SDL_RENDER_VSYNC"] = "0"
os.environ.setdefault("SDL_HINT_RENDER_VSYNC", "0")
import math
import time

import pygame

ANDROID = ("ANDROID_ARGUMENT" in os.environ) or ("ANDROID_PRIVATE" in os.environ)
FORCE_TOUCH = os.environ.get("BS_TOUCH") == "1"
OVERLAY = ANDROID or FORCE_TOUCH

W, H = 1980, 1080            # brawl.py 의 논리 해상도
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "assets", "kfont.ttf")

in_match = False             # brawl.py 매치 루프가 켜고 끈다 (오버레이/조이스틱 표시용)

# ----------------------------------------------------------------------------
# 저장 경로
# ----------------------------------------------------------------------------
def data_dir():
    if ANDROID:
        for k in ("ANDROID_PRIVATE", "ANDROID_ARGUMENT"):
            v = os.environ.get(k)
            if v and os.path.isdir(v) and os.access(v, os.W_OK):
                return v
    return HERE


# ----------------------------------------------------------------------------
# 폰트
# ----------------------------------------------------------------------------
_font_cache = {}


FONT_BLACK = os.path.join(HERE, "assets", "kfont_black.otf")


_GLYPH_FIX = {"⌫": "←", "◈": "◆", "☄": "★", "⚪": "○", "👑": "♛", "💠": "◆", "💢": "※",
              "🔴": "●", "🔵": "●", "🟠": "●", "🟡": "●", "🟢": "●"}


def _fixtxt(t):
    if not isinstance(t, str):
        return t
    if any(ord(c) > 0x2E7F and not (0xAC00 <= ord(c) <= 0xD7A3 or 0x3000 <= ord(c) <= 0x9FFF or 0xFF00 <= ord(c) <= 0xFFEF) for c in t):
        t = "".join(_GLYPH_FIX.get(c, c if ord(c) < 0x1F000 else "") for c in t)
    elif any(c in _GLYPH_FIX for c in t):
        t = "".join(_GLYPH_FIX.get(c, c) for c in t)
    return t


class _KFont(pygame.font.Font):
    def render(self, text, *a, **k):
        return pygame.font.Font.render(self, _fixtxt(text), *a, **k)

    def size(self, text):
        return pygame.font.Font.size(self, _fixtxt(text))


def _sysfont(name=None, size=20, bold=False, italic=False):
    key = (int(size), bool(bold))
    f = _font_cache.get(key)
    if f is None:
        f = None
        if bold and os.path.exists(FONT_BLACK):
            try:
                f = _KFont(FONT_BLACK, key[0])      # 굵은 글씨는 두꺼운 Black 폰트 (게임 느낌·가독성)
            except Exception:
                f = None
        if f is None:
            try:
                f = _KFont(FONT_PATH, key[0])
            except Exception:
                f = pygame.font.Font(None, key[0])
        _font_cache[key] = f
    return f


def _install_fonts():
    if ANDROID or os.environ.get("BS_FORCE_FONT") == "1":
        pygame.font.SysFont = _sysfont


# ----------------------------------------------------------------------------
# 터치 입력 상태
# ----------------------------------------------------------------------------
B_UP, B_DOWN, B_LEFT, B_RIGHT, B_BLINK, B_Q, B_E = 1, 2, 4, 8, 16, 32, 64
B_SLIDE = 128

JOY_R = 130
JOY_HOME = (300, 800)
BUTTONS = {            # name -> (cx, cy, r, bit, label, color)
    "atk": (1745, 865, 128, 0, "공격", (235, 70, 80)),
    "q": (1715, 610, 88, B_Q, "Q", (90, 160, 255)),
    "e": (1500, 725, 88, B_E, "E", (255, 150, 80)),
    "f": (1500, 940, 76, B_BLINK, "F", (200, 120, 255)),
    "s": (1290, 940, 70, B_SLIDE, "슬라이딩", (120, 230, 170)),
}
TOP_BTNS = {           # name -> (rect, label, key)
    "esc": (pygame.Rect(W - 104, 56, 84, 66), "ESC", pygame.K_ESCAPE),
}

MENU_BTNS = {}
LEFT_BTNS = {}         # (왼쪽 여백이 있을 때만) 이름 -> (rect, 라벨, 키, 누르고있기 여부)
_hold_fingers = {}
_swallow = [0.0]       # 버튼 터치 직후 SDL이 만드는 가짜 마우스 클릭 무시
_drag = {"y": None, "acc": 0.0}

_joy = {"id": None, "base": JOY_HOME, "cur": JOY_HOME}
LAYOUT = {"size": 1.0, "alpha": 1.0, "pos": 0, "left": False}
_BASE = {}


def _capture_base():
    _BASE.update(jr=JOY_R, jh=JOY_HOME, bt=dict(BUTTONS))


def _restore_base():
    global JOY_R, JOY_HOME
    if _BASE:
        JOY_R = _BASE["jr"]
        JOY_HOME = _BASE["jh"]
        BUTTONS.clear()
        BUTTONS.update(_BASE["bt"])


def _apply_layout():
    """설정의 조이스틱 크기·투명도·위치·왼손 모드를 기준 위치 위에 적용"""
    global JOY_R, JOY_HOME
    if not _BASE:
        _capture_base()
    sz = max(0.6, min(1.6, float(LAYOUT.get("size", 1.0))))
    pos = int(LAYOUT.get("pos", 0))
    left = bool(LAYOUT.get("left", False))
    JOY_R = max(60, int(_BASE["jr"] * sz))
    hx, hy = _BASE["jh"]
    dy = -140 if pos == 2 else 0
    dx = 110 if pos == 1 else 0
    hx, hy = hx + dx, hy + dy
    bt = {}
    for n, (cx, cy, r, bit, lab, col) in _BASE["bt"].items():
        nr = max(40, int(r * (0.8 + 0.2 * sz)))
        cx2 = cx - dx
        cy2 = cy + dy
        if left:
            cx2 = W - cx2
        bt[n] = (cx2, cy2, nr, bit, lab, col)
    if left:
        hx = W - hx
    JOY_HOME = (hx, hy)
    BUTTONS.clear()
    BUTTONS.update(bt)
    if _joy.get("id") is None:
        _joy["base"] = _joy["cur"] = JOY_HOME
    _sprites.clear()


def apply_layout(size=1.0, alpha=1.0, pos=0, left=False):
    LAYOUT.update(size=float(size), alpha=float(alpha), pos=int(pos), left=bool(left))
    _restore_base()
    _apply_layout()


ON_F11 = [None]        # PC 전체 화면 전환 함수
SIDE = [None, False]   # [메뉴용 양옆 그림(왼쪽, 오른쪽), 이번 프레임에 경기 화면이 양옆을 그렸는지]


def release_all():
    """누르고 있던 손가락을 모두 뗀 것으로 (일시정지처럼 화면이 바뀔 때)"""
    _joy.update(id=None, base=JOY_HOME, cur=JOY_HOME)
    _btn_fingers.clear()
    _atk["id"] = None
    _sk["id"] = None
    _ball["drag"] = False
    _hold_fingers.clear()
    del TAPS[:]


def _on_joy_side(x):
    return (x >= W * 0.5) if LAYOUT.get("left") else (x < W * 0.5)
_btn_fingers = {}      # finger_id -> button name
_sprites = {}
KIND_KR = {"attack": "근접", "shot": "사격", "aoe": "폭발", "heal": "회복", "shield": "방어", "move": "돌진", "blink": "순간이동",
           "buff": "강화", "trap": "설치", "summon": "소환", "cc": "제어", "stun": "기절", "pull": "끌기", "invis": "은신", "ult": "궁극", "kick": "슛"}
ICON = {}             # {'q': 'attack', 'e': 'heal', ...} 브롤이 채운다 → 버튼에 알아보기 쉬운 아이콘
_orig_get_pressed = None
CD = None             # {'q': (남은초, 전체초, 사용가능), 'e': ..., 'f': ...} 브롤이 매 프레임 채운다 (None=정보없음)


_geom = {"ww": W, "wh": H, "sc": 1.0, "ox": 0.0, "oy": 0.0}


def _calc_geom(ww, wh):
    sc = min(ww / float(W), wh / float(H))
    _geom.update(ww=ww, wh=wh, sc=sc, ox=(ww - W * sc) / 2.0, oy=(wh - H * sc) / 2.0)


def _to_logical(e):
    g = _geom
    return (e.x * g["ww"] - g["ox"]) / g["sc"], (e.y * g["wh"] - g["oy"]) / g["sc"]


def _px_to_logical(x, y):
    g = _geom
    return int((x - g["ox"]) / g["sc"]), int((y - g["oy"]) / g["sc"])


def _shift_controls(ox):
    """화면이 가로로 더 길 때: 조이스틱/버튼을 양옆 여백 쪽으로 옮겨 게임 화면을 덜 가린다."""
    global JOY_HOME
    _restore_base()
    k = max(0, ox - 30)
    JOY_HOME = (JOY_HOME[0] - k, JOY_HOME[1])
    _joy["base"] = _joy["cur"] = JOY_HOME
    for n, (cx, cy, r, bit, lab, col) in list(BUTTONS.items()):
        BUTTONS[n] = (cx + k, cy, r, bit, lab, col)
    if ox >= 170:
        LEFT_BTNS["search"] = (pygame.Rect(-134, 820, 84, 66), "검색", pygame.K_SLASH, False)
        LEFT_BTNS["map"] = (pygame.Rect(-134, 904, 84, 66), "맵", pygame.K_m, True)
        # 오른쪽 여백(폭 ox) 안에 ESC/✓ 와 십자 방향 버튼을 모아 둔다 -> 게임 화면을 전혀 안 가림
        x0 = W + 4
        def put(D, n, x, y):
            rect, lab, key = D[n]
            D[n] = (pygame.Rect(x, y, rect.w, rect.h), lab, key)
        put(TOP_BTNS, "esc", x0, 40)
    else:
        for D in (TOP_BTNS, MENU_BTNS):
            for n, (rect, lab, key) in list(D.items()):
                D[n] = (rect.move(k, 0), lab, key)
    _capture_base()
    _apply_layout()


def _post_key(key):
    for t in (pygame.KEYDOWN, pygame.KEYUP):
        pygame.event.post(pygame.event.Event(t, key=key, mod=0, unicode="", scancode=0))


TAPS = []


TAP_HOOK = None         # 치트 창·알람 배너 탭 (netplay 가 채움)


# ---- 수동 평타 ----
# 조준 코드: 0 안 쏨 · 1 자동 조준 · 2~255 방향 (254칸). 온라인에서는 입력에 그대로 실려 감.
_atk = {"id": None, "base": (0, 0), "cur": (0, 0)}
_latch = {"touch": 0, "mouse": False, "key": False}


def dir_code(dx, dy):
    return 2 + int(round(math.atan2(dy, dx) / (2 * math.pi) * 254)) % 254


def code_dir(code):
    a = (code - 2) / 254.0 * 2 * math.pi
    return math.cos(a), math.sin(a)


def _atk_code():
    dx, dy = _atk["cur"][0] - _atk["base"][0], _atk["cur"][1] - _atk["base"][1]
    return dir_code(dx, dy) if math.hypot(dx, dy) > 42 else 1


BALL = False            # 유준볼에서 내가 공을 들고 있음: 슛 버튼 하나만 보이고, 놓을 때 찬다
_ball = {"stale": False, "mouse": False, "drag": False, "shot": 0, "off": 0.0}
SHOT = 0xFFFF           # E 자리에 이 값이 오면 "Q 자리 값은 슛 방향" 이라는 뜻 (평타와 섞이지 않는 별도 신호)


def ball_mode(on):
    """브롤이 매 프레임 알려 줌. 공을 잡는 순간 누르고 있던 손가락·마우스는 무시"""
    global BALL
    on = bool(on)
    if on == BALL:
        return
    BALL = on
    _ball["mouse"] = False
    try:
        held = _atk["id"] is not None or (not (ANDROID or OVERLAY) and pygame.mouse.get_pressed()[0])
    except Exception:
        held = _atk["id"] is not None
    _ball["stale"] = held
    _ball["shot"], _ball["drag"], _ball["off"] = 0, False, time.time()
    _latch.update(touch=0, mouse=False, key=False)
    if on:
        _sk["id"] = None
        _skey.clear(); _skey_done.clear()
        _cast.update(q=0, e=0)


def aim_preview(pos=None):
    """지금 직접 조준 중이면 방향 코드 (조준선 그리기용), 아니면 0"""
    if BALL and _ball["stale"]:
        return 0
    if _atk["id"] is not None:
        c = _atk_code()
        return c if c > 1 else 0
    if pos is not None and not (ANDROID or OVERLAY):
        try:
            if pygame.mouse.get_pressed()[0]:
                m = pygame.mouse.get_pos()
                return dir_code(m[0] - pos[0], m[1] - pos[1])
        except Exception:
            pass
    return 0


def fire_code(pos=None):
    """P1 평타 입력. pos = 내 캐릭터 화면 위치 (마우스 조준용). 짧은 탭도 한 번은 반드시 전달."""
    tl, _latch["touch"] = _latch["touch"], 0
    ml, _latch["mouse"] = _latch["mouse"], False
    kl, _latch["key"] = _latch["key"], False
    if not in_match:
        return 0
    if BALL or _ball["stale"]:                    # 공을 들면 놓는 순간 한 번만 (누르는 동안은 조준)
        down = _atk["id"] is not None
        m = None
        if not (ANDROID or OVERLAY) and pos is not None:
            try:
                down = down or bool(pygame.mouse.get_pressed()[0])
                p = pygame.mouse.get_pos()
                m = dir_code(p[0] - pos[0], p[1] - pos[1])
            except Exception:
                pass
        if _ball["stale"]:
            if not down or (not BALL and time.time() - _ball["off"] > 0.3):      # 공을 잃으면 누르고 있던 버튼도 곧 다시 평타가 됨
                _ball["stale"] = False
            return 0
        if tl:
            _ball["shot"] = tl
        elif m is not None and _ball["mouse"] and not down:
            _ball["mouse"] = False
            _ball["shot"] = m
        elif m is not None and (down or ml):
            _ball["mouse"] = down
            if not down:
                _ball["shot"] = m
        elif kl:
            _ball["shot"] = 1
        return 0                                      # 슛은 평타 신호가 아니라 cast_values 로 나감 (핑이 높아도 평타가 슛이 되지 않게)
    if _atk["id"] is not None:
        return _atk_code()
    if tl:
        return tl
    try:
        if not (ANDROID or OVERLAY) and pos is not None and (ml or pygame.mouse.get_pressed()[0]):
            m = pygame.mouse.get_pos()
            return dir_code(m[0] - pos[0], m[1] - pos[1])
        if kl or (_orig_get_pressed or pygame.key.get_pressed)()[pygame.K_SPACE]:
            return 1
    except Exception:
        pass
    return 0


# ---- 수동 스킬 ----
# 값(16비트): 아래 8비트 조준 코드(1 자동, 2~255 방향) | 위 8비트 거리(0~255)
_sk = {"id": None, "slot": "q", "cur": (0, 0), "dragged": False}
_cast = {"q": 0, "e": 0}                      # 놓아서 확정된 발동 (한 번만 전달)
_skey = {}                                    # PC: 누르고 있는 스킬 키 → 누른 시각
_skey_done = {}                               # PC: 길게 눌렀다 뗀 것 (마우스 위치로 확정)
_cast_at = {"q": 0.0, "e": 0.0}
SKILL_KEYS = {"q": 113, "e": 101}             # brawl 이 키 설정에 맞춰 바꿈
HOLD_AIM = 0.22


def _sk_touch_value():
    b = BUTTONS[_sk["slot"]]
    dx, dy = _sk["cur"][0] - b[0], _sk["cur"][1] - b[1]
    d = math.hypot(dx, dy)
    if d <= 42:
        return 0 if _sk["dragged"] else 1         # 끌었다가 가운데로 되돌리면 취소
    return dir_code(dx, dy) | (int(min(1.0, (d - 42) / 108.0) * 255) << 8)


def _mouse_value(pos, reach):
    m = pygame.mouse.get_pos()
    dx, dy = m[0] - pos[0], m[1] - pos[1]
    return dir_code(dx, dy) | (int(min(1.0, math.hypot(dx, dy) / max(60.0, reach)) * 255) << 8)


def cast_values(pos, reach):
    """이번에 발동할 (Q값, E값). reach = (Q 사거리, E 사거리)"""
    s, _ball["shot"] = _ball["shot"], 0
    if s and in_match:
        return [s, SHOT]
    out = []
    for i, k in enumerate(("q", "e")):
        v, _cast[k] = _cast[k], 0
        if _skey_done.pop(k, None) and pos is not None:
            v = _mouse_value(pos, reach[i])
        out.append(v if in_match and time.time() - _cast_at[k] < 0.5 else 0)
    return out


def skill_preview(pos, reach):
    """조준 중인 스킬 (칸, 값). 값 0 = 취소 위치. 조준 중이 아니면 None"""
    if _sk["id"] is not None:
        return _sk["slot"], _sk_touch_value()
    now = time.time()
    for i, k in enumerate(("q", "e")):
        t0 = _skey.get(k)
        if t0 is not None and now - t0 >= HOLD_AIM and pos is not None:
            return k, _mouse_value(pos, reach[i])
    return None


def _skill_key(e, down):
    for k in ("q", "e"):
        if getattr(e, "key", None) == SKILL_KEYS[k]:
            if down:
                _skey.setdefault(k, time.time())
            else:
                t0 = _skey.pop(k, None)
                if t0 is None:
                    continue
                if time.time() - t0 < HOLD_AIM:
                    _cast[k] = 1                      # 톡 = 자동 조준
                else:
                    _skey_done[k] = True
                _cast_at[k] = time.time()


def _finger(e):
    x, y = _to_logical(e)
    fid = e.finger_id
    if e.type == pygame.FINGERDOWN:
        if TAP_HOOK is not None and TAP_HOOK(x, y):
            _swallow[0] = time.time() + 0.3
            return
        for name, (rect, _l, key) in TOP_BTNS.items():
            if rect.inflate(30, 30).collidepoint(x, y):
                _swallow[0] = time.time() + 0.3
                _post_key(key)
                return
        if not in_match:
            for name, (rect, _l, key, hold) in LEFT_BTNS.items():
                if rect.inflate(20, 20).collidepoint(x, y):
                    _swallow[0] = time.time() + 0.3
                    if hold:
                        _hold_fingers[fid] = key
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode="", scancode=0))
                    else:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode="/" if key == pygame.K_SLASH else "", scancode=0))
                        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=0, unicode="", scancode=0))
                    return
            for name, (rect, _l, key) in MENU_BTNS.items():
                if rect.inflate(30, 30).collidepoint(x, y):
                    _swallow[0] = time.time() + 0.3
                    _post_key(key)
                    return
            return
        if "search" in LEFT_BTNS and LEFT_BTNS["search"][0].inflate(20, 20).collidepoint(x, y):
            _swallow[0] = time.time() + 0.3
            _post_key(pygame.K_SLASH)
            return
        if "map" in LEFT_BTNS and LEFT_BTNS["map"][0].inflate(20, 20).collidepoint(x, y):
            _swallow[0] = time.time() + 0.3
            _post_key(pygame.K_m)
            return
        for name, (cx, cy, r, bit, _l, _c) in BUTTONS.items():
            if (name == "s" and not (CD and CD.get("s"))) or (BALL and name != "atk"):
                continue
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r + 28) ** 2:
                _btn_fingers[fid] = name
                if name in ("q", "e"):
                    info = CD.get(name, 0) if CD is not None else 0
                    if info == 0 or (info and info[2]):
                        _sk.update(id=fid, slot=name, cur=(x, y), dragged=False)
                if name == "atk":
                    _atk.update(id=fid, base=(cx, cy), cur=(x, y))
                return
        if (not _on_joy_side(x)) or _joy["id"] is not None:
            TAPS.append((int(x), int(y)))         # 조이스틱·버튼이 아닌 탭 (핀 등) — 이동 중 다른 손가락도 OK
            del TAPS[:-8]
        if _on_joy_side(x) and _joy["id"] is None:
            _joy["id"] = fid
            _joy["base"] = (x, y)
            _joy["cur"] = (x, y)
    elif e.type == pygame.FINGERMOTION:
        if fid == _atk["id"]:
            _atk["cur"] = (x, y)
            if BALL and math.hypot(x - _atk["base"][0], y - _atk["base"][1]) > 42:
                _ball["drag"] = True
        if fid == _sk["id"]:
            _sk["cur"] = (x, y)
            b = BUTTONS[_sk["slot"]]
            if math.hypot(x - b[0], y - b[1]) > 42:
                _sk["dragged"] = True
        if fid == _joy["id"]:
            _joy["cur"] = (x, y)
            # 베이스가 너무 멀어지면 끌고 간다 (플로팅 조이스틱)
            bx, by = _joy["base"]
            d = math.hypot(x - bx, y - by)
            if d > JOY_R * 1.6:
                k = (d - JOY_R * 1.6) / d
                _joy["base"] = (bx + (x - bx) * k, by + (y - by) * k)
    elif e.type == pygame.FINGERUP:
        hk = _hold_fingers.pop(fid, None)
        if hk is not None:
            pygame.event.post(pygame.event.Event(pygame.KEYUP, key=hk, mod=0, unicode="", scancode=0))
        if fid == _joy["id"]:
            _joy["id"] = None
            _joy["base"] = JOY_HOME
            _joy["cur"] = JOY_HOME
        _btn_fingers.pop(fid, None)
        if fid == _atk["id"]:
            _latch["touch"] = 0 if BALL and _ball["drag"] and _atk_code() == 1 else _atk_code()      # 슛: 끌었다가 가운데로 되돌리면 취소
            _ball["drag"] = False
            _atk["id"] = None
        if fid == _sk["id"]:
            _cast[_sk["slot"]] = _sk_touch_value()
            _cast_at[_sk["slot"]] = time.time()
            _sk["id"] = None


def _joy_bits():
    if _joy["id"] is None:
        return 0
    bx, by = _joy["base"]
    cx, cy = _joy["cur"]
    dx, dy = cx - bx, cy - by
    mag = math.hypot(dx, dy)
    if mag < JOY_R * 0.28:
        return 0
    bits = 0
    if dx > mag * 0.38: bits |= B_RIGHT
    if dx < -mag * 0.38: bits |= B_LEFT
    if dy > mag * 0.38: bits |= B_DOWN
    if dy < -mag * 0.38: bits |= B_UP
    return bits


def _touch_bits():
    bits = _joy_bits()
    for name in set(_btn_fingers.values()):
        if name in ("q", "e"):
            continue                          # 스킬은 놓을 때 발동 (cast_values)
        if CD is not None:
            info = CD.get(name, 0)
            if info is None or (info != 0 and not info[2]):
                continue                      # 쿨타임 중/없는 스킬은 눌려도 무시 (준비되면 꾹 누르고 있던 게 바로 나감)
        bits |= BUTTONS[name][3]
    return bits


def move_dir():
    """지금 조이스틱이 실제로 움직이는 방향 (정규화, 없으면 None)"""
    b = _joy_bits()
    dx = (1 if b & B_RIGHT else 0) - (1 if b & B_LEFT else 0)
    dy = (1 if b & B_DOWN else 0) - (1 if b & B_UP else 0)
    if dx == 0 and dy == 0:
        return None
    m = math.hypot(dx, dy)
    return (dx / m, dy / m)


def get_local_bits():
    """이 기기의 현재 입력(터치 + 물리 키보드)을 비트로."""
    bits = _touch_bits() if in_match else 0
    try:
        k = (_orig_get_pressed or pygame.key.get_pressed)()
        K = pygame
        if k[K.K_w] or k[K.K_UP]: bits |= B_UP
        if k[K.K_s] or k[K.K_DOWN]: bits |= B_DOWN
        if k[K.K_a] or k[K.K_LEFT]: bits |= B_LEFT
        if k[K.K_d] or k[K.K_RIGHT]: bits |= B_RIGHT
        if k[K.K_f]: bits |= B_BLINK
        if k[K.K_x]: bits |= B_SLIDE
    except Exception:
        pass
    return bits


# ----------------------------------------------------------------------------
# 키 상태 / 이벤트 가로채기
# ----------------------------------------------------------------------------
class _Keys:
    def __init__(self, real, extra):
        self.real, self.extra = real, extra

    def __getitem__(self, k):
        return k in self.extra or bool(self.real[k])


def _virtual_p1_keys():
    K = pygame
    bits = _touch_bits()
    s = set()
    if bits & B_UP: s.add(K.K_w)
    if bits & B_DOWN: s.add(K.K_s)
    if bits & B_LEFT: s.add(K.K_a)
    if bits & B_RIGHT: s.add(K.K_d)
    if bits & B_BLINK: s.add(K.K_f)
    if bits & B_Q: s.add(K.K_q)
    if bits & B_E: s.add(K.K_e)
    if bits & B_SLIDE: s.add(K.K_x)
    return s


def _get_pressed():
    real = _orig_get_pressed()
    if OVERAL_ACTIVE():
        return _Keys(real, _virtual_p1_keys())
    if _hold_fingers:
        return _Keys(real, set(_hold_fingers.values()))
    return real


def OVERAL_ACTIVE():
    return OVERLAY and in_match


def _filter_events(evs):
    out = []
    for e in evs:
        t = e.type
        if in_match:
            if t == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 0) == 1 and not (ANDROID or OVERLAY):
                _latch["mouse"] = True
            elif t == pygame.KEYDOWN and getattr(e, "key", None) == pygame.K_SPACE:
                _latch["key"] = True
            if t in (pygame.KEYDOWN, pygame.KEYUP):
                _skill_key(e, t == pygame.KEYDOWN)
            elif t == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 0) == 3:
                _skey.clear()                         # 우클릭 = 조준 취소
                if BALL and _ball["mouse"]:
                    _ball["stale"], _ball["mouse"] = True, False
        else:
            _skey.clear()
        if t in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
            if OVERLAY:
                _finger(e)
            continue
        if OVERLAY and t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            if time.time() < _swallow[0]:
                continue
            if not in_match:
                if t == pygame.MOUSEBUTTONDOWN:
                    _drag["y"], _drag["acc"] = e.pos[1], 0.0
                elif t == pygame.MOUSEBUTTONUP:
                    _drag["y"] = None
                elif t == pygame.MOUSEMOTION and _drag["y"] is not None and e.buttons[0]:
                    _drag["acc"] += e.pos[1] - _drag["y"]
                    _drag["y"] = e.pos[1]
                    while abs(_drag["acc"]) >= 60:
                        st = 1 if _drag["acc"] > 0 else -1
                        _drag["acc"] -= 60 * st
                        out.append(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=st, flipped=False,
                                                      precise_x=0.0, precise_y=float(st), which=0))
        if _BAR_OX and t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            d = dict(e.__dict__)
            d["pos"] = (e.pos[0] - _BAR_OX, e.pos[1])
            e = pygame.event.Event(t, d)
        if _VIRT and t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            d = dict(e.__dict__)
            d["pos"] = _px_to_logical(*e.pos)
            if "rel" in d:
                d["rel"] = (int(e.rel[0] / _geom["sc"]), int(e.rel[1] / _geom["sc"]))
            e = pygame.event.Event(t, d)
        if t == pygame.KEYDOWN and ON_F11[0] is not None and (e.key == pygame.K_F11 or (e.key == pygame.K_RETURN and getattr(e, "mod", 0) & pygame.KMOD_ALT)):
            ON_F11[0]()
            continue
        if t in (pygame.KEYDOWN, pygame.KEYUP) and getattr(e, "key", None) == getattr(pygame, "K_AC_BACK", -1):
            e = pygame.event.Event(t, key=pygame.K_ESCAPE, mod=0, unicode="", scancode=0)
        out.append(e)
    return out


# ----------------------------------------------------------------------------
# 오버레이 그리기
# ----------------------------------------------------------------------------
def draw_icon(surf, kind, cx, cy, s, col=(255, 255, 255), dim=False):
    """스킬 종류 아이콘: attack 공격 · aoe 범위폭발 · heal 회복 · shield 방어 · move 이동 · buff 강화 · trap 설치 · summon 소환 · cc 제어 · ult 변신/궁"""
    w = max(3, int(s * 0.15))
    a = 140 if dim else 255
    c = (col[0], col[1], col[2])
    ol = (0, 0, 0)
    def L(p, q, ww=w):
        pygame.draw.line(surf, ol, p, q, ww + 3)
        pygame.draw.line(surf, c, p, q, ww)
    def P(pts, fill=True):
        pygame.draw.polygon(surf, ol, pts, 0 if not fill else 0)
        pygame.draw.polygon(surf, c, [(x + 0, y + 0) for x, y in pts], 0 if fill else w)
    if kind == "attack":                                   # 칼
        L((cx - s, cy + s), (cx + s * 0.75, cy - s * 0.75), w + 1)
        L((cx - s * 0.55, cy + s * 0.05), (cx + s * 0.05, cy + s * 0.65), w)
        L((cx - s, cy + s), (cx - s * 0.75, cy + s * 0.75), w + 2)
    elif kind == "aoe":                                    # 폭발
        pts = []
        for i in range(16):
            ang = i * math.pi / 8
            rr = s if i % 2 == 0 else s * 0.5
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
        pygame.draw.polygon(surf, ol, [(x, y) for x, y in pts], 0)
        pygame.draw.polygon(surf, c, [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.86) for x, y in pts], 0)
    elif kind == "heal":                                   # 십자(회복)
        c = (110, 255, 150)
        pygame.draw.rect(surf, ol, (cx - s * 0.36 - 2, cy - s - 2, s * 0.72 + 4, s * 2 + 4), border_radius=4)
        pygame.draw.rect(surf, ol, (cx - s - 2, cy - s * 0.36 - 2, s * 2 + 4, s * 0.72 + 4), border_radius=4)
        pygame.draw.rect(surf, c, (cx - s * 0.36, cy - s, s * 0.72, s * 2), border_radius=3)
        pygame.draw.rect(surf, c, (cx - s, cy - s * 0.36, s * 2, s * 0.72), border_radius=3)
    elif kind == "shield":                                 # 방패
        pts = [(cx - s * 0.85, cy - s * 0.8), (cx + s * 0.85, cy - s * 0.8), (cx + s * 0.85, cy + s * 0.1), (cx, cy + s), (cx - s * 0.85, cy + s * 0.1)]
        pygame.draw.polygon(surf, ol, [(cx + (x - cx) * 1.12, cy + (y - cy) * 1.12) for x, y in pts], 0)
        pygame.draw.polygon(surf, (120, 200, 255), pts, 0)
        pygame.draw.line(surf, (255, 255, 255), (cx, cy - s * 0.7), (cx, cy + s * 0.65), max(2, w - 1))
    elif kind == "move":                                   # 이동(겹화살)
        for dxo in (-s * 0.55, s * 0.15):
            L((cx + dxo - s * 0.1, cy - s * 0.8), (cx + dxo + s * 0.6, cy), w)
            L((cx + dxo - s * 0.1, cy + s * 0.8), (cx + dxo + s * 0.6, cy), w)
        L((cx - s, cy), (cx - s * 0.3, cy), w - 1)
    elif kind == "buff":                                   # 강화(위 화살)
        c = (255, 225, 110)
        pts = [(cx, cy - s), (cx + s * 0.85, cy + s * 0.05), (cx + s * 0.3, cy + s * 0.05), (cx + s * 0.3, cy + s), (cx - s * 0.3, cy + s), (cx - s * 0.3, cy + s * 0.05), (cx - s * 0.85, cy + s * 0.05)]
        pygame.draw.polygon(surf, ol, [(cx + (x - cx) * 1.14, cy + (y - cy) * 1.14) for x, y in pts], 0)
        pygame.draw.polygon(surf, c, pts, 0)
    elif kind == "trap":                                   # 설치(가시)
        for i in range(3):
            x0 = cx - s * 0.9 + i * s * 0.9
            pts = [(x0 - s * 0.45, cy + s * 0.85), (x0, cy - s * 0.85), (x0 + s * 0.45, cy + s * 0.85)]
            pygame.draw.polygon(surf, ol, [(x0 + (x - x0) * 1.2, cy + (y - cy) * 1.1) for x, y in pts], 0)
            pygame.draw.polygon(surf, c, pts, 0)
    elif kind == "summon":                                 # 소환(작은 셋)
        for (ox, oy) in ((0, -s * 0.5), (-s * 0.6, s * 0.5), (s * 0.6, s * 0.5)):
            pygame.draw.circle(surf, ol, (int(cx + ox), int(cy + oy)), int(s * 0.5) + 2)
            pygame.draw.circle(surf, c, (int(cx + ox), int(cy + oy)), int(s * 0.5))
    elif kind == "skull":                                  # 자멸/처형: 해골
        pygame.draw.circle(surf, ol, (int(cx), int(cy - s * 0.15)), int(s * 0.85) + 2)
        pygame.draw.circle(surf, (235, 235, 240), (int(cx), int(cy - s * 0.15)), int(s * 0.85))
        pygame.draw.rect(surf, ol, (cx - s * 0.45 - 2, cy + s * 0.35 - 2, s * 0.9 + 4, s * 0.6 + 4), border_radius=3)
        pygame.draw.rect(surf, (235, 235, 240), (cx - s * 0.45, cy + s * 0.35, s * 0.9, s * 0.6), border_radius=3)
        for ex in (-0.35, 0.35):
            pygame.draw.circle(surf, (30, 30, 40), (int(cx + s * ex), int(cy - s * 0.15)), max(2, int(s * 0.24)))
    elif kind == "gas":                                    # 자기장: 독구름
        for (ox, oy, rr) in ((-0.5, 0.1, 0.5), (0.1, -0.25, 0.62), (0.55, 0.15, 0.45), (0.0, 0.3, 0.5)):
            pygame.draw.circle(surf, ol, (int(cx + s * ox), int(cy + s * oy)), int(s * rr) + 2)
        for (ox, oy, rr) in ((-0.5, 0.1, 0.5), (0.1, -0.25, 0.62), (0.55, 0.15, 0.45), (0.0, 0.3, 0.5)):
            pygame.draw.circle(surf, (190, 90, 255), (int(cx + s * ox), int(cy + s * oy)), int(s * rr))
    elif kind == "shot":                                   # 사격: 과녁 + 십자선
        pygame.draw.circle(surf, ol, (int(cx), int(cy)), int(s) + 2)
        pygame.draw.circle(surf, c, (int(cx), int(cy)), int(s), w)
        pygame.draw.circle(surf, c, (int(cx), int(cy)), int(s * 0.45), max(2, w - 1))
        L((cx - s * 1.25, cy), (cx - s * 0.5, cy), w - 1)
        L((cx + s * 0.5, cy), (cx + s * 1.25, cy), w - 1)
        L((cx, cy - s * 1.25), (cx, cy - s * 0.5), w - 1)
        L((cx, cy + s * 0.5), (cx, cy + s * 1.25), w - 1)
    elif kind == "blink":                                  # 순간이동: 점선 원 + 화살
        for i in range(8):
            a0 = i * math.pi / 4
            pygame.draw.circle(surf, ol, (int(cx + math.cos(a0) * s), int(cy + math.sin(a0) * s)), w + 2)
            pygame.draw.circle(surf, (200, 150, 255), (int(cx + math.cos(a0) * s), int(cy + math.sin(a0) * s)), w)
        pygame.draw.circle(surf, ol, (int(cx), int(cy)), int(s * 0.38) + 2)
        pygame.draw.circle(surf, (255, 255, 255), (int(cx), int(cy)), int(s * 0.38))
    elif kind == "stun":                                   # 기절: 번개
        c = (255, 235, 90)
        pts = [(cx + s * 0.2, cy - s), (cx - s * 0.65, cy + s * 0.1), (cx - s * 0.05, cy + s * 0.1), (cx - s * 0.25, cy + s), (cx + s * 0.7, cy - s * 0.15), (cx + s * 0.1, cy - s * 0.15)]
        pygame.draw.polygon(surf, ol, [(cx + (x - cx) * 1.18, cy + (y - cy) * 1.1) for x, y in pts], 0)
        pygame.draw.polygon(surf, c, pts, 0)
    elif kind == "pull":                                   # 끌기: 안쪽으로 향하는 화살
        c = (255, 170, 200)
        for sx_ in (-1, 1):
            L((cx + sx_ * s, cy), (cx + sx_ * s * 0.2, cy), w)
            L((cx + sx_ * s * 0.2, cy), (cx + sx_ * s * 0.55, cy - s * 0.35), w - 1)
            L((cx + sx_ * s * 0.2, cy), (cx + sx_ * s * 0.55, cy + s * 0.35), w - 1)
    elif kind == "invis":                                  # 은신: 점선 사람 모양
        c = (190, 190, 210)
        pygame.draw.circle(surf, ol, (int(cx), int(cy - s * 0.5)), int(s * 0.42) + 2)
        pygame.draw.circle(surf, c, (int(cx), int(cy - s * 0.5)), int(s * 0.42), max(2, w - 1))
        pygame.draw.arc(surf, ol, (cx - s * 0.85, cy - s * 0.05, s * 1.7, s * 1.5), 0, math.pi, w + 3)
        pygame.draw.arc(surf, c, (cx - s * 0.85, cy - s * 0.05, s * 1.7, s * 1.5), 0, math.pi, max(2, w - 1))
    elif kind == "kick":                                   # 유준볼 슛: 축구공 + 속도선
        for i, oy in enumerate((-0.45, 0.05, 0.55)):
            L((cx - s * 1.15, cy + s * oy), (cx - s * (0.72 if i != 1 else 0.55), cy + s * oy), w - 1)
        bx, rr = cx + s * 0.28, s * 0.82
        pygame.draw.circle(surf, ol, (int(bx), int(cy)), int(rr) + 3)
        pygame.draw.circle(surf, (245, 248, 255), (int(bx), int(cy)), int(rr))
        for i in range(6):
            ang = -math.pi / 2 + i * math.tau / 5
            qx, qy, qr = (bx, cy, rr * 0.36) if i == 5 else (bx + math.cos(ang) * rr * 0.80, cy + math.sin(ang) * rr * 0.80, rr * 0.22)
            pygame.draw.polygon(surf, (34, 40, 62), [(qx + math.cos(-math.pi / 2 + k * math.tau / 5) * qr, qy + math.sin(-math.pi / 2 + k * math.tau / 5) * qr) for k in range(5)])
    elif kind == "cc":                                     # 제어(눈꽃)
        c = (170, 235, 255)
        for i in range(3):
            ang = i * math.pi / 3
            L((cx - math.cos(ang) * s, cy - math.sin(ang) * s), (cx + math.cos(ang) * s, cy + math.sin(ang) * s), w)
    else:                                                  # ult / 기타: 별
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = s if i % 2 == 0 else s * 0.45
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
        pygame.draw.polygon(surf, ol, [(cx + (x - cx) * 1.15, cy + (y - cy) * 1.15) for x, y in pts], 0)
        pygame.draw.polygon(surf, (255, 215, 90), pts, 0)


def _sprite(kind, r=0, label="", color=(255, 255, 255), size=0, icon=""):
    key = (kind, r, label, color, size, icon)
    s = _sprites.get(key)
    if s is not None:
        return s
    f = _sysfont(None, (44 if len(label) <= 2 else 28) if kind != "top" else 30)
    import glassui as G
    if kind in ("btn", "btn_dn"):                          # 2.5D 유리 버튼 (btn_dn = 눌려서 내려간 모양)
        dn = kind == "btn_dn"
        s = pygame.Surface((r * 2 + 4, r * 2 + 14), pygame.SRCALPHA)
        oy = 6 if dn else 0
        s.blit(G.slab(r * 2, r * 2, color, 150 if not dn else 205, r, 3 if dn else 9, (255, 255, 255), (255, 255, 255) if dn else None), (2, 2 + oy))
        if icon:
            draw_icon(s, icon, r + 2, r + 2 + oy - int(r * 0.16), r * 0.42, (255, 255, 255))
            f2 = _sysfont(None, 28, True)
            kr = KIND_KR.get(icon, "")
            t, d = f2.render(kr, True, (255, 255, 255)), f2.render(kr, True, (10, 14, 34))
            s.blit(d, (r + 2 - t.get_width() // 2, r + 4 + oy + int(r * 0.42)))
            s.blit(t, (r + 2 - t.get_width() // 2, r + 2 + oy + int(r * 0.42)))
            f3 = _sysfont(None, 26, True)
            t3 = f3.render(label, True, (255, 255, 255))
            s.blit(G.slab(36, 36, (24, 30, 62), 235, 18, 3), (int(r * 0.38) - 18, int(r * 0.38) - 18 + oy))
            s.blit(t3, (int(r * 0.38) - t3.get_width() // 2, int(r * 0.38) + oy - t3.get_height() // 2))
        else:
            t = f.render(label, True, (255, 255, 255))
            s.blit(t, (r + 2 - t.get_width() // 2, r + 2 + oy - t.get_height() // 2))
    elif kind == "btn_off":
        s = pygame.Surface((r * 2 + 4, r * 2 + 14), pygame.SRCALPHA)
        s.blit(G.slab(r * 2, r * 2, (22, 26, 46), 188, r, 5, (150, 160, 200)), (2, 2 + 4))
        if icon and color != (90, 90, 100):
            draw_icon(s, icon, r + 2, r + 6 - int(r * 0.5), r * 0.26, (190, 196, 220), True)
            f2 = _sysfont(None, 26, True)
            t = f2.render(KIND_KR.get(icon, "") or label, True, (160, 168, 196))
            s.blit(t, (r + 2 - t.get_width() // 2, r + 4 + int(r * 0.42)))
        elif label:
            t = f.render(label, True, (150, 156, 180))
            s.blit(t, (r + 2 - t.get_width() // 2, r + 4 - t.get_height() // 2 - (0 if color == (90, 90, 100) else r // 2 + 14)))
    elif kind == "joy_base":
        s = pygame.Surface((JOY_R * 2 + 4, JOY_R * 2 + 4), pygame.SRCALPHA)
        c0 = (JOY_R + 2, JOY_R + 2)
        pygame.draw.circle(s, (10, 14, 34, 96), c0, JOY_R)
        for i in range(10):                                # 안쪽으로 파인 그릇처럼
            pygame.draw.circle(s, (120, 160, 255, 8 + i * 5), c0, JOY_R - i * 3, 3)
        pygame.draw.circle(s, (210, 224, 255, 170), c0, JOY_R, 3)
        for k in range(4):
            a_ = k * math.pi / 2
            x_, y_ = c0[0] + math.cos(a_) * JOY_R * 0.78, c0[1] + math.sin(a_) * JOY_R * 0.78
            n_ = (math.cos(a_) * 10, math.sin(a_) * 10)
            pygame.draw.polygon(s, (225, 234, 255, 150), [(x_ + n_[0], y_ + n_[1]), (x_ - n_[0] * 0.4 - n_[1], y_ - n_[1] * 0.4 + n_[0]), (x_ - n_[0] * 0.4 + n_[1], y_ - n_[1] * 0.4 - n_[0])])
    elif kind == "joy_knob":
        s = pygame.Surface((100, 110), pygame.SRCALPHA)
        s.blit(G.slab(98, 98, (96, 132, 236), 232, 49, 9), (1, 1))
        pygame.draw.circle(s, (255, 255, 255, 60), (50, 50), 26, 3)
    elif kind == "top":
        s = pygame.Surface((84, 72), pygame.SRCALPHA)
        s.blit(G.slab(84, 64, (36, 46, 92), 178, 16, 6), (0, 0))
        t, d = f.render(label, True, (255, 255, 255)), f.render(label, True, (10, 14, 34))
        s.blit(d, (42 - t.get_width() // 2, 33 - t.get_height() // 2 + 2))
        s.blit(t, (42 - t.get_width() // 2, 33 - t.get_height() // 2))
    try:
        _al = float(LAYOUT.get("alpha", 1.0))
        if _al < 0.999 and kind in ("btn", "btn_dn", "btn_off", "joy_base", "joy_knob"):
            s.set_alpha(max(30, int(255 * _al)))
    except Exception:
        pass
    _sprites[key] = s
    return s


HINT = {}              # 버튼 위에 띄우는 사용 불가 이유 {'q': '거리 밖'}
_hint_cache = {}


def _draw_hints(surf, dx):
    for name, msg in HINT.items():
        b = BUTTONS.get(name)
        if not b:
            continue
        cx, cy, r = b[0] + dx, b[1], b[2]
        pygame.draw.circle(surf, (255, 60, 60), (cx, cy), r + 4, 6)
        t = _hint_cache.get(msg)
        if t is None:
            f = _sysfont(None, 30, True)
            a_, o_ = f.render(msg, True, (255, 255, 255)), pygame.Surface((1, 1))
            t = pygame.Surface((a_.get_width() + 18, a_.get_height() + 6), pygame.SRCALPHA)
            pygame.draw.rect(t, (200, 30, 40, 235), t.get_rect(), border_radius=12)
            t.blit(a_, (9, 3))
            _hint_cache[msg] = t
        surf.blit(t, (cx - t.get_width() // 2, cy + r - t.get_height() + 8))


def draw_overlay(surf, dx=0):
    if surf is None:
        return
    for name, (rect, label, _k) in TOP_BTNS.items():
        surf.blit(_sprite("top", label=label), (rect.x + dx, rect.y))
    if not in_match:
        for name, (rect, label, _k) in MENU_BTNS.items():
            surf.blit(_sprite("top", label=label), (rect.x + dx, rect.y))
        for name, (rect, label, _k, _h) in LEFT_BTNS.items():
            surf.blit(_sprite("top", label=label), (rect.x + dx, rect.y))
        return
    for _n in ("search", "map"):
        if _n in LEFT_BTNS:
            _sr, _sl = LEFT_BTNS[_n][0], LEFT_BTNS[_n][1]
            surf.blit(_sprite("top", label=_sl), (_sr.x + dx, _sr.y))
    bx, by = _joy["base"]
    base = _sprite("joy_base")
    surf.blit(base, (bx - JOY_R - 2 + dx, by - JOY_R - 2))
    kx, ky = _joy["cur"]
    d = math.hypot(kx - bx, ky - by)
    if d > JOY_R:
        kx, ky = bx + (kx - bx) * JOY_R / d, by + (ky - by) * JOY_R / d
    surf.blit(_sprite("joy_knob"), (kx - 50 + dx, ky - 50))
    active = set(_btn_fingers.values())
    now = time.time()
    if _atk["id"] is not None and "atk" in BUTTONS:          # 끌어서 조준: 버튼 위에 손잡이
        cx, cy = BUTTONS["atk"][0], BUTTONS["atk"][1]
        kx, ky = _atk["cur"]
        d = math.hypot(kx - cx, ky - cy)
        if d > 150:
            kx, ky = cx + (kx - cx) * 150 / d, cy + (ky - cy) * 150 / d
    for name, (cx, cy, r, _bit, label, col) in BUTTONS.items():
        info = CD.get(name, 0) if CD is not None else 0
        if name == "s" and not info:
            continue
        if BALL:
            if name != "atk":
                continue
            label, col = "슛", (60, 185, 110)
            surf.blit(_sprite("btn_dn" if name in active else "btn", r, label, col, 0, "kick"), (cx - r - 2 + dx, cy - r - 2))
            pr = r + 7 + int(5 * (0.5 + 0.5 * math.sin(now * 7)))
            pygame.draw.circle(surf, (200, 255, 210), (cx + dx, cy), pr, 4)
            if name in active:
                pygame.draw.circle(surf, (255, 255, 255), (cx + dx, cy), 150, 3)
            continue
        dn_ = name in active and (info == 0 or (info and info[2]))
        if info is None:                                   # 이 브롤러에겐 없는 스킬
            surf.blit(_sprite("btn_off", r, label, (90, 90, 100)), (cx - r - 2 + dx, cy - r - 2))
            continue
        if info != 0 and not info[2]:                      # 쿨타임 중: 어둡게 + 돌아가는 게이지 + 남은 초
            rem, tot = info[0], max(0.1, info[1])
            surf.blit(_sprite("btn_off", r, label, col, 0, ICON.get(name, "")), (cx - r - 2 + dx, cy - r - 2))
            fr = max(0.0, min(1.0, 1.0 - rem / tot))
            rect = pygame.Rect(cx - r + dx, cy - r, r * 2, r * 2)
            if fr > 0.01:
                pygame.draw.arc(surf, (255, 255, 255), rect, math.pi / 2, math.pi / 2 + fr * 2 * math.pi, 7)
            txt = ("%.1f" % rem) if rem < 10 else str(int(rem + 0.99))
            tf = _sysfont(None, 54 if name != "f" else 46, True)
            ts = tf.render(txt, True, (255, 255, 255))
            if rem > 0.05:
                surf.blit(ts, (cx - ts.get_width() // 2 + dx, cy - ts.get_height() // 2))
            continue
        surf.blit(_sprite("btn_dn" if dn_ else "btn", r, label, col, 0, ICON.get(name, "")), (cx - r - 2 + dx, cy - r - 2))
        if info != 0 and name not in active:               # 준비됨: 테두리 반짝
            pr = r + 6 + int(4 * (0.5 + 0.5 * math.sin(now * 6)))
            pygame.draw.circle(surf, (255, 255, 255, 0) if False else (255, 255, 200), (cx + dx, cy), pr, 3)

    if _atk["id"] is not None:
        surf.blit(_sprite("joy_knob"), (kx - 50 + dx, ky - 50))
    if _sk["id"] is not None:
        cx, cy = BUTTONS[_sk["slot"]][0], BUTTONS[_sk["slot"]][1]
        sx, sy = _sk["cur"]
        d = math.hypot(sx - cx, sy - cy)
        if d > 150:
            sx, sy = cx + (sx - cx) * 150 / d, cy + (sy - cy) * 150 / d
        pygame.draw.circle(surf, (255, 255, 255), (cx + dx, cy), 150, 3)
        surf.blit(_sprite("joy_knob"), (sx - 50 + dx, sy - 50))
    if in_match:
        _draw_hints(surf, dx)


# ----------------------------------------------------------------------------
# 설치
# ----------------------------------------------------------------------------


def install_early():
    global _orig_get_pressed
    _install_fonts()
    _orig_get_pressed = pygame.key.get_pressed
    pygame.key.get_pressed = _get_pressed

    _oget, _opoll = pygame.event.get, pygame.event.poll

    def get(*a, **k):
        return _filter_events(_oget(*a, **k))

    def poll():
        while True:
            e = _opoll()
            if e.type == pygame.NOEVENT:
                return e
            r = _filter_events([e])
            if r:
                return r[0]

    pygame.event.get = get
    pygame.event.poll = poll

    global _VIRT
    use_virt = os.environ.get("BS_VIRT") == "1"
    _oflip = pygame.display.flip

    if not use_virt:
        def flip():
            if OVERLAY:
                try:
                    if _BAR_OX and _REAL[0] is not None:
                        _r = _REAL[0]
                        if SIDE[1]:                       # 경기 화면이 양옆까지 이미 그림
                            SIDE[1] = False
                        elif SIDE[0] is not None and not in_match:
                            _r.blit(SIDE[0][0], (0, 0))
                            _r.blit(SIDE[0][1], (_BAR_OX + W, 0))
                        else:
                            _r.fill((12, 16, 32), (0, 0, _BAR_OX, _r.get_height()))
                            _r.fill((12, 16, 32), (_BAR_OX + W, 0, _r.get_width() - _BAR_OX - W, _r.get_height()))
                        draw_overlay(_r, _BAR_OX)
                    else:
                        draw_overlay(pygame.display.get_surface())
                except Exception:
                    pass
            _oflip()

        pygame.display.flip = flip
        if ANDROID or os.environ.get("BS_ASPECT"):
            # GPU 스케일링(SDL 렌더러) + 기기 화면비에 맞춘 논리 해상도(검은 띠 없음).
            # 게임은 가운데 1980x1080 서브서피스에 그리고, 양옆 여백은 배경색으로 채운다.
            _osm = pygame.display.set_mode
            st = {"sub": None, "real": None}

            def _aspect():
                try:
                    if os.environ.get("BS_ASPECT"):
                        return float(os.environ["BS_ASPECT"])
                    pygame.display.init()
                    dw, dh = pygame.display.get_desktop_sizes()[0]
                    if dw > 0 and dh > 0:
                        return max(dw, dh) / float(min(dw, dh))
                except Exception:
                    pass
                return W / float(H)

            def _set_mode(size=(0, 0), flags=0, *a, **k):
                global _BAR_OX
                vw = int(min(2600, max(W, round(H * _aspect()))))
                vw += vw & 1
                try:
                    k.pop("vsync", None)
                    try:
                        real = _osm((vw, H), pygame.SCALED | pygame.FULLSCREEN if ANDROID else pygame.SCALED, vsync=0, *a, **k)
                    except Exception:
                        real = _osm((vw, H), pygame.SCALED | pygame.FULLSCREEN if ANDROID else pygame.SCALED, *a, **k)
                except Exception:
                    real = _osm((W, H), 0)
                    vw = W
                if vw > W:
                    ox = (vw - W) // 2
                    real.fill((12, 16, 32))
                    sub = real.subsurface((ox, 0, W, H))
                    st["real"], st["sub"] = real, sub
                    _REAL[0] = real
                    _BAR_OX = ox
                    _geom.update(ww=vw, wh=H, sc=1.0, ox=float(ox), oy=0.0)
                    if not st.get("shifted"):
                        st["shifted"] = True
                        _shift_controls(ox)
                    return sub
                st["real"], st["sub"] = real, real
                return real

            pygame.display.set_mode = _set_mode
            _ogs = pygame.display.get_surface
            pygame.display.get_surface = lambda: st["sub"] if st["sub"] is not None else _ogs()
            _omp = pygame.mouse.get_pos
            pygame.mouse.get_pos = lambda: (_omp()[0] - _BAR_OX, _omp()[1])
        if os.environ.get("BS_PRESET") == "1":
            pygame.display.init()
            pygame.display.set_mode((W, H))
        return

    # ---- 가상 화면 방식: 진짜 창은 기기 해상도, 게임은 1980x1080 서피스에 그린다 ----
    pygame.display.init()
    try:
        real = pygame.display.set_mode((0, 0), pygame.FULLSCREEN if ANDROID else 0) if ANDROID else pygame.display.set_mode((1280, 720))
    except Exception:
        real = pygame.display.set_mode((1280, 720))
    virt = pygame.Surface((W, H)).convert()
    _VIRT = True
    st = {"dest": None, "size": None}

    def _present():
        rw, rh = real.get_size()
        if st["size"] != (rw, rh):
            _calc_geom(rw, rh)
            g = _geom
            dw, dh = max(1, int(W * g["sc"])), max(1, int(H * g["sc"]))
            real.fill((0, 0, 0))
            st["dest"] = real.subsurface(pygame.Rect(int(g["ox"]), int(g["oy"]), dw, dh))
            st["size"] = (rw, rh)
        if OVERLAY:
            try:
                draw_overlay(virt)
            except Exception:
                pass
        if st["dest"].get_size() == (W, H):
            st["dest"].blit(virt, (0, 0))
        else:
            pygame.transform.scale(virt, st["dest"].get_size(), st["dest"])
        _oflip()

    def set_mode(*a, **k):
        return virt

    def get_pos():
        x, y = _omouse_pos()
        return _px_to_logical(x, y)

    _omouse_pos = pygame.mouse.get_pos
    pygame.mouse.get_pos = get_pos
    pygame.display.set_mode = set_mode
    pygame.display.get_surface = lambda: virt
    pygame.display.flip = _present
    pygame.display.update = lambda *a, **k: _present()
    _calc_geom(*real.get_size())


_VIRT = False
_BAR_OX = 0
_REAL = [None]
