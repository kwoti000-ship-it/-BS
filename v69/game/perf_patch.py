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

_PAIR_SRC = r"""
# ---- 52. 밴픽 AI 3단계: 실측 1대1 승률 행렬로 상대 조합 전체에 대한 기대 승률을 계산해서 픽/밴 ----
_BS_PAIR = {'ranger|oblivion': 0.0, 'oblivion|ranger': 1.0, 'ranger|corrupted_toxic': 1.0, 'corrupted_toxic|ranger': 0.0, 'ranger|yuta': 1.0, 'yuta|ranger': 0.0, 'ranger|guardian': 1.0, 'guardian|ranger': 0.0, 'ranger|charger': 0.0, 'charger|ranger': 1.0, 'ranger|gundevil': 1.0, 'gundevil|ranger': 0.0, 'ranger|magma': 0.0, 'magma|ranger': 1.0, 'ranger|warden': 0.0, 'warden|ranger': 1.0, 'tank|storm': 0.0, 'storm|tank': 1.0, 'tank|frost': 0.0, 'frost|tank': 1.0, 'tank|ranger': 1.0, 'ranger|tank': 0.0, 'tank|corrupted_toxic': 0.0, 'corrupted_toxic|tank': 1.0, 'tank|magma': 0.0, 'magma|tank': 1.0, 'tank|reze': 0.0, 'reze|tank': 1.0, 'tank|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|tank': 1.0, 'tank|mahoraga': 0.0, 'mahoraga|tank': 1.0, 'assassin|zeropang': 0.0, 'zeropang|assassin': 1.0, 'assassin|gojo_shibuya': 0.0, 'gojo_shibuya|assassin': 1.0, 'assassin|erceus': 1.0, 'erceus|assassin': 0.0, 'assassin|spiderman': 0.0, 'spiderman|assassin': 1.0, 'assassin|akani': 1.0, 'akani|assassin': 0.0, 'assassin|shironi': 1.0, 'shironi|assassin': 0.0, 'assassin|nytrom': 0.0, 'nytrom|assassin': 1.0, 'assassin|soul_master': 1.0, 'soul_master|assassin': 0.0, 'toji|marionettist': 0.0, 'marionettist|toji': 1.0, 'toji|nebulloid': 0.0, 'nebulloid|toji': 1.0, 'toji|mogger': 0.0, 'mogger|toji': 1.0, 'toji|higuruma': 1.0, 'higuruma|toji': 0.0, 'toji|baldwin_iv': 0.0, 'baldwin_iv|toji': 1.0, 'toji|bruiser': 0.0, 'bruiser|toji': 1.0, 'toji|gojo': 0.0, 'gojo|toji': 1.0, 'toji|eclipse': 1.0, 'eclipse|toji': 0.0, 'medic|midorini': 0.0, 'midorini|medic': 1.0, 'medic|sheep_eat_human': 0.0, 'sheep_eat_human|medic': 1.0, 'medic|mahoraga': 1.0, 'mahoraga|medic': 0.0, 'medic|toxic': 0.0, 'toxic|medic': 1.0, 'medic|ember': 1.0, 'ember|medic': 0.0, 'medic|leesin_corrupted': 0.0, 'leesin_corrupted|medic': 1.0, 'medic|ranger': 1.0, 'ranger|medic': 0.0, 'medic|gojo_shibuya': 0.0, 'gojo_shibuya|medic': 1.0, 'grenadier|full_rage': 0.0, 'full_rage|grenadier': 1.0, 'grenadier|tank': 1.0, 'tank|grenadier': 0.0, 'grenadier|death_creator': 1.0, 'death_creator|grenadier': 0.0, 'grenadier|soul_master': 1.0, 'soul_master|grenadier': 0.0, 'grenadier|tokyo_madness': 0.0, 'tokyo_madness|grenadier': 1.0, 'grenadier|reguard': 1.0, 'reguard|grenadier': 0.0, 'grenadier|mogger': 0.0, 'mogger|grenadier': 1.0, 'grenadier|gojo_shibuya': 0.0, 'gojo_shibuya|grenadier': 1.0, 'guardian|sans': 0.0, 'sans|guardian': 1.0, 'guardian|marionettist': 0.0, 'marionettist|guardian': 1.0, 'guardian|shironi': 0.0, 'shironi|guardian': 1.0, 'guardian|warigari': 0.0, 'warigari|guardian': 1.0, 'guardian|inferno': 0.0, 'inferno|guardian': 1.0, 'guardian|magma': 0.0, 'magma|guardian': 1.0, 'guardian|alea': 0.5, 'alea|guardian': 0.5, 'guardian|infinity_detector': 0.0, 'infinity_detector|guardian': 1.0, 'artillery|villain': 1.0, 'villain|artillery': 0.0, 'artillery|hitman': 1.0, 'hitman|artillery': 0.0, 'artillery|nebula': 1.0, 'nebula|artillery': 0.0, 'artillery|yokai': 1.0, 'yokai|artillery': 0.0, 'artillery|nytrom': 1.0, 'nytrom|artillery': 0.0, 'artillery|aoni': 1.0, 'aoni|artillery': 0.0, 'artillery|aizo': 1.0, 'aizo|artillery': 0.0, 'artillery|voltrix': 1.0, 'voltrix|artillery': 0.0, 'vanguard|scout': 1.0, 'scout|vanguard': 0.0, 'vanguard|reze': 0.0, 'reze|vanguard': 1.0, 'vanguard|subaru': 1.0, 'subaru|vanguard': 0.0, 'vanguard|sheep_eat_human': 1.0, 'sheep_eat_human|vanguard': 0.0, 'vanguard|mogger': 1.0, 'mogger|vanguard': 0.0, 'vanguard|nebulloid': 1.0, 'nebulloid|vanguard': 0.0, 'vanguard|trickster': 1.0, 'trickster|vanguard': 0.0, 'vanguard|yuta': 1.0, 'yuta|vanguard': 0.0, 'trapper|gundevil': 1.0, 'gundevil|trapper': 0.0, 'trapper|coco': 1.0, 'coco|trapper': 0.0, 'trapper|leesin': 1.0, 'leesin|trapper': 0.0, 'trapper|zeropang': 0.0, 'zeropang|trapper': 1.0, 'trapper|frost': 0.0, 'frost|trapper': 1.0, 'trapper|trickster': 1.0, 'trickster|trapper': 0.0, 'trapper|baldwin_iv': 1.0, 'baldwin_iv|trapper': 0.0, 'trapper|shironi': 1.0, 'shironi|trapper': 0.0, 'storm|claude': 1.0, 'claude|storm': 0.0, 'storm|grenadier': 1.0, 'grenadier|storm': 0.0, 'storm|leesin': 1.0, 'leesin|storm': 0.0, 'storm|spiderman': 1.0, 'spiderman|storm': 0.0, 'storm|subaru': 1.0, 'subaru|storm': 0.0, 'storm|eclipse': 1.0, 'eclipse|storm': 0.0, 'storm|reze': 1.0, 'reze|storm': 0.0, 'storm|artillery': 0.0, 'artillery|storm': 1.0, 'scout|perfect_face': 0.5, 'perfect_face|scout': 0.5, 'scout|sacrifice': 0.0, 'sacrifice|scout': 1.0, 'scout|naoya': 0.0, 'naoya|scout': 1.0, 'scout|sans': 0.0, 'sans|scout': 1.0, 'scout|alphamale': 1.0, 'alphamale|scout': 0.0, 'scout|toji': 0.0, 'toji|scout': 1.0, 'scout|inferno': 0.0, 'inferno|scout': 1.0, 'scout|leesin_corrupted': 0.0, 'leesin_corrupted|scout': 1.0, 'bruiser|yoru': 0.0, 'yoru|bruiser': 1.0, 'bruiser|nebula': 1.0, 'nebula|bruiser': 0.0, 'bruiser|reaper': 0.0, 'reaper|bruiser': 1.0, 'bruiser|soul_master': 1.0, 'soul_master|bruiser': 0.0, 'bruiser|death_creator': 1.0, 'death_creator|bruiser': 0.0, 'bruiser|makima': 1.0, 'makima|bruiser': 0.0, 'bruiser|red_dragon_apocalypse': 0.5, 'red_dragon_apocalypse|bruiser': 0.5, 'bruiser|leesin_corrupted': 0.0, 'leesin_corrupted|bruiser': 1.0, 'toxic|saber': 1.0, 'saber|toxic': 0.0, 'toxic|sans': 1.0, 'sans|toxic': 0.0, 'toxic|aizen': 1.0, 'aizen|toxic': 0.0, 'toxic|sacrifice': 0.0, 'sacrifice|toxic': 1.0, 'toxic|despair': 1.0, 'despair|toxic': 0.0, 'toxic|spiderman': 1.0, 'spiderman|toxic': 0.0, 'toxic|tank': 1.0, 'tank|toxic': 0.0, 'frost|sans': 1.0, 'sans|frost': 0.0, 'frost|crashno': 1.0, 'crashno|frost': 0.0, 'frost|reguard': 1.0, 'reguard|frost': 0.0, 'frost|yokai': 1.0, 'yokai|frost': 0.0, 'frost|mogger': 0.0, 'mogger|frost': 1.0, 'frost|reze': 1.0, 'reze|frost': 0.0, 'frost|sheep_eat_human': 1.0, 'sheep_eat_human|frost': 0.0, 'warden|soul_master': 1.0, 'soul_master|warden': 0.0, 'warden|midorini': 0.0, 'midorini|warden': 1.0, 'warden|perfect_face': 1.0, 'perfect_face|warden': 0.0, 'warden|grenadier': 1.0, 'grenadier|warden': 0.0, 'warden|charger': 1.0, 'charger|warden': 0.0, 'warden|sans': 1.0, 'sans|warden': 0.0, 'warden|magma': 1.0, 'magma|warden': 0.0, 'warden|hitman': 1.0, 'hitman|warden': 0.0, 'ember|yuta': 1.0, 'yuta|ember': 0.0, 'ember|makima': 0.0, 'makima|ember': 1.0, 'ember|gojo': 0.5, 'gojo|ember': 0.5, 'ember|corrupted_toxic': 1.0, 'corrupted_toxic|ember': 0.0, 'ember|zeropang': 0.0, 'zeropang|ember': 1.0, 'ember|subaru': 1.0, 'subaru|ember': 0.0, 'ember|coco': 1.0, 'coco|ember': 0.0, 'ember|warden': 0.0, 'warden|ember': 1.0, 'zeropang|artillery': 0.0, 'artillery|zeropang': 1.0, 'zeropang|aoni': 1.0, 'aoni|zeropang': 0.0, 'zeropang|voltrix': 1.0, 'voltrix|zeropang': 0.0, 'zeropang|hitman': 1.0, 'hitman|zeropang': 0.0, 'zeropang|oblivion': 1.0, 'oblivion|zeropang': 0.0, 'zeropang|yoin': 1.0, 'yoin|zeropang': 0.0, 'zeropang|shadow': 1.0, 'shadow|zeropang': 0.0, 'zeropang|alea': 1.0, 'alea|zeropang': 0.0, 'voltrix|tank': 1.0, 'tank|voltrix': 0.0, 'voltrix|spiderman': 0.0, 'spiderman|voltrix': 1.0, 'voltrix|soul_master': 1.0, 'soul_master|voltrix': 0.0, 'voltrix|rewinder': 0.0, 'rewinder|voltrix': 1.0, 'voltrix|indominus': 1.0, 'indominus|voltrix': 0.0, 'voltrix|mahoraga': 1.0, 'mahoraga|voltrix': 0.0, 'voltrix|sheep_eat_human': 1.0, 'sheep_eat_human|voltrix': 0.0, 'voltrix|jogo': 0.0, 'jogo|voltrix': 1.0, 'spiderman|leesin_corrupted': 1.0, 'leesin_corrupted|spiderman': 0.0, 'spiderman|alea': 1.0, 'alea|spiderman': 0.0, 'spiderman|nytrom': 1.0, 'nytrom|spiderman': 0.0, 'spiderman|full_rage': 0.0, 'full_rage|spiderman': 1.0, 'spiderman|claude': 1.0, 'claude|spiderman': 0.0, 'spiderman|villain': 1.0, 'villain|spiderman': 0.0, 'spiderman|scout': 1.0, 'scout|spiderman': 0.0, 'spiderman|yoru': 0.5, 'yoru|spiderman': 0.5, 'mocobomb|ranger': 1.0, 'ranger|mocobomb': 0.0, 'mocobomb|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|mocobomb': 0.0, 'mocobomb|perfect_face': 1.0, 'perfect_face|mocobomb': 0.0, 'mocobomb|sans': 1.0, 'sans|mocobomb': 0.0, 'mocobomb|mahoraga': 0.0, 'mahoraga|mocobomb': 1.0, 'mocobomb|gojo': 1.0, 'gojo|mocobomb': 0.0, 'mocobomb|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|mocobomb': 0.0, 'mocobomb|chunram': 1.0, 'chunram|mocobomb': 0.0, 'crashno|aizen': 0.0, 'aizen|crashno': 1.0, 'crashno|chunram': 1.0, 'chunram|crashno': 0.0, 'crashno|medic': 0.0, 'medic|crashno': 1.0, 'crashno|saitama': 0.0, 'saitama|crashno': 1.0, 'crashno|mogger': 0.0, 'mogger|crashno': 1.0, 'crashno|hitman': 1.0, 'hitman|crashno': 0.0, 'crashno|avantgarde': 0.0, 'avantgarde|crashno': 1.0, 'crashno|ranger': 1.0, 'ranger|crashno': 0.0, 'nebulloid|tank': 1.0, 'tank|nebulloid': 0.0, 'nebulloid|soul_master': 1.0, 'soul_master|nebulloid': 0.0, 'nebulloid|alphamale': 1.0, 'alphamale|nebulloid': 0.0, 'nebulloid|gojo_shibuya': 0.0, 'gojo_shibuya|nebulloid': 1.0, 'nebulloid|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|nebulloid': 0.0, 'nebulloid|gundevil': 1.0, 'gundevil|nebulloid': 0.0, 'nebulloid|yoin': 1.0, 'yoin|nebulloid': 0.0, 'nebulloid|yuta': 1.0, 'yuta|nebulloid': 0.0, 'gojo|assassin': 1.0, 'assassin|gojo': 0.0, 'gojo|shironi': 1.0, 'shironi|gojo': 0.0, 'gojo|reze': 1.0, 'reze|gojo': 0.0, 'gojo|warden': 0.0, 'warden|gojo': 1.0, 'gojo|inferno': 0.5, 'inferno|gojo': 0.5, 'gojo|nebulloid': 0.0, 'nebulloid|gojo': 1.0, 'gojo|scout': 1.0, 'scout|gojo': 0.0, 'sukuna|claude': 1.0, 'claude|sukuna': 0.0, 'sukuna|ember': 1.0, 'ember|sukuna': 0.0, 'sukuna|denji': 1.0, 'denji|sukuna': 0.0, 'sukuna|chunram': 1.0, 'chunram|sukuna': 0.0, 'sukuna|midorini': 1.0, 'midorini|sukuna': 0.0, 'sukuna|scout': 1.0, 'scout|sukuna': 0.0, 'sukuna|artillery': 0.0, 'artillery|sukuna': 1.0, 'sukuna|grenadier': 1.0, 'grenadier|sukuna': 0.0, 'reaper|indominus': 1.0, 'indominus|reaper': 0.0, 'reaper|shadow': 1.0, 'shadow|reaper': 0.0, 'reaper|akani': 1.0, 'akani|reaper': 0.0, 'reaper|assassin': 1.0, 'assassin|reaper': 0.0, 'reaper|vanguard': 1.0, 'vanguard|reaper': 0.0, 'reaper|sukuna': 0.0, 'sukuna|reaper': 1.0, 'reaper|mogger': 0.0, 'mogger|reaper': 1.0, 'reaper|leesin_corrupted': 0.5, 'leesin_corrupted|reaper': 0.5, 'leesin|midorini': 0.0, 'midorini|leesin': 1.0, 'leesin|despair': 1.0, 'despair|leesin': 0.0, 'leesin|guardian': 1.0, 'guardian|leesin': 0.0, 'leesin|marionettist': 0.0, 'marionettist|leesin': 1.0, 'leesin|indominus': 0.0, 'indominus|leesin': 1.0, 'leesin|avantgarde': 1.0, 'avantgarde|leesin': 0.0, 'leesin|leesin_corrupted': 0.0, 'leesin_corrupted|leesin': 1.0, 'leesin|aizen': 1.0, 'aizen|leesin': 0.0, 'psyker|yuta': 1.0, 'yuta|psyker': 0.0, 'psyker|sans': 1.0, 'sans|psyker': 0.0, 'psyker|shadow': 1.0, 'shadow|psyker': 0.0, 'psyker|subaru': 1.0, 'subaru|psyker': 0.0, 'psyker|bunnyhop': 1.0, 'bunnyhop|psyker': 0.0, 'psyker|gojo_shibuya': 0.0, 'gojo_shibuya|psyker': 1.0, 'psyker|sheep_eat_human': 1.0, 'sheep_eat_human|psyker': 0.0, 'psyker|inferno': 1.0, 'inferno|psyker': 0.0, 'higuruma|saber': 0.0, 'saber|higuruma': 1.0, 'higuruma|spiderman': 0.0, 'spiderman|higuruma': 1.0, 'higuruma|assassin': 1.0, 'assassin|higuruma': 0.0, 'higuruma|hitman': 1.0, 'hitman|higuruma': 0.0, 'higuruma|okinawa': 0.0, 'okinawa|higuruma': 1.0, 'higuruma|oblivion': 0.0, 'oblivion|higuruma': 1.0, 'higuruma|toxic': 0.0, 'toxic|higuruma': 1.0, 'higuruma|erceus': 0.5, 'erceus|higuruma': 0.5, 'hakari|saber': 0.0, 'saber|hakari': 1.0, 'hakari|sukuna': 0.0, 'sukuna|hakari': 1.0, 'hakari|yoru': 1.0, 'yoru|hakari': 0.0, 'hakari|subaru': 1.0, 'subaru|hakari': 0.0, 'hakari|reaper': 0.0, 'reaper|hakari': 1.0, 'hakari|trapper': 1.0, 'trapper|hakari': 0.0, 'hakari|hitman': 1.0, 'hitman|hakari': 0.0, 'hakari|saitama': 1.0, 'saitama|hakari': 0.0, 'grabber|despair': 1.0, 'despair|grabber': 0.0, 'grabber|saber': 0.0, 'saber|grabber': 1.0, 'grabber|assassin': 0.0, 'assassin|grabber': 1.0, 'grabber|psyker': 0.0, 'psyker|grabber': 1.0, 'grabber|spiderman': 1.0, 'spiderman|grabber': 0.0, 'grabber|warden': 0.0, 'warden|grabber': 1.0, 'grabber|cheater': 1.0, 'cheater|grabber': 0.0, 'grabber|reze': 1.0, 'reze|grabber': 0.0, 'rewinder|indominus': 0.0, 'indominus|rewinder': 1.0, 'rewinder|sacrifice': 1.0, 'sacrifice|rewinder': 0.0, 'rewinder|nebula': 1.0, 'nebula|rewinder': 0.0, 'rewinder|erceus': 1.0, 'erceus|rewinder': 0.0, 'rewinder|magma': 0.0, 'magma|rewinder': 1.0, 'rewinder|mocobomb': 0.0, 'mocobomb|rewinder': 1.0, 'rewinder|spiderman': 1.0, 'spiderman|rewinder': 0.0, 'rewinder|charger': 0.0, 'charger|rewinder': 1.0, 'bunnyhop|assassin': 1.0, 'assassin|bunnyhop': 0.0, 'bunnyhop|magma': 0.0, 'magma|bunnyhop': 1.0, 'bunnyhop|death_creator': 1.0, 'death_creator|bunnyhop': 0.0, 'bunnyhop|akani': 1.0, 'akani|bunnyhop': 0.0, 'bunnyhop|hakari': 0.5, 'hakari|bunnyhop': 0.5, 'bunnyhop|tank': 1.0, 'tank|bunnyhop': 0.0, 'bunnyhop|toji': 0.0, 'toji|bunnyhop': 1.0, 'bunnyhop|midorini': 0.0, 'midorini|bunnyhop': 1.0, 'sacrifice|shadow': 1.0, 'shadow|sacrifice': 0.0, 'sacrifice|leesin_corrupted': 1.0, 'leesin_corrupted|sacrifice': 0.0, 'sacrifice|subaru': 0.0, 'subaru|sacrifice': 1.0, 'sacrifice|perfect_face': 0.0, 'perfect_face|sacrifice': 1.0, 'sacrifice|toji': 0.0, 'toji|sacrifice': 1.0, 'sacrifice|charger': 1.0, 'charger|sacrifice': 0.0, 'sacrifice|magma': 1.0, 'magma|sacrifice': 0.0, 'sacrifice|trickster': 1.0, 'trickster|sacrifice': 0.0, 'shockworld|yuta': 1.0, 'yuta|shockworld': 0.0, 'shockworld|trapper': 1.0, 'trapper|shockworld': 0.0, 'shockworld|claude': 1.0, 'claude|shockworld': 0.0, 'shockworld|shironi': 1.0, 'shironi|shockworld': 0.0, 'shockworld|denji': 1.0, 'denji|shockworld': 0.0, 'shockworld|storm': 1.0, 'storm|shockworld': 0.0, 'shockworld|crashno': 1.0, 'crashno|shockworld': 0.0, 'shockworld|mogger': 1.0, 'mogger|shockworld': 0.0, 'reze|trapper': 0.5, 'trapper|reze': 0.5, 'reze|zeropang': 0.0, 'zeropang|reze': 1.0, 'reze|inferno': 0.0, 'inferno|reze': 1.0, 'reze|sheep_eat_human': 0.0, 'sheep_eat_human|reze': 1.0, 'reze|rewinder': 1.0, 'rewinder|reze': 0.0, 'reze|mogger': 0.0, 'mogger|reze': 1.0, 'reze|shadow': 0.0, 'shadow|reze': 1.0, 'reze|alea': 0.0, 'alea|reze': 1.0, 'nytrom|gojo_shibuya': 0.0, 'gojo_shibuya|nytrom': 1.0, 'nytrom|hitman': 1.0, 'hitman|nytrom': 0.0, 'nytrom|leesin_corrupted': 0.0, 'leesin_corrupted|nytrom': 1.0, 'nytrom|bruiser': 0.0, 'bruiser|nytrom': 1.0, 'nytrom|nebula': 0.0, 'nebula|nytrom': 1.0, 'nytrom|yokai': 0.0, 'yokai|nytrom': 1.0, 'nytrom|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|nytrom': 1.0, 'nytrom|cheater': 1.0, 'cheater|nytrom': 0.0, 'magma|tokyo_madness': 1.0, 'tokyo_madness|magma': 0.0, 'magma|gojo_shibuya': 0.0, 'gojo_shibuya|magma': 1.0, 'magma|alphamale': 0.0, 'alphamale|magma': 1.0, 'magma|leesin': 1.0, 'leesin|magma': 0.0, 'magma|naoya': 1.0, 'naoya|magma': 0.0, 'magma|scout': 1.0, 'scout|magma': 0.0, 'magma|chunram': 1.0, 'chunram|magma': 0.0, 'despair|denji': 0.0, 'denji|despair': 1.0, 'despair|warden': 0.0, 'warden|despair': 1.0, 'despair|aizo': 0.0, 'aizo|despair': 1.0, 'despair|eclipse': 0.0, 'eclipse|despair': 1.0, 'despair|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|despair': 1.0, 'despair|sacrifice': 0.0, 'sacrifice|despair': 1.0, 'despair|tank': 1.0, 'tank|despair': 0.0, 'despair|naoya': 0.0, 'naoya|despair': 1.0, 'chunram|shield_counter': 0.0, 'shield_counter|chunram': 1.0, 'chunram|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|chunram': 1.0, 'chunram|indominus': 0.0, 'indominus|chunram': 1.0, 'chunram|nebula': 0.0, 'nebula|chunram': 1.0, 'chunram|sheep_eat_human': 1.0, 'sheep_eat_human|chunram': 0.0, 'chunram|guardian': 0.0, 'guardian|chunram': 1.0, 'chunram|zeropang': 0.0, 'zeropang|chunram': 1.0, 'chunram|soul_master': 0.0, 'soul_master|chunram': 1.0, 'mahoraga|reaper': 0.0, 'reaper|mahoraga': 1.0, 'mahoraga|shield_counter': 1.0, 'shield_counter|mahoraga': 0.0, 'mahoraga|ember': 1.0, 'ember|mahoraga': 0.0, 'mahoraga|reze': 1.0, 'reze|mahoraga': 0.0, 'mahoraga|vanguard': 1.0, 'vanguard|mahoraga': 0.0, 'mahoraga|claude': 1.0, 'claude|mahoraga': 0.0, 'mahoraga|aizo': 1.0, 'aizo|mahoraga': 0.0, 'mahoraga|avantgarde': 1.0, 'avantgarde|mahoraga': 0.0, 'jogo|sans': 0.0, 'sans|jogo': 1.0, 'jogo|yuta': 0.0, 'yuta|jogo': 1.0, 'jogo|death_creator': 0.0, 'death_creator|jogo': 1.0, 'jogo|reguard': 1.0, 'reguard|jogo': 0.0, 'jogo|eclipse': 1.0, 'eclipse|jogo': 0.0, 'jogo|bunnyhop': 1.0, 'bunnyhop|jogo': 0.0, 'jogo|shield_counter': 1.0, 'shield_counter|jogo': 0.0, 'jogo|vanguard': 1.0, 'vanguard|jogo': 0.0, 'makima|midorini': 0.0, 'midorini|makima': 1.0, 'makima|eclipse': 1.0, 'eclipse|makima': 0.0, 'makima|akani': 0.0, 'akani|makima': 1.0, 'makima|grenadier': 0.0, 'grenadier|makima': 1.0, 'makima|vanguard': 0.0, 'vanguard|makima': 1.0, 'makima|shironi': 0.0, 'shironi|makima': 1.0, 'makima|perfect_face': 1.0, 'perfect_face|makima': 0.0, 'makima|mogger': 0.0, 'mogger|makima': 1.0, 'naoya|mahoraga': 0.0, 'mahoraga|naoya': 1.0, 'naoya|grenadier': 0.0, 'grenadier|naoya': 1.0, 'naoya|warden': 0.0, 'warden|naoya': 1.0, 'naoya|yokai': 0.0, 'yokai|naoya': 1.0, 'naoya|full_rage': 0.0, 'full_rage|naoya': 1.0, 'naoya|coco': 1.0, 'coco|naoya': 0.0, 'naoya|bunnyhop': 0.0, 'bunnyhop|naoya': 1.0, 'yuta|cheater': 1.0, 'cheater|yuta': 0.0, 'yuta|voltrix': 0.0, 'voltrix|yuta': 1.0, 'yuta|akani': 0.0, 'akani|yuta': 1.0, 'yuta|zeropang': 0.0, 'zeropang|yuta': 1.0, 'yuta|gojo': 0.0, 'gojo|yuta': 1.0, 'yuta|avantgarde': 0.0, 'avantgarde|yuta': 1.0, 'yuta|leesin': 1.0, 'leesin|yuta': 0.0, 'yuta|marionettist': 0.0, 'marionettist|yuta': 1.0, 'erceus|mogger': 0.0, 'mogger|erceus': 1.0, 'erceus|shield_counter': 1.0, 'shield_counter|erceus': 0.0, 'erceus|nebulloid': 0.0, 'nebulloid|erceus': 1.0, 'erceus|alea': 1.0, 'alea|erceus': 0.0, 'erceus|shironi': 0.0, 'shironi|erceus': 1.0, 'erceus|bunnyhop': 0.0, 'bunnyhop|erceus': 1.0, 'erceus|scout': 0.0, 'scout|erceus': 1.0, 'denji|rewinder': 0.0, 'rewinder|denji': 1.0, 'denji|trapper': 0.0, 'trapper|denji': 1.0, 'denji|reaper': 0.0, 'reaper|denji': 1.0, 'denji|medic': 1.0, 'medic|denji': 0.0, 'denji|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|denji': 1.0, 'denji|sans': 0.0, 'sans|denji': 1.0, 'denji|oblivion': 0.0, 'oblivion|denji': 1.0, 'reinhard|sheep_eat_human': 1.0, 'sheep_eat_human|reinhard': 0.0, 'reinhard|yoin': 0.0, 'yoin|reinhard': 1.0, 'reinhard|erceus': 1.0, 'erceus|reinhard': 0.0, 'reinhard|saber': 0.0, 'saber|reinhard': 1.0, 'reinhard|trapper': 0.0, 'trapper|reinhard': 1.0, 'reinhard|aizo': 1.0, 'aizo|reinhard': 0.0, 'reinhard|guardian': 1.0, 'guardian|reinhard': 0.0, 'reinhard|grenadier': 0.0, 'grenadier|reinhard': 1.0, 'shadow|bunnyhop': 0.0, 'bunnyhop|shadow': 1.0, 'shadow|jogo': 0.0, 'jogo|shadow': 1.0, 'shadow|makima': 1.0, 'makima|shadow': 0.0, 'shadow|oblivion': 0.0, 'oblivion|shadow': 1.0, 'shadow|trapper': 0.0, 'trapper|shadow': 1.0, 'shadow|rewinder': 1.0, 'rewinder|shadow': 0.0, 'shadow|toxic': 0.0, 'toxic|shadow': 1.0, 'shadow|yuta': 0.0, 'yuta|shadow': 1.0, 'aizen|alphamale': 0.0, 'alphamale|aizen': 1.0, 'aizen|marionettist': 0.0, 'marionettist|aizen': 1.0, 'aizen|reguard': 1.0, 'reguard|aizen': 0.0, 'aizen|gojo': 0.0, 'gojo|aizen': 1.0, 'aizen|trickster': 1.0, 'trickster|aizen': 0.0, 'aizen|sans': 0.0, 'sans|aizen': 1.0, 'aizen|nebulloid': 0.0, 'nebulloid|aizen': 1.0, 'aizen|storm': 0.5, 'storm|aizen': 0.5, 'gundevil|baldwin_iv': 0.0, 'baldwin_iv|gundevil': 1.0, 'gundevil|gojo': 0.0, 'gojo|gundevil': 1.0, 'gundevil|villain': 0.0, 'villain|gundevil': 1.0, 'gundevil|psyker': 0.0, 'psyker|gundevil': 1.0, 'gundevil|sheep_eat_human': 0.0, 'sheep_eat_human|gundevil': 1.0, 'gundevil|hitman': 0.0, 'hitman|gundevil': 1.0, 'gundevil|yokai': 0.0, 'yokai|gundevil': 1.0, 'yokai|leesin': 1.0, 'leesin|yokai': 0.0, 'yokai|inferno': 1.0, 'inferno|yokai': 0.0, 'yokai|voltrix': 0.0, 'voltrix|yokai': 1.0, 'yokai|yoin': 0.0, 'yoin|yokai': 1.0, 'yokai|cheater': 1.0, 'cheater|yokai': 0.0, 'yokai|shironi': 1.0, 'shironi|yokai': 0.0, 'yokai|sacrifice': 1.0, 'sacrifice|yokai': 0.0, 'yokai|warden': 1.0, 'warden|yokai': 0.0, 'reguard|leesin_corrupted': 1.0, 'leesin_corrupted|reguard': 0.0, 'reguard|mahoraga': 0.0, 'mahoraga|reguard': 1.0, 'reguard|bunnyhop': 0.0, 'bunnyhop|reguard': 1.0, 'reguard|scout': 0.0, 'scout|reguard': 1.0, 'reguard|eclipse': 0.0, 'eclipse|reguard': 1.0, 'reguard|bruiser': 0.0, 'bruiser|reguard': 1.0, 'reguard|makima': 1.0, 'makima|reguard': 0.0, 'reguard|assassin': 0.0, 'assassin|reguard': 1.0, 'okinawa|infinity_detector': 1.0, 'infinity_detector|okinawa': 0.0, 'okinawa|despair': 1.0, 'despair|okinawa': 0.0, 'okinawa|trickster': 0.5, 'trickster|okinawa': 0.5, 'okinawa|cheater': 0.0, 'cheater|okinawa': 1.0, 'okinawa|toxic': 0.0, 'toxic|okinawa': 1.0, 'okinawa|warden': 0.0, 'warden|okinawa': 1.0, 'okinawa|artillery': 0.0, 'artillery|okinawa': 1.0, 'okinawa|mahoraga': 0.0, 'mahoraga|okinawa': 1.0, 'perfect_face|villain': 0.0, 'villain|perfect_face': 1.0, 'perfect_face|toji': 1.0, 'toji|perfect_face': 0.0, 'perfect_face|gojo': 0.0, 'gojo|perfect_face': 1.0, 'perfect_face|denji': 0.0, 'denji|perfect_face': 1.0, 'perfect_face|charger': 0.0, 'charger|perfect_face': 1.0, 'perfect_face|bruiser': 0.0, 'bruiser|perfect_face': 1.0, 'perfect_face|gundevil': 1.0, 'gundevil|perfect_face': 0.0, 'perfect_face|magma': 0.0, 'magma|perfect_face': 1.0, 'subaru|erceus': 0.0, 'erceus|subaru': 1.0, 'subaru|rewinder': 0.0, 'rewinder|subaru': 1.0, 'subaru|tank': 1.0, 'tank|subaru': 0.0, 'subaru|hitman': 0.0, 'hitman|subaru': 1.0, 'subaru|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|subaru': 1.0, 'subaru|voltrix': 0.0, 'voltrix|subaru': 1.0, 'subaru|ranger': 1.0, 'ranger|subaru': 0.0, 'subaru|inferno': 0.0, 'inferno|subaru': 1.0, 'infinity_detector|death_creator': 0.0, 'death_creator|infinity_detector': 1.0, 'infinity_detector|spiderman': 0.0, 'spiderman|infinity_detector': 1.0, 'infinity_detector|oblivion': 0.0, 'oblivion|infinity_detector': 1.0, 'infinity_detector|jogo': 0.0, 'jogo|infinity_detector': 1.0, 'infinity_detector|akani': 0.0, 'akani|infinity_detector': 1.0, 'infinity_detector|reaper': 0.0, 'reaper|infinity_detector': 1.0, 'infinity_detector|charger': 0.0, 'charger|infinity_detector': 1.0, 'infinity_detector|sacrifice': 1.0, 'sacrifice|infinity_detector': 0.0, 'mogger|midorini': 0.0, 'midorini|mogger': 1.0, 'mogger|shironi': 0.5, 'shironi|mogger': 0.5, 'mogger|full_rage': 0.0, 'full_rage|mogger': 1.0, 'mogger|death_creator': 0.0, 'death_creator|mogger': 1.0, 'mogger|alea': 1.0, 'alea|mogger': 0.0, 'mogger|psyker': 0.0, 'psyker|mogger': 1.0, 'mogger|ember': 1.0, 'ember|mogger': 0.0, 'oblivion|crashno': 0.0, 'crashno|oblivion': 1.0, 'oblivion|trapper': 0.0, 'trapper|oblivion': 1.0, 'oblivion|shockworld': 1.0, 'shockworld|oblivion': 0.0, 'oblivion|bunnyhop': 0.0, 'bunnyhop|oblivion': 1.0, 'oblivion|death_creator': 1.0, 'death_creator|oblivion': 0.0, 'oblivion|inferno': 1.0, 'inferno|oblivion': 0.0, 'oblivion|trickster': 1.0, 'trickster|oblivion': 0.0, 'oblivion|vanguard': 0.0, 'vanguard|oblivion': 1.0, 'red_dragon_apocalypse|toji': 0.0, 'toji|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|naoya': 1.0, 'naoya|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|scout': 1.0, 'scout|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|full_rage': 0.0, 'full_rage|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|gojo_shibuya': 0.0, 'gojo_shibuya|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|akani': 1.0, 'akani|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|leesin_corrupted': 0.0, 'leesin_corrupted|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|alea': 1.0, 'alea|red_dragon_apocalypse': 0.0, 'trickster|yoru': 0.0, 'yoru|trickster': 1.0, 'trickster|full_rage': 0.0, 'full_rage|trickster': 1.0, 'trickster|shockworld': 0.0, 'shockworld|trickster': 1.0, 'trickster|magma': 0.0, 'magma|trickster': 1.0, 'trickster|leesin': 0.0, 'leesin|trickster': 1.0, 'trickster|despair': 1.0, 'despair|trickster': 0.0, 'trickster|mocobomb': 0.0, 'mocobomb|trickster': 1.0, 'trickster|coco': 0.0, 'coco|trickster': 1.0, 'cheater|sukuna': 0.0, 'sukuna|cheater': 1.0, 'cheater|mocobomb': 0.0, 'mocobomb|cheater': 1.0, 'cheater|guardian': 0.0, 'guardian|cheater': 1.0, 'cheater|aoni': 0.0, 'aoni|cheater': 1.0, 'cheater|infinity_detector': 1.0, 'infinity_detector|cheater': 0.0, 'cheater|gojo': 0.0, 'gojo|cheater': 1.0, 'cheater|trapper': 0.0, 'trapper|cheater': 1.0, 'cheater|perfect_face': 1.0, 'perfect_face|cheater': 0.0, 'aizo|oblivion': 0.0, 'oblivion|aizo': 1.0, 'aizo|ranger': 1.0, 'ranger|aizo': 0.0, 'aizo|psyker': 0.0, 'psyker|aizo': 1.0, 'aizo|reguard': 1.0, 'reguard|aizo': 0.0, 'aizo|hakari': 0.0, 'hakari|aizo': 1.0, 'aizo|yoin': 1.0, 'yoin|aizo': 0.0, 'aizo|alea': 0.0, 'alea|aizo': 1.0, 'aizo|inferno': 0.0, 'inferno|aizo': 1.0, 'nebula|infinity_detector': 1.0, 'infinity_detector|nebula': 0.0, 'nebula|yokai': 0.0, 'yokai|nebula': 1.0, 'nebula|magma': 1.0, 'magma|nebula': 0.0, 'nebula|nebulloid': 0.0, 'nebulloid|nebula': 1.0, 'nebula|trapper': 0.0, 'trapper|nebula': 1.0, 'nebula|makima': 0.0, 'makima|nebula': 1.0, 'nebula|gojo': 0.0, 'gojo|nebula': 1.0, 'soul_master|sheep_eat_human': 1.0, 'sheep_eat_human|soul_master': 0.0, 'soul_master|gundevil': 1.0, 'gundevil|soul_master': 0.0, 'soul_master|shield_counter': 1.0, 'shield_counter|soul_master': 0.0, 'soul_master|yuta': 1.0, 'yuta|soul_master': 0.0, 'soul_master|shironi': 1.0, 'shironi|soul_master': 0.0, 'soul_master|sukuna': 0.0, 'sukuna|soul_master': 1.0, 'soul_master|mogger': 0.0, 'mogger|soul_master': 1.0, 'warigari|corrupted_toxic': 0.5, 'corrupted_toxic|warigari': 0.5, 'warigari|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|warigari': 1.0, 'warigari|chunram': 1.0, 'chunram|warigari': 0.0, 'warigari|reguard': 1.0, 'reguard|warigari': 0.0, 'warigari|leesin_corrupted': 1.0, 'leesin_corrupted|warigari': 0.0, 'warigari|despair': 1.0, 'despair|warigari': 0.0, 'warigari|gojo': 0.0, 'gojo|warigari': 1.0, 'warigari|bunnyhop': 1.0, 'bunnyhop|warigari': 0.0, 'alea|frost': 0.0, 'frost|alea': 1.0, 'alea|warden': 0.0, 'warden|alea': 1.0, 'alea|aoni': 0.0, 'aoni|alea': 1.0, 'alea|leesin': 1.0, 'leesin|alea': 0.0, 'alea|avantgarde': 0.0, 'avantgarde|alea': 1.0, 'alea|sacrifice': 0.0, 'sacrifice|alea': 1.0, 'alea|infinity_detector': 1.0, 'infinity_detector|alea': 0.0, 'alea|chunram': 1.0, 'chunram|alea': 0.0, 'aoni|saitama': 0.0, 'saitama|aoni': 1.0, 'aoni|reinhard': 0.0, 'reinhard|aoni': 1.0, 'aoni|shadow': 0.0, 'shadow|aoni': 1.0, 'aoni|ember': 1.0, 'ember|aoni': 0.0, 'aoni|midorini': 1.0, 'midorini|aoni': 0.0, 'aoni|magma': 0.5, 'magma|aoni': 0.5, 'aoni|mocobomb': 1.0, 'mocobomb|aoni': 0.0, 'aoni|shield_counter': 1.0, 'shield_counter|aoni': 0.0, 'akani|yokai': 0.0, 'yokai|akani': 1.0, 'akani|grenadier': 0.0, 'grenadier|akani': 1.0, 'akani|baldwin_iv': 0.0, 'baldwin_iv|akani': 1.0, 'akani|jogo': 0.0, 'jogo|akani': 1.0, 'akani|toji': 0.0, 'toji|akani': 1.0, 'akani|aizen': 0.0, 'aizen|akani': 1.0, 'akani|full_rage': 0.0, 'full_rage|akani': 1.0, 'akani|perfect_face': 0.0, 'perfect_face|akani': 1.0, 'midorini|tokyo_madness': 1.0, 'tokyo_madness|midorini': 0.0, 'midorini|okinawa': 1.0, 'okinawa|midorini': 0.0, 'midorini|denji': 1.0, 'denji|midorini': 0.0, 'midorini|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|midorini': 0.0, 'midorini|warigari': 0.5, 'warigari|midorini': 0.5, 'midorini|toxic': 0.0, 'toxic|midorini': 1.0, 'midorini|erceus': 1.0, 'erceus|midorini': 0.0, 'shironi|subaru': 1.0, 'subaru|shironi': 0.0, 'shironi|cheater': 1.0, 'cheater|shironi': 0.0, 'shironi|medic': 0.0, 'medic|shironi': 1.0, 'shironi|inferno': 1.0, 'inferno|shironi': 0.0, 'shironi|denji': 0.0, 'denji|shironi': 1.0, 'shironi|gojo_shibuya': 0.0, 'gojo_shibuya|shironi': 1.0, 'marionettist|shironi': 1.0, 'shironi|marionettist': 0.0, 'marionettist|charger': 0.0, 'charger|marionettist': 1.0, 'marionettist|rewinder': 1.0, 'rewinder|marionettist': 0.0, 'marionettist|akani': 1.0, 'akani|marionettist': 0.0, 'marionettist|indominus': 0.0, 'indominus|marionettist': 1.0, 'marionettist|spiderman': 0.0, 'spiderman|marionettist': 1.0, 'marionettist|corrupted_toxic': 0.0, 'corrupted_toxic|marionettist': 1.0, 'sheep_eat_human|saitama': 0.0, 'saitama|sheep_eat_human': 1.0, 'sheep_eat_human|mahoraga': 0.0, 'mahoraga|sheep_eat_human': 1.0, 'sheep_eat_human|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|sheep_eat_human': 1.0, 'sheep_eat_human|shockworld': 0.0, 'shockworld|sheep_eat_human': 1.0, 'sheep_eat_human|denji': 0.0, 'denji|sheep_eat_human': 1.0, 'sheep_eat_human|yokai': 0.0, 'yokai|sheep_eat_human': 1.0, 'baldwin_iv|oblivion': 0.0, 'oblivion|baldwin_iv': 1.0, 'baldwin_iv|assassin': 1.0, 'assassin|baldwin_iv': 0.0, 'baldwin_iv|corrupted_toxic': 1.0, 'corrupted_toxic|baldwin_iv': 0.0, 'baldwin_iv|shield_counter': 1.0, 'shield_counter|baldwin_iv': 0.0, 'baldwin_iv|ember': 1.0, 'ember|baldwin_iv': 0.0, 'baldwin_iv|psyker': 0.0, 'psyker|baldwin_iv': 1.0, 'baldwin_iv|tank': 1.0, 'tank|baldwin_iv': 0.0, 'baldwin_iv|erceus': 1.0, 'erceus|baldwin_iv': 0.0, 'corrupted_toxic|okinawa': 0.0, 'okinawa|corrupted_toxic': 1.0, 'corrupted_toxic|rewinder': 0.0, 'rewinder|corrupted_toxic': 1.0, 'corrupted_toxic|psyker': 0.0, 'psyker|corrupted_toxic': 1.0, 'corrupted_toxic|reze': 1.0, 'reze|corrupted_toxic': 0.0, 'corrupted_toxic|gundevil': 1.0, 'gundevil|corrupted_toxic': 0.0, 'corrupted_toxic|yoin': 0.0, 'yoin|corrupted_toxic': 1.0, 'leesin_corrupted|shironi': 1.0, 'shironi|leesin_corrupted': 0.0, 'leesin_corrupted|oblivion': 1.0, 'oblivion|leesin_corrupted': 0.0, 'leesin_corrupted|yoru': 0.0, 'yoru|leesin_corrupted': 1.0, 'leesin_corrupted|chunram': 1.0, 'chunram|leesin_corrupted': 0.0, 'leesin_corrupted|midorini': 0.0, 'midorini|leesin_corrupted': 1.0, 'leesin_corrupted|shadow': 1.0, 'shadow|leesin_corrupted': 0.0, 'leesin_corrupted|magma': 0.0, 'magma|leesin_corrupted': 1.0, 'leesin_corrupted|higuruma': 1.0, 'higuruma|leesin_corrupted': 0.0, 'gojo_shibuya|reinhard': 1.0, 'reinhard|gojo_shibuya': 0.0, 'gojo_shibuya|ember': 1.0, 'ember|gojo_shibuya': 0.0, 'gojo_shibuya|spiderman': 1.0, 'spiderman|gojo_shibuya': 0.0, 'gojo_shibuya|yuta': 1.0, 'yuta|gojo_shibuya': 0.0, 'gojo_shibuya|inferno': 1.0, 'inferno|gojo_shibuya': 0.0, 'gojo_shibuya|infinity_detector': 1.0, 'infinity_detector|gojo_shibuya': 0.0, 'gojo_shibuya|grabber': 0.0, 'grabber|gojo_shibuya': 1.0, 'gojo_shibuya|toxic': 1.0, 'toxic|gojo_shibuya': 0.0, 'saitama|inferno': 1.0, 'inferno|saitama': 0.0, 'saitama|full_rage': 1.0, 'full_rage|saitama': 0.0, 'saitama|ember': 1.0, 'ember|saitama': 0.0, 'saitama|rewinder': 0.0, 'rewinder|saitama': 1.0, 'saitama|guardian': 1.0, 'guardian|saitama': 0.0, 'saitama|higuruma': 1.0, 'higuruma|saitama': 0.0, 'saitama|despair': 1.0, 'despair|saitama': 0.0, 'saitama|shield_counter': 1.0, 'shield_counter|saitama': 0.0, 'coco|leesin': 1.0, 'leesin|coco': 0.0, 'coco|yokai': 0.0, 'yokai|coco': 1.0, 'coco|makima': 0.0, 'makima|coco': 1.0, 'coco|scout': 0.0, 'scout|coco': 1.0, 'coco|infinity_detector': 1.0, 'infinity_detector|coco': 0.0, 'coco|magma': 0.0, 'magma|coco': 1.0, 'coco|eclipse': 1.0, 'eclipse|coco': 0.0, 'coco|crashno': 1.0, 'crashno|coco': 0.0, 'inferno|mogger': 0.0, 'mogger|inferno': 1.0, 'inferno|ranger': 1.0, 'ranger|inferno': 0.0, 'inferno|full_rage': 0.0, 'full_rage|inferno': 1.0, 'inferno|chunram': 1.0, 'chunram|inferno': 0.0, 'inferno|makima': 0.0, 'makima|inferno': 1.0, 'inferno|trickster': 1.0, 'trickster|inferno': 0.0, 'inferno|storm': 0.0, 'storm|inferno': 1.0, 'charger|gojo_shibuya': 1.0, 'gojo_shibuya|charger': 0.0, 'charger|denji': 1.0, 'denji|charger': 0.0, 'charger|reze': 1.0, 'reze|charger': 0.0, 'charger|okinawa': 1.0, 'okinawa|charger': 0.0, 'charger|magma': 1.0, 'magma|charger': 0.0, 'charger|reinhard': 0.0, 'reinhard|charger': 1.0, 'charger|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|charger': 1.0, 'charger|nebula': 1.0, 'nebula|charger': 0.0, 'yoin|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|yoin': 0.0, 'yoin|yoru': 1.0, 'yoru|yoin': 0.0, 'yoin|despair': 1.0, 'despair|yoin': 0.0, 'yoin|eclipse': 1.0, 'eclipse|yoin': 0.0, 'yoin|avantgarde': 1.0, 'avantgarde|yoin': 0.0, 'yoin|tokyo_madness': 0.0, 'tokyo_madness|yoin': 1.0, 'yoin|toxic': 0.0, 'toxic|yoin': 1.0, 'yoin|chunram': 1.0, 'chunram|yoin': 0.0, 'sans|grabber': 1.0, 'grabber|sans': 0.0, 'sans|eclipse': 1.0, 'eclipse|sans': 0.0, 'sans|bruiser': 1.0, 'bruiser|sans': 0.0, 'sans|okinawa': 1.0, 'okinawa|sans': 0.0, 'sans|aizo': 1.0, 'aizo|sans': 0.0, 'sans|tank': 1.0, 'tank|sans': 0.0, 'full_rage|medic': 1.0, 'medic|full_rage': 0.0, 'full_rage|reze': 1.0, 'reze|full_rage': 0.0, 'full_rage|yokai': 1.0, 'yokai|full_rage': 0.0, 'full_rage|alphamale': 1.0, 'alphamale|full_rage': 0.0, 'full_rage|cheater': 1.0, 'cheater|full_rage': 0.0, 'full_rage|ranger': 1.0, 'ranger|full_rage': 0.0, 'full_rage|grabber': 1.0, 'grabber|full_rage': 0.0, 'full_rage|shadow': 1.0, 'shadow|full_rage': 0.0, 'tokyo_madness|infinity_detector': 1.0, 'infinity_detector|tokyo_madness': 0.0, 'tokyo_madness|warden': 0.0, 'warden|tokyo_madness': 1.0, 'tokyo_madness|psyker': 1.0, 'psyker|tokyo_madness': 0.0, 'tokyo_madness|shironi': 1.0, 'shironi|tokyo_madness': 0.0, 'tokyo_madness|baldwin_iv': 1.0, 'baldwin_iv|tokyo_madness': 0.0, 'tokyo_madness|vanguard': 0.0, 'vanguard|tokyo_madness': 1.0, 'tokyo_madness|reguard': 1.0, 'reguard|tokyo_madness': 0.0, 'tokyo_madness|makima': 1.0, 'makima|tokyo_madness': 0.0, 'yoru|charger': 0.0, 'charger|yoru': 1.0, 'yoru|artillery': 0.0, 'artillery|yoru': 1.0, 'yoru|medic': 1.0, 'medic|yoru': 0.0, 'yoru|coco': 1.0, 'coco|yoru': 0.0, 'yoru|scout': 1.0, 'scout|yoru': 0.0, 'yoru|nebulloid': 1.0, 'nebulloid|yoru': 0.0, 'yoru|aizen': 1.0, 'aizen|yoru': 0.0, 'yoon_suk_yeol|assassin': 1.0, 'assassin|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|aizo': 1.0, 'aizo|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|grenadier': 0.0, 'grenadier|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|mahoraga': 0.0, 'mahoraga|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|bunnyhop': 1.0, 'bunnyhop|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|yuta': 1.0, 'yuta|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|toji': 1.0, 'toji|yoon_suk_yeol': 0.0, 'villain|mogger': 0.0, 'mogger|villain': 1.0, 'villain|despair': 1.0, 'despair|villain': 0.0, 'villain|jogo': 0.0, 'jogo|villain': 1.0, 'villain|inferno': 0.0, 'inferno|villain': 1.0, 'villain|cheater': 1.0, 'cheater|villain': 0.0, 'villain|frost': 1.0, 'frost|villain': 0.0, 'villain|aoni': 0.0, 'aoni|villain': 1.0, 'villain|reguard': 1.0, 'reguard|villain': 0.0, 'alphamale|grabber': 0.0, 'grabber|alphamale': 1.0, 'alphamale|sans': 0.0, 'sans|alphamale': 1.0, 'alphamale|chunram': 1.0, 'chunram|alphamale': 0.0, 'alphamale|makima': 0.0, 'makima|alphamale': 1.0, 'alphamale|marionettist': 0.0, 'marionettist|alphamale': 1.0, 'alphamale|vanguard': 0.0, 'vanguard|alphamale': 1.0, 'alphamale|jogo': 0.0, 'jogo|alphamale': 1.0, 'alphamale|saber': 1.0, 'saber|alphamale': 0.0, 'shield_counter|trickster': 1.0, 'trickster|shield_counter': 0.0, 'shield_counter|charger': 0.0, 'charger|shield_counter': 1.0, 'shield_counter|shadow': 0.0, 'shadow|shield_counter': 1.0, 'shield_counter|ranger': 1.0, 'ranger|shield_counter': 0.0, 'shield_counter|sans': 1.0, 'sans|shield_counter': 0.0, 'shield_counter|reinhard': 0.0, 'reinhard|shield_counter': 1.0, 'shield_counter|claude': 0.0, 'claude|shield_counter': 1.0, 'shield_counter|voltrix': 0.0, 'voltrix|shield_counter': 1.0, 'death_creator|gojo': 0.0, 'gojo|death_creator': 1.0, 'death_creator|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|death_creator': 1.0, 'death_creator|ranger': 0.0, 'ranger|death_creator': 1.0, 'death_creator|sukuna': 0.0, 'sukuna|death_creator': 1.0, 'death_creator|yokai': 0.0, 'yokai|death_creator': 1.0, 'death_creator|sacrifice': 0.0, 'sacrifice|death_creator': 1.0, 'death_creator|higuruma': 1.0, 'higuruma|death_creator': 0.0, 'hitman|voltrix': 0.0, 'voltrix|hitman': 1.0, 'hitman|aizen': 0.0, 'aizen|hitman': 1.0, 'hitman|gojo': 0.0, 'gojo|hitman': 1.0, 'hitman|erceus': 0.0, 'erceus|hitman': 1.0, 'hitman|makima': 1.0, 'makima|hitman': 0.0, 'hitman|baldwin_iv': 0.0, 'baldwin_iv|hitman': 1.0, 'hitman|villain': 0.0, 'villain|hitman': 1.0, 'avantgarde|storm': 0.0, 'storm|avantgarde': 1.0, 'avantgarde|vanguard': 0.0, 'vanguard|avantgarde': 1.0, 'avantgarde|saitama': 0.0, 'saitama|avantgarde': 1.0, 'avantgarde|yokai': 0.0, 'yokai|avantgarde': 1.0, 'avantgarde|coco': 0.5, 'coco|avantgarde': 0.5, 'avantgarde|full_rage': 0.0, 'full_rage|avantgarde': 1.0, 'avantgarde|mocobomb': 0.0, 'mocobomb|avantgarde': 1.0, 'avantgarde|ranger': 1.0, 'ranger|avantgarde': 0.0, 'indominus|leesin_corrupted': 0.0, 'leesin_corrupted|indominus': 1.0, 'indominus|yoru': 1.0, 'yoru|indominus': 0.0, 'indominus|soul_master': 1.0, 'soul_master|indominus': 0.0, 'indominus|villain': 1.0, 'villain|indominus': 0.0, 'indominus|claude': 1.0, 'claude|indominus': 0.0, 'indominus|red_dragon_apocalypse': 0.5, 'red_dragon_apocalypse|indominus': 0.5, 'indominus|yoin': 0.0, 'yoin|indominus': 1.0, 'indominus|medic': 1.0, 'medic|indominus': 0.0, 'saber|shield_counter': 1.0, 'shield_counter|saber': 0.0, 'saber|despair': 1.0, 'despair|saber': 0.0, 'saber|vanguard': 1.0, 'vanguard|saber': 0.0, 'saber|coco': 1.0, 'coco|saber': 0.0, 'saber|akani': 1.0, 'akani|saber': 0.0, 'saber|villain': 1.0, 'villain|saber': 0.0, 'saber|artillery': 1.0, 'artillery|saber': 0.0, 'claude|sacrifice': 1.0, 'sacrifice|claude': 0.0, 'claude|jogo': 1.0, 'jogo|claude': 0.0, 'claude|trapper': 1.0, 'trapper|claude': 0.0, 'claude|cheater': 1.0, 'cheater|claude': 0.0, 'claude|medic': 0.0, 'medic|claude': 1.0, 'claude|voltrix': 0.0, 'voltrix|claude': 1.0, 'eclipse|full_rage': 0.0, 'full_rage|eclipse': 1.0, 'eclipse|voltrix': 0.0, 'voltrix|eclipse': 1.0, 'eclipse|saitama': 0.0, 'saitama|eclipse': 1.0, 'eclipse|sukuna': 0.0, 'sukuna|eclipse': 1.0, 'eclipse|leesin': 0.0, 'leesin|eclipse': 1.0, 'eclipse|reaper': 0.0, 'reaper|eclipse': 1.0, 'eclipse|ember': 0.0, 'ember|eclipse': 1.0, 'eclipse|yoru': 0.0, 'yoru|eclipse': 1.0, 'ranger|grabber': 0.0, 'grabber|ranger': 1.0, 'ranger|shadow': 0.0, 'shadow|ranger': 1.0, 'ranger|reze': 0.0, 'reze|ranger': 1.0, 'ranger|midorini': 0.0, 'midorini|ranger': 1.0, 'ranger|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|ranger': 1.0, 'ranger|marionettist': 0.0, 'marionettist|ranger': 1.0, 'ranger|saitama': 0.0, 'saitama|ranger': 1.0, 'ranger|ember': 0.0, 'ember|ranger': 1.0, 'tank|shield_counter': 0.0, 'shield_counter|tank': 1.0, 'tank|naoya': 0.0, 'naoya|tank': 1.0, 'tank|claude': 0.0, 'claude|tank': 1.0, 'tank|full_rage': 0.0, 'full_rage|tank': 1.0, 'tank|yuta': 0.0, 'yuta|tank': 1.0, 'tank|leesin_corrupted': 0.0, 'leesin_corrupted|tank': 1.0, 'tank|yoin': 0.0, 'yoin|tank': 1.0, 'tank|psyker': 0.0, 'psyker|tank': 1.0, 'assassin|warigari': 0.0, 'warigari|assassin': 1.0, 'assassin|perfect_face': 1.0, 'perfect_face|assassin': 0.0, 'assassin|grenadier': 0.5, 'grenadier|assassin': 0.5, 'assassin|inferno': 1.0, 'inferno|assassin': 0.0, 'assassin|corrupted_toxic': 0.0, 'corrupted_toxic|assassin': 1.0, 'assassin|storm': 0.0, 'storm|assassin': 1.0, 'assassin|yoru': 1.0, 'yoru|assassin': 0.0, 'assassin|shield_counter': 1.0, 'shield_counter|assassin': 0.0, 'toji|toxic': 0.0, 'toxic|toji': 1.0, 'toji|oblivion': 0.0, 'oblivion|toji': 1.0, 'toji|tank': 1.0, 'tank|toji': 0.0, 'toji|yoru': 1.0, 'yoru|toji': 0.0, 'toji|gundevil': 1.0, 'gundevil|toji': 0.0, 'toji|aizen': 1.0, 'aizen|toji': 0.0, 'toji|aizo': 1.0, 'aizo|toji': 0.0, 'medic|trapper': 0.0, 'trapper|medic': 1.0, 'medic|yokai': 0.0, 'yokai|medic': 1.0, 'medic|jogo': 0.0, 'jogo|medic': 1.0, 'medic|reaper': 0.0, 'reaper|medic': 1.0, 'medic|gojo': 0.0, 'gojo|medic': 1.0, 'medic|marionettist': 1.0, 'marionettist|medic': 0.0, 'medic|grenadier': 0.0, 'grenadier|medic': 1.0, 'medic|cheater': 1.0, 'cheater|medic': 0.0, 'grenadier|shockworld': 0.0, 'shockworld|grenadier': 1.0, 'grenadier|reze': 1.0, 'reze|grenadier': 0.0, 'grenadier|nebulloid': 0.0, 'nebulloid|grenadier': 1.0, 'grenadier|ember': 1.0, 'ember|grenadier': 0.0, 'grenadier|gundevil': 1.0, 'gundevil|grenadier': 0.0, 'grenadier|yoru': 1.0, 'yoru|grenadier': 0.0, 'grenadier|subaru': 1.0, 'subaru|grenadier': 0.0, 'grenadier|yuta': 1.0, 'yuta|grenadier': 0.0, 'guardian|villain': 0.0, 'villain|guardian': 1.0, 'guardian|yoin': 0.0, 'yoin|guardian': 1.0, 'guardian|denji': 0.0, 'denji|guardian': 1.0, 'guardian|coco': 0.0, 'coco|guardian': 1.0, 'guardian|artillery': 0.0, 'artillery|guardian': 1.0, 'guardian|shadow': 1.0, 'shadow|guardian': 0.0, 'guardian|leesin_corrupted': 0.0, 'leesin_corrupted|guardian': 1.0, 'guardian|death_creator': 0.0, 'death_creator|guardian': 1.0, 'artillery|mocobomb': 0.0, 'mocobomb|artillery': 1.0, 'artillery|magma': 1.0, 'magma|artillery': 0.0, 'artillery|alphamale': 1.0, 'alphamale|artillery': 0.0, 'artillery|tank': 1.0, 'tank|artillery': 0.0, 'artillery|denji': 1.0, 'denji|artillery': 0.0, 'artillery|sans': 1.0, 'sans|artillery': 0.0, 'artillery|crashno': 1.0, 'crashno|artillery': 0.0, 'vanguard|magma': 1.0, 'magma|vanguard': 0.0, 'vanguard|chunram': 1.0, 'chunram|vanguard': 0.0, 'vanguard|crashno': 1.0, 'crashno|vanguard': 0.0, 'vanguard|gojo_shibuya': 0.0, 'gojo_shibuya|vanguard': 1.0, 'vanguard|baldwin_iv': 1.0, 'baldwin_iv|vanguard': 0.0, 'vanguard|bruiser': 1.0, 'bruiser|vanguard': 0.0, 'vanguard|storm': 1.0, 'storm|vanguard': 0.0, 'trapper|toxic': 0.0, 'toxic|trapper': 1.0, 'trapper|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|trapper': 0.0, 'trapper|eclipse': 1.0, 'eclipse|trapper': 0.0, 'trapper|inferno': 0.0, 'inferno|trapper': 1.0, 'trapper|full_rage': 0.0, 'full_rage|trapper': 1.0, 'trapper|despair': 1.0, 'despair|trapper': 0.0, 'trapper|yoru': 0.0, 'yoru|trapper': 1.0, 'trapper|infinity_detector': 0.0, 'infinity_detector|trapper': 1.0, 'storm|alphamale': 1.0, 'alphamale|storm': 0.0, 'storm|erceus': 1.0, 'erceus|storm': 0.0, 'storm|nebulloid': 1.0, 'nebulloid|storm': 0.0, 'storm|soul_master': 1.0, 'soul_master|storm': 0.0, 'storm|reinhard': 1.0, 'reinhard|storm': 0.0, 'storm|villain': 0.0, 'villain|storm': 1.0, 'scout|tokyo_madness': 0.0, 'tokyo_madness|scout': 1.0, 'scout|cheater': 1.0, 'cheater|scout': 0.0, 'scout|artillery': 0.0, 'artillery|scout': 1.0, 'scout|nytrom': 1.0, 'nytrom|scout': 0.0, 'scout|aoni': 0.0, 'aoni|scout': 1.0, 'scout|zeropang': 0.0, 'zeropang|scout': 1.0, 'scout|bruiser': 0.0, 'bruiser|scout': 1.0, 'bruiser|gojo': 0.0, 'gojo|bruiser': 1.0, 'bruiser|baldwin_iv': 1.0, 'baldwin_iv|bruiser': 0.0, 'bruiser|mahoraga': 1.0, 'mahoraga|bruiser': 0.0, 'bruiser|magma': 1.0, 'magma|bruiser': 0.0, 'bruiser|artillery': 0.0, 'artillery|bruiser': 1.0, 'bruiser|marionettist': 1.0, 'marionettist|bruiser': 0.0, 'bruiser|psyker': 0.0, 'psyker|bruiser': 1.0, 'bruiser|bunnyhop': 0.0, 'bunnyhop|bruiser': 1.0, 'toxic|gundevil': 1.0, 'gundevil|toxic': 0.0, 'toxic|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|toxic': 0.0, 'toxic|reze': 1.0, 'reze|toxic': 0.0, 'toxic|cheater': 1.0, 'cheater|toxic': 0.0, 'toxic|subaru': 1.0, 'subaru|toxic': 0.0, 'toxic|assassin': 1.0, 'assassin|toxic': 0.0, 'frost|bunnyhop': 1.0, 'bunnyhop|frost': 0.0, 'frost|akani': 1.0, 'akani|frost': 0.0, 'frost|aizo': 1.0, 'aizo|frost': 0.0, 'frost|warigari': 1.0, 'warigari|frost': 0.0, 'frost|vanguard': 0.0, 'vanguard|frost': 1.0, 'frost|erceus': 1.0, 'erceus|frost': 0.0, 'frost|eclipse': 1.0, 'eclipse|frost': 0.0, 'frost|leesin': 1.0, 'leesin|frost': 0.0, 'warden|oblivion': 1.0, 'oblivion|warden': 0.0, 'warden|death_creator': 1.0, 'death_creator|warden': 0.0, 'warden|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|warden': 0.0, 'warden|crashno': 1.0, 'crashno|warden': 0.0, 'warden|reze': 1.0, 'reze|warden': 0.0, 'warden|claude': 1.0, 'claude|warden': 0.0, 'ember|yokai': 0.0, 'yokai|ember': 1.0, 'ember|erceus': 0.0, 'erceus|ember': 1.0, 'ember|crashno': 0.0, 'crashno|ember': 1.0, 'ember|vanguard': 1.0, 'vanguard|ember': 0.0, 'ember|shadow': 1.0, 'shadow|ember': 0.0, 'ember|oblivion': 0.0, 'oblivion|ember': 1.0, 'ember|magma': 0.0, 'magma|ember': 1.0, 'zeropang|soul_master': 1.0, 'soul_master|zeropang': 0.0, 'zeropang|coco': 1.0, 'coco|zeropang': 0.0, 'zeropang|aizo': 1.0, 'aizo|zeropang': 0.0, 'zeropang|makima': 1.0, 'makima|zeropang': 0.0, 'zeropang|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|zeropang': 0.0, 'zeropang|cheater': 1.0, 'cheater|zeropang': 0.0, 'zeropang|denji': 1.0, 'denji|zeropang': 0.0, 'zeropang|psyker': 0.0, 'psyker|zeropang': 1.0, 'voltrix|trickster': 1.0, 'trickster|voltrix': 0.0, 'voltrix|alphamale': 1.0, 'alphamale|voltrix': 0.0, 'voltrix|grabber': 1.0, 'grabber|voltrix': 0.0, 'voltrix|vanguard': 1.0, 'vanguard|voltrix': 0.0, 'voltrix|corrupted_toxic': 0.0, 'corrupted_toxic|voltrix': 1.0, 'voltrix|nebula': 1.0, 'nebula|voltrix': 0.0, 'voltrix|yoru': 1.0, 'yoru|voltrix': 0.0, 'spiderman|yoin': 1.0, 'yoin|spiderman': 0.0, 'spiderman|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|spiderman': 1.0, 'spiderman|trapper': 1.0, 'trapper|spiderman': 0.0, 'spiderman|saber': 0.0, 'saber|spiderman': 1.0, 'spiderman|mahoraga': 0.0, 'mahoraga|spiderman': 1.0, 'spiderman|leesin': 1.0, 'leesin|spiderman': 0.0, 'spiderman|aizen': 1.0, 'aizen|spiderman': 0.0, 'mocobomb|baldwin_iv': 0.0, 'baldwin_iv|mocobomb': 1.0, 'mocobomb|assassin': 0.0, 'assassin|mocobomb': 1.0, 'mocobomb|oblivion': 1.0, 'oblivion|mocobomb': 0.0, 'mocobomb|yoin': 0.0, 'yoin|mocobomb': 1.0, 'mocobomb|medic': 0.0, 'medic|mocobomb': 1.0, 'mocobomb|frost': 0.0, 'frost|mocobomb': 1.0, 'mocobomb|sukuna': 1.0, 'sukuna|mocobomb': 0.0, 'crashno|nebula': 1.0, 'nebula|crashno': 0.0, 'crashno|gojo': 0.0, 'gojo|crashno': 1.0, 'crashno|villain': 0.0, 'villain|crashno': 1.0, 'crashno|reguard': 1.0, 'reguard|crashno': 0.0, 'crashno|yoru': 1.0, 'yoru|crashno': 0.0, 'crashno|voltrix': 1.0, 'voltrix|crashno': 0.0, 'crashno|inferno': 0.0, 'inferno|crashno': 1.0, 'crashno|spiderman': 0.0, 'spiderman|crashno': 1.0, 'nebulloid|baldwin_iv': 1.0, 'baldwin_iv|nebulloid': 0.0, 'nebulloid|subaru': 1.0, 'subaru|nebulloid': 0.0, 'nebulloid|midorini': 1.0, 'midorini|nebulloid': 0.0, 'nebulloid|scout': 1.0, 'scout|nebulloid': 0.0, 'nebulloid|sukuna': 1.0, 'sukuna|nebulloid': 0.0, 'nebulloid|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|nebulloid': 0.0, 'nebulloid|bruiser': 1.0, 'bruiser|nebulloid': 0.0, 'gojo|alphamale': 0.0, 'alphamale|gojo': 1.0, 'gojo|sheep_eat_human': 1.0, 'sheep_eat_human|gojo': 0.0, 'gojo|shadow': 1.0, 'shadow|gojo': 0.0, 'gojo|shield_counter': 1.0, 'shield_counter|gojo': 0.0, 'gojo|full_rage': 1.0, 'full_rage|gojo': 0.0, 'gojo|midorini': 0.0, 'midorini|gojo': 1.0, 'gojo|naoya': 0.0, 'naoya|gojo': 1.0, 'gojo|subaru': 1.0, 'subaru|gojo': 0.0, 'sukuna|trapper': 1.0, 'trapper|sukuna': 0.0, 'sukuna|tokyo_madness': 1.0, 'tokyo_madness|sukuna': 0.0, 'sukuna|grabber': 0.0, 'grabber|sukuna': 1.0, 'sukuna|hitman': 1.0, 'hitman|sukuna': 0.0, 'sukuna|higuruma': 1.0, 'higuruma|sukuna': 0.0, 'sukuna|aoni': 1.0, 'aoni|sukuna': 0.0, 'sukuna|warden': 0.0, 'warden|sukuna': 1.0, 'sukuna|warigari': 0.0, 'warigari|sukuna': 1.0, 'reaper|perfect_face': 1.0, 'perfect_face|reaper': 0.0, 'reaper|gojo_shibuya': 1.0, 'gojo_shibuya|reaper': 0.0, 'reaper|reguard': 1.0, 'reguard|reaper': 0.0, 'reaper|zeropang': 0.0, 'zeropang|reaper': 1.0, 'reaper|death_creator': 1.0, 'death_creator|reaper': 0.0, 'reaper|saber': 1.0, 'saber|reaper': 0.0, 'reaper|reze': 1.0, 'reze|reaper': 0.0, 'reaper|aoni': 1.0, 'aoni|reaper': 0.0, 'leesin|yoru': 0.0, 'yoru|leesin': 1.0, 'leesin|shield_counter': 0.0, 'shield_counter|leesin': 1.0, 'leesin|bunnyhop': 0.0, 'bunnyhop|leesin': 1.0, 'leesin|villain': 0.5, 'villain|leesin': 0.5, 'leesin|denji': 1.0, 'denji|leesin': 0.0, 'leesin|grabber': 0.0, 'grabber|leesin': 1.0, 'leesin|mahoraga': 0.0, 'mahoraga|leesin': 1.0, 'leesin|sans': 0.0, 'sans|leesin': 1.0, 'psyker|saber': 1.0, 'saber|psyker': 0.0, 'psyker|voltrix': 1.0, 'voltrix|psyker': 0.0, 'psyker|oblivion': 1.0, 'oblivion|psyker': 0.0, 'psyker|nytrom': 1.0, 'nytrom|psyker': 0.0, 'psyker|hitman': 1.0, 'hitman|psyker': 0.0, 'psyker|death_creator': 1.0, 'death_creator|psyker': 0.0, 'psyker|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|psyker': 0.0, 'higuruma|tokyo_madness': 0.0, 'tokyo_madness|higuruma': 1.0, 'higuruma|ranger': 1.0, 'ranger|higuruma': 0.0, 'higuruma|mocobomb': 0.0, 'mocobomb|higuruma': 1.0, 'higuruma|bunnyhop': 1.0, 'bunnyhop|higuruma': 0.0, 'higuruma|claude': 0.0, 'claude|higuruma': 1.0, 'higuruma|reinhard': 0.0, 'reinhard|higuruma': 1.0, 'higuruma|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|higuruma': 1.0, 'higuruma|tank': 0.0, 'tank|higuruma': 1.0, 'hakari|death_creator': 0.0, 'death_creator|hakari': 1.0, 'hakari|tank': 1.0, 'tank|hakari': 0.0, 'hakari|reinhard': 1.0, 'reinhard|hakari': 0.0, 'hakari|jogo': 0.0, 'jogo|hakari': 1.0, 'hakari|zeropang': 0.0, 'zeropang|hakari': 1.0, 'hakari|shadow': 1.0, 'shadow|hakari': 0.0, 'hakari|toji': 1.0, 'toji|hakari': 0.0, 'grabber|inferno': 0.0, 'inferno|grabber': 1.0, 'grabber|yoru': 0.5, 'yoru|grabber': 0.5, 'grabber|death_creator': 1.0, 'death_creator|grabber': 0.0, 'grabber|trickster': 1.0, 'trickster|grabber': 0.0, 'grabber|higuruma': 1.0, 'higuruma|grabber': 0.0, 'grabber|naoya': 0.0, 'naoya|grabber': 1.0, 'grabber|eclipse': 1.0, 'eclipse|grabber': 0.0, 'rewinder|aizen': 0.0, 'aizen|rewinder': 1.0, 'rewinder|hitman': 1.0, 'hitman|rewinder': 0.0, 'rewinder|gojo': 0.0, 'gojo|rewinder': 1.0, 'rewinder|trapper': 0.0, 'trapper|rewinder': 1.0, 'rewinder|gojo_shibuya': 0.0, 'gojo_shibuya|rewinder': 1.0, 'rewinder|grabber': 0.0, 'grabber|rewinder': 1.0, 'rewinder|sukuna': 0.0, 'sukuna|rewinder': 1.0, 'bunnyhop|mahoraga': 1.0, 'mahoraga|bunnyhop': 0.0, 'bunnyhop|crashno': 1.0, 'crashno|bunnyhop': 0.0, 'bunnyhop|saitama': 0.0, 'saitama|bunnyhop': 1.0, 'bunnyhop|aizen': 1.0, 'aizen|bunnyhop': 0.0, 'bunnyhop|despair': 1.0, 'despair|bunnyhop': 0.0, 'bunnyhop|alphamale': 1.0, 'alphamale|bunnyhop': 0.0, 'bunnyhop|yoin': 0.0, 'yoin|bunnyhop': 1.0, 'sacrifice|medic': 1.0, 'medic|sacrifice': 0.0, 'sacrifice|full_rage': 0.0, 'full_rage|sacrifice': 1.0, 'sacrifice|nebulloid': 0.0, 'nebulloid|sacrifice': 1.0, 'sacrifice|gojo': 1.0, 'gojo|sacrifice': 0.0, 'sacrifice|soul_master': 1.0, 'soul_master|sacrifice': 0.0, 'sacrifice|gundevil': 1.0, 'gundevil|sacrifice': 0.0, 'sacrifice|corrupted_toxic': 0.0, 'corrupted_toxic|sacrifice': 1.0, 'sacrifice|okinawa': 0.0, 'okinawa|sacrifice': 1.0, 'shockworld|artillery': 0.0, 'artillery|shockworld': 1.0, 'shockworld|perfect_face': 1.0, 'perfect_face|shockworld': 0.0, 'shockworld|warden': 0.0, 'warden|shockworld': 1.0, 'shockworld|yokai': 0.0, 'yokai|shockworld': 1.0, 'shockworld|higuruma': 1.0, 'higuruma|shockworld': 0.0, 'shockworld|yoru': 1.0, 'yoru|shockworld': 0.0, 'shockworld|nebula': 1.0, 'nebula|shockworld': 0.0, 'shockworld|infinity_detector': 1.0, 'infinity_detector|shockworld': 0.0, 'reze|yokai': 0.0, 'yokai|reze': 1.0, 'reze|gojo_shibuya': 0.0, 'gojo_shibuya|reze': 1.0, 'reze|shield_counter': 0.0, 'shield_counter|reze': 1.0, 'reze|shockworld': 0.0, 'shockworld|reze': 1.0, 'reze|gundevil': 0.0, 'gundevil|reze': 1.0, 'reze|claude': 0.0, 'claude|reze': 1.0, 'reze|nebulloid': 0.0, 'nebulloid|reze': 1.0, 'nytrom|trapper': 0.0, 'trapper|nytrom': 1.0, 'nytrom|rewinder': 0.0, 'rewinder|nytrom': 1.0, 'nytrom|infinity_detector': 1.0, 'infinity_detector|nytrom': 0.0, 'nytrom|vanguard': 0.0, 'vanguard|nytrom': 1.0, 'nytrom|reaper': 0.0, 'reaper|nytrom': 1.0, 'nytrom|mogger': 0.0, 'mogger|nytrom': 1.0, 'nytrom|erceus': 1.0, 'erceus|nytrom': 0.0, 'nytrom|jogo': 0.0, 'jogo|nytrom': 1.0, 'magma|yoru': 0.0, 'yoru|magma': 1.0, 'magma|hakari': 0.0, 'hakari|magma': 1.0, 'magma|hitman': 1.0, 'hitman|magma': 0.0, 'magma|baldwin_iv': 0.0, 'baldwin_iv|magma': 1.0, 'magma|midorini': 0.0, 'midorini|magma': 1.0, 'magma|mogger': 1.0, 'mogger|magma': 0.0, 'despair|marionettist': 1.0, 'marionettist|despair': 0.0, 'despair|mahoraga': 0.0, 'mahoraga|despair': 1.0, 'despair|midorini': 0.0, 'midorini|despair': 1.0, 'despair|sans': 0.0, 'sans|despair': 1.0, 'despair|perfect_face': 0.0, 'perfect_face|despair': 1.0, 'despair|ember': 1.0, 'ember|despair': 0.0, 'despair|yokai': 0.0, 'yokai|despair': 1.0, 'chunram|shadow': 0.0, 'shadow|chunram': 1.0, 'chunram|yoru': 0.0, 'yoru|chunram': 1.0, 'chunram|gundevil': 0.5, 'gundevil|chunram': 0.5, 'chunram|perfect_face': 1.0, 'perfect_face|chunram': 0.0, 'chunram|toxic': 0.0, 'toxic|chunram': 1.0, 'chunram|coco': 0.0, 'coco|chunram': 1.0, 'chunram|sans': 0.0, 'sans|chunram': 1.0, 'mahoraga|warden': 0.0, 'warden|mahoraga': 1.0, 'mahoraga|frost': 1.0, 'frost|mahoraga': 0.0, 'mahoraga|erceus': 1.0, 'erceus|mahoraga': 0.0, 'mahoraga|sacrifice': 1.0, 'sacrifice|mahoraga': 0.0, 'mahoraga|hakari': 0.0, 'hakari|mahoraga': 1.0, 'mahoraga|eclipse': 1.0, 'eclipse|mahoraga': 0.0, 'jogo|bruiser': 1.0, 'bruiser|jogo': 0.0, 'jogo|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|jogo': 1.0, 'jogo|yokai': 1.0, 'yokai|jogo': 0.0, 'jogo|nebulloid': 0.0, 'nebulloid|jogo': 1.0, 'jogo|leesin': 1.0, 'leesin|jogo': 0.0, 'jogo|makima': 0.0, 'makima|jogo': 1.0, 'jogo|psyker': 1.0, 'psyker|jogo': 0.0, 'makima|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|makima': 1.0, 'makima|reinhard': 0.0, 'reinhard|makima': 1.0, 'makima|yuta': 0.0, 'yuta|makima': 1.0, 'makima|sheep_eat_human': 0.0, 'sheep_eat_human|makima': 1.0, 'makima|oblivion': 1.0, 'oblivion|makima': 0.0, 'makima|crashno': 0.0, 'crashno|makima': 1.0, 'naoya|mogger': 0.0, 'mogger|naoya': 1.0, 'naoya|alphamale': 0.0, 'alphamale|naoya': 1.0, 'naoya|warigari': 1.0, 'warigari|naoya': 0.0, 'naoya|baldwin_iv': 0.0, 'baldwin_iv|naoya': 1.0, 'naoya|aoni': 0.0, 'aoni|naoya': 1.0, 'naoya|charger': 0.0, 'charger|naoya': 1.0, 'naoya|frost': 0.0, 'frost|naoya': 1.0, 'yuta|inferno': 0.0, 'inferno|yuta': 1.0, 'yuta|scout': 1.0, 'scout|yuta': 0.0, 'yuta|hakari': 0.0, 'hakari|yuta': 1.0, 'yuta|reguard': 1.0, 'reguard|yuta': 0.0, 'yuta|crashno': 1.0, 'crashno|yuta': 0.0, 'yuta|coco': 1.0, 'coco|yuta': 0.0, 'yuta|higuruma': 1.0, 'higuruma|yuta': 0.0, 'yuta|midorini': 0.0, 'midorini|yuta': 1.0, 'erceus|claude': 0.0, 'claude|erceus': 1.0, 'erceus|sacrifice': 0.0, 'sacrifice|erceus': 1.0, 'erceus|death_creator': 1.0, 'death_creator|erceus': 0.0, 'erceus|charger': 0.0, 'charger|erceus': 1.0, 'erceus|okinawa': 0.0, 'okinawa|erceus': 1.0, 'erceus|sukuna': 0.0, 'sukuna|erceus': 1.0, 'erceus|trapper': 0.0, 'trapper|erceus': 1.0, 'erceus|villain': 0.0, 'villain|erceus': 1.0, 'denji|saitama': 0.0, 'saitama|denji': 1.0, 'denji|aoni': 0.0, 'aoni|denji': 1.0, 'denji|akani': 1.0, 'akani|denji': 0.0, 'denji|shadow': 1.0, 'shadow|denji': 0.0, 'denji|storm': 0.0, 'storm|denji': 1.0, 'denji|subaru': 1.0, 'subaru|denji': 0.0, 'denji|full_rage': 0.0, 'full_rage|denji': 1.0, 'reinhard|zeropang': 0.0, 'zeropang|reinhard': 1.0, 'reinhard|leesin': 1.0, 'leesin|reinhard': 0.0, 'reinhard|reguard': 1.0, 'reguard|reinhard': 0.0, 'reinhard|yokai': 1.0, 'yokai|reinhard': 0.0, 'reinhard|avantgarde': 1.0, 'avantgarde|reinhard': 0.0, 'reinhard|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|reinhard': 1.0, 'shadow|corrupted_toxic': 1.0, 'corrupted_toxic|shadow': 0.0, 'shadow|nytrom': 1.0, 'nytrom|shadow': 0.0, 'shadow|frost': 0.0, 'frost|shadow': 1.0, 'shadow|aizen': 0.0, 'aizen|shadow': 1.0, 'shadow|villain': 0.0, 'villain|shadow': 1.0, 'shadow|sans': 0.0, 'sans|shadow': 1.0, 'shadow|infinity_detector': 1.0, 'infinity_detector|shadow': 0.0, 'aizen|grabber': 0.0, 'grabber|aizen': 1.0, 'aizen|claude': 0.0, 'claude|aizen': 1.0, 'aizen|coco': 0.0, 'coco|aizen': 1.0, 'aizen|sacrifice': 0.0, 'sacrifice|aizen': 1.0, 'aizen|reze': 1.0, 'reze|aizen': 0.0, 'aizen|naoya': 0.0, 'naoya|aizen': 1.0, 'gundevil|infinity_detector': 0.0, 'infinity_detector|gundevil': 1.0, 'gundevil|yoin': 0.0, 'yoin|gundevil': 1.0, 'gundevil|scout': 0.0, 'scout|gundevil': 1.0, 'gundevil|zeropang': 0.0, 'zeropang|gundevil': 1.0, 'gundevil|naoya': 0.0, 'naoya|gundevil': 1.0, 'gundevil|akani': 0.0, 'akani|gundevil': 1.0, 'yokai|assassin': 0.0, 'assassin|yokai': 1.0, 'yokai|shadow': 1.0, 'shadow|yokai': 0.0, 'yokai|infinity_detector': 1.0, 'infinity_detector|yokai': 0.0, 'yokai|erceus': 1.0, 'erceus|yokai': 0.0, 'yokai|sukuna': 0.0, 'sukuna|yokai': 1.0, 'yokai|tank': 1.0, 'tank|yokai': 0.0, 'yokai|grabber': 1.0, 'grabber|yokai': 0.0, 'reguard|full_rage': 0.0, 'full_rage|reguard': 1.0, 'reguard|sukuna': 0.0, 'sukuna|reguard': 1.0, 'reguard|inferno': 0.0, 'inferno|reguard': 1.0, 'reguard|soul_master': 1.0, 'soul_master|reguard': 0.0, 'reguard|midorini': 0.0, 'midorini|reguard': 1.0, 'reguard|okinawa': 0.0, 'okinawa|reguard': 1.0, 'reguard|infinity_detector': 1.0, 'infinity_detector|reguard': 0.0, 'okinawa|guardian': 0.0, 'guardian|okinawa': 1.0, 'okinawa|grenadier': 0.0, 'grenadier|okinawa': 1.0, 'okinawa|zeropang': 0.0, 'zeropang|okinawa': 1.0, 'okinawa|leesin': 0.0, 'leesin|okinawa': 1.0, 'okinawa|shield_counter': 1.0, 'shield_counter|okinawa': 0.0, 'okinawa|inferno': 0.0, 'inferno|okinawa': 1.0, 'okinawa|chunram': 1.0, 'chunram|okinawa': 0.0, 'okinawa|soul_master': 0.0, 'soul_master|okinawa': 1.0, 'perfect_face|trapper': 0.0, 'trapper|perfect_face': 1.0, 'perfect_face|jogo': 0.0, 'jogo|perfect_face': 1.0, 'perfect_face|okinawa': 1.0, 'okinawa|perfect_face': 0.0, 'perfect_face|spiderman': 0.0, 'spiderman|perfect_face': 1.0, 'perfect_face|storm': 0.0, 'storm|perfect_face': 1.0, 'perfect_face|saber': 0.0, 'saber|perfect_face': 1.0, 'subaru|claude': 0.0, 'claude|subaru': 1.0, 'subaru|alea': 1.0, 'alea|subaru': 0.0, 'subaru|yokai': 0.0, 'yokai|subaru': 1.0, 'subaru|aoni': 0.0, 'aoni|subaru': 1.0, 'subaru|aizo': 1.0, 'aizo|subaru': 0.0, 'subaru|reaper': 0.0, 'reaper|subaru': 1.0, 'subaru|trapper': 0.0, 'trapper|subaru': 1.0, 'subaru|reguard': 0.0, 'reguard|subaru': 1.0, 'infinity_detector|voltrix': 0.0, 'voltrix|infinity_detector': 1.0, 'infinity_detector|erceus': 1.0, 'erceus|infinity_detector': 0.0, 'infinity_detector|leesin_corrupted': 0.0, 'leesin_corrupted|infinity_detector': 1.0, 'infinity_detector|saitama': 0.0, 'saitama|infinity_detector': 1.0, 'infinity_detector|inferno': 0.0, 'inferno|infinity_detector': 1.0, 'infinity_detector|yoin': 0.0, 'yoin|infinity_detector': 1.0, 'infinity_detector|gojo': 0.0, 'gojo|infinity_detector': 1.0, 'mogger|scout': 1.0, 'scout|mogger': 0.0, 'mogger|zeropang': 1.0, 'zeropang|mogger': 0.0, 'mogger|reinhard': 0.0, 'reinhard|mogger': 1.0, 'mogger|okinawa': 1.0, 'okinawa|mogger': 0.0, 'mogger|coco': 1.0, 'coco|mogger': 0.0, 'mogger|hitman': 1.0, 'hitman|mogger': 0.0, 'mogger|leesin': 0.0, 'leesin|mogger': 1.0, 'oblivion|tokyo_madness': 0.0, 'tokyo_madness|oblivion': 1.0, 'oblivion|corrupted_toxic': 1.0, 'corrupted_toxic|oblivion': 0.0, 'oblivion|reaper': 0.0, 'reaper|oblivion': 1.0, 'oblivion|warigari': 0.0, 'warigari|oblivion': 1.0, 'oblivion|sheep_eat_human': 1.0, 'sheep_eat_human|oblivion': 0.0, 'oblivion|perfect_face': 1.0, 'perfect_face|oblivion': 0.0, 'red_dragon_apocalypse|claude': 1.0, 'claude|red_dragon_apocalypse': 0.0, 'red_dragon_apocalypse|voltrix': 0.0, 'voltrix|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|shockworld': 0.0, 'shockworld|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|bunnyhop': 0.0, 'bunnyhop|red_dragon_apocalypse': 1.0, 'red_dragon_apocalypse|medic': 1.0, 'medic|red_dragon_apocalypse': 0.0, 'trickster|villain': 0.0, 'villain|trickster': 1.0, 'trickster|subaru': 0.0, 'subaru|trickster': 1.0, 'trickster|claude': 0.0, 'claude|trickster': 1.0, 'trickster|charger': 0.0, 'charger|trickster': 1.0, 'trickster|marionettist': 0.0, 'marionettist|trickster': 1.0, 'cheater|death_creator': 0.0, 'death_creator|cheater': 1.0, 'cheater|akani': 1.0, 'akani|cheater': 0.0, 'cheater|gojo_shibuya': 0.0, 'gojo_shibuya|cheater': 1.0, 'cheater|ember': 0.0, 'ember|cheater': 1.0, 'cheater|aizo': 0.0, 'aizo|cheater': 1.0, 'cheater|bruiser': 0.0, 'bruiser|cheater': 1.0, 'cheater|assassin': 0.0, 'assassin|cheater': 1.0, 'aizo|warden': 0.0, 'warden|aizo': 1.0, 'aizo|hitman': 1.0, 'hitman|aizo': 0.0, 'aizo|midorini': 0.0, 'midorini|aizo': 1.0, 'aizo|guardian': 1.0, 'guardian|aizo': 0.0, 'aizo|sacrifice': 1.0, 'sacrifice|aizo': 0.0, 'aizo|spiderman': 0.0, 'spiderman|aizo': 1.0, 'aizo|ember': 0.0, 'ember|aizo': 1.0, 'aizo|avantgarde': 0.0, 'avantgarde|aizo': 1.0, 'nebula|denji': 0.0, 'denji|nebula': 1.0, 'nebula|yuta': 1.0, 'yuta|nebula': 0.0, 'nebula|coco': 1.0, 'coco|nebula': 0.0, 'nebula|hitman': 1.0, 'hitman|nebula': 0.0, 'nebula|aizo': 1.0, 'aizo|nebula': 0.0, 'nebula|reaper': 0.0, 'reaper|nebula': 1.0, 'nebula|reguard': 1.0, 'reguard|nebula': 0.0, 'soul_master|midorini': 0.0, 'midorini|soul_master': 1.0, 'soul_master|perfect_face': 1.0, 'perfect_face|soul_master': 0.0, 'soul_master|tokyo_madness': 0.0, 'tokyo_madness|soul_master': 1.0, 'soul_master|coco': 1.0, 'coco|soul_master': 0.0, 'soul_master|gojo_shibuya': 0.0, 'gojo_shibuya|soul_master': 1.0, 'soul_master|hitman': 1.0, 'hitman|soul_master': 0.0, 'soul_master|nebula': 0.0, 'nebula|soul_master': 1.0, 'warigari|grabber': 1.0, 'grabber|warigari': 0.0, 'warigari|soul_master': 1.0, 'soul_master|warigari': 0.0, 'warigari|shironi': 0.0, 'shironi|warigari': 1.0, 'warigari|yuta': 1.0, 'yuta|warigari': 0.0, 'warigari|yoin': 0.0, 'yoin|warigari': 1.0, 'warigari|nebula': 1.0, 'nebula|warigari': 0.0, 'alea|naoya': 1.0, 'naoya|alea': 0.0, 'alea|yuta': 0.0, 'yuta|alea': 1.0, 'alea|vanguard': 0.0, 'vanguard|alea': 1.0, 'alea|magma': 0.0, 'magma|alea': 1.0, 'alea|inferno': 0.0, 'inferno|alea': 1.0, 'alea|yoin': 0.0, 'yoin|alea': 1.0, 'alea|grenadier': 0.0, 'grenadier|alea': 1.0, 'aoni|eclipse': 1.0, 'eclipse|aoni': 0.0, 'aoni|makima': 1.0, 'makima|aoni': 0.0, 'aoni|aizo': 1.0, 'aizo|aoni': 0.0, 'aoni|nytrom': 1.0, 'nytrom|aoni': 0.0, 'aoni|sacrifice': 1.0, 'sacrifice|aoni': 0.0, 'akani|trapper': 0.0, 'trapper|akani': 1.0, 'akani|grabber': 0.0, 'grabber|akani': 1.0, 'akani|erceus': 0.0, 'erceus|akani': 1.0, 'akani|charger': 0.0, 'charger|akani': 1.0, 'akani|alphamale': 0.0, 'alphamale|akani': 1.0, 'akani|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|akani': 1.0, 'akani|saitama': 0.0, 'saitama|akani': 1.0, 'midorini|guardian': 1.0, 'guardian|midorini': 0.0, 'midorini|saber': 0.0, 'saber|midorini': 1.0, 'midorini|perfect_face': 1.0, 'perfect_face|midorini': 0.0, 'midorini|mahoraga': 1.0, 'mahoraga|midorini': 0.0, 'midorini|mocobomb': 0.0, 'mocobomb|midorini': 1.0, 'midorini|assassin': 1.0, 'assassin|midorini': 0.0, 'midorini|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|midorini': 0.0, 'shironi|spiderman': 0.0, 'spiderman|shironi': 1.0, 'shironi|ember': 1.0, 'ember|shironi': 0.0, 'shironi|rewinder': 0.0, 'rewinder|shironi': 1.0, 'shironi|scout': 1.0, 'scout|shironi': 0.0, 'shironi|hakari': 0.0, 'hakari|shironi': 1.0, 'shironi|villain': 1.0, 'villain|shironi': 0.0, 'shironi|shield_counter': 1.0, 'shield_counter|shironi': 0.0, 'shironi|yoin': 0.0, 'yoin|shironi': 1.0, 'marionettist|zeropang': 0.0, 'zeropang|marionettist': 1.0, 'marionettist|sukuna': 0.0, 'sukuna|marionettist': 1.0, 'marionettist|full_rage': 0.0, 'full_rage|marionettist': 1.0, 'marionettist|reguard': 1.0, 'reguard|marionettist': 0.0, 'marionettist|shockworld': 0.0, 'shockworld|marionettist': 1.0, 'marionettist|oblivion': 0.0, 'oblivion|marionettist': 1.0, 'marionettist|cheater': 1.0, 'cheater|marionettist': 0.0, 'sheep_eat_human|akani': 0.0, 'akani|sheep_eat_human': 1.0, 'sheep_eat_human|trickster': 0.0, 'trickster|sheep_eat_human': 1.0, 'sheep_eat_human|tokyo_madness': 0.0, 'tokyo_madness|sheep_eat_human': 1.0, 'sheep_eat_human|avantgarde': 1.0, 'avantgarde|sheep_eat_human': 0.0, 'sheep_eat_human|claude': 0.0, 'claude|sheep_eat_human': 1.0, 'sheep_eat_human|nebulloid': 0.0, 'nebulloid|sheep_eat_human': 1.0, 'sheep_eat_human|bruiser': 0.0, 'bruiser|sheep_eat_human': 1.0, 'sheep_eat_human|toxic': 0.0, 'toxic|sheep_eat_human': 1.0, 'baldwin_iv|death_creator': 0.0, 'death_creator|baldwin_iv': 1.0, 'baldwin_iv|eclipse': 1.0, 'eclipse|baldwin_iv': 0.0, 'baldwin_iv|infinity_detector': 1.0, 'infinity_detector|baldwin_iv': 0.0, 'baldwin_iv|villain': 1.0, 'villain|baldwin_iv': 0.0, 'baldwin_iv|reaper': 0.0, 'reaper|baldwin_iv': 1.0, 'baldwin_iv|saitama': 0.0, 'saitama|baldwin_iv': 1.0, 'corrupted_toxic|storm': 0.0, 'storm|corrupted_toxic': 1.0, 'corrupted_toxic|perfect_face': 1.0, 'perfect_face|corrupted_toxic': 0.0, 'corrupted_toxic|grenadier': 0.0, 'grenadier|corrupted_toxic': 1.0, 'corrupted_toxic|sukuna': 0.0, 'sukuna|corrupted_toxic': 1.0, 'corrupted_toxic|shironi': 0.0, 'shironi|corrupted_toxic': 1.0, 'corrupted_toxic|reinhard': 0.0, 'reinhard|corrupted_toxic': 1.0, 'leesin_corrupted|villain': 1.0, 'villain|leesin_corrupted': 0.0, 'leesin_corrupted|denji': 0.0, 'denji|leesin_corrupted': 1.0, 'leesin_corrupted|shockworld': 0.0, 'shockworld|leesin_corrupted': 1.0, 'leesin_corrupted|mocobomb': 0.0, 'mocobomb|leesin_corrupted': 1.0, 'leesin_corrupted|nebula': 1.0, 'nebula|leesin_corrupted': 0.0, 'leesin_corrupted|mahoraga': 1.0, 'mahoraga|leesin_corrupted': 0.0, 'gojo_shibuya|storm': 1.0, 'storm|gojo_shibuya': 0.0, 'gojo_shibuya|death_creator': 1.0, 'death_creator|gojo_shibuya': 0.0, 'gojo_shibuya|makima': 1.0, 'makima|gojo_shibuya': 0.0, 'gojo_shibuya|gojo': 0.0, 'gojo|gojo_shibuya': 1.0, 'gojo_shibuya|yoin': 1.0, 'yoin|gojo_shibuya': 0.0, 'gojo_shibuya|naoya': 1.0, 'naoya|gojo_shibuya': 0.0, 'gojo_shibuya|mahoraga': 0.0, 'mahoraga|gojo_shibuya': 1.0, 'saitama|medic': 1.0, 'medic|saitama': 0.0, 'saitama|mahoraga': 1.0, 'mahoraga|saitama': 0.0, 'saitama|nebulloid': 0.0, 'nebulloid|saitama': 1.0, 'saitama|mocobomb': 1.0, 'mocobomb|saitama': 0.0, 'saitama|saber': 1.0, 'saber|saitama': 0.0, 'saitama|artillery': 0.0, 'artillery|saitama': 1.0, 'saitama|naoya': 1.0, 'naoya|saitama': 0.0, 'coco|assassin': 0.0, 'assassin|coco': 1.0, 'coco|medic': 1.0, 'medic|coco': 0.0, 'coco|mocobomb': 0.0, 'mocobomb|coco': 1.0, 'coco|subaru': 1.0, 'subaru|coco': 0.0, 'coco|warden': 0.0, 'warden|coco': 1.0, 'coco|sans': 0.0, 'sans|coco': 1.0, 'inferno|mocobomb': 0.0, 'mocobomb|inferno': 1.0, 'inferno|zeropang': 0.0, 'zeropang|inferno': 1.0, 'inferno|perfect_face': 1.0, 'perfect_face|inferno': 0.0, 'inferno|indominus': 0.0, 'indominus|inferno': 1.0, 'inferno|yoru': 1.0, 'yoru|inferno': 0.0, 'charger|indominus': 1.0, 'indominus|charger': 0.0, 'charger|leesin': 1.0, 'leesin|charger': 0.0, 'charger|scout': 1.0, 'scout|charger': 0.0, 'charger|mogger': 1.0, 'mogger|charger': 0.0, 'charger|midorini': 1.0, 'midorini|charger': 0.0, 'charger|yuta': 1.0, 'yuta|charger': 0.0, 'yoin|aizen': 1.0, 'aizen|yoin': 0.0, 'yoin|mahoraga': 0.0, 'mahoraga|yoin': 1.0, 'yoin|scout': 1.0, 'scout|yoin': 0.0, 'yoin|soul_master': 1.0, 'soul_master|yoin': 0.0, 'yoin|higuruma': 1.0, 'higuruma|yoin': 0.0, 'yoin|sans': 0.0, 'sans|yoin': 1.0, 'yoin|sukuna': 0.0, 'sukuna|yoin': 1.0, 'yoin|assassin': 1.0, 'assassin|yoin': 0.0, 'sans|reinhard': 1.0, 'reinhard|sans': 0.0, 'sans|shironi': 1.0, 'shironi|sans': 0.0, 'sans|cheater': 1.0, 'cheater|sans': 0.0, 'sans|death_creator': 1.0, 'death_creator|sans': 0.0, 'sans|avantgarde': 1.0, 'avantgarde|sans': 0.0, 'sans|tokyo_madness': 1.0, 'tokyo_madness|sans': 0.0, 'sans|gojo': 1.0, 'gojo|sans': 0.0, 'full_rage|nebulloid': 0.0, 'nebulloid|full_rage': 1.0, 'full_rage|shield_counter': 1.0, 'shield_counter|full_rage': 0.0, 'full_rage|chunram': 1.0, 'chunram|full_rage': 0.0, 'full_rage|aoni': 0.0, 'aoni|full_rage': 1.0, 'full_rage|corrupted_toxic': 1.0, 'corrupted_toxic|full_rage': 0.0, 'full_rage|psyker': 0.0, 'psyker|full_rage': 1.0, 'full_rage|rewinder': 1.0, 'rewinder|full_rage': 0.0, 'full_rage|coco': 1.0, 'coco|full_rage': 0.0, 'tokyo_madness|chunram': 1.0, 'chunram|tokyo_madness': 0.0, 'tokyo_madness|spiderman': 1.0, 'spiderman|tokyo_madness': 0.0, 'tokyo_madness|tank': 1.0, 'tank|tokyo_madness': 0.0, 'tokyo_madness|hakari': 0.0, 'hakari|tokyo_madness': 1.0, 'tokyo_madness|yuta': 1.0, 'yuta|tokyo_madness': 0.0, 'tokyo_madness|jogo': 0.0, 'jogo|tokyo_madness': 1.0, 'tokyo_madness|avantgarde': 1.0, 'avantgarde|tokyo_madness': 0.0, 'yoru|rewinder': 1.0, 'rewinder|yoru': 0.0, 'yoru|avantgarde': 1.0, 'avantgarde|yoru': 0.0, 'yoru|jogo': 0.0, 'jogo|yoru': 1.0, 'yoru|alea': 1.0, 'alea|yoru': 0.0, 'yoru|yokai': 0.0, 'yokai|yoru': 1.0, 'yoru|bunnyhop': 0.0, 'bunnyhop|yoru': 1.0, 'yoru|death_creator': 1.0, 'death_creator|yoru': 0.0, 'yoon_suk_yeol|tokyo_madness': 0.0, 'tokyo_madness|yoon_suk_yeol': 1.0, 'yoon_suk_yeol|gundevil': 1.0, 'gundevil|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|guardian': 1.0, 'guardian|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|vanguard': 1.0, 'vanguard|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|alea': 1.0, 'alea|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|baldwin_iv': 1.0, 'baldwin_iv|yoon_suk_yeol': 0.0, 'yoon_suk_yeol|soul_master': 1.0, 'soul_master|yoon_suk_yeol': 0.0, 'villain|alea': 1.0, 'alea|villain': 0.0, 'villain|gojo': 0.0, 'gojo|villain': 1.0, 'villain|chunram': 1.0, 'chunram|villain': 0.0, 'villain|hakari': 1.0, 'hakari|villain': 0.0, 'villain|bruiser': 1.0, 'bruiser|villain': 0.0, 'alphamale|erceus': 0.0, 'erceus|alphamale': 1.0, 'alphamale|ranger': 1.0, 'ranger|alphamale': 0.0, 'alphamale|toxic': 0.0, 'toxic|alphamale': 1.0, 'alphamale|spiderman': 0.0, 'spiderman|alphamale': 1.0, 'alphamale|zeropang': 0.0, 'zeropang|alphamale': 1.0, 'alphamale|hitman': 1.0, 'hitman|alphamale': 0.0, 'alphamale|ember': 1.0, 'ember|alphamale': 0.0, 'shield_counter|tokyo_madness': 0.0, 'tokyo_madness|shield_counter': 1.0, 'shield_counter|avantgarde': 0.0, 'avantgarde|shield_counter': 1.0, 'shield_counter|coco': 0.0, 'coco|shield_counter': 1.0, 'shield_counter|bunnyhop': 0.0, 'bunnyhop|shield_counter': 1.0, 'shield_counter|higuruma': 0.0, 'higuruma|shield_counter': 1.0, 'shield_counter|villain': 0.0, 'villain|shield_counter': 1.0, 'death_creator|frost': 1.0, 'frost|death_creator': 0.0, 'death_creator|artillery': 1.0, 'artillery|death_creator': 0.0, 'death_creator|claude': 0.0, 'claude|death_creator': 1.0, 'death_creator|full_rage': 0.0, 'full_rage|death_creator': 1.0, 'death_creator|assassin': 0.0, 'assassin|death_creator': 1.0, 'hitman|alea': 0.0, 'alea|hitman': 1.0, 'hitman|aoni': 0.0, 'aoni|hitman': 1.0, 'hitman|bruiser': 0.0, 'bruiser|hitman': 1.0, 'hitman|marionettist': 0.0, 'marionettist|hitman': 1.0, 'hitman|reaper': 0.0, 'reaper|hitman': 1.0, 'avantgarde|akani': 1.0, 'akani|avantgarde': 0.0, 'avantgarde|gojo_shibuya': 0.0, 'gojo_shibuya|avantgarde': 1.0, 'avantgarde|aoni': 0.0, 'aoni|avantgarde': 1.0, 'avantgarde|cheater': 1.0, 'cheater|avantgarde': 0.0, 'avantgarde|toxic': 0.0, 'toxic|avantgarde': 1.0, 'avantgarde|ember': 1.0, 'ember|avantgarde': 0.0, 'avantgarde|zeropang': 0.0, 'zeropang|avantgarde': 1.0, 'avantgarde|eclipse': 1.0, 'eclipse|avantgarde': 0.0, 'indominus|cheater': 1.0, 'cheater|indominus': 0.0, 'indominus|full_rage': 0.0, 'full_rage|indominus': 1.0, 'indominus|nebula': 1.0, 'nebula|indominus': 0.0, 'indominus|ember': 1.0, 'ember|indominus': 0.0, 'indominus|toji': 1.0, 'toji|indominus': 0.0, 'indominus|bunnyhop': 0.0, 'bunnyhop|indominus': 1.0, 'indominus|eclipse': 1.0, 'eclipse|indominus': 0.0, 'indominus|mocobomb': 1.0, 'mocobomb|indominus': 0.0, 'saber|scout': 1.0, 'scout|saber': 0.0, 'saber|subaru': 1.0, 'subaru|saber': 0.0, 'saber|aizen': 1.0, 'aizen|saber': 0.0, 'saber|sheep_eat_human': 1.0, 'sheep_eat_human|saber': 0.0, 'saber|tokyo_madness': 0.0, 'tokyo_madness|saber': 1.0, 'saber|tank': 1.0, 'tank|saber': 0.0, 'claude|akani': 1.0, 'akani|claude': 0.0, 'claude|scout': 1.0, 'scout|claude': 0.0, 'claude|guardian': 1.0, 'guardian|claude': 0.0, 'claude|mogger': 0.0, 'mogger|claude': 1.0, 'claude|frost': 0.0, 'frost|claude': 1.0, 'claude|charger': 0.0, 'charger|claude': 1.0, 'claude|toxic': 0.0, 'toxic|claude': 1.0, 'claude|ember': 1.0, 'ember|claude': 0.0, 'eclipse|denji': 0.0, 'denji|eclipse': 1.0, 'eclipse|tank': 1.0, 'tank|eclipse': 0.0, 'eclipse|assassin': 1.0, 'assassin|eclipse': 0.0, 'eclipse|reinhard': 0.0, 'reinhard|eclipse': 1.0, 'eclipse|grenadier': 0.0, 'grenadier|eclipse': 1.0}

def _bs_pair_wr(a, b):
    v = _BS_PAIR.get(a + "|" + b)
    return 0.5 if v is None else v


def _bs_draft_score(a, enemies, mine):
    if not enemies:
        base = 0.5
    else:
        base = sum(_bs_pair_wr(a, b) for b in enemies) / len(enemies)
    # 같은 팀끼리 겹치는 조합은 약간 감점 (조합 다양성)
    dup = sum(1 for m in mine if m == a)
    return base - 0.03 * dup


def _bs_ai_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default
        if ban:
            # 상대가 다음에 고를 가장 위협적인 브롤러 (상대 입장에서 우리 조합에 가장 강한 것)
            return max(av, key=lambda a: _bs_draft_score(a, my or [], enemy or []))
        return max(av, key=lambda a: _bs_draft_score(a, enemy or [], my or []))
    except Exception:
        return default
"""

