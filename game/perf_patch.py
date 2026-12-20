# -*- coding: utf-8 -*-
# ================= 36. 인게임 성능 (모바일 프레임) =================
# apply_patches.py 에서 touch_patch.py 다음에 exec 된다 (rep / src 공유)

# ---- 36-1. 모듈 헬퍼: SDL 내장 스케일러(NEON/SSE)로 카메라 확대 ----
rep("class World:\n", r'''import time as _bs_time
try:
    import pygame.gfxdraw as _GFX
except Exception:
    _GFX = None

_SDLZ = {"tried": False, "lib": None, "R": None, "w": {}}


def _sdlz_lib():
    """안드로이드: libSDL2.so 의 SDL_SoftStretchLinear (NEON 쌍선형) 를 ctypes 로 쓴다. 실패하면 None."""
    if _SDLZ["tried"]:
        return _SDLZ["lib"]
    _SDLZ["tried"] = True
    if os.environ.get("BS_NO_SDLZOOM") == "1":
        return None
    try:
        import ctypes
        import glob
        cands = ["libSDL2.so"] if TOUCHUI.ANDROID else []
        _pd = os.path.dirname(pygame.__file__)
        cands += glob.glob(os.path.join(_pd, "SDL2.dll"))
        cands += glob.glob(os.path.join(_pd, "..", "pygame.libs", "libSDL2-2*.so*"))
        cands += glob.glob(os.path.join(_pd, ".dylibs", "libSDL2*.dylib"))
        L = None
        for c in cands:
            try:
                L = ctypes.CDLL(c)
                break
            except Exception:
                L = None
        if L is None:
            return None

        class _R(ctypes.Structure):
            _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]
        L.SDL_CreateRGBSurfaceFrom.restype = ctypes.c_void_p
        L.SDL_CreateRGBSurfaceFrom.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                               ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
        L.SDL_FreeSurface.argtypes = [ctypes.c_void_p]
        L.SDL_FreeSurface.restype = None
        for _fn in ("SDL_SoftStretchLinear", "SDL_SoftStretch"):
            _f = getattr(L, _fn)
            _f.argtypes = [ctypes.c_void_p, ctypes.POINTER(_R), ctypes.c_void_p, ctypes.POINTER(_R)]
            _f.restype = ctypes.c_int
        _SDLZ["R"] = _R
        _SDLZ["byref"] = ctypes.byref
        _SDLZ["lib"] = L
    except Exception:
        _SDLZ["lib"] = None
    return _SDLZ["lib"]


def _sdlz_wrap(L, s, slot):
    k = (s._pixels_address, s.get_width(), s.get_height(), s.get_pitch())
    e = _SDLZ["w"].get(slot)
    if e is not None and e[2] is s and e[0] == k:
        return e[1]
    if e is not None:
        _SDLZ["w"].pop(slot, None)
        try:
            L.SDL_FreeSurface(e[1])
        except Exception:
            pass
    m = s.get_masks()
    p = L.SDL_CreateRGBSurfaceFrom(k[0], k[1], k[2], 32, k[3], m[0] & 0xFFFFFFFF, m[1] & 0xFFFFFFFF, m[2] & 0xFFFFFFFF, m[3] & 0xFFFFFFFF)
    if not p:
        return None
    _SDLZ["w"][slot] = (k, p, s)
    return p


_DISC = {"m": {}, "px": 0}


def _bs_disc(r, cr, cg, cb, a):
    """반투명 원 스프라이트 캐시 (알파를 미리 구워 둔 SRCALPHA → SIMD 합성 한 번이면 끝). 페이드 중 알파는 12단위로 묶음."""
    a = max(0, min(255, (int(a) + 6) // 12 * 12))
    k = (r, cr, cg, cb, a)
    m = _DISC["m"]
    s = m.get(k)
    if s is None:
        n = (2 * r + 2) * (2 * r + 2)
        if _DISC["px"] + n > 6000000:          # 약 24MB 넘으면 비움
            m.clear()
            _DISC["px"] = 0
        s = pygame.Surface((2 * r + 2, 2 * r + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (cr, cg, cb, a), (r + 1, r + 1), r)
        m[k] = s
        _DISC["px"] += n
    return s


def _bs_zoom(src, rect, dst, linear):
    """src 의 rect 영역을 dst 전체로 확대. SDL 스케일러(쌍선형/최근접) → 실패하면 pygame 최근접."""
    L = _sdlz_lib()
    if L is not None and src.get_bitsize() == 32 and dst.get_bitsize() == 32 and src.get_masks() == dst.get_masks():
        try:
            ps = _sdlz_wrap(L, src, "src")
            pd = _sdlz_wrap(L, dst, "dst")
            if ps and pd:
                R = _SDLZ["R"]
                br = _SDLZ["byref"]
                fn = L.SDL_SoftStretchLinear if linear else L.SDL_SoftStretch
                if fn(ps, br(R(rect.x, rect.y, rect.w, rect.h)), pd, br(R(0, 0, dst.get_width(), dst.get_height()))) == 0:
                    return True
        except Exception:
            _SDLZ["lib"] = None
    sub = src.subsurface(rect)
    if dst.get_size() == sub.get_size():
        dst.blit(sub, (0, 0))
    else:
        try:
            pygame.transform.scale(sub, dst.get_size(), dst)
        except Exception:
            dst.blit(pygame.transform.scale(sub, dst.get_size()), (0, 0))
    return False


class World:
''')

# ---- 36-2. 카메라 확대: 소프트웨어 smoothscale(ARM 에선 SIMD 없음) 대신 SDL 스케일러 + 화면 흔들림 지원 ----
rep('''    def _cam_apply(self, target):
        # world 버퍼(self._cam_buf)의 보이는 부분만 확대해서 실제 화면에 그린다
        self._cam_buf.set_clip(None)
        src = self._cam_buf.subsurface(self._cam_rect)
        dst = self._real_screen
        import time as _tm
        _t0 = _tm.perf_counter()
        if getattr(self, "_zoom_hq", True):
            big = pygame.transform.smoothscale(src, (WIDTH, HEIGHT))
            dst.blit(big, (0, 0))
            _dt = _tm.perf_counter() - _t0
            self._zoom_avg = getattr(self, "_zoom_avg", _dt) * 0.9 + _dt * 0.1
            if getattr(self, "_zoom_n", 0) > 40 and self._zoom_avg > 0.018:
                self._zoom_hq = False             # 기기가 못 버티면 빠른 방식으로
            self._zoom_n = getattr(self, "_zoom_n", 0) + 1
        elif dst.get_size() == (WIDTH, HEIGHT):
            pygame.transform.scale(src, (WIDTH, HEIGHT), dst)
        else:
            dst.blit(pygame.transform.scale(src, (WIDTH, HEIGHT)), (0, 0))
        self.screen = self._real_screen
''', '''    def _cam_apply(self, target):
        # world 버퍼(self._cam_buf)의 보이는 부분만 확대해서 실제 화면에 그린다 (SDL 내장 스케일러: NEON 쌍선형)
        self._cam_buf.set_clip(None)
        r = self._cam_rect
        if self.time < self.screen_shake_until and self.screen_shake_mag > 0:
            _rem = max(0.0, self.screen_shake_until - self.time)
            _cur = max(1, int(self.screen_shake_mag * min(1.0, _rem / 0.25) / self.CAM_ZOOM))
            r = r.move(random.randint(-_cur, _cur), random.randint(-_cur, _cur)).clamp(self._cam_buf.get_rect())
        import time as _tm
        _t0 = _tm.perf_counter()
        if not hasattr(self, "_zoom_hq"):
            self._zoom_hq = False                 # 처음엔 가벼운 최근접 확대로 시작 (초반 FPS 한 자릿수 방지) → 여유 있으면 나중에 부드러운 확대로 올림
        _hq = self._zoom_hq
        _sdl = _bs_zoom(self._cam_buf, r, self._real_screen, _hq)
        _dt = _tm.perf_counter() - _t0
        self._zoom_avg = getattr(self, "_zoom_avg", _dt) * 0.92 + _dt * 0.08
        self._zoom_n = getattr(self, "_zoom_n", 0) + 1
        if (not _hq) and not getattr(self, "_zoom_up_done", False) and self._zoom_n > 150 and getattr(self, "_draw_ema", 1.0) < 0.0065:
            self._zoom_up_done = True
            self._zoom_hq = True                  # 프레임이 충분히 빠르면 부드러운 확대로
        if _hq and (not _sdl or (self._zoom_n > 50 and getattr(self, "_draw_ema", 0.0) > 0.009 and self._zoom_avg > 0.0012)):
            self._zoom_hq = False                 # 프레임이 빠듯한 기기면 최근접 확대로 (훨씬 가벼움)
        self.screen = self._real_screen
''')

# ---- 36-3. 카메라 모드에선 쓰지도 않는 전체화면 버퍼를 매 프레임 지우지 않는다 ----
rep('''    def draw(self):
        # 내부 버퍼를 먼저 클리어 (흔들림 오프셋으로 인한 미노출 영역 잔상 방지)
        _direct = TOUCHUI.ANDROID and not (self.time < self.screen_shake_until)
''', '''    def draw(self):
        # 내부 버퍼를 먼저 클리어 (흔들림 오프셋으로 인한 미노출 영역 잔상 방지)
        _camT0 = self._cam_target() if TOUCHUI.ANDROID else None
        _direct = TOUCHUI.ANDROID and (_camT0 is not None or not (self.time < self.screen_shake_until))
''')
rep("        _camT = self._cam_target() if TOUCHUI.ANDROID else None\n", "        _camT = _camT0\n")

# ---- 36-4. 스킬 이펙트 / 장판: 임시 투명 서피스(지우기+그리기+합성 3단계) 대신 화면에 바로 반투명 원 + 화면 밖이면 생략 ----
rep('''    def draw_skill_fx(self):
        for fx in self.skill_fx[-26:]:''', '''    def draw_skill_fx(self):
        if _GFX is not None:
            return self._draw_skill_fx_fast()
        for fx in self.skill_fx[-26:]:''')
rep('''    def draw_hazards(self):
        for h in self.hazards:''', '''    def _draw_skill_fx_fast(self):
        scr = self.screen
        cl = scr.get_clip()
        L0, T0, R0, B0 = cl.left, cl.top, cl.right, cl.bottom
        t4 = self.time * 4.0
        _fc, _ac = _GFX.filled_circle, _GFX.aacircle
        for fx in self.skill_fx[-26:]:
            pos, radius, max_r, color, life = fx
            if radius <= 0:
                continue
            if len(color) == 4:
                rgb = (color[0], color[1], color[2])
                ca = int(max(0, min(255, color[3])))
            else:
                rgb = color
                ca = 255
            alpha = int(220 * max(0.0, min(1.0, life)))
            if alpha <= 0:
                continue
            r = int(radius)
            x, y = int(pos.x), int(pos.y)
            if x + r + 4 < L0 or x - r - 4 > R0 or y + r + 4 < T0 or y - r - 4 > B0:
                continue
            a_fill = int(max(0, min(255, (ca * 0.35 + alpha * 0.65) * 0.35)))
            a_edge = int(max(0, min(255, (ca * 0.5 + alpha * 0.5))))
            a_orb = int(max(0, min(255, (ca * 0.3 + alpha * 0.7) * 0.6)))
            cr, cg, cb = rgb[0], rgb[1], rgb[2]
            if a_fill > 0 and r > 0:
                _fc(scr, x, y, r, (cr, cg, cb, a_fill))
            _ac(scr, x, y, r, (cr, cg, cb, a_edge))
            if r > 2:
                _ac(scr, x, y, r - 1, (cr, cg, cb, a_edge))
            _ac(scr, x, y, max(4, int(r * 0.55)), (255, 255, 255, int(alpha * 0.4)))
            for i in range(4):
                ang = t4 + i * 1.5707963
                _fc(scr, x + int(math.cos(ang) * r), y + int(math.sin(ang) * r), 3, (cr, cg, cb, a_orb))

    def draw_hazards(self):
        if _GFX is not None:
            scr = self.screen
            cl = scr.get_clip()
            for h in self.hazards:
                pos, radius, value, team, remaining, color, kind = h[:7]
                alpha = int(120 * max(0.0, min(1.0, remaining)))
                if alpha <= 0:
                    continue
                r = int(radius)
                x, y = int(pos.x), int(pos.y)
                if x + r + 3 < cl.left or x - r - 3 > cl.right or y + r + 3 < cl.top or y - r - 3 > cl.bottom:
                    continue
                if r > 0:
                    if r >= 40:
                        scr.blit(_bs_disc(r, color[0], color[1], color[2], alpha), (x - r - 1, y - r - 1))
                    else:
                        _GFX.filled_circle(scr, x, y, r, (color[0], color[1], color[2], alpha))
                pygame.draw.circle(scr, (80, 180, 255) if team == 0 else (255, 80, 120), (x, y), r, 2)
                if kind == 3:
                    for p in self.players:
                        if not p.alive or p.team == team:
                            continue
                        if (p.pos - pos).length() > radius:
                            continue
                        pygame.draw.line(scr, (255, 220, 220), (x, y), (int(p.pos.x), int(p.pos.y)), 3)
            return
        for h in self.hazards:''')