rep("def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key", _PAIR_SRC + "\n\ndef _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key")


# ---- 53. 스턴 감지 · 상대 스킬 준비 중이면 거리 벌리기 · 스턴 중이면 대시 낭비 안 하기 ----
_STUN_SRC = """
def _bs_stun_avoid(self, mv):
    if not _bs_pro_on(self):
        return mv
    w = self.world
    t = w.time
    if t < getattr(self, "frozen_until", 0.0):
        return vec2()
    threat = vec2()
    for e in w.players:
        if not e.alive or e.team == self.team or e.archetype in ("heist_safe", "sandbag"):
            continue
        d = e.pos - self.pos
        L = d.length()
        if L < 1 or L > 260:
            continue
        ready = False
        if _CN() is None:
            # 로컬 전용: 상대의 실제 스킬 준비 상태를 봄 (온라인에서는 숨은 정보라 안 봄)
            for nm in ("skill_q", "skill_e"):
                s = getattr(e, nm, None)
                if s is not None and s.can_use(t):
                    ready = True
        if ready:
            threat += (self.pos - e.pos).normalize() * (260.0 - L) / 260.0
    if threat.length_squared() > 0:
        mv = mv + threat.normalize() * 1.1
    return mv

"""
rep("def _bs_pro_target(self, target, enemies):", _STUN_SRC + "\ndef _bs_pro_target(self, target, enemies):")
rep("        move_vec = _bs_pro_move(self, move_vec, target, dist, los_to_target, dt)\n",
    "        move_vec = _bs_pro_move(self, move_vec, target, dist, los_to_target, dt)\n        move_vec = _bs_stun_avoid(self, move_vec)\n")


# ---- 54. 승리 집중: 회피·견제가 목표를 덮지 않게, 이길 때는 몰아붙이기 ----
_WIN_SRC = """
def _bs_win_push(self, mv, target, dist, enemies):
    if not _bs_pro_on(self):
        return mv
    w = self.world
    mode = getattr(w, "mode", "")
    if target is not None and target.alive and dist > 1:
        tn = (target.pos - self.pos) / dist
        mine = [p for p in w.players if p.alive and p.team == self.team]
        theirs = [p for p in enemies if p.alive and p.archetype not in ("heist_safe", "sandbag")]
        adv = len(mine) - len(theirs)
        thp = target.hp / max(1.0, target.max_hp)
        shp = self.hp / max(1.0, self.max_hp)
        if thp < 0.35 or adv >= 1 or (shp - thp) > 0.25:
            if dist > self.range * 0.7:
                mv = mv + tn * 1.6
        elif shp < 0.3 and adv <= 0 and mode not in ("hotzone",):
            mv = mv - tn * 1.2
    if mode in ("gemgrab", "hotzone", "heist"):
        mv = _bs_obj_move(self, mv, target, dist, enemies)
    return mv

"""
rep("def _bs_pro_target(self, target, enemies):", _WIN_SRC + "\ndef _bs_pro_target(self, target, enemies):")
rep("        move_vec = _bs_stun_avoid(self, move_vec)\n",
    "        if getattr(self.world, 'mode', '') not in ('gemgrab', 'hotzone', 'heist') or self.hp < self.max_hp * 0.4:\n            move_vec = _bs_stun_avoid(self, move_vec)\n        move_vec = _bs_win_push(self, move_vec, target, dist, enemies)\n")