# ---- 36-5. 이클립스 어둠 / 초코 장판: 매 프레임 전체화면 투명 서피스 생성 제거 ----
rep('''        if getattr(self, 'boss_hunt', False):
            _f = self.get_font(22, True)
            _t = _f.render('보스 사냥 · 막타를 치면 +34점 · 100점이면 승리', True, (255, 220, 160))
            sc.blit(_t, (sc.get_width() // 2 - _t.get_width() // 2, 100))
        _hu = getattr(self, 'human', None)
        if _hu is not None and _hu.alive:
            _dk = now < getattr(self, 'ec_dark_until', 0.0) and getattr(self, 'ec_dark_owner', None) is not _hu
            _bl = now < getattr(_hu, 'ec_blind_until', 0.0)
            if _dk or _bl:
                _ov = pygame.Surface(sc.get_size(), pygame.SRCALPHA)
                _ov.fill((6, 4, 20, 150 if _dk and not _bl else 215))
                pygame.draw.circle(_ov, (0, 0, 0, 0), (int(_hu.pos.x), int(_hu.pos.y)), 190 if _dk and not _bl else 110)
                sc.blit(_ov, (0, 0))
''', '''        _hu = None
        try:
            _hu = self._find_me() if getattr(self, '_cam_on', False) else None
        except Exception:
            _hu = None
        if _hu is None:
            _hu = getattr(self, 'human', None)
        if _hu is not None and _hu.alive:
            _dk = now < getattr(self, 'ec_dark_until', 0.0) and getattr(self, 'ec_dark_owner', None) is not _hu
            _bl = now < getattr(_hu, 'ec_blind_until', 0.0)
            if _dk or _bl:
                _al, _rad = (150, 190) if (_dk and not _bl) else (215, 110)
                self._bs_dark(sc, int(_hu.pos.x), int(_hu.pos.y), _rad, _al)
''')
rep('''                _s = pygame.Surface((_re * 2 + 6, _re * 2 + 6), pygame.SRCALPHA)
                c = (_re + 3, _re + 3)
                pygame.draw.circle(_s, (85, 45, 22, 190), c, _re)''', '''                _ck = getattr(self, '_choco_cache', None)
                if _ck is None:
                    _ck = self._choco_cache = {}
                _s = _ck.get(_re)
                if _s is None:
                    if len(_ck) > 40:
                        _ck.clear()
                    _s = _ck[_re] = pygame.Surface((_re * 2 + 6, _re * 2 + 6), pygame.SRCALPHA)
                else:
                    _s.fill((0, 0, 0, 0))
                c = (_re + 3, _re + 3)
                pygame.draw.circle(_s, (85, 45, 22, 190), c, _re)''')
rep("    def draw_bs_parts(self):\n", '''    def _bs_dark(self, sc, px, py, rad, al):
        """화면 전체를 어둡게 + (px,py) 둘레 rad 만 보이게. 전체화면 투명 서피스 없이: 곱하기 채우기 4장 + 작은 구멍 스프라이트."""
        k = max(0, min(255, 255 - al))
        cache = self.__dict__.setdefault('_dark_cache', {})
        hole = cache.get((rad, al))
        if hole is None:
            hole = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
            hole.fill((0, 0, 0, al))
            pygame.draw.circle(hole, (0, 0, 0, 0), (rad, rad), rad)
            cache[(rad, al)] = hole
        W, H = sc.get_size()
        x0, y0, x1, y1 = px - rad, py - rad, px + rad, py + rad
        mul = (k, k, k)
        if y0 > 0:
            sc.fill(mul, (0, 0, W, y0), special_flags=pygame.BLEND_MULT)
        if y1 < H:
            sc.fill(mul, (0, y1, W, H - y1), special_flags=pygame.BLEND_MULT)
        if x0 > 0:
            sc.fill(mul, (0, max(0, y0), x0, min(H, y1) - max(0, y0)), special_flags=pygame.BLEND_MULT)
        if x1 < W:
            sc.fill(mul, (x1, max(0, y0), W - x1, min(H, y1) - max(0, y0)), special_flags=pygame.BLEND_MULT)
        sc.blit(hole, (x0, y0))

    def draw_bs_parts(self):
''')
# 보스 사냥 안내는 화면 고정 HUD 로 (카메라 확대 안에 그려져 잘리던 문제) + 글자 캐시
rep("    def draw_hud(self):\n        teams = ", '''    def draw_hud(self):
        if getattr(self, 'boss_hunt', False):
            _bt = self.__dict__.get('_boss_hint')
            if _bt is None:
                _bt = self._boss_hint = self.get_font(22, True).render('보스 사냥 · 막타를 치면 +34점 · 100점이면 승리', True, (255, 220, 160))
            self.screen.blit(_bt, (WIDTH // 2 - _bt.get_width() // 2, 100))
        teams = ''')

# ---- 36-6. 그리기 시간 측정 (확대 품질 자동 조절용) ----
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''def _bs_timed_draw(self):
    _t0 = _bs_time.perf_counter()
    try:
        return _World_draw_raw(self)
    finally:
        _d = _bs_time.perf_counter() - _t0
        self._draw_ema = getattr(self, "_draw_ema", _d) * 0.93 + _d * 0.07


_World_draw_raw = World.draw
World.draw = _bs_timed_draw
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ---- 36-7. 대미지 숫자 외곽선: 반지름 안 모든 점(최대 수백 번 합성) 대신 원 둘레 24점 ----
rep('''def fit_text_to_width(font, text, max_width):
    if font.size(text)[0] <= max_width:''', '''_OL_OFFS = {}


def _ol_offsets(th):
    o = _OL_OFFS.get(th)
    if o is None:
        if th <= 2:
            o = [(dx, dy) for dx in range(-th, th + 1) for dy in range(-th, th + 1) if dx * dx + dy * dy <= th * th + 1 and (dx or dy)]
        else:
            s = set()
            for rr, n in ((th, 16), (th * 0.55, 8)):
                for i in range(n):
                    a = i * 6.2831853 / n
                    s.add((int(round(rr * math.cos(a))), int(round(rr * math.sin(a)))))
            s.discard((0, 0))
            o = sorted(s)
        _OL_OFFS[th] = o
    return o


_FIT_MEMO = {}


def fit_text_to_width(font, text, max_width):
    k = (font, text, int(max_width))
    r = _FIT_MEMO.get(k)
    if r is None:
        if len(_FIT_MEMO) > 2000:
            _FIT_MEMO.clear()
        r = _FIT_MEMO[k] = _fit_text_to_width_raw(font, text, max_width)
    return r


def _fit_text_to_width_raw(font, text, max_width):
    if font.size(text)[0] <= max_width:''')
rep('''                for dx in range(-th, th + 1):
                    for dy in range(-th, th + 1):
                        if dx * dx + dy * dy <= th * th + 1 and (dx or dy):
                            srf.blit(ink, (th + 3 + dx, th + 3 + dy))''', '''                for dx, dy in _ol_offsets(th):
                    srf.blit(ink, (th + 3 + dx, th + 3 + dy))''')
rep('''                    for dx in range(-th, th + 1):
                        for dy in range(-th, th + 1):
                            if dx * dx + dy * dy <= th * th + 1 and (dx or dy):
                                srf.blit(ink, (ox + dx, oy + dy))''', '''                    for dx, dy in _ol_offsets(th):
                        srf.blit(ink, (ox + dx, oy + dy))''')

# ---- 36-8. 판 도중 GC 멈춤 줄이기: 판 시작 때 기존 객체를 얼려(gc.freeze) 수집 대상에서 빼고, 판이 끝나면 풀어 준다 ----
rep("""            running = True
            back_to_menu = False
            TOUCHUI.in_match = True
            while running:
                if online_sess is not None:""", """            running = True
            back_to_menu = False
            TOUCHUI.in_match = True
            try:
                import gc as _gc
                _gc.collect()
                _gc.freeze()
            except Exception:
                pass
            while running:
                if online_sess is not None:""")
rep("""                pygame.display.flip()
            
            TOUCHUI.in_match = False
""", """                pygame.display.flip()
            
            TOUCHUI.in_match = False
            try:
                import gc as _gc
                _gc.unfreeze()
            except Exception:
                pass
""")
rep("""        except Exception as game_exc:
            import traceback
            tb_str = traceback.format_exc()
""", """        except Exception as game_exc:
            import traceback
            tb_str = traceback.format_exc()
            try:
                import gc as _gc
                _gc.unfreeze()
            except Exception:
                pass
""")

# ---- 36-9. 캐릭터 체력 숫자·이름의 검은 테두리: 매 프레임 복사+20번 합성 → 미리 합성해 둔 테두리 한 장 ----
import re as _re
_pat = _re.compile(
    r"(?P<ind>[ ]+)(?P<cp>\w+) = (?P<sh>\w+)\.copy\(\); (?P=cp)\.set_alpha\((?P<a>\d+)\)\n"
    r"(?P=ind)for ox in \(-2,-1,0,1,2\):\n"
    r"(?P=ind)    for oy in \(-2,-1,0,1,2\):\n"
    r"(?P=ind)        if ox==0 and oy==0: continue\n"
    r"(?P=ind)        if abs\(ox\)\+abs\(oy\) > 3: continue\n"
    r"(?P=ind)        base_surf\.blit\((?P=cp), \(int\((?P<x>\w+)\+ox\), int\((?P<y>\w+)\+oy\)\)\)\n")
_n_ring = len(_pat.findall(src))
assert _n_ring >= 8, _n_ring
src = _pat.sub(lambda m: "%sbase_surf.blit(_bs_ring(%s, %s), (int(%s) - 2, int(%s) - 2))\n" % (m.group("ind"), m.group("sh"), m.group("a"), m.group("x"), m.group("y")), src)
rep("def _bs_zoom(src, rect, dst, linear):", '''_RING = {}


def _bs_ring(sh, a):
    """그림자 글자(sh)를 둘레 20칸에 깔아 만든 테두리 한 장 (캐시: 원본 서피스가 같으면 재사용)."""
    k = (id(sh), a)
    e = _RING.get(k)
    if e is not None and e[0] is sh:
        return e[1]
    if len(_RING) > 700:
        _RING.clear()
    w, h = sh.get_size()
    out = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
    cp = sh.copy()
    cp.set_alpha(a)
    for ox in (-2, -1, 0, 1, 2):
        for oy in (-2, -1, 0, 1, 2):
            if (ox or oy) and abs(ox) + abs(oy) <= 3:
                out.blit(cp, (2 + ox, 2 + oy))
    _RING[k] = (sh, out)
    return out


def _bs_zoom(src, rect, dst, linear):''')
_pat2 = _re.compile(
    r"(?P<ind>[ ]+)(?P<cp>\w+) = (?P<sh>\w+)\.copy\(\)(?:; |\n(?P=ind))(?P=cp)\.set_alpha\((?P<a>\w+)\)\n"
    r"(?P=ind)for ox in \(-2, ?-1, ?0, ?1, ?2\):\n"
    r"(?P=ind)    for oy in \(-2, ?-1, ?0, ?1, ?2\):\n"
    r"(?P=ind)        if ox ?== ?0 and oy ?== ?0:(?: continue\n|\n(?P=ind)            continue\n)"
    r"(?P=ind)        if abs\(ox\) ?\+ ?abs\(oy\) > 3:(?: continue\n|\n(?P=ind)            continue\n)"
    r"(?P=ind)        base_surf\.blit\((?P=cp), \(int\((?P<x>\w+) ?\+ ?ox\), int\((?P<y>\w+) ?\+ ?oy\)\)\)\n")