rep("    if thr.length_squared() > 0:\n        mv = mv + thr * 2.4\n", "    if thr.length_squared() > 0:\n        mv = mv + thr * 1.5\n")


# ---- 55. A/B 결과: 탄궤적 회피·스트레이핑·스킬 경계 이동층은 목표 모드에서 손해 → 끔 (집중 사격·스킬·승리 집중은 유지) ----
rep("        move_vec = _bs_pro_move(self, move_vec, target, dist, los_to_target, dt)\n", "")
rep("        if getattr(self.world, 'mode', '') not in ('gemgrab', 'hotzone', 'heist') or self.hp < self.max_hp * 0.4:\n            move_vec = _bs_stun_avoid(self, move_vec)\n", "")


# ---- 56. 모드별 3대3 실측(2700판) 기반 픽: 지금 모드에서 이기는 브롤러를 우선 ----
_PICK_MODE_SRC = """
_BS_MODE_STR = {'knockout': {'sacrifice': 51, 'magma': 44, 'villain': 53, 'gojo': 56, 'full_rage': 60, 'hakari': 60, 'warigari': 65, 'yoin': 57, 'alphamale': 32, 'trickster': 34, 'shockworld': 68, 'reguard': 41, 'death_creator': 53, 'storm': 65, 'nytrom': 41, 'eclipse': 38, 'subaru': 47, 'rainbowking': 61, 'saber': 64, 'okinawa': 35, 'sukuna': 51, 'bunnyhop': 63, 'cheater': 31, 'aoni': 44, 'aizen': 53, 'reze': 37, 'denji': 49, 'coco': 44, 'spiderman': 60, 'higuruma': 38, 'yuta': 42, 'shadow': 42, 'ranger': 41, 'alea': 43, 'nonbreath': 55, 'claude': 45, 'jogo': 74, 'yokai': 52, 'sans': 58, 'trapper': 57, 'crashno': 37, 'leesin_corrupted': 48, 'frost': 61, 'soul_master': 53, 'akani': 34, 'medic': 50, 'zeropang': 66, 'baldwin_iv': 63, 'marionettist': 43, 'ragdoller': 55, 'slasher': 63, 'bibimmyeon': 61, 'nebulloid': 66, 'gojo_shibuya': 48, 'infinity_detector': 41, 'grenadier': 50, 'reaper': 54, 'tokyo_madness': 57, 'avantgarde': 38, 'voltrix': 74, 'makima': 39, 'warden': 67, 'ember': 48, 'gundevil': 32, 'bruiser': 46, 'rewinder': 45, 'charger': 61, 'hitman': 33, 'tank': 37, 'perfect_face': 41, 'shield_counter': 42, 'red_dragon_apocalypse': 45, 'yoon_suk_yeol': 64, 'scout': 32, 'aizo': 44, 'oblivion': 50, 'psyker': 65, 'guardian': 43, 'inferno': 56, 'yoru': 52, 'sheep_eat_human': 40, 'assassin': 50, 'naoya': 59, 'saitama': 63, 'reinhard': 50, 'indominus': 54, 'mahoraga': 57, 'midorini': 70, 'artillery': 63, 'mocobomb': 54, 'despair': 42, 'toji': 48, 'corrupted_toxic': 41, 'grabber': 54, 'mogger': 49, 'vanguard': 61, 'nebula': 48, 'leesin': 36, 'erceus': 34, 'toxic': 61, 'shironi': 44, 'chunram': 29}, 'hotzone': {'yokai': 51, 'denji': 50, 'artillery': 59, 'villain': 60, 'magma': 56, 'psyker': 59, 'saitama': 58, 'higuruma': 41, 'grabber': 52, 'claude': 38, 'slasher': 48, 'assassin': 52, 'alphamale': 45, 'subaru': 45, 'nytrom': 50, 'infinity_detector': 43, 'zeropang': 76, 'sukuna': 41, 'yoon_suk_yeol': 79, 'coco': 52, 'shironi': 58, 'trickster': 37, 'yoru': 50, 'nonbreath': 51, 'tank': 46, 'despair': 35, 'saber': 52, 'guardian': 41, 'aizo': 44, 'hakari': 52, 'cheater': 32, 'ember': 52, 'charger': 62, 'okinawa': 50, 'shadow': 43, 'sans': 64, 'gundevil': 35, 'death_creator': 48, 'yuta': 54, 'spiderman': 56, 'red_dragon_apocalypse': 45, 'mogger': 58, 'chunram': 45, 'rainbowking': 47, 'akani': 45, 'aoni': 54, 'yoin': 49, 'sacrifice': 47, 'perfect_face': 45, 'bruiser': 62, 'warigari': 59, 'gojo_shibuya': 57, 'medic': 46, 'nebula': 55, 'corrupted_toxic': 42, 'eclipse': 41, 'soul_master': 42, 'mocobomb': 52, 'baldwin_iv': 51, 'scout': 44, 'gojo': 56, 'nebulloid': 59, 'storm': 66, 'avantgarde': 45, 'inferno': 58, 'reaper': 53, 'vanguard': 48, 'warden': 63, 'trapper': 57, 'shockworld': 53, 'mahoraga': 56, 'full_rage': 61, 'marionettist': 54, 'reguard': 44, 'leesin_corrupted': 47, 'oblivion': 50, 'crashno': 38, 'hitman': 33, 'ragdoller': 40, 'jogo': 43, 'grenadier': 54, 'midorini': 57, 'makima': 38, 'reinhard': 67, 'shield_counter': 44, 'bunnyhop': 57, 'indominus': 41, 'reze': 44, 'naoya': 44, 'tokyo_madness': 57, 'aizen': 49, 'ranger': 39, 'alea': 43, 'sheep_eat_human': 35, 'erceus': 52, 'bibimmyeon': 52, 'toxic': 64, 'leesin': 36, 'rewinder': 41, 'frost': 75, 'voltrix': 52, 'toji': 45}, 'gemgrab': {'hakari': 74, 'toji': 55, 'red_dragon_apocalypse': 40, 'reze': 48, 'corrupted_toxic': 49, 'gojo': 59, 'assassin': 54, 'scout': 49, 'magma': 58, 'sans': 62, 'villain': 56, 'grabber': 62, 'okinawa': 42, 'higuruma': 30, 'akani': 48, 'alea': 41, 'shockworld': 76, 'grenadier': 43, 'indominus': 61, 'aizen': 47, 'spiderman': 60, 'shield_counter': 32, 'sheep_eat_human': 39, 'slasher': 53, 'toxic': 83, 'psyker': 69, 'coco': 44, 'saitama': 52, 'sacrifice': 46, 'yuta': 40, 'aizo': 31, 'inferno': 49, 'despair': 41, 'nytrom': 40, 'ranger': 30, 'erceus': 46, 'voltrix': 59, 'gojo_shibuya': 53, 'ragdoller': 61, 'shironi': 47, 'tokyo_madness': 55, 'bibimmyeon': 61, 'yokai': 51, 'denji': 38, 'jogo': 54, 'infinity_detector': 45, 'nebulloid': 71, 'yoon_suk_yeol': 62, 'claude': 47, 'perfect_face': 51, 'midorini': 52, 'avantgarde': 49, 'reaper': 58, 'marionettist': 53, 'bunnyhop': 47, 'gundevil': 31, 'baldwin_iv': 46, 'rainbowking': 41, 'leesin_corrupted': 54, 'oblivion': 66, 'crashno': 40, 'soul_master': 44, 'warigari': 66, 'hitman': 40, 'trapper': 58, 'yoin': 49, 'mogger': 61, 'medic': 51, 'death_creator': 44, 'eclipse': 42, 'frost': 53, 'sukuna': 62, 'chunram': 28, 'trickster': 26, 'naoya': 40, 'aoni': 40, 'charger': 55, 'makima': 42, 'ember': 39, 'saber': 47, 'bruiser': 60, 'reguard': 50, 'alphamale': 49, 'vanguard': 65, 'rewinder': 46, 'artillery': 71, 'subaru': 39, 'zeropang': 71, 'leesin': 38, 'yoru': 48, 'guardian': 35, 'cheater': 31, 'mahoraga': 48, 'full_rage': 53, 'shadow': 44, 'mocobomb': 56, 'storm': 57, 'nonbreath': 57, 'warden': 64, 'nebula': 45, 'reinhard': 55, 'tank': 38}, 'heist': {'oblivion': 53, 'death_creator': 40, 'cheater': 33, 'inferno': 53, 'warden': 69, 'baldwin_iv': 63, 'gojo_shibuya': 53, 'okinawa': 39, 'yokai': 58, 'ranger': 34, 'jogo': 50, 'midorini': 87, 'medic': 53, 'grabber': 47, 'makima': 27, 'gundevil': 41, 'subaru': 41, 'full_rage': 72, 'denji': 59, 'saber': 53, 'claude': 36, 'guardian': 37, 'nebulloid': 72, 'infinity_detector': 38, 'reaper': 76, 'reinhard': 48, 'nonbreath': 43, 'sans': 74, 'spiderman': 46, 'tank': 45, 'coco': 43, 'mocobomb': 60, 'yoin': 54, 'yuta': 33, 'shadow': 42, 'zeropang': 78, 'yoru': 49, 'crashno': 41, 'magma': 50, 'tokyo_madness': 52, 'grenadier': 61, 'despair': 38, 'hakari': 52, 'storm': 46, 'ragdoller': 60, 'ember': 33, 'hitman': 38, 'shockworld': 57, 'sukuna': 51, 'reguard': 39, 'rewinder': 38, 'indominus': 56, 'trapper': 60, 'psyker': 63, 'eclipse': 39, 'corrupted_toxic': 53, 'villain': 56, 'leesin_corrupted': 58, 'slasher': 68, 'yoon_suk_yeol': 70, 'scout': 48, 'perfect_face': 56, 'gojo': 48, 'chunram': 33, 'bruiser': 62, 'artillery': 59, 'toxic': 74, 'reze': 34, 'alea': 47, 'shironi': 47, 'akani': 38, 'toji': 34, 'alphamale': 49, 'mogger': 58, 'vanguard': 50, 'assassin': 34, 'charger': 51, 'voltrix': 64, 'bibimmyeon': 53, 'mahoraga': 64, 'trickster': 32, 'nebula': 52, 'erceus': 41, 'bunnyhop': 51, 'aoni': 60, 'higuruma': 47, 'shield_counter': 38, 'warigari': 58, 'aizen': 38, 'rainbowking': 42, 'nytrom': 33, 'aizo': 46, 'saitama': 71, 'frost': 64, 'red_dragon_apocalypse': 29, 'sheep_eat_human': 51, 'leesin': 50, 'avantgarde': 48, 'naoya': 42, 'soul_master': 39, 'sacrifice': 46, 'marionettist': 51}}
_BS_CUR_MODE = ["knockout"]


def _bs_mode_str(a):
    t = _BS_MODE_STR.get(_BS_CUR_MODE[0]) or _BS_MODE_STR.get("knockout") or {}
    return t.get(a, 50) / 100.0

""" 
rep("def _bs_pair_wr(a, b):", _PICK_MODE_SRC + "\n\ndef _bs_pair_wr(a, b):")
rep("    return base - 0.03 * dup\n", "    return 0.45 * base + 0.55 * _bs_mode_str(a) - 0.03 * dup\n")
rep("                    commit_selection(_bs_ai_pick(phase == 1,", "                    _BS_CUR_MODE[0] = (comp_mode if comp_mode in ('knockout', 'gemgrab', 'hotzone', 'heist') else 'knockout')\n                    commit_selection(_bs_ai_pick(phase == 1,")