_n_ring2 = len(_pat2.findall(src))
assert _n_ring2 >= 6, _n_ring2
src = _pat2.sub(lambda m: "%sbase_surf.blit(_bs_ring(%s, %s), (int(%s) - 2, int(%s) - 2))\n" % (m.group("ind"), m.group("sh"), m.group("a"), m.group("x"), m.group("y")), src)

# ---- 36-9. 판 시작 직후 FPS 가 0 으로 보이던 것: 30프레임을 모을 때까지 갱신 안 해서 → 처음엔 바로, 이후 10프레임마다 갱신 ----
rep("""        if self.fps_frame_count % 30 == 0:
            self.fps_display = self.fps_accumulator / 30.0
            self.fps_accumulator = 0.0
            self.fps_frame_count = 0""", """        if not self.fps_display and self.fps_frame_count >= 2:
            self.fps_display = self.fps_accumulator / self.fps_frame_count
        if self.fps_frame_count % 30 == 0:
            self.fps_display = self.fps_accumulator / 30.0
            self.fps_accumulator = 0.0
            self.fps_frame_count = 0""")

# ================= 37. 하이퍼차지 보라 불꽃 오라 (모든 브롤러 공통) =================
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''_HY_CACHE = {}


def _bs_hy_glow(r):
    g = _HY_CACHE.get(("g", r))
    if g is None:
        R = int(r * 3.4)
        g = pygame.Surface((R * 2, R * 2), pygame.SRCALPHA)
        for i in range(R, 0, -3):
            k = i / float(R)
            pygame.draw.circle(g, (130, 30, 235, int(190 * (1.0 - k) ** 1.4)), (R, R), i)
        _HY_CACHE[("g", r)] = g
    return g


def _bs_hyper_aura_back(self, surf, t):
    r = int(self.radius)
    x, y = self.pos.x, self.pos.y
    pulse = 0.78 + 0.22 * math.sin(t * 7.0)
    g = _bs_hy_glow(r)
    g.set_alpha(int(255 * pulse))
    surf.blit(g, (x - g.get_width() / 2, y - g.get_height() / 2 - r * 0.25))
    # 일렁이는 보라 불꽃 혀 (바깥 → 안쪽 3겹). 난수 안 씀: 시간 함수만 → 시뮬 난수열 영향 없음
    N = 14
    S = int(r * 7.4)
    tmp = _HY_CACHE.get(("t", S))
    if tmp is None:
        tmp = _HY_CACHE[("t", S)] = pygame.Surface((S, S), pygame.SRCALPHA)
    tmp.fill((0, 0, 0, 0))
    cx = cy = S // 2
    layers = ((1.0, (120, 35, 225, 200)), (0.72, (176, 80, 255, 225)), (0.44, (236, 190, 255, 245)))
    for sc, col in layers:
        for i in range(N):
            ph = i * 2.399 + t * (1.6 + 0.12 * (i % 3))
            ang = i * (2 * math.pi / N) + 0.25 * math.sin(t * 2.0 + i)
            bx, by = cx + math.cos(ang) * r * 0.95, cy + math.sin(ang) * r * 0.75 + r * 0.3
            ln = r * (1.9 + 0.9 * (0.5 + 0.5 * math.sin(t * 9.0 + i * 1.7))) * sc
            up = -1.0 - 0.15 * math.cos(ang)                       # 불꽃은 위쪽으로 솟음
            sway = math.sin(t * 6.0 + ph) * r * 0.32 * sc
            tx, ty = bx + math.cos(ang) * r * 0.35 * sc + sway, by + up * ln
            w = r * 0.55 * sc
            mx, my = bx + sway * 0.45 + math.cos(ang) * r * 0.2, by + up * ln * 0.55
            pygame.draw.polygon(tmp, col, [(bx - w, by), (mx - w * 0.55, my), (tx, ty), (mx + w * 0.55, my), (bx + w, by)])
    surf.blit(tmp, (x - cx, y - cy))


def _bs_hyper_aura_front(self, surf, t):
    r = int(self.radius)
    x, y = self.pos.x, self.pos.y
    for i in range(9):                                        # 위로 솟는 불씨
        k = (t * (0.7 + 0.09 * (i % 4)) + i * 0.137) % 1.0
        ang = i * 2.1 + t * 1.3
        px = x + math.cos(ang) * r * (0.5 + 0.6 * k) + math.sin(t * 5.0 + i) * r * 0.18
        py = y + r * 0.35 - k * r * 2.7
        pr = max(1, int(r * 0.12 * (1.0 - k) + 1))
        pygame.draw.circle(surf, (236, 190, 255) if i % 2 else (190, 110, 255), (int(px), int(py)), pr)
    pygame.draw.circle(surf, (205, 140, 255), (int(x), int(y)), r + 2 + int(1.5 * math.sin(t * 10.0)), 2)


_Player_draw_hy = Player.draw


def _bs_hyper_draw(self, surf):
    try:
        hy = self.alive and getattr(self, "hyper_charge_active", False) and self.world.time < getattr(self, "hyper_charge_until", 0.0)
    except Exception:
        hy = False
    if not hy:
        return _Player_draw_hy(self, surf)
    t = self.world.time
    try:
        _bs_hyper_aura_back(self, surf, t)
    except Exception:
        pass
    _Player_draw_hy(self, surf)
    try:
        _bs_hyper_aura_front(self, surf, t)
    except Exception:
        pass


Player.draw = _bs_hyper_draw
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ================= 38. 하이퍼 평타 보라 불꽃 + 나오야 규칙(투영주법) 확장 =================
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''_Bullet_draw_hy = Bullet.draw


def _bs_bullet_draw_hy(self, surf):
    try:
        o = self.owner
        hy = self.alive and o is not None and getattr(o, "hyper_charge_active", False) and o.world.time < getattr(o, "hyper_charge_until", 0.0) and self.radius <= 30
    except Exception:
        hy = False
    if hy:
        try:
            t = o.world.time
            cx, cy = self.pos.x, self.pos.y
            v = self.vel
            L = v.length()
            d = (v / L) if L > 1 else vec2(1, 0)
            nx, ny = -d.y, d.x
            r = max(5, self.radius)
            sp = min(1.0, max(0.0, (L - 80.0) / 500.0))                 # 속력에 비례: 느리거나 멈춘 탄은 꼬리 없음
            if sp <= 0.02:
                raise ValueError("slow")
            ln = (r * 5.0 * sp + 4.0 * math.sin(t * 40.0 + cx * 0.05) * sp) + 2.0
            for sc, col in ((1.0, (120, 35, 225)), (0.68, (176, 80, 255)), (0.38, (236, 190, 255))):
                w = r * 1.5 * sc
                wob = math.sin(t * 30.0 + cy * 0.07 + sc * 3.0) * r * 0.6 * sc
                tail = (cx - d.x * ln * sc + nx * wob, cy - d.y * ln * sc + ny * wob)
                mid = (cx - d.x * ln * 0.5 * sc + nx * wob * 0.4, cy - d.y * ln * 0.5 * sc + ny * wob * 0.4)
                pygame.draw.polygon(surf, col, [(cx + nx * w, cy + ny * w), (mid[0] + nx * w * 0.8, mid[1] + ny * w * 0.8), tail, (mid[0] - nx * w * 0.8, mid[1] - ny * w * 0.8), (cx - nx * w, cy - ny * w)])
            pygame.draw.circle(surf, (190, 110, 255), (int(cx), int(cy)), int(r * 1.9), 3)
        except ValueError:
            try:
                pygame.draw.circle(surf, (190, 110, 255), (int(self.pos.x), int(self.pos.y)), int(max(5, self.radius) * 1.6), 2)   # 멈춘 탄: 작은 보라 링만
            except Exception:
                pass
        except Exception:
            pass
    _Bullet_draw_hy(self, surf)


Bullet.draw = _bs_bullet_draw_hy

# ---- 나오야: 규칙 부여(투영주법 접촉) · 프레임 파쇄 · 시포월궁전(하이퍼) ----
_NAO_RULE_T = 3.0


def _nao_mark(e, t, dur=_NAO_RULE_T):
    e.nao_rule_until = max(getattr(e, "nao_rule_until", 0.0), t + dur)


def _bs_naoya_x(self, dt):
    w = self.world
    t = w.time
    fr = getattr(self, "naoya_frames", 0)
    prev = getattr(self, "_nq_prev", 0)
    self._nq_prev = fr
    hyper = getattr(self, "hyper_charge_active", False) and t < getattr(self, "hyper_charge_until", 0.0)
    foes = [e for e in w.players if e.alive and e.team != self.team]
    if fr > 0 and prev <= 0 and hyper:                       # 하이퍼 + 투영주법 → 영역 전개 「시포월궁전」
        self.nao_dom_until = t + 4.0
        self.nao_dom_c = self.pos.copy()
        w.damage_texts.append([self.pos.copy(), "영역전개 「시포월궁전」", (230, 180, 255), 1.6])
        w.skill_fx.append([self.pos.copy(), 0.0, 300.0, (170, 80, 255), 0.6])
    if fr > 0:                                               # 투영 중 손이 닿은 적에게 규칙 부여
        for e in foes:
            if (e.pos - self.pos).length() < 85 + e.radius and getattr(e, "nao_rule_until", 0.0) < t + 1.0:
                _nao_mark(e, t)
                w.damage_texts.append([e.pos.copy(), "규칙 부여", (255, 240, 120), 0.8])
    if fr > 0 and prev <= 0:
        self._nq_hits = 0
    if prev > 0 and fr <= 0:                                 # 투영주법 끝: 공기 프레임 파쇄 + 투영 중 평타 수만큼 지연 타격(프레임 카운터)
        w.skill_fx.append([self.pos.copy(), 0.0, 160.0, (255, 240, 140), 0.4])
        nh = min(8, getattr(self, "_nq_hits", 0))
        self._nq_hits = 0
        for e in foes:
            if (e.pos - self.pos).length() < 160 + e.radius or (nh and (e.pos - self.pos).length() < 300 + e.radius):
                bonus = 0.12 * nh if (nh and getattr(e, "nao_rule_until", 0.0) > t) else 0.0
                e.take_damage(self.damage * (0.7 + bonus), self)
                if bonus:
                    w.damage_texts.append([e.pos.copy() + vec2(0, -26), "프레임 카운터 x%d" % nh, (255, 200, 90), 1.0])
                _nao_mark(e, t)
                w.damage_texts.append([e.pos.copy(), "프레임 파쇄!", (255, 240, 140), 0.9])
    # E(초가속) 사용 감지 → 대상에게 규칙 부여 + 0.6초 뒤 되감기 재격
    _er = getattr(self.skill_e, "ready_at", 0)
    _ep = getattr(self, "_ne_prev", _er)
    self._ne_prev = _er
    if _er > _ep + 0.5:
        tg = None
        bd = 170.0
        for e in foes:
            dd = (e.pos - self.pos).length()
            if dd < bd:
                bd, tg = dd, e
        if tg is not None:
            _nao_mark(tg, t, 4.0)
            self.nao_echo = (t + 0.6, tg, self.pos.copy())
            w.damage_texts.append([tg.pos.copy(), "프레임 고정", (255, 240, 120), 0.8])
    ec = getattr(self, "nao_echo", None)
    if ec is not None and t >= ec[0]:
        self.nao_echo = None
        tg = ec[1]
        if tg.alive:
            w.skill_fx.append([tg.pos.copy(), 0.0, 90.0, (255, 240, 120), 0.35])
            tg.take_damage(self.damage * (1.1 if hyper else 0.8), self)
            tg.frozen_until = max(getattr(tg, "frozen_until", 0.0), t + 0.45)
            w.damage_texts.append([tg.pos.copy(), "되감기 재격!", (255, 220, 100), 1.0])
    dom = getattr(self, "nao_dom_until", 0.0) > t
    if dom:
        c = self.nao_dom_c
        for e in foes:
            if (e.pos - c).length() < 300 + e.radius:        # 필중: 영역 안은 계속 규칙이 걸림
                _nao_mark(e, t, 1.0)
    for e in foes:                                           # 규칙 위반(급회전) → 1초 동결
        if getattr(e, "nao_rule_until", 0.0) <= t:
            continue
        last = getattr(e, "_nr_last", None)
        e._nr_last = e.pos.copy()
        if last is None:
            continue
        d = e.pos - last
        if d.length() < 0.6:
            continue
        nd = d.normalize()
        pd = getattr(e, "_nr_dir", None)
        e._nr_dir = nd
        if pd is not None and nd.dot(pd) < 0.2 and t >= getattr(e, "_nr_cd", 0.0):
            e.frozen_until = max(getattr(e, "frozen_until", 0.0), t + 1.0)
            e._nr_cd = t + (1.0 if dom else 2.0)
            w.damage_texts.append([e.pos.copy(), "규칙 위반! 동결", (255, 120, 120), 1.0])
            w.skill_fx.append([e.pos.copy(), 0.0, 60.0, (255, 240, 120), 0.3])