# ============ 57. V69 실험층 (기능별 플래그, A/B로 검증된 것만 켬) ============
_V69_SRC = """
_V69 = {"space": True, "hidden": True, "skill": True}


def _v69_on(self):
    return getattr(self, "_bs_v69", True) and _bs_pro_on(self)


def _v69_local():
    return _CN() is None


def _v69_enemy_ready(e, t):
    # 숨은 정보: 로컬에서만 호출됨
    for nm in ("skill_q", "skill_e"):
        s = getattr(e, nm, None)
        if s is not None:
            try:
                if s.can_use(t):
                    return True
            except Exception:
                pass
    return False


def _v69_move(self, mv, target, dist, los):
    if not _v69_on(self) or target is None or not target.alive or dist < 1:
        return mv
    if getattr(self.world, "mode", "") in ("gemgrab", "hotzone", "heist"):
        return mv
    t = self.world.time
    tn = (target.pos - self.pos) / dist
    er = float(getattr(target, "range", 300))
    mr = float(self.range)
    thp = target.hp / max(1.0, target.max_hp)
    want = None
    if _V69["space"] and mr > er * 1.12:
        want = min(mr * 0.85, max(er + 60.0, mr * 0.6))
    if _V69["hidden"] and _v69_local() and thp > 0.35:
        if t < getattr(target, "frozen_until", 0.0):
            want = mr * 0.5
        elif _v69_enemy_ready(target, t) and mr >= er:
            want = max(want or 0.0, er + 70.0)
    if want is None:
        return mv
    if dist < want - 30:
        mv = mv - tn * 1.3
    elif dist > want + 60 and dist < mr * 1.6:
        mv = mv + tn * 0.9
    return mv


def _v69_skill_ok(self, target, t):
    if not _V69["skill"] or not _v69_on(self):
        return True
    if target is None:
        return True
    if target.hp < target.max_hp * 0.45:
        return True
    if t < getattr(target, "frozen_until", 0.0):
        return True
    if _v69_local() and not _v69_enemy_ready(target, t):
        return True
    return False

"""
rep("def _bs_pro_target(self, target, enemies):", _V69_SRC + "\ndef _bs_pro_target(self, target, enemies):")
rep("        move_vec = _bs_win_push(self, move_vec, target, dist, enemies)\n",
    "        move_vec = _bs_win_push(self, move_vec, target, dist, enemies)\n        move_vec = _v69_move(self, move_vec, target, dist, los_to_target)\n")
rep("        if t - since > 1.2 and 10 < L < self.range * 0.95:\n",
    "        if (t - since > 1.2 and 10 < L < self.range * 0.95 and _v69_skill_ok(self, target, t)) or (t - since > 4.5 and 10 < L < self.range * 0.95):\n")


# ---- 58. 버그 수정: 벽 우회 후보 점수가 같으면 vec2 비교로 TypeError (실제 맵에서 AI 크래시) ----
src = src.replace("                    cand_dirs.sort(reverse=True)\n", "                    cand_dirs.sort(key=lambda _c: _c[0], reverse=True)\n")


# ---- 59. V69 확정분 (A/B 검증됨): 로컬 AI 기어 = 생존 의지+체력, 경쟁전 AI 출전 순서 = 모드 실측 강한 순 ----
src = src.replace('_V69 = {"space": True, "hidden": True, "skill": True}', '_V69 = {"space": False, "hidden": False, "skill": False}')
_V69B_SRC = """
_V69_GEARS = ["last_stand", "health"]


def _v69_gear(self):
    if getattr(self, "_v69_geared", False):
        return
    self._v69_geared = True
    if _CN() is None and getattr(self, "_bs_v69", True):
        try:
            self.selected_gears = list(_V69_GEARS)
        except Exception:
            pass


def _v69_order(lineup, mode):
    try:
        t = _BS_MODE_STR.get(mode) or _BS_MODE_STR.get("knockout") or {}
        return sorted(list(lineup), key=lambda a: -t.get(a, 50))
    except Exception:
        return lineup

"""
rep("def _bs_pro_target(self, target, enemies):", _V69B_SRC + "\ndef _bs_pro_target(self, target, enemies):")
rep("        target = _bs_obj_target(self, _bs_pro_target(self, target, enemies), enemies)\n",
    "        _v69_gear(self)\n        target = _bs_obj_target(self, _bs_pro_target(self, target, enemies), enemies)\n")
rep("            competitive_loadouts = {_t: [random_loadout_for_brawler(_a) for _a in competitive_lineups[_t]] for _t in (0, 1)}\n",
    "            if online_sess is None:\n"
    "                competitive_lineups = (list(competitive_lineups[0]), _v69_order(competitive_lineups[1], comp_mode))\n"
    "            competitive_loadouts = {_t: [random_loadout_for_brawler(_a) for _a in competitive_lineups[_t]] for _t in (0, 1)}\n")