_Player_take_dmg_nao = Player.take_damage


def _bs_take_dmg_nao(self, dmg, attacker):
    r = _Player_take_dmg_nao(self, dmg, attacker)
    try:
        if attacker is not None and attacker is not self and getattr(attacker, "archetype", "") == "naoya" and getattr(attacker, "naoya_frames", 0) > 0 and dmg < attacker.damage * 0.9:
            attacker._nq_hits = getattr(attacker, "_nq_hits", 0) + 1       # 투영 중 평타(스킬 피해 제외) 횟수
    except Exception:
        pass
    return r


Player.take_damage = _bs_take_dmg_nao
_Player_bs_tick_nao = Player._bs_tick


def _bs_tick_nao(self, dt):
    _Player_bs_tick_nao(self, dt)
    if self.archetype == "naoya" and self.alive:
        try:
            _bs_naoya_x(self, dt)
        except Exception:
            pass


Player._bs_tick = _bs_tick_nao
_Player_draw_nao = Player.draw


def _bs_draw_nao(self, surf):
    if self.archetype != "naoya" or not self.alive:
        return _Player_draw_nao(self, surf)
    w = self.world
    t = w.time
    try:
        dom = getattr(self, "nao_dom_until", 0.0) > t
        if dom:                                              # 시포월궁전: 보라 프레임 격자 영역
            c = self.nao_dom_c
            R = 300
            k = min(1.0, (self.nao_dom_until - t) / 0.5)
            pygame.draw.circle(surf, (120, 50, 200), (int(c.x), int(c.y)), R, 3)
            for i in range(-4, 5):
                o = i * R / 4.0
                hh = int((R * R - o * o) ** 0.5)
                pygame.draw.line(surf, (150, 80, 230), (int(c.x + o), int(c.y - hh)), (int(c.x + o), int(c.y + hh)), 1)
                pygame.draw.line(surf, (150, 80, 230), (int(c.x - hh), int(c.y + o)), (int(c.x + hh), int(c.y + o)), 1)
        tr = getattr(self, "naoya_trail", None)
        if tr and getattr(self, "naoya_frames", 0) > 0:      # 24프레임 필름 잔상
            n = len(tr)
            s = int(self.radius * 1.7)
            for i in range(0, n, 2):
                a = (i + 1) / n
                col = (int(255 * a + 100 * (1 - a)), int(240 * a + 100 * (1 - a)), int(120 * a + 220 * (1 - a)))
                pygame.draw.rect(surf, col, (int(tr[i].x - s / 2), int(tr[i].y - s / 2), s, s), 1)
        for e in w.players:                                  # 규칙이 걸린 적에게 프레임 괄호
            if e.alive and e.team != self.team and getattr(e, "nao_rule_until", 0.0) > t:
                x, y, q = int(e.pos.x), int(e.pos.y), int(e.radius + 8)
                col = (255, 240, 120) if getattr(e, "frozen_until", 0.0) <= t else (255, 110, 110)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        pygame.draw.lines(surf, col, False, [(x + sx * q, y + sy * (q - 8)), (x + sx * q, y + sy * q), (x + sx * (q - 8), y + sy * q)], 2)
    except Exception:
        pass
    _Player_draw_nao(self, surf)


Player.draw = _bs_draw_nao
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ================= 39. 도트딜·장판딜 숫자: 소수점이라 '-0' 으로 뜨던 것 → 소수 누적(캐리) 후 정수로 표시, '-0' 은 안 띄움 =================
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''_NCARRY = [0.0]


def _bs_n(x):
    """대미지 표시용 정수. 소수 부분은 버리지 않고 쌓아 두었다가 1 넘으면 같이 표시 → 틱 대미지 합이 숫자에 반영됨"""
    try:
        x = float(x)
    except Exception:
        return 0
    if x <= 0:
        return 0
    _NCARRY[0] += x
    n = int(_NCARRY[0])
    if n > 0:
        _NCARRY[0] -= n
    if _NCARRY[0] > 50:
        _NCARRY[0] = 0.0
    return n


def _bs_zero_txt(s):
    return isinstance(s, str) and (s in ("-0", "0", "+0") or s.startswith("-0 ") or s.startswith("-0)"))


_BOSS_NEXT = False
MODE_NAMES_KR = {
''')
_pz = _re.compile(r"""(f(?P<q>["'])-\{)int\(""")
_nz = len(_pz.findall(src))
assert _nz >= 20, _nz
src = _pz.sub(lambda m: m.group(1) + "_bs_n(", src)
rep("""    def draw_damage_texts(self):
        lst = self.damage_texts
        if not lst:
            return
""", """    def draw_damage_texts(self):
        lst = self.damage_texts
        if not lst:
            return
        if any(_bs_zero_txt(_e[1]) for _e in lst):
            lst[:] = [_e for _e in lst if not _bs_zero_txt(_e[1])]
            if not lst:
                return
""")
_pz2 = _re.compile(r"""(damage_texts\.append\(\[[^\n]*?f")\{int\((\w+)\)\}(")""")
_nz2 = len(_pz2.findall(src))
src = _pz2.sub(lambda m: m.group(1) + "{_bs_n(" + m.group(2) + ")}" + m.group(3), src)
print("bs_n sites:", _nz, _nz2)

# ================= 40. 킬캠 삭제 · 아방가르드 슬라이딩(빙글 돌며 사방에 물감) =================
rep("    def _bs_kc_record(self):\n", "    def _bs_kc_record(self):\n        return\n")
rep("    def _bs_killcam_draw(self):\n", "    def _bs_killcam_draw(self):\n        return\n")
# 슬라이딩: 더 길고(0.5초) 느리게 미끄러지며 사방에 물감
rep("                user.av_dash_until = w.time + 0.28\n", "                user.av_dash_until = w.time + 0.5\n                user.av_spin_t0 = w.time\n")
rep("                user.knockback_speed = 1250.0\n                user.knockback_until = w.time + 0.28\n                user.invulnerable_until = max(getattr(user, 'invulnerable_until', 0.0), w.time + 0.3)\n                w.damage_texts.append([user.pos.copy() + vec2(0, -34), '붓질!', (120, 220, 255), 0.7])",
    "                user.knockback_speed = 720.0\n                user.knockback_until = w.time + 0.5\n                user.invulnerable_until = max(getattr(user, 'invulnerable_until', 0.0), w.time + 0.35)\n                w.damage_texts.append([user.pos.copy() + vec2(0, -34), '슬라이딩 붓질!', (120, 220, 255), 0.9])")
rep("                self.av_dash_t = w.time + 0.05\n                w.bs_zones.append(['paint', self.pos.copy(), 60.0, 0.0, w.time + 4.0, self, ((255, 80, 120), (80, 200, 255), (255, 220, 60))[int(w.time * 20) % 3]])\n",
    "                self.av_dash_t = w.time + 0.05\n"
    "                _pc = ((255, 80, 120), (80, 200, 255), (255, 220, 60), (160, 255, 120))\n"
    "                w.bs_zones.append(['paint', self.pos.copy(), 60.0, 0.0, w.time + 4.0, self, _pc[int(w.time * 20) % 3]])\n"
    "                _sa = (w.time - getattr(self, 'av_spin_t0', w.time)) * 26.0           # 빙글 도는 각도 (시간 함수, 난수 X)\n"
    "                for _k in range(4):                                                    # 사방으로 물감 자국\n"
    "                    _an = _sa + _k * 1.5708\n"
    "                    _ds = 85.0 + 45.0 * math.sin(w.time * 47.0 + _k * 1.9)\n"
    "                    w.bs_zones.append(['paint', self.pos + vec2(math.cos(_an), math.sin(_an)) * _ds, 42.0, 0.0, w.time + 3.2, self, _pc[(_k + int(w.time * 20)) % 4]])\n"
    "                w._bs_burst(self.pos, [_pc[0], _pc[1], _pc[2], _pc[3]], 10, 640, 8, 0.5, int(w.time * 90))\n"
    "                if len(w.bs_zones) > 150:\n"
    "                    del w.bs_zones[:len(w.bs_zones) - 150]\n")
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''_Player_draw_av = Player.draw


def _bs_draw_av(self, surf):
    if self.archetype == "avantgarde" and self.alive and self.world.time < getattr(self, "av_dash_until", 0.0):
        try:
            t = self.world.time
            ph = (t - getattr(self, "av_spin_t0", t)) * 26.0
            x, y, r = self.pos.x, self.pos.y, self.radius
            cols = ((255, 80, 120), (80, 200, 255), (255, 220, 60), (160, 255, 120))
            for k in range(4):                                         # 빙글 도는 붓 (물감 꼬리 4줄)
                for j in range(6):
                    an = ph - j * 0.28 + k * 1.5708
                    rr = r * (1.5 + 0.18 * j)
                    pygame.draw.circle(surf, cols[k], (int(x + math.cos(an) * rr), int(y + math.sin(an) * rr)), max(2, int(r * 0.34 - j * 1.4)))
            pygame.draw.circle(surf, (255, 255, 255), (int(x), int(y)), int(r + 4), 2)
        except Exception:
            pass
    return _Player_draw_av(self, surf)


Player.draw = _bs_draw_av
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ================= 41. 맵 이탈 방지: 대시·순간이동·넉백·벽 파괴로 테두리 밖으로 못 나감 =================
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''_World_update_bb = World.update


def _bs_bounds(w):
    g = getattr(w, "grid", None)
    if g is None:
        return None
    bb = getattr(g, "_bs_bb", None)
    if bb is not None and bb[0] is g.grid:
        return bb
    xs = []
    ys = []
    for y, row in enumerate(g.grid):
        for x, v in enumerate(row):
            if v == 0:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    ring = []                                    # 바닥 영역 바깥 한 겹의 벽 = 맵 테두리 (처음부터 벽이었던 칸만)
    for y in range(max(0, y0 - 1), min(MAP_H, y1 + 2)):
        for x in range(max(0, x0 - 1), min(MAP_W, x1 + 2)):
            if (x < x0 or x > x1 or y < y0 or y > y1) and g.grid[y][x] == 1:
                ring.append((x, y))
    bb = (g.grid, x0, x1, y0, y1, ring)
    g._bs_bb = bb
    return bb


def _bs_world_update_bb(self, dt):
    r = _World_update_bb(self, dt)
    try:
        bb = _bs_bounds(self)
        if bb is None:
            return r
        _, x0, x1, y0, y1, ring = bb
        g = self.grid
        fixed = False
        for (cx, cy) in ring:                    # 부서진 테두리 벽 복구
            if g.grid[cy][cx] != 1:
                g.grid[cy][cx] = 1
                try:
                    g.covers.discard((cx, cy))
                    g.bushes.discard((cx, cy))
                except Exception:
                    pass
                fixed = True
        if fixed:
            try:
                g._bake()
            except Exception:
                pass
        t = self.time
        for p in self.players:
            if not p.alive:
                continue
            rr = p.radius
            lo_x, hi_x = x0 * TILE + rr, (x1 + 1) * TILE - rr
            lo_y, hi_y = y0 * TILE + rr, (y1 + 1) * TILE - rr
            if p.pos.x < lo_x:
                p.pos.x = lo_x
            elif p.pos.x > hi_x:
                p.pos.x = hi_x
            if p.pos.y < lo_y:
                p.pos.y = lo_y
            elif p.pos.y > hi_y:
                p.pos.y = hi_y
            gx, gy = int(p.pos.x // TILE), int(p.pos.y // TILE)
            if 0 <= gx < MAP_W and 0 <= gy < MAP_H and g.grid[gy][gx] == 1:       # 벽 속에 박힌 채 0.6초 넘으면 마지막 정상 위치로
                if not hasattr(p, "_bs_wall_t") or p._bs_wall_t is None:
                    p._bs_wall_t = t
                elif t - p._bs_wall_t > 0.6 and getattr(p, "_bs_ok_pos", None) is not None:
                    p.pos = p._bs_ok_pos.copy()
                    p._bs_wall_t = None
            else:
                p._bs_wall_t = None
                p._bs_ok_pos = p.pos.copy()
    except Exception:
        pass
    return r


World.update = _bs_world_update_bb
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ---- 42: 라인하르트 — 검성의 가호 스택(최대 3) + 평타 3연격/가호 일격 ----
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''_Player_mod_out_rh = Player.modify_outgoing_damage


def _bs_mod_out_rh(self, dmg, target):
    r = _Player_mod_out_rh(self, dmg, target)
    try:
        if self.archetype == "reinhard" and target is not None and r > 0:
            w = self.world
            t = w.time
            if t - getattr(self, "_rh_gain_t", -9.0) > 0.12:
                self._rh_gain_t = t
                blessed = t < getattr(self, "reinhard_blessing_until", 0.0)
                old = getattr(self, "rh_stacks", 0)
                new = min(3, old + (2 if blessed else 1))
                self.rh_stacks = new
                self._rh_last_hit = t
                if new > old:
                    w.damage_texts.append([self.pos.copy() + vec2(0, -34), "가호 %d" % new, (255, 225, 120), 0.7])
                    if new >= 3:
                        w.skill_fx.append([self.pos.copy(), 0.0, 90.0, (255, 225, 120), 0.35])
    except Exception:
        pass
    return r


Player.modify_outgoing_damage = _bs_mod_out_rh
_Player_take_dmg_rh = Player.take_damage


def _bs_take_dmg_rh(self, dmg, attacker):
    try:
        if self.archetype == "reinhard" and dmg > 0 and attacker is not None and attacker is not self:
            n = getattr(self, "rh_stacks", 0)
            if n > 0:
                dmg *= 1.0 - 0.08 * n                      # 스택당 받는 피해 -8% (최대 -24%)
    except Exception:
        pass
    return _Player_take_dmg_rh(self, dmg, attacker)


Player.take_damage = _bs_take_dmg_rh
_Player_bs_tick_rh = Player._bs_tick


def _bs_tick_rh(self, dt):
    _Player_bs_tick_rh(self, dt)
    if self.archetype != "reinhard" or not self.alive:
        return
    try:
        w = self.world
        t = w.time
        n = getattr(self, "rh_stacks", 0)
        if n > 0 and t - getattr(self, "_rh_last_hit", t) > 6.0 and t - getattr(self, "_rh_dec_t", 0.0) > 2.0:
            self._rh_dec_t = t                             # 6초 동안 못 맞히면 2초마다 스택 1씩 감소
            self.rh_stacks = n - 1
        _er = getattr(self.skill_e, "ready_at", 0)
        _ep = getattr(self, "_rh_eprev", _er)
        self._rh_eprev = _er
        if _er > _ep + 0.5:                                # 용검 레이드: 주변 베기 + 가호 스택 가득
            hyper = getattr(self, "hyper_charge_active", False) and t < getattr(self, "hyper_charge_until", 0.0)
            self.rh_stacks = 3
            self._rh_last_hit = t
            self._rh_gain_t = t + 0.3
            w.skill_fx.append([self.pos.copy(), 0.0, 210.0, (255, 225, 120), 0.5])
            w.skill_fx.append([self.pos.copy(), 0.0, 120.0, (255, 255, 255), 0.35])
            w.damage_texts.append([self.pos.copy() + vec2(0, -40), "용검 레이드! 가호 3", (255, 225, 120), 1.2])
            for e in w.players:
                if e.alive and e.team != self.team and (e.pos - self.pos).length() < 190 + e.radius:
                    e.take_damage(self.damage * (2.4 if hyper else 1.8), self)
    except Exception:
        pass


Player._bs_tick = _bs_tick_rh
_Player_fire_rh = Player.fire


def _bs_fire_rh(self, t, aim_dir):
    if self.archetype != "reinhard":
        return _Player_fire_rh(self, t, aim_dir)
    nb0 = len(self.world.bullets)
    nf = self.next_fire
    _Player_fire_rh(self, t, aim_dir)
    try:
        if self.next_fire == nf:
            return
        w = self.world
        now = w.time
        new = [b for b in w.bullets[nb0:] if b.owner is self]
        if not new:
            return
        b = new[0]
        if now - getattr(self, "_rh_ct", -9.0) > 1.3:
            self._rh_combo = 0
        self._rh_ct = now
        self._rh_combo = getattr(self, "_rh_combo", 0) + 1
        if getattr(self, "rh_stacks", 0) >= 3:             # 가호 일격: 스택 1 소모, 관통 + 강화 검기
            self.rh_stacks = 2
            b.damage *= 1.6
            b.radius *= 1.3
            if b.max_dist:
                b.max_dist *= 1.3
            b.pierce = True
            b.color_override = (255, 225, 120)
            w.damage_texts.append([self.pos.copy() + vec2(0, -34), "가호 일격!", (255, 225, 120), 0.7])
            w.skill_fx.append([self.pos + aim_dir.normalize() * 40, 0.0, 70.0, (255, 225, 120), 0.3])
        if self._rh_combo >= 3:                            # 3연격: 부채꼴 검풍 (양옆 검기 2개 추가)
            self._rh_combo = 0
            base = aim_dir.normalize()
            sp = b.vel.length() if b.vel.length() > 1 else 1450.0
            for ang in (-24, 24):
                d = base.rotate(ang)
                nb = Bullet(self, self.pos + d * 30, d * sp, b.damage * 0.7, radius=b.radius, max_dist=b.max_dist)
                nb.color_override = b.color_override or (200, 240, 255)
                nb.pierce = b.pierce
                w.bullets.append(nb)
            w.skill_fx.append([self.pos + base * 45, 0.0, 85.0, (200, 240, 255), 0.3])
            w.damage_texts.append([self.pos.copy() + vec2(0, -24), "삼연격!", (200, 240, 255), 0.6])
    except Exception:
        pass


Player.fire = _bs_fire_rh
_Player_draw_rh = Player.draw


def _bs_draw_rh(self, surf):
    _Player_draw_rh(self, surf)
    n = getattr(self, "rh_stacks", 0)
    if self.archetype != "reinhard" or not self.alive or n <= 0:
        return
    try:
        t = self.world.time
        cx, cy = int(self.pos.x), int(self.pos.y)
        if n >= 2:
            rr = int(self.radius + 8 + 2 * math.sin(t * 6))
            pygame.draw.circle(surf, (255, 225, 120) if n >= 3 else (230, 200, 120), (cx, cy), rr, 2)
        for i in range(n):
            a = t * 2.2 + i * 6.2832 / 3
            ox = int(math.cos(a) * (self.radius + 14))
            oy = int(math.sin(a) * (self.radius + 14) * 0.6) - int(self.radius * 0.2)
            pygame.draw.circle(surf, (255, 240, 170), (cx + ox, cy + oy), 5)
            pygame.draw.circle(surf, (255, 200, 80), (cx + ox, cy + oy), 5, 1)
    except Exception:
        pass


Player.draw = _bs_draw_rh
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ---- 43: AI 사람처럼 — 회피(탄 예측)·좌우 스트레이프·저체력 후퇴·스킬 놓침 보완 (결정은 0.1초마다 1번, 난수 미사용=락스텝 안전) ----
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", '''def _aih_h(x):
    return ((int(x * 997.0) * 2654435761) & 0xFFFF) / 65535.0


def _aih_decide(self):
    w = self.world
    t = w.time
    foes = [e for e in w.players if e.alive and e.team != self.team and e.archetype not in ("sandbag", "heist_safe")]
    if not foes:
        self._aih_dir = None
        return
    e = min(foes, key=lambda q: (q.pos - self.pos).length_squared())
    dv = e.pos - self.pos
    d = dv.length()
    # 1) 날아오는 적 탄환 예측 회피
    best = None
    rr = self.radius + 14.0
    for b in w.bullets:
        try:
            if not b.alive or b.owner is None or b.owner.team == self.team:
                continue
            v = b.vel
            sp2 = v.x * v.x + v.y * v.y
            if sp2 < 2500.0:
                continue
            rel = self.pos - b.pos
            tt = (rel.x * v.x + rel.y * v.y) / sp2
            if tt <= 0.0 or tt > 0.42:
                continue
            cx = rel.x - v.x * tt
            cy = rel.y - v.y * tt
            if cx * cx + cy * cy < (rr + b.radius) ** 2 and (best is None or tt < best[0]):
                best = (tt, v, cx, cy)
        except Exception:
            continue
    if best is not None:                                        # 항상 최선으로 회피
        tt, v, cx, cy = best
        vl = (v.x * v.x + v.y * v.y) ** 0.5
        px, py = -v.y / vl, v.x / vl
        side = 1.0 if (cx * px + cy * py) >= 0 else -1.0
        dr = vec2(px * side, py * side)
        g = w.grid
        for s in (1.0, -1.0):
            p2 = self.pos + dr * s * 46.0
            try:
                if not g.blocked(int(p2.x // TILE), int(p2.y // TILE)):
                    self._aih_dir = dr * s
                    break
            except Exception:
                self._aih_dir = dr * s
                break
        else:
            self._aih_dir = None
        self._aih_until = t + 0.26
        self._aih_w = 0.9
        self._aih_kind = "dodge"
        return
    if t < getattr(self, "_aih_until", 0.0) and getattr(self, "_aih_kind", "") == "dodge":
        return
    # 2) 저체력이면 원거리형은 거리 벌리며 후퇴
    rng = max(150.0, float(getattr(self, "range", 300)))
    if self.hp < self.max_hp * 0.3 and rng > 330 and d < rng * 0.85 and e.hp > self.hp * 0.5:
        n = -dv / d if d > 1 else vec2(1, 0)
        self._aih_dir = n
        self._aih_until = t + 0.25
        self._aih_w = 0.55
        self._aih_kind = "retreat"
        return
    # 3) 교전 중 좌우 스트레이프 (1~1.8초마다 방향 전환)
    if d < max(380.0, rng * 1.15):
        ph = int(t / (1.0 + 0.8 * _aih_h(self.pos.y + (getattr(self, "pid", 0) or 0) * 13.0)))
        side = 1.0 if (ph % 2 == 0) else -1.0
        n = dv / d if d > 1 else vec2(1, 0)
        self._aih_dir = vec2(-n.y * side, n.x * side)
        self._aih_until = t + 0.2
        self._aih_w = 0.32
        self._aih_kind = "strafe"
    else:
        self._aih_dir = None
    # 4) 스킬이 오래 놀고 있으면(기존 규칙이 못 쓴 경우) 사거리 안에서 사용
    if d < min(520.0, rng * 1.3 + 120.0):
        aim = dv / d if d > 1 else vec2(1, 0)
        try:
            tv = e.vel
            aim = (dv + tv * min(0.5, d / 900.0)).normalize()
        except Exception:
            pass
        for nm, cast in (("q", self.cast_skill_q), ("e", self.cast_skill_e)):
            sk = getattr(self, "skill_" + nm, None)
            if sk is None or sk is self.__dict__.get("skill") and nm == "e":
                continue
            key = "_aih_rs_" + nm
            if sk.can_use(t):
                rs = getattr(self, key, None)
                if rs is None:
                    setattr(self, key, t)
                elif t - rs > 0.25:
                    setattr(self, key, None)
                    try:
                        cast(t, aim)
                    except Exception:
                        pass
                    break
            else:
                setattr(self, key, None)


_Player_update_ai_aih = Player.update_ai


def _bs_update_ai_aih(self, dt):
    if self.alive and not getattr(self, "_aih_off", False) and self.archetype not in ("sandbag", "heist_safe", "bruiser_turret"):
        t = self.world.time
        if t >= getattr(self, "_aih_next", 0.0):
            self._aih_next = t + 0.05
            try:
                _aih_decide(self)
            except Exception:
                self._aih_dir = None
        self._aih_on = True
    return _Player_update_ai_aih(self, dt)


Player.update_ai = _bs_update_ai_aih
_Player_move_aih = Player.move


def _bs_move_aih(self, dt, grid, input_vec):
    try:
        if getattr(self, "_aih_on", False):
            self._aih_on = False
            d = getattr(self, "_aih_dir", None)
            if d is not None and self.world.time < getattr(self, "_aih_until", 0.0) and input_vec is not None:
                n = input_vec.length()
                if n > 0.01 or getattr(self, "_aih_kind", "") == "dodge":
                    base = input_vec / n if n > 0.01 else vec2(0, 0)
                    wgt = getattr(self, "_aih_w", 0.3)
                    mx = base * (1.0 - wgt) + d * wgt
                    ml = mx.length()
                    if ml > 0.01:
                        input_vec = mx / ml * (n if n > 0.01 else 1.0)
    except Exception:
        pass
    return _Player_move_aih(self, dt, grid, input_vec)


Player.move = _bs_move_aih
_BOSS_NEXT = False
MODE_NAMES_KR = {
''')

# ---- 44: 효과음 + 설정(소리) + 2P 토글 제거 + 훈련장 랜덤 ----
rep("_BOSS_NEXT = False\nMODE_NAMES_KR = {\n", open("sfx_code.py", encoding="utf-8").read() + "\n_BOSS_NEXT = False\nMODE_NAMES_KR = {\n")
rep('    (pygame.K_3, "2P 토글", "", (90, 100, 150)),\n', "")
rep("                        two_players = not two_players\n", "                        pass\n")
rep("            two_players = True\n", "            two_players = False\n", 2)
rep("f\"[3] 2P 모드 토글 (현재: {'ON' if two_players else 'OFF'})\",", "\"[3] (2P 모드 없음 · 상대는 항상 AI)\",")
rep('"[6] 설정 (점멸 키 배치)",', '"[6] 설정 (소리 · 표시)",')
rep('(pygame.K_6, "설정", "점멸 키 배치", (90, 90, 110)),', '(pygame.K_6, "설정", "소리 · 표시", (90, 90, 110)),')
rep('pygame.mixer.music.set_volume(0.1)  # 전체 BGM 볼륨의 10%로 재생', 'pygame.mixer.music.set_volume(max(0.0, min(1.0, _BS_SET["bgm"] * 0.3)))')
rep("        try:\n            world = World(screen, font, mode=target_mode, two_players=two_players, \n", "        try:\n            _BS_OFF[0] = online_sess is None\n            world = World(screen, font, mode=target_mode, two_players=two_players, \n")
rep("                                world = World(screen, font, mode=target_mode, two_players=two_players, \n", "                                _BS_OFF[0] = online_sess is None\n                                world = World(screen, font, mode=target_mode, two_players=two_players, \n")

# ---- 45: 스킬 종류 아이콘 · 황금 뱃지 · 자동샷 표적 ----
rep("                # 스킬 이름 아래에 표시 (정적 문자열이므로 모두 캐시)\n", "                _bs_hud_icon(self, p, label, bx, by, box_size)\n                # 스킬 이름 아래에 표시 (정적 문자열이므로 모두 캐시)\n")
rep("""            badge_txt = "x1.3"
            badge_surf = self.world.font.render(badge_txt, True, (80, 50, 0), (255, 215, 120))
            badge_outline = self.world.font.render(badge_txt, True, (255, 255, 255))
            bsx = self.pos.x - badge_surf.get_width()/2
            bsy = by - 18 - badge_surf.get_height()
            base_surf.blit(badge_surf, (bsx, bsy))
""", "            _bs_gold_badge(self, base_surf, by)\n")
rep("""                stack_txt = f"적응: {int(stacks)}"
                st_surf = self.world.font.render(stack_txt, True, (255, 220, 50))
                sx = self.pos.x - st_surf.get_width()/2
                sy = by - 16
                base_surf.blit(st_surf, (sx, sy))
""", "                _bs_mahoraga_badge(self, base_surf, by, stacks)\n")
rep("""            if enemies:
                target = min(enemies, key=lambda e: (e.pos-h.pos).length_squared())
                bullet_speed = getattr(h, "bullet_speed", 360.0)
                aim = smart_aim(h.pos, target.pos, target.vel, bullet_speed) or (target.pos - h.pos)
            
            if aim.length_squared() > 0:
                h.fire(self.time, aim)
""", """            _can = False
            if enemies:
                target, _can = _bs_pick_target(self, h, enemies)
                bullet_speed = getattr(h, "bullet_speed", 360.0)
                aim = _bs_aim(h, target, bullet_speed)
            
            if aim.length_squared() > 0 and _can:
                h.fire(self.time, aim)
""")

# ---- 46: 아이젠 오브 획득(훈련장·젬그랩) · 평타 항상 발사 · 효과음 제거 ----
rep("""        if self.mode == "gemgrab":
            return
            
        if self.time_in_round > 2.0 and self.time >= self.next_powerup_time:
            self.spawn_powerup()
""", """        if self.mode != "gemgrab" and not self.is_training and self.time_in_round > 2.0 and self.time >= self.next_powerup_time:
            self.spawn_powerup()
""")
rep("""            if not self.is_training:
                self.update_powerups(dt)
                self.update_gems(dt)
                self.update_hotzone(dt)
""", """            if not self.is_training:
                self.update_powerups(dt)
                self.update_gems(dt)
                self.update_hotzone(dt)
            elif self.powerups:
                self.update_powerups(dt)
""")
rep("""            if aim.length_squared() > 0 and _can:
                h.fire(self.time, aim)""", """            if aim.length_squared() > 0:
                h.fire(self.time, aim)""")

# ---- 47: 킬로그 + 모드별 상단 HUD ----
_old_top = '        # 1. 상단 중앙 시간 및 라운드 정보\n        time_str = f"{int(self.remaining)}s"\n        time_col = (255, 255, 255) if self.remaining > 10 else (255, 100, 100)\n        self.blit_text_with_outline(time_str, (WIDTH//2, 10), time_col, center=True)\n        \n        # 젬 그랩 카운트다운 표시\n        if self.mode == "gemgrab" and self.gem_countdown_active:\n            cd_str = f"COUNTDOWN: {int(self.gem_countdown_timer)}"\n            cd_col = team_color.get(self.gem_countdown_team, (255, 255, 255))\n            font_large = self.get_font(64, True)\n            self.blit_text_with_outline(cd_str, (WIDTH//2, 70), cd_col, center=True, font=font_large)\n            \n        # 핫존 게이지 표시\n        if self.mode == "hotzone":\n            bar_w, bar_h = 300, 20\n            # P1 게이지 (왼쪽 상단)\n            pygame.draw.rect(self.screen, (100, 100, 100), (20, 20, bar_w, bar_h))\n            if self.hotzone_progress.get(0, 0.0) > 0:\n                pygame.draw.rect(self.screen, team_color[0], (20, 20, int(bar_w * (self.hotzone_progress[0]/100.0)), bar_h))\n            pygame.draw.rect(self.screen, (255, 255, 255), (20, 20, bar_w, bar_h), 2)\n            self.blit_text_with_outline(f"P1 {int(self.hotzone_progress.get(0,0))}%", (20 + bar_w//2, 27), (255, 255, 255), center=True)\n            \n            # P2 게이지 (오른쪽 상단)\n            pygame.draw.rect(self.screen, (100, 100, 100), (WIDTH - 20 - bar_w, 20, bar_w, bar_h))\n            if self.hotzone_progress.get(1, 0.0) > 0:\n                pygame.draw.rect(self.screen, team_color[1], (WIDTH - 20 - bar_w, 20, int(bar_w * (self.hotzone_progress[1]/100.0)), bar_h))\n            pygame.draw.rect(self.screen, (255, 255, 255), (WIDTH - 20 - bar_w, 20, bar_w, bar_h), 2)\n            self.blit_text_with_outline(f"P2 {int(self.hotzone_progress.get(1,0))}%", (WIDTH - 20 - bar_w//2, 27), (255, 255, 255), center=True)\n            \n            # 3P 게이지 (위쪽 중앙, 시간 표시 아래)\n            if self.is_3p:\n                p3_bar_w = 260\n                pygame.draw.rect(self.screen, (100, 100, 100), (WIDTH//2 - p3_bar_w//2, 48, p3_bar_w, bar_h))\n                if self.hotzone_progress.get(2, 0.0) > 0:\n                    pygame.draw.rect(self.screen, team_color[2], (WIDTH//2 - p3_bar_w//2, 48, int(p3_bar_w * (self.hotzone_progress[2]/100.0)), bar_h))\n                pygame.draw.rect(self.screen, (255, 255, 255), (WIDTH//2 - p3_bar_w//2, 48, p3_bar_w, bar_h), 2)\n                self.blit_text_with_outline(f"P3 {int(self.hotzone_progress.get(2,0))}%", (WIDTH//2, 55), (255, 255, 255), center=True)\n            \n        # 하이스트 모드 금고 체력바 표시\n        if self.mode == "heist":\n            safe0 = next((p for p in self.players if p.team == 0 and p.archetype == "heist_safe"), None)\n            safe1 = next((p for p in self.players if p.team == 1 and p.archetype == "heist_safe"), None)\n            safe2 = next((p for p in self.players if p.team == 2 and p.archetype == "heist_safe"), None) if self.is_3p else None\n            bar_w, bar_h = 250, 15\n                \n            # 왼쪽 금고 (P1 진영)\n            if safe0:\n                s0_ratio = getattr(safe0, "display_hp", safe0.hp) / safe0.max_hp\n                pygame.draw.rect(self.screen, (100, 100, 100), (20, 20, bar_w, bar_h))\n                if s0_ratio > 0:\n                    pygame.draw.rect(self.screen, team_color[0], (20, 20, int(bar_w * s0_ratio), bar_h))\n                pygame.draw.rect(self.screen, (255, 255, 255), (20, 20, bar_w, bar_h), 2)\n                self.blit_text_with_outline(f"P1 {int(safe0.hp)}", (20 + bar_w//2, 27), (255, 255, 255), center=True)\n                \n            # 오른쪽 금고 (P2 진영)\n            if safe1:\n                s1_ratio = getattr(safe1, "display_hp", safe1.hp) / safe1.max_hp\n                pygame.draw.rect(self.screen, (100, 100, 100), (WIDTH - 20 - bar_w, 20, bar_w, bar_h))\n                if s1_ratio > 0:\n                    pygame.draw.rect(self.screen, team_color[1], (WIDTH - 20 - bar_w, 20, int(bar_w * s1_ratio), bar_h))\n                pygame.draw.rect(self.screen, (255, 255, 255), (WIDTH - 20 - bar_w, 20, bar_w, bar_h), 2)\n                self.blit_text_with_outline(f"P2 {int(safe1.hp)}", (WIDTH - 20 - bar_w//2, 27), (255, 255, 255), center=True)\n            \n            # 중앙 위쪽 금고 (P3 진영) - 3p 모드\n            if self.is_3p and safe2:\n                s2_ratio = getattr(safe2, "display_hp", safe2.hp) / safe2.max_hp\n                p3_bar_w = 260\n                pygame.draw.rect(self.screen, (100, 100, 100), (WIDTH//2 - p3_bar_w//2, 48, p3_bar_w, bar_h))\n                if s2_ratio > 0:\n                    pygame.draw.rect(self.screen, team_color[2], (WIDTH//2 - p3_bar_w//2, 48, int(p3_bar_w * s2_ratio), bar_h))\n                pygame.draw.rect(self.screen, (255, 255, 255), (WIDTH//2 - p3_bar_w//2, 48, p3_bar_w, bar_h), 2)\n                self.blit_text_with_outline(f"P3 {int(safe2.hp)}", (WIDTH//2, 55), (255, 255, 255), center=True)\n        else:\n            # 2. 스코어 표시 (하이스트 모드가 아닐 때만)\n            if self.is_3p:\n                score_str = f"{self.rounds_won.get(0,0)} : {self.rounds_won.get(2,0)} : {self.rounds_won.get(1,0)}"\n            else:\n                score_str = f"{self.rounds_won[0]} : {self.rounds_won[1]}"\n            self.blit_text_with_outline(score_str, (WIDTH//2, 40), (200, 200, 200), center=True)\n        \n'
rep(_old_top, "        _bs_top_hud(self, teams, team_color)\n        \n")

# ---- 48: 경쟁전 로컬 — AI(P2) 밴/픽 ----
rep("""        _cn = _CN()
        if _cn is not None and not _remote and not _cn.my_turn(phase, current_picker):
            temp_select_idx = None
            return
""", """        _cn = _CN()
        if _cn is not None and not _remote and not _cn.my_turn(phase, current_picker):
            temp_select_idx = None
            return
        if _cn is None and not _remote and (phase == 1 or (phase == 3 and current_picker == 1)):
            temp_select_idx = None                       # 로컬: P2 차례는 AI 가 알아서 함
            return
""")
rep("""        dr_rec = _dr_recommend(comp_mode, phase, all_bans, all_picks, dr_my, dr_enemy)

        fx_ban_effects""", """        dr_rec = _dr_recommend(comp_mode, phase, all_bans, all_picks, dr_my, dr_enemy)
        if _cn is None and not coin_phase and choosing and (phase == 1 or (phase == 3 and current_picker == 1)):
            _ai_wait = globals().get('_BS_AI_DRAFT', [0.0])
            _ai_wait[0] += dt
            globals()['_BS_AI_DRAFT'] = _ai_wait
            if _ai_wait[0] > 1.2:
                _ai_wait[0] = 0.0
                _lst = dr_rec.get("bans" if phase == 1 else "picks") or []
                _lst = [x[0] for x in _lst if x[0] not in unavailable]
                if not _lst:
                    _lst = [a for a in archetypes if a not in unavailable]
                if _lst:
                    _sv = idx
                    idx = -5
                    temp_select_idx = -5
                    commit_selection(_lst[0], fx_t=0.9, _remote=True)
                    idx = _sv
                    temp_select_idx = None
                    all_bans = p1_bans + p2_bans
                    all_picks = p1_picks + p2_picks
                    unavailable = all_bans + all_picks
        else:
            if '_BS_AI_DRAFT' in globals():
                globals()['_BS_AI_DRAFT'][0] = 0.0

        fx_ban_effects""")


# 슬래셔: 은신 중에는 자동 평타 금지 (E 재사용으로 기습)
rep("            if aim.length_squared() > 0:\n                h.fire(self.time, aim)\n",
    "            if aim.length_squared() > 0 and not (h.archetype == 'slasher' and self.time < getattr(h, 'bs_stealth_until', 0.0)):\n                h.fire(self.time, aim)\n")


# ============ 49. AI 가 게임모드 목표대로 움직이고, 탄을 제대로 피하고, 더 정확히 쏨 ============
rep("class World:\n", r'''def _bs_team_gems(w):
    tg = {}
    for p in w.players:
        if p.alive and p.archetype != "heist_safe":
            tg[p.team] = tg.get(p.team, 0) + getattr(p, "gems_count", 0)
    return tg


def _bs_obj_target(self, target, enemies):
    w = self.world
    mode = getattr(w, "mode", "")
    if mode not in ("gemgrab", "hotzone", "heist") or getattr(w, "is_training", False) or getattr(w, "boss_hunt", False):
        return target
    try:
        reach = max(self.range, 220.0)
        fighters = [e for e in enemies if e.archetype != "heist_safe"]
        if mode == "heist":
            safes = [e for e in enemies if e.archetype == "heist_safe"]
            if safes:
                es = min(safes, key=lambda e: (e.pos - self.pos).length_squared())
                nf = min(fighters, key=lambda e: (e.pos - self.pos).length_squared()) if fighters else None
                nfd = (nf.pos - self.pos).length() if nf is not None else 9999.0
                if target.archetype == "heist_safe":
                    if nf is not None and nfd < reach * 0.9:
                        return nf
                elif nfd > reach * 1.25:
                    return es
        elif mode == "gemgrab":
            best = None
            for e in fighters:
                gc = getattr(e, "gems_count", 0)
                d = (e.pos - self.pos).length()
                if gc >= 3 and d < reach * 1.5 and (best is None or gc > getattr(best, "gems_count", 0)):
                    best = e
            if best is not None and (target.pos - self.pos).length() > reach * 0.45:
                return best
        elif mode == "hotzone":
            c, R = w.hotzone_center, w.hotzone_radius
            if (target.pos - c).length() > R:
                for e in fighters:
                    if (e.pos - c).length() <= R and (e.pos - self.pos).length() < reach * 1.5:
                        return e
    except Exception:
        pass
    return target


def _bs_obj_move(self, mv, target, dist, enemies):
    w = self.world
    mode = getattr(w, "mode", "")
    if mode not in ("gemgrab", "hotzone", "heist") or getattr(w, "is_training", False) or getattr(w, "boss_hunt", False):
        return mv
    try:
        fighters = [e for e in enemies if e.archetype != "heist_safe"]
        ne = min(((e.pos - self.pos).length() for e in fighters), default=9999.0)
        reach = max(self.range, 220.0)
        fight = ne < reach * 1.15
        goal = None
        s_idle, s_fight = 0.85, 0.28
        hold = False
        allies = [p for p in w.players if p.alive and p.team == self.team and p.archetype != "heist_safe"]
        if mode == "hotzone":
            c, R = w.hotzone_center, w.hotzone_radius
            dz = (c - self.pos).length()
            en_in = sum(1 for e in fighters if (e.pos - c).length() <= R)
            my_in = sum(1 for p in allies if (p.pos - c).length() <= R)
            my_prog = w.hotzone_progress.get(self.team, 0.0)
            en_prog = max([v for t, v in w.hotzone_progress.items() if t != self.team] or [0.0])
            if en_prog > my_prog + 10 or (en_in > 0 and my_in == 0):
                goal, s_idle, s_fight = c, 0.95, (0.85 if ne > reach * 0.4 else 0.4)
            elif dz > R * 0.55:
                goal, s_idle, s_fight = c, 0.95, (0.75 if dz > R * 1.0 else 0.5)
            elif not fight and my_in > 0 and en_in == 0:
                hold = True
            elif fight and dz > R * 0.8:
                goal, s_idle, s_fight = c, 0.9, 0.55
        elif mode == "gemgrab":
            tg = _bs_team_gems(w)
            cd = getattr(w, "gem_countdown_active", False)
            cteam = getattr(w, "gem_countdown_team", None)
            if cd and cteam == self.team:
                mine_g = getattr(self, "gems_count", 0)
                if mine_g > 0 or ne < reach * 1.6:
                    away = vec2()
                    for e in fighters:
                        dd = (self.pos - e.pos)
                        L = dd.length()
                        if 1 < L < 800:
                            away += dd / (L * L) * 800
                    if away.length_squared() > 0:
                        goal = self.pos + away.normalize() * 300
                        s_idle, s_fight = 0.9, 0.75 if mine_g > 0 else 0.35
                else:
                    car = [p for p in allies if getattr(p, "gems_count", 0) > 0]
                    if car and fighters:
                        cp = min(car, key=lambda p: (p.pos - self.pos).length_squared())
                        ep = min(fighters, key=lambda e: (e.pos - cp.pos).length_squared())
                        dv = ep.pos - cp.pos
                        goal = cp.pos + (dv.normalize() * 130 if dv.length_squared() > 0 else vec2())
                        s_idle, s_fight = 0.8, 0.4
            elif cd and cteam != self.team:
                car = [e for e in fighters if e.team == cteam and getattr(e, "gems_count", 0) > 0] or [e for e in fighters if e.team == cteam]
                if car:
                    cp = min(car, key=lambda e: (e.pos - self.pos).length_squared())
                    goal, s_idle, s_fight = cp.pos, 0.95, 0.7
            else:
                gems = list(getattr(w, "gems", []))
                if gems:
                    g = min(gems, key=lambda p: (p - self.pos).length_squared())
                    mine_d = (g - self.pos).length()
                    en_d = min(((e.pos - g).length() for e in fighters), default=9999.0)
                    if mine_d < en_d + 170 or ne > reach * 2:
                        goal, s_idle, s_fight = g, 0.95, (0.55 if mine_d < 300 else 0.35)
                if goal is None:
                    cx = w.hotzone_center if hasattr(w, "hotzone_center") else vec2(WIDTH // 2, HEIGHT // 2)
                    if (cx - self.pos).length() > 260:
                        goal, s_idle, s_fight = cx, 0.6, 0.15
        elif mode == "heist":
            safes_e = [e for e in enemies if e.archetype == "heist_safe"]
            safes_m = [p for p in w.players if p.alive and p.team == self.team and p.archetype == "heist_safe"]
            es = min(safes_e, key=lambda e: (e.pos - self.pos).length_squared()) if safes_e else None
            ms = safes_m[0] if safes_m else None
            order = [p for p in w.players if p.team == self.team and p.archetype != "heist_safe"]
            idx = order.index(self) if self in order else 0
            threat = None
            if ms is not None:
                near = [e for e in fighters if (e.pos - ms.pos).length() < 520]
                if near:
                    threat = min(near, key=lambda e: (e.pos - ms.pos).length_squared())
            defender = ms is not None and len(order) >= 3 and idx == 0
            if ms is not None and threat is not None and (defender or ms.hp < ms.max_hp * 0.5 or (threat.pos - ms.pos).length() < 300):
                goal, s_idle, s_fight = threat.pos, 0.9, 0.6
            elif defender:
                if es is not None and (ms.pos - self.pos).length() > 280:
                    goal, s_idle, s_fight = ms.pos, 0.85, 0.3
                else:
                    hold = True
            elif es is not None:
                if (es.pos - self.pos).length() > reach * 0.7:
                    goal, s_idle, s_fight = es.pos, 0.95, 0.5
                elif not fight:
                    hold = True
        if hold and not fight:
            return vec2()
        if goal is None:
            return mv
        v = goal - self.pos
        if v.length_squared() < 4:
            return mv
        sw = s_fight if fight else s_idle
        vn = v.normalize()
        if mv.length_squared() > 0:
            return mv.normalize() * (1.0 - sw) + vn * sw
        return vn * sw
    except Exception:
        return mv


class World:
''')
rep("            target = enemies[0]\n        self.target = target\n",
    "            target = enemies[0]\n        target = _bs_obj_target(self, target, enemies)\n        self.target = target\n")
rep("        dodge = vec2()\n        for b in self.world.bullets:\n",
    "        move_vec = _bs_obj_move(self, move_vec, target, dist, enemies)\n        dodge = vec2()\n        for b in self.world.bullets:\n")
rep("            side = vec2(-dir_b.y, dir_b.x)\n            if random.random() < 0.5:\n                side = -side\n            dodge += side * (1.0 - t_hit/0.6)\n",
    "            side = vec2(-dir_b.y, dir_b.x)\n"
    "            _lat = to_me.dot(side)\n"
    "            if abs(_lat) < 8:\n                _lat = getattr(self, '_bs_dsign', 1.0)\n"
    "            if _lat < 0:\n                side = -side\n"
    "            _pp = self.pos + side * 48\n"
    "            if self.world.grid.blocked(int(_pp.x // TILE), int(_pp.y // TILE)):\n                side = -side\n"
    "            self._bs_dsign = 1.0 if side.dot(vec2(-dir_b.y, dir_b.x)) > 0 else -1.0\n"
    "            dodge += side * (1.0 - t_hit/0.6) * 1.6\n")
rep("            move_vec += dodge * 0.9\n", "            move_vec += dodge * 1.4\n")
rep("    mixed_aim = aim * 0.85 + to * 0.15\n", "    mixed_aim = aim * 0.96 + to * 0.04\n")


# ============ 50. 고수 AI: 사람 상대일 때만 집중 사격 · 스킬 묵히지 않기 · 탄 예측 100% · 밴픽 AI ============
_PRO_AI_SRC = '''
def _bs_pro_on(self):
    w = self.world
    if getattr(w, "is_training", False) or getattr(w, "boss_hunt", False):
        return False
    for p in w.players:
        if p.alive and p.team != self.team and p.is_human and not getattr(p, "net_ai", False):
            return True
    return False


def _bs_pro_target(self, target, enemies):
    if not _bs_pro_on(self):
        return target
    w = self.world
    best, bs = None, 1e18
    for e in enemies:
        if e.archetype in ("heist_safe", "sandbag"):
            continue
        d = (e.pos - self.pos).length()
        if d > self.range * 1.5:
            continue
        if not w.grid.los((self.pos.x, self.pos.y), (e.pos.x, e.pos.y)):
            continue
        s = e.hp + d * 0.8 - (350.0 if (e.is_human and not getattr(e, "net_ai", False)) else 0.0)
        if s < bs:
            bs, best = s, e
    return best if best is not None else target


_PRO_SKIP = ("medic", "claude", "shield_counter", "guardian", "heist_safe", "sandbag", "bruiser_turret")


def _bs_pro_tick(self, target, enemies):
    if self.archetype in _PRO_SKIP or not _bs_pro_on(self):
        return
    t = self.world.time
    d = target.pos - self.pos
    L = d.length()
    for nm, cast in (("skill_q", self.cast_skill_q), ("skill_e", self.cast_skill_e)):
        s = getattr(self, nm, None)
        if s is None or (nm == "skill_e" and s is getattr(self, "skill_q", None)):
            continue
        key = "_bsp_" + nm
        if not s.can_use(t):
            setattr(self, key, None)
            continue
        since = getattr(self, key, None)
        if since is None:
            setattr(self, key, t)
            continue
        if t - since > 1.2 and 10 < L < self.range * 0.95:
            cast(t, d)
            setattr(self, key, None)


def _bs_ai_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        en_roles = [_drafter_role(x) for x in enemy]
        my_roles = [_drafter_role(x) for x in my]
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default

        def sc(a):
            r = _drafter_role(a)
            s = _TL_SCORE.get(_dr_tier_of(a), 50.0) * 2.0
            s += sum((_DR_COUNTER.get(r, {}).get(er, 1.0) - 1.0) for er in en_roles) * 18.0
            if not ban:
                s -= 6.0 * my_roles.count(r)
            return s
        return max(av, key=sc)
    except Exception:
        return default
'''
rep("def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key", _PRO_AI_SRC + "\n\ndef _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key")
rep("            target = enemies[0]\n        target = _bs_obj_target(self, target, enemies)\n        self.target = target\n",
    "            target = enemies[0]\n        target = _bs_obj_target(self, _bs_pro_target(self, target, enemies), enemies)\n        self.target = target\n        _bs_pro_tick(self, target, enemies)\n")
rep("                    commit_selection(_lst[0], fx_t=0.9, _remote=True)\n",
    "                    commit_selection(_bs_ai_pick(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0]), fx_t=0.9, _remote=True)\n")
rep("    mixed_aim = aim * 0.96 + to * 0.04\n", "    mixed_aim = aim * 0.99 + to * 0.01\n")


# ---- 51. 고수 AI 2단계: 탄 궤적 읽기 · 응급 대시 · 스트레이핑 · 거리 유지 · 실측 승률 기반 픽 ----
_BS_STR_TXT = ""
rep("def _bs_pro_on(self):\n    w = self.world\n",
    "_BS_PRO_F = {'dodge': True, 'strafe': True, 'space': False}\n"
    "_BS_STR = {'ranger': 20, 'oblivion': 59, 'corrupted_toxic': 36, 'yuta': 34, 'guardian': 17, 'charger': 87, 'gundevil': 7, 'magma': 58, 'warden': 91, 'tank': 6, 'storm': 79, 'frost': 82, 'reze': 14, 'yoon_suk_yeol': 71, 'mahoraga': 71, 'assassin': 49, 'zeropang': 91, 'gojo_shibuya': 85, 'erceus': 29, 'spiderman': 65, 'akani': 16, 'shironi': 44, 'nytrom': 21, 'soul_master': 33, 'toji': 50, 'marionettist': 54, 'nebulloid': 88, 'mogger': 69, 'higuruma': 20, 'baldwin_iv': 57, 'bruiser': 58, 'gojo': 72, 'eclipse': 12, 'medic': 31, 'midorini': 76, 'sheep_eat_human': 20, 'toxic': 94, 'ember': 34, 'leesin_corrupted': 65, 'grenadier': 69, 'full_rage': 86, 'death_creator': 31, 'tokyo_madness': 70, 'reguard': 15, 'sans': 75, 'warigari': 68, 'inferno': 58, 'alea': 26, 'infinity_detector': 15, 'artillery': 89, 'villain': 57, 'hitman': 9, 'nebula': 40, 'yokai': 73, 'aoni': 72, 'aizo': 28, 'voltrix': 66, 'vanguard': 72, 'scout': 24, 'subaru': 19, 'trickster': 11, 'trapper': 66, 'coco': 39, 'leesin': 30, 'claude': 53, 'perfect_face': 24, 'sacrifice': 52, 'naoya': 37, 'alphamale': 34, 'yoru': 53, 'reaper': 84, 'makima': 34, 'red_dragon_apocalypse': 43, 'saber': 76, 'aizen': 32, 'despair': 10, 'crashno': 39, 'yoin': 69, 'shadow': 30, 'rewinder': 45, 'indominus': 69, 'jogo': 74, 'mocobomb': 69, 'chunram': 9, 'saitama': 86, 'avantgarde': 37, 'sukuna': 79, 'denji': 44, 'psyker': 90, 'bunnyhop': 67, 'okinawa': 33, 'hakari': 68, 'grabber': 64, 'cheater': 11, 'shockworld': 84, 'shield_counter': 20, 'reinhard': 61, 'slasher': 67, 'ragdoller': 73, 'nonbreath': 63, 'bibimmyeon': 73, 'rainbowking': 57}\n\n\ndef _bs_pro_on(self):\n    if getattr(self, '_bs_force_pro', False):\n        return True\n    w = self.world\n")
rep("            s = _TL_SCORE.get(_dr_tier_of(a), 50.0) * 2.0\n            s += sum(",
    "            _t = _TL_SCORE.get(_dr_tier_of(a), 50.0)\n            s = float(_BS_STR.get(a, _t)) * 1.6 + _t * 0.6\n            s += sum(")
_PRO_MOVE = """
def _bs_pro_move(self, mv, target, dist, los, dt):
    if not _bs_pro_on(self):
        return mv
    w = self.world
    t = w.time
    thr = vec2()
    urgent = False
    for b in w.bullets:
        if not b.alive or not b.owner or b.owner.team == self.team:
            continue
        v = b.vel
        sp = v.length()
        if sp < 1.0:
            continue
        db = v / sp
        rel = self.pos - b.pos
        al = rel.dot(db)
        if al < -self.radius or al > sp * 1.0:
            continue
        side0 = vec2(-db.y, db.x)
        perp = rel.dot(side0)
        reach = self.radius + getattr(b, 'radius', 8) + 16
        if abs(perp) > reach + 34:
            continue
        th = max(al, 0.0) / sp
        wt = 1.0 - th
        if abs(perp) < 7:
            sg = getattr(self, '_bs_dsign', 1.0)
        else:
            sg = 1.0 if perp >= 0 else -1.0
        push = side0 * sg
        _pp = self.pos + push * 52
        if w.grid.blocked(int(_pp.x // TILE), int(_pp.y // TILE)):
            push = push * -1
            sg = -sg
        self._bs_dsign = sg
        thr += push * wt * (1.7 if abs(perp) < reach else 0.8)
        if th < 0.2 and abs(perp) < reach:
            urgent = True
    if thr.length_squared() > 1.0:
        thr = thr.normalize()
    if not _BS_PRO_F['dodge']:
        thr = vec2()
    if thr.length_squared() > 0:
        mv = mv + thr * 2.4
        if urgent and hasattr(self, 'slide') and getattr(self, 'slide_ready', 0.0) <= t and getattr(self, 'slide_until', 0.0) <= t:
            self.slide(t, thr)
    if los and target is not None and dist > 1:
        tn = (target.pos - self.pos) / dist
        if t >= getattr(self, '_bs_flip_at', 0.0):
            self._bs_flip_at = t + random.uniform(0.35, 0.9)
            self._bs_strafe = -getattr(self, '_bs_strafe', 1.0) if random.random() < 0.8 else getattr(self, '_bs_strafe', 1.0)
        sg = getattr(self, '_bs_strafe', 1.0)
        st = vec2(-tn.y, tn.x) * sg
        _pp = self.pos + st * 52
        if w.grid.blocked(int(_pp.x // TILE), int(_pp.y // TILE)):
            self._bs_strafe = -sg
            st = st * -1
        if dist < self.range * 1.3 and _BS_PRO_F['strafe']:
            mv = mv + st * 0.65
        if self.range > 260 and _BS_PRO_F['space']:
            if dist < self.range * 0.5:
                mv = mv - tn * 0.9
            elif dist > self.range * 0.88 and dist < self.range * 1.6:
                mv = mv + tn * 0.4
    return mv

"""
rep("def _bs_pro_target(self, target, enemies):", _PRO_MOVE + "\ndef _bs_pro_target(self, target, enemies):")
rep("        if dodge.length_squared() > 0:\n            move_vec += dodge * 1.4\n        self.move(dt, self.world.grid, move_vec)\n",
    "        if dodge.length_squared() > 0:\n            move_vec += dodge * 1.4\n        move_vec = _bs_pro_move(self, move_vec, target, dist, los_to_target, dt)\n        self.move(dt, self.world.grid, move_vec)\n")
