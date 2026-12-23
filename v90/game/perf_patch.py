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


# ============ 60. V70 밴픽: 표본 수 기반 베이지안 보정 + 선픽/후픽 구분(남은 상대 픽 수만큼 카운터 위험) ============
# 공정: 공개된 밴/픽 정보만 사용. 상대가 아직 고르지 않은 캐릭터는 모름.
_V70_SRC = r"""
_V70_T = {"pair":{"ranger|oblivion":[0.0,1],"oblivion|ranger":[1.0,1],"ranger|corrupted_toxic":[2.0,2],"corrupted_toxic|ranger":[0.0,2],"ranger|yuta":[1.0,1],"yuta|ranger":[0.0,1],"ranger|guardian":[1.0,1],"guardian|ranger":[0.0,1],"ranger|charger":[0.0,1],"charger|ranger":[1.0,1],"ranger|gundevil":[1.0,1],"gundevil|ranger":[0.0,1],"ranger|magma":[0.0,1],"magma|ranger":[1.0,1],"ranger|warden":[0.0,1],"warden|ranger":[1.0,1],"tank|storm":[0.0,2],"storm|tank":[2.0,2],"tank|frost":[0.0,2],"frost|tank":[2.0,2],"tank|ranger":[1.0,1],"ranger|tank":[0.0,1],"tank|corrupted_toxic":[0.0,1],"corrupted_toxic|tank":[1.0,1],"tank|magma":[0.0,1],"magma|tank":[1.0,1],"tank|reze":[0.0,1],"reze|tank":[1.0,1],"tank|yoon_suk_yeol":[0.0,2],"yoon_suk_yeol|tank":[2.0,2],"tank|mahoraga":[0.0,1],"mahoraga|tank":[1.0,1],"assassin|zeropang":[0.0,1],"zeropang|assassin":[1.0,1],"assassin|gojo_shibuya":[0.0,1],"gojo_shibuya|assassin":[1.0,1],"assassin|erceus":[1.0,1],"erceus|assassin":[0.0,1],"assassin|spiderman":[0.0,1],"spiderman|assassin":[1.0,1],"assassin|akani":[1.0,1],"akani|assassin":[0.0,1],"assassin|shironi":[1.0,1],"shironi|assassin":[0.0,1],"assassin|nytrom":[0.0,1],"nytrom|assassin":[1.0,1],"assassin|soul_master":[2.0,2],"soul_master|assassin":[0.0,2],"toji|marionettist":[0.0,2],"marionettist|toji":[2.0,2],"toji|nebulloid":[0.0,1],"nebulloid|toji":[1.0,1],"toji|mogger":[0.0,1],"mogger|toji":[1.0,1],"toji|higuruma":[1.0,1],"higuruma|toji":[0.0,1],"toji|baldwin_iv":[0.0,2],"baldwin_iv|toji":[2.0,2],"toji|bruiser":[0.0,1],"bruiser|toji":[1.0,1],"toji|gojo":[0.0,1],"gojo|toji":[1.0,1],"toji|eclipse":[1.0,1],"eclipse|toji":[0.0,1],"medic|midorini":[0.0,1],"midorini|medic":[1.0,1],"medic|sheep_eat_human":[0.0,1],"sheep_eat_human|medic":[1.0,1],"medic|mahoraga":[1.0,1],"mahoraga|medic":[0.0,1],"medic|toxic":[0.0,2],"toxic|medic":[2.0,2],"medic|ember":[1.0,1],"ember|medic":[0.0,1],"medic|leesin_corrupted":[0.0,1],"leesin_corrupted|medic":[1.0,1],"medic|ranger":[1.0,1],"ranger|medic":[0.0,1],"medic|gojo_shibuya":[0.0,1],"gojo_shibuya|medic":[1.0,1],"grenadier|full_rage":[0.0,1],"full_rage|grenadier":[1.0,1],"grenadier|tank":[1.0,1],"tank|grenadier":[0.0,1],"grenadier|death_creator":[1.0,1],"death_creator|grenadier":[0.0,1],"grenadier|soul_master":[1.0,1],"soul_master|grenadier":[0.0,1],"grenadier|tokyo_madness":[0.0,1],"tokyo_madness|grenadier":[1.0,1],"grenadier|reguard":[1.0,1],"reguard|grenadier":[0.0,1],"grenadier|mogger":[0.0,1],"mogger|grenadier":[1.0,1],"grenadier|gojo_shibuya":[0.0,1],"gojo_shibuya|grenadier":[1.0,1],"guardian|sans":[0.0,1],"sans|guardian":[1.0,1],"guardian|marionettist":[0.0,1],"marionettist|guardian":[1.0,1],"guardian|shironi":[0.0,1],"shironi|guardian":[1.0,1],"guardian|warigari":[0.0,2],"warigari|guardian":[2.0,2],"guardian|inferno":[0.0,1],"inferno|guardian":[1.0,1],"guardian|magma":[0.0,1],"magma|guardian":[1.0,1],"guardian|alea":[1.0,2],"alea|guardian":[1.0,2],"guardian|infinity_detector":[0.0,1],"infinity_detector|guardian":[1.0,1],"artillery|villain":[1.0,1],"villain|artillery":[0.0,1],"artillery|hitman":[1.0,1],"hitman|artillery":[0.0,1],"artillery|nebula":[1.0,1],"nebula|artillery":[0.0,1],"artillery|yokai":[1.0,1],"yokai|artillery":[0.0,1],"artillery|nytrom":[1.0,1],"nytrom|artillery":[0.0,1],"artillery|aoni":[1.0,1],"aoni|artillery":[0.0,1],"artillery|aizo":[1.0,1],"aizo|artillery":[0.0,1],"artillery|voltrix":[1.0,1],"voltrix|artillery":[0.0,1],"vanguard|scout":[2.0,2],"scout|vanguard":[0.0,2],"vanguard|reze":[0.0,1],"reze|vanguard":[1.0,1],"vanguard|subaru":[1.0,1],"subaru|vanguard":[0.0,1],"vanguard|sheep_eat_human":[1.0,1],"sheep_eat_human|vanguard":[0.0,1],"vanguard|mogger":[1.0,1],"mogger|vanguard":[0.0,1],"vanguard|nebulloid":[1.0,1],"nebulloid|vanguard":[0.0,1],"vanguard|trickster":[1.0,1],"trickster|vanguard":[0.0,1],"vanguard|yuta":[1.0,1],"yuta|vanguard":[0.0,1],"trapper|gundevil":[1.0,1],"gundevil|trapper":[0.0,1],"trapper|coco":[1.0,1],"coco|trapper":[0.0,1],"trapper|leesin":[1.0,1],"leesin|trapper":[0.0,1],"trapper|zeropang":[0.0,1],"zeropang|trapper":[1.0,1],"trapper|frost":[0.0,1],"frost|trapper":[1.0,1],"trapper|trickster":[2.0,2],"trickster|trapper":[0.0,2],"trapper|baldwin_iv":[2.0,2],"baldwin_iv|trapper":[0.0,2],"trapper|shironi":[1.0,1],"shironi|trapper":[0.0,1],"storm|claude":[1.0,1],"claude|storm":[0.0,1],"storm|grenadier":[1.0,1],"grenadier|storm":[0.0,1],"storm|leesin":[1.0,1],"leesin|storm":[0.0,1],"storm|spiderman":[1.0,1],"spiderman|storm":[0.0,1],"storm|subaru":[1.0,1],"subaru|storm":[0.0,1],"storm|eclipse":[1.0,1],"eclipse|storm":[0.0,1],"storm|reze":[1.0,1],"reze|storm":[0.0,1],"storm|artillery":[0.0,1],"artillery|storm":[1.0,1],"scout|perfect_face":[1.0,2],"perfect_face|scout":[1.0,2],"scout|sacrifice":[0.0,1],"sacrifice|scout":[1.0,1],"scout|naoya":[0.0,2],"naoya|scout":[2.0,2],"scout|sans":[0.0,1],"sans|scout":[1.0,1],"scout|alphamale":[1.0,1],"alphamale|scout":[0.0,1],"scout|toji":[0.0,1],"toji|scout":[1.0,1],"scout|inferno":[0.0,1],"inferno|scout":[1.0,1],"scout|leesin_corrupted":[0.0,1],"leesin_corrupted|scout":[1.0,1],"bruiser|yoru":[0.0,1],"yoru|bruiser":[1.0,1],"bruiser|nebula":[1.0,1],"nebula|bruiser":[0.0,1],"bruiser|reaper":[0.0,1],"reaper|bruiser":[1.0,1],"bruiser|soul_master":[2.0,2],"soul_master|bruiser":[0.0,2],"bruiser|death_creator":[1.0,1],"death_creator|bruiser":[0.0,1],"bruiser|makima":[1.0,1],"makima|bruiser":[0.0,1],"bruiser|red_dragon_apocalypse":[1.0,2],"red_dragon_apocalypse|bruiser":[1.0,2],"bruiser|leesin_corrupted":[0.0,2],"leesin_corrupted|bruiser":[2.0,2],"toxic|saber":[2.0,2],"saber|toxic":[0.0,2],"toxic|sans":[2.0,2],"sans|toxic":[0.0,2],"toxic|aizen":[1.0,1],"aizen|toxic":[0.0,1],"toxic|sacrifice":[0.0,1],"sacrifice|toxic":[1.0,1],"toxic|despair":[1.0,1],"despair|toxic":[0.0,1],"toxic|spiderman":[2.0,2],"spiderman|toxic":[0.0,2],"toxic|tank":[1.0,1],"tank|toxic":[0.0,1],"frost|sans":[2.0,2],"sans|frost":[0.0,2],"frost|crashno":[1.0,1],"crashno|frost":[0.0,1],"frost|reguard":[1.0,1],"reguard|frost":[0.0,1],"frost|yokai":[1.0,1],"yokai|frost":[0.0,1],"frost|mogger":[0.0,1],"mogger|frost":[1.0,1],"frost|reze":[1.0,1],"reze|frost":[0.0,1],"frost|sheep_eat_human":[1.0,1],"sheep_eat_human|frost":[0.0,1],"warden|soul_master":[1.0,1],"soul_master|warden":[0.0,1],"warden|midorini":[0.0,2],"midorini|warden":[2.0,2],"warden|perfect_face":[1.0,1],"perfect_face|warden":[0.0,1],"warden|grenadier":[1.0,1],"grenadier|warden":[0.0,1],"warden|charger":[1.0,1],"charger|warden":[0.0,1],"warden|sans":[1.0,1],"sans|warden":[0.0,1],"warden|magma":[2.0,2],"magma|warden":[0.0,2],"warden|hitman":[1.0,1],"hitman|warden":[0.0,1],"ember|yuta":[1.0,1],"yuta|ember":[0.0,1],"ember|makima":[0.0,1],"makima|ember":[1.0,1],"ember|gojo":[1.0,2],"gojo|ember":[1.0,2],"ember|corrupted_toxic":[2.0,2],"corrupted_toxic|ember":[0.0,2],"ember|zeropang":[0.0,1],"zeropang|ember":[1.0,1],"ember|subaru":[1.0,1],"subaru|ember":[0.0,1],"ember|coco":[1.0,1],"coco|ember":[0.0,1],"ember|warden":[0.0,1],"warden|ember":[1.0,1],"zeropang|artillery":[0.0,1],"artillery|zeropang":[1.0,1],"zeropang|aoni":[1.0,1],"aoni|zeropang":[0.0,1],"zeropang|voltrix":[1.0,1],"voltrix|zeropang":[0.0,1],"zeropang|hitman":[2.0,2],"hitman|zeropang":[0.0,2],"zeropang|oblivion":[1.0,1],"oblivion|zeropang":[0.0,1],"zeropang|yoin":[1.0,1],"yoin|zeropang":[0.0,1],"zeropang|shadow":[1.0,1],"shadow|zeropang":[0.0,1],"zeropang|alea":[1.0,1],"alea|zeropang":[0.0,1],"voltrix|tank":[1.0,1],"tank|voltrix":[0.0,1],"voltrix|spiderman":[0.0,1],"spiderman|voltrix":[1.0,1],"voltrix|soul_master":[1.0,1],"soul_master|voltrix":[0.0,1],"voltrix|rewinder":[0.0,2],"rewinder|voltrix":[2.0,2],"voltrix|indominus":[1.0,1],"indominus|voltrix":[0.0,1],"voltrix|mahoraga":[1.0,1],"mahoraga|voltrix":[0.0,1],"voltrix|sheep_eat_human":[1.0,1],"sheep_eat_human|voltrix":[0.0,1],"voltrix|jogo":[0.0,2],"jogo|voltrix":[2.0,2],"spiderman|leesin_corrupted":[1.0,1],"leesin_corrupted|spiderman":[0.0,1],"spiderman|alea":[1.0,1],"alea|spiderman":[0.0,1],"spiderman|nytrom":[1.0,1],"nytrom|spiderman":[0.0,1],"spiderman|full_rage":[0.0,1],"full_rage|spiderman":[1.0,1],"spiderman|claude":[1.0,1],"claude|spiderman":[0.0,1],"spiderman|villain":[1.0,1],"villain|spiderman":[0.0,1],"spiderman|scout":[1.0,1],"scout|spiderman":[0.0,1],"spiderman|yoru":[1.0,2],"yoru|spiderman":[1.0,2],"mocobomb|ranger":[1.0,1],"ranger|mocobomb":[0.0,1],"mocobomb|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|mocobomb":[0.0,1],"mocobomb|perfect_face":[1.0,1],"perfect_face|mocobomb":[0.0,1],"mocobomb|sans":[1.0,1],"sans|mocobomb":[0.0,1],"mocobomb|mahoraga":[0.0,1],"mahoraga|mocobomb":[1.0,1],"mocobomb|gojo":[1.0,1],"gojo|mocobomb":[0.0,1],"mocobomb|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|mocobomb":[0.0,1],"mocobomb|chunram":[1.0,1],"chunram|mocobomb":[0.0,1],"crashno|aizen":[0.0,1],"aizen|crashno":[1.0,1],"crashno|chunram":[1.0,1],"chunram|crashno":[0.0,1],"crashno|medic":[0.0,1],"medic|crashno":[1.0,1],"crashno|saitama":[0.0,1],"saitama|crashno":[1.0,1],"crashno|mogger":[0.0,1],"mogger|crashno":[1.0,1],"crashno|hitman":[2.0,2],"hitman|crashno":[0.0,2],"crashno|avantgarde":[0.0,1],"avantgarde|crashno":[1.0,1],"crashno|ranger":[1.0,1],"ranger|crashno":[0.0,1],"nebulloid|tank":[1.0,1],"tank|nebulloid":[0.0,1],"nebulloid|soul_master":[1.0,1],"soul_master|nebulloid":[0.0,1],"nebulloid|alphamale":[1.0,1],"alphamale|nebulloid":[0.0,1],"nebulloid|gojo_shibuya":[0.0,1],"gojo_shibuya|nebulloid":[1.0,1],"nebulloid|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|nebulloid":[0.0,1],"nebulloid|gundevil":[2.0,2],"gundevil|nebulloid":[0.0,2],"nebulloid|yoin":[1.0,1],"yoin|nebulloid":[0.0,1],"nebulloid|yuta":[1.0,1],"yuta|nebulloid":[0.0,1],"gojo|assassin":[1.0,1],"assassin|gojo":[0.0,1],"gojo|shironi":[1.0,1],"shironi|gojo":[0.0,1],"gojo|reze":[1.0,1],"reze|gojo":[0.0,1],"gojo|warden":[0.0,1],"warden|gojo":[1.0,1],"gojo|inferno":[1.0,2],"inferno|gojo":[1.0,2],"gojo|nebulloid":[0.0,2],"nebulloid|gojo":[2.0,2],"gojo|scout":[1.0,1],"scout|gojo":[0.0,1],"sukuna|claude":[1.0,1],"claude|sukuna":[0.0,1],"sukuna|ember":[2.0,2],"ember|sukuna":[0.0,2],"sukuna|denji":[1.0,1],"denji|sukuna":[0.0,1],"sukuna|chunram":[1.0,1],"chunram|sukuna":[0.0,1],"sukuna|midorini":[1.0,1],"midorini|sukuna":[0.0,1],"sukuna|scout":[1.0,1],"scout|sukuna":[0.0,1],"sukuna|artillery":[0.0,1],"artillery|sukuna":[1.0,1],"sukuna|grenadier":[1.0,1],"grenadier|sukuna":[0.0,1],"reaper|indominus":[1.0,1],"indominus|reaper":[0.0,1],"reaper|shadow":[1.0,1],"shadow|reaper":[0.0,1],"reaper|akani":[1.0,1],"akani|reaper":[0.0,1],"reaper|assassin":[1.0,1],"assassin|reaper":[0.0,1],"reaper|vanguard":[1.0,1],"vanguard|reaper":[0.0,1],"reaper|sukuna":[0.0,1],"sukuna|reaper":[1.0,1],"reaper|mogger":[0.0,2],"mogger|reaper":[2.0,2],"reaper|leesin_corrupted":[1.0,2],"leesin_corrupted|reaper":[1.0,2],"leesin|midorini":[0.0,1],"midorini|leesin":[1.0,1],"leesin|despair":[1.0,1],"despair|leesin":[0.0,1],"leesin|guardian":[1.0,1],"guardian|leesin":[0.0,1],"leesin|marionettist":[0.0,1],"marionettist|leesin":[1.0,1],"leesin|indominus":[0.0,1],"indominus|leesin":[1.0,1],"leesin|avantgarde":[1.0,1],"avantgarde|leesin":[0.0,1],"leesin|leesin_corrupted":[0.0,1],"leesin_corrupted|leesin":[1.0,1],"leesin|aizen":[1.0,1],"aizen|leesin":[0.0,1],"psyker|yuta":[1.0,1],"yuta|psyker":[0.0,1],"psyker|sans":[1.0,1],"sans|psyker":[0.0,1],"psyker|shadow":[1.0,1],"shadow|psyker":[0.0,1],"psyker|subaru":[1.0,1],"subaru|psyker":[0.0,1],"psyker|bunnyhop":[1.0,1],"bunnyhop|psyker":[0.0,1],"psyker|gojo_shibuya":[0.0,1],"gojo_shibuya|psyker":[1.0,1],"psyker|sheep_eat_human":[1.0,1],"sheep_eat_human|psyker":[0.0,1],"psyker|inferno":[2.0,2],"inferno|psyker":[0.0,2],"higuruma|saber":[0.0,2],"saber|higuruma":[2.0,2],"higuruma|spiderman":[0.0,1],"spiderman|higuruma":[1.0,1],"higuruma|assassin":[1.0,1],"assassin|higuruma":[0.0,1],"higuruma|hitman":[1.0,1],"hitman|higuruma":[0.0,1],"higuruma|okinawa":[0.0,1],"okinawa|higuruma":[1.0,1],"higuruma|oblivion":[0.0,2],"oblivion|higuruma":[2.0,2],"higuruma|toxic":[0.0,2],"toxic|higuruma":[2.0,2],"higuruma|erceus":[1.0,2],"erceus|higuruma":[1.0,2],"hakari|saber":[0.0,1],"saber|hakari":[1.0,1],"hakari|sukuna":[0.0,1],"sukuna|hakari":[1.0,1],"hakari|yoru":[1.0,1],"yoru|hakari":[0.0,1],"hakari|subaru":[1.0,1],"subaru|hakari":[0.0,1],"hakari|reaper":[0.0,1],"reaper|hakari":[1.0,1],"hakari|trapper":[1.0,1],"trapper|hakari":[0.0,1],"hakari|hitman":[2.0,2],"hitman|hakari":[0.0,2],"hakari|saitama":[1.0,1],"saitama|hakari":[0.0,1],"grabber|despair":[2.0,2],"despair|grabber":[0.0,2],"grabber|saber":[0.0,1],"saber|grabber":[1.0,1],"grabber|assassin":[0.0,1],"assassin|grabber":[1.0,1],"grabber|psyker":[0.0,1],"psyker|grabber":[1.0,1],"grabber|spiderman":[1.0,1],"spiderman|grabber":[0.0,1],"grabber|warden":[0.0,1],"warden|grabber":[1.0,1],"grabber|cheater":[1.0,1],"cheater|grabber":[0.0,1],"grabber|reze":[1.0,1],"reze|grabber":[0.0,1],"rewinder|indominus":[0.0,1],"indominus|rewinder":[1.0,1],"rewinder|sacrifice":[1.0,1],"sacrifice|rewinder":[0.0,1],"rewinder|nebula":[2.0,2],"nebula|rewinder":[0.0,2],"rewinder|erceus":[1.0,1],"erceus|rewinder":[0.0,1],"rewinder|magma":[0.0,2],"magma|rewinder":[2.0,2],"rewinder|mocobomb":[0.0,1],"mocobomb|rewinder":[1.0,1],"rewinder|spiderman":[1.0,1],"spiderman|rewinder":[0.0,1],"rewinder|charger":[0.0,2],"charger|rewinder":[2.0,2],"bunnyhop|assassin":[1.0,1],"assassin|bunnyhop":[0.0,1],"bunnyhop|magma":[0.0,1],"magma|bunnyhop":[1.0,1],"bunnyhop|death_creator":[2.0,2],"death_creator|bunnyhop":[0.0,2],"bunnyhop|akani":[1.0,1],"akani|bunnyhop":[0.0,1],"bunnyhop|hakari":[1.0,2],"hakari|bunnyhop":[1.0,2],"bunnyhop|tank":[1.0,1],"tank|bunnyhop":[0.0,1],"bunnyhop|toji":[0.0,1],"toji|bunnyhop":[1.0,1],"bunnyhop|midorini":[0.0,1],"midorini|bunnyhop":[1.0,1],"sacrifice|shadow":[1.0,1],"shadow|sacrifice":[0.0,1],"sacrifice|leesin_corrupted":[1.0,1],"leesin_corrupted|sacrifice":[0.0,1],"sacrifice|subaru":[0.0,1],"subaru|sacrifice":[1.0,1],"sacrifice|perfect_face":[0.0,1],"perfect_face|sacrifice":[1.0,1],"sacrifice|toji":[0.0,2],"toji|sacrifice":[2.0,2],"sacrifice|charger":[1.0,1],"charger|sacrifice":[0.0,1],"sacrifice|magma":[1.0,1],"magma|sacrifice":[0.0,1],"sacrifice|trickster":[1.0,1],"trickster|sacrifice":[0.0,1],"shockworld|yuta":[1.0,1],"yuta|shockworld":[0.0,1],"shockworld|trapper":[1.0,1],"trapper|shockworld":[0.0,1],"shockworld|claude":[2.0,2],"claude|shockworld":[0.0,2],"shockworld|shironi":[1.0,1],"shironi|shockworld":[0.0,1],"shockworld|denji":[1.0,1],"denji|shockworld":[0.0,1],"shockworld|storm":[1.0,1],"storm|shockworld":[0.0,1],"shockworld|crashno":[1.0,1],"crashno|shockworld":[0.0,1],"shockworld|mogger":[1.0,1],"mogger|shockworld":[0.0,1],"reze|trapper":[0.5,1],"trapper|reze":[0.5,1],"reze|zeropang":[0.0,1],"zeropang|reze":[1.0,1],"reze|inferno":[0.0,1],"inferno|reze":[1.0,1],"reze|sheep_eat_human":[0.0,1],"sheep_eat_human|reze":[1.0,1],"reze|rewinder":[1.0,1],"rewinder|reze":[0.0,1],"reze|mogger":[0.0,1],"mogger|reze":[1.0,1],"reze|shadow":[0.0,1],"shadow|reze":[1.0,1],"reze|alea":[0.0,1],"alea|reze":[1.0,1],"nytrom|gojo_shibuya":[0.0,1],"gojo_shibuya|nytrom":[1.0,1],"nytrom|hitman":[1.0,1],"hitman|nytrom":[0.0,1],"nytrom|leesin_corrupted":[0.0,1],"leesin_corrupted|nytrom":[1.0,1],"nytrom|bruiser":[0.0,1],"bruiser|nytrom":[1.0,1],"nytrom|nebula":[0.0,2],"nebula|nytrom":[2.0,2],"nytrom|yokai":[0.0,1],"yokai|nytrom":[1.0,1],"nytrom|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|nytrom":[1.0,1],"nytrom|cheater":[1.0,1],"cheater|nytrom":[0.0,1],"magma|tokyo_madness":[1.0,1],"tokyo_madness|magma":[0.0,1],"magma|gojo_shibuya":[0.0,1],"gojo_shibuya|magma":[1.0,1],"magma|alphamale":[0.0,1],"alphamale|magma":[1.0,1],"magma|leesin":[1.0,1],"leesin|magma":[0.0,1],"magma|naoya":[1.0,1],"naoya|magma":[0.0,1],"magma|scout":[1.0,1],"scout|magma":[0.0,1],"magma|chunram":[2.0,2],"chunram|magma":[0.0,2],"despair|denji":[0.0,2],"denji|despair":[2.0,2],"despair|warden":[0.0,1],"warden|despair":[1.0,1],"despair|aizo":[0.0,1],"aizo|despair":[1.0,1],"despair|eclipse":[0.0,1],"eclipse|despair":[1.0,1],"despair|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|despair":[1.0,1],"despair|sacrifice":[0.0,1],"sacrifice|despair":[1.0,1],"despair|tank":[1.0,1],"tank|despair":[0.0,1],"despair|naoya":[0.0,2],"naoya|despair":[2.0,2],"chunram|shield_counter":[0.0,1],"shield_counter|chunram":[1.0,1],"chunram|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|chunram":[1.0,1],"chunram|indominus":[0.0,1],"indominus|chunram":[1.0,1],"chunram|nebula":[0.0,1],"nebula|chunram":[1.0,1],"chunram|sheep_eat_human":[1.0,1],"sheep_eat_human|chunram":[0.0,1],"chunram|guardian":[0.0,1],"guardian|chunram":[1.0,1],"chunram|zeropang":[0.0,1],"zeropang|chunram":[1.0,1],"chunram|soul_master":[0.0,1],"soul_master|chunram":[1.0,1],"mahoraga|reaper":[0.0,1],"reaper|mahoraga":[1.0,1],"mahoraga|shield_counter":[1.0,1],"shield_counter|mahoraga":[0.0,1],"mahoraga|ember":[1.0,1],"ember|mahoraga":[0.0,1],"mahoraga|reze":[1.0,1],"reze|mahoraga":[0.0,1],"mahoraga|vanguard":[1.0,1],"vanguard|mahoraga":[0.0,1],"mahoraga|claude":[1.0,1],"claude|mahoraga":[0.0,1],"mahoraga|aizo":[1.0,1],"aizo|mahoraga":[0.0,1],"mahoraga|avantgarde":[1.0,1],"avantgarde|mahoraga":[0.0,1],"jogo|sans":[0.0,1],"sans|jogo":[1.0,1],"jogo|yuta":[0.0,1],"yuta|jogo":[1.0,1],"jogo|death_creator":[0.0,1],"death_creator|jogo":[1.0,1],"jogo|reguard":[1.0,1],"reguard|jogo":[0.0,1],"jogo|eclipse":[2.0,2],"eclipse|jogo":[0.0,2],"jogo|bunnyhop":[1.0,1],"bunnyhop|jogo":[0.0,1],"jogo|shield_counter":[1.0,1],"shield_counter|jogo":[0.0,1],"jogo|vanguard":[1.0,1],"vanguard|jogo":[0.0,1],"makima|midorini":[0.0,1],"midorini|makima":[1.0,1],"makima|eclipse":[1.0,1],"eclipse|makima":[0.0,1],"makima|akani":[0.0,1],"akani|makima":[1.0,1],"makima|grenadier":[0.0,1],"grenadier|makima":[1.0,1],"makima|vanguard":[0.0,2],"vanguard|makima":[2.0,2],"makima|shironi":[0.0,2],"shironi|makima":[2.0,2],"makima|perfect_face":[1.0,1],"perfect_face|makima":[0.0,1],"makima|mogger":[0.0,1],"mogger|makima":[1.0,1],"naoya|mahoraga":[0.0,1],"mahoraga|naoya":[1.0,1],"naoya|grenadier":[0.0,1],"grenadier|naoya":[1.0,1],"naoya|warden":[0.0,1],"warden|naoya":[1.0,1],"naoya|yokai":[0.0,1],"yokai|naoya":[1.0,1],"naoya|full_rage":[0.0,1],"full_rage|naoya":[1.0,1],"naoya|coco":[1.0,1],"coco|naoya":[0.0,1],"naoya|bunnyhop":[0.0,2],"bunnyhop|naoya":[2.0,2],"yuta|cheater":[1.0,1],"cheater|yuta":[0.0,1],"yuta|voltrix":[0.0,1],"voltrix|yuta":[1.0,1],"yuta|akani":[0.0,1],"akani|yuta":[1.0,1],"yuta|zeropang":[0.0,1],"zeropang|yuta":[1.0,1],"yuta|gojo":[0.0,1],"gojo|yuta":[1.0,1],"yuta|avantgarde":[0.0,1],"avantgarde|yuta":[1.0,1],"yuta|leesin":[1.0,1],"leesin|yuta":[0.0,1],"yuta|marionettist":[0.0,1],"marionettist|yuta":[1.0,1],"erceus|mogger":[0.0,1],"mogger|erceus":[1.0,1],"erceus|shield_counter":[2.0,2],"shield_counter|erceus":[0.0,2],"erceus|nebulloid":[0.0,1],"nebulloid|erceus":[1.0,1],"erceus|alea":[1.0,1],"alea|erceus":[0.0,1],"erceus|shironi":[0.0,1],"shironi|erceus":[1.0,1],"erceus|bunnyhop":[0.0,1],"bunnyhop|erceus":[1.0,1],"erceus|scout":[0.0,1],"scout|erceus":[1.0,1],"denji|rewinder":[0.0,1],"rewinder|denji":[1.0,1],"denji|trapper":[0.0,1],"trapper|denji":[1.0,1],"denji|reaper":[0.0,1],"reaper|denji":[1.0,1],"denji|medic":[1.0,1],"medic|denji":[0.0,1],"denji|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|denji":[1.0,1],"denji|sans":[0.0,1],"sans|denji":[1.0,1],"denji|oblivion":[0.0,1],"oblivion|denji":[1.0,1],"reinhard|sheep_eat_human":[1.0,1],"sheep_eat_human|reinhard":[0.0,1],"reinhard|yoin":[0.0,1],"yoin|reinhard":[1.0,1],"reinhard|erceus":[1.0,1],"erceus|reinhard":[0.0,1],"reinhard|saber":[0.0,1],"saber|reinhard":[1.0,1],"reinhard|trapper":[0.0,1],"trapper|reinhard":[1.0,1],"reinhard|aizo":[1.0,1],"aizo|reinhard":[0.0,1],"reinhard|guardian":[1.0,1],"guardian|reinhard":[0.0,1],"reinhard|grenadier":[0.0,1],"grenadier|reinhard":[1.0,1],"shadow|bunnyhop":[0.0,1],"bunnyhop|shadow":[1.0,1],"shadow|jogo":[0.0,1],"jogo|shadow":[1.0,1],"shadow|makima":[1.0,1],"makima|shadow":[0.0,1],"shadow|oblivion":[0.0,1],"oblivion|shadow":[1.0,1],"shadow|trapper":[0.0,1],"trapper|shadow":[1.0,1],"shadow|rewinder":[1.0,1],"rewinder|shadow":[0.0,1],"shadow|toxic":[0.0,1],"toxic|shadow":[1.0,1],"shadow|yuta":[0.0,1],"yuta|shadow":[1.0,1],"aizen|alphamale":[0.0,1],"alphamale|aizen":[1.0,1],"aizen|marionettist":[0.0,1],"marionettist|aizen":[1.0,1],"aizen|reguard":[1.0,1],"reguard|aizen":[0.0,1],"aizen|gojo":[0.0,1],"gojo|aizen":[1.0,1],"aizen|trickster":[1.0,1],"trickster|aizen":[0.0,1],"aizen|sans":[0.0,2],"sans|aizen":[2.0,2],"aizen|nebulloid":[0.0,1],"nebulloid|aizen":[1.0,1],"aizen|storm":[1.0,2],"storm|aizen":[1.0,2],"gundevil|baldwin_iv":[0.0,1],"baldwin_iv|gundevil":[1.0,1],"gundevil|gojo":[0.0,1],"gojo|gundevil":[1.0,1],"gundevil|villain":[0.0,1],"villain|gundevil":[1.0,1],"gundevil|psyker":[0.0,1],"psyker|gundevil":[1.0,1],"gundevil|sheep_eat_human":[0.0,2],"sheep_eat_human|gundevil":[2.0,2],"gundevil|hitman":[0.0,1],"hitman|gundevil":[1.0,1],"gundevil|yokai":[0.0,1],"yokai|gundevil":[1.0,1],"yokai|leesin":[1.0,1],"leesin|yokai":[0.0,1],"yokai|inferno":[1.0,1],"inferno|yokai":[0.0,1],"yokai|voltrix":[0.0,1],"voltrix|yokai":[1.0,1],"yokai|yoin":[0.0,1],"yoin|yokai":[1.0,1],"yokai|cheater":[1.0,1],"cheater|yokai":[0.0,1],"yokai|shironi":[1.0,1],"shironi|yokai":[0.0,1],"yokai|sacrifice":[1.0,1],"sacrifice|yokai":[0.0,1],"yokai|warden":[1.0,1],"warden|yokai":[0.0,1],"reguard|leesin_corrupted":[1.0,1],"leesin_corrupted|reguard":[0.0,1],"reguard|mahoraga":[0.0,2],"mahoraga|reguard":[2.0,2],"reguard|bunnyhop":[0.0,1],"bunnyhop|reguard":[1.0,1],"reguard|scout":[0.0,1],"scout|reguard":[1.0,1],"reguard|eclipse":[0.0,1],"eclipse|reguard":[1.0,1],"reguard|bruiser":[0.0,1],"bruiser|reguard":[1.0,1],"reguard|makima":[1.0,1],"makima|reguard":[0.0,1],"reguard|assassin":[0.0,1],"assassin|reguard":[1.0,1],"okinawa|infinity_detector":[1.0,1],"infinity_detector|okinawa":[0.0,1],"okinawa|despair":[1.0,1],"despair|okinawa":[0.0,1],"okinawa|trickster":[1.0,2],"trickster|okinawa":[1.0,2],"okinawa|cheater":[0.0,1],"cheater|okinawa":[1.0,1],"okinawa|toxic":[0.0,1],"toxic|okinawa":[1.0,1],"okinawa|warden":[0.0,2],"warden|okinawa":[2.0,2],"okinawa|artillery":[0.0,1],"artillery|okinawa":[1.0,1],"okinawa|mahoraga":[0.0,2],"mahoraga|okinawa":[2.0,2],"perfect_face|villain":[0.0,1],"villain|perfect_face":[1.0,1],"perfect_face|toji":[1.0,1],"toji|perfect_face":[0.0,1],"perfect_face|gojo":[0.0,1],"gojo|perfect_face":[1.0,1],"perfect_face|denji":[0.0,1],"denji|perfect_face":[1.0,1],"perfect_face|charger":[0.0,1],"charger|perfect_face":[1.0,1],"perfect_face|bruiser":[0.0,1],"bruiser|perfect_face":[1.0,1],"perfect_face|gundevil":[1.0,1],"gundevil|perfect_face":[0.0,1],"perfect_face|magma":[0.0,1],"magma|perfect_face":[1.0,1],"subaru|erceus":[0.0,1],"erceus|subaru":[1.0,1],"subaru|rewinder":[0.0,1],"rewinder|subaru":[1.0,1],"subaru|tank":[1.0,1],"tank|subaru":[0.0,1],"subaru|hitman":[0.0,1],"hitman|subaru":[1.0,1],"subaru|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|subaru":[1.0,1],"subaru|voltrix":[0.0,1],"voltrix|subaru":[1.0,1],"subaru|ranger":[1.0,1],"ranger|subaru":[0.0,1],"subaru|inferno":[0.0,1],"inferno|subaru":[1.0,1],"infinity_detector|death_creator":[0.0,1],"death_creator|infinity_detector":[1.0,1],"infinity_detector|spiderman":[0.0,1],"spiderman|infinity_detector":[1.0,1],"infinity_detector|oblivion":[0.0,2],"oblivion|infinity_detector":[2.0,2],"infinity_detector|jogo":[0.0,1],"jogo|infinity_detector":[1.0,1],"infinity_detector|akani":[0.0,1],"akani|infinity_detector":[1.0,1],"infinity_detector|reaper":[0.0,1],"reaper|infinity_detector":[1.0,1],"infinity_detector|charger":[0.0,1],"charger|infinity_detector":[1.0,1],"infinity_detector|sacrifice":[1.0,1],"sacrifice|infinity_detector":[0.0,1],"mogger|midorini":[0.0,1],"midorini|mogger":[1.0,1],"mogger|shironi":[1.0,2],"shironi|mogger":[1.0,2],"mogger|full_rage":[0.0,1],"full_rage|mogger":[1.0,1],"mogger|death_creator":[0.0,1],"death_creator|mogger":[1.0,1],"mogger|alea":[1.0,1],"alea|mogger":[0.0,1],"mogger|psyker":[0.0,1],"psyker|mogger":[1.0,1],"mogger|ember":[1.0,1],"ember|mogger":[0.0,1],"oblivion|crashno":[0.0,1],"crashno|oblivion":[1.0,1],"oblivion|trapper":[0.0,1],"trapper|oblivion":[1.0,1],"oblivion|shockworld":[1.0,1],"shockworld|oblivion":[0.0,1],"oblivion|bunnyhop":[0.0,1],"bunnyhop|oblivion":[1.0,1],"oblivion|death_creator":[1.0,1],"death_creator|oblivion":[0.0,1],"oblivion|inferno":[1.0,1],"inferno|oblivion":[0.0,1],"oblivion|trickster":[1.0,1],"trickster|oblivion":[0.0,1],"oblivion|vanguard":[0.0,1],"vanguard|oblivion":[1.0,1],"red_dragon_apocalypse|toji":[0.0,1],"toji|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|naoya":[1.0,1],"naoya|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|scout":[1.0,1],"scout|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|full_rage":[0.0,1],"full_rage|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|gojo_shibuya":[0.0,1],"gojo_shibuya|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|akani":[1.0,1],"akani|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|leesin_corrupted":[0.0,1],"leesin_corrupted|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|alea":[1.0,1],"alea|red_dragon_apocalypse":[0.0,1],"trickster|yoru":[0.0,1],"yoru|trickster":[1.0,1],"trickster|full_rage":[0.0,1],"full_rage|trickster":[1.0,1],"trickster|shockworld":[0.0,1],"shockworld|trickster":[1.0,1],"trickster|magma":[0.0,1],"magma|trickster":[1.0,1],"trickster|leesin":[0.0,1],"leesin|trickster":[1.0,1],"trickster|despair":[1.0,1],"despair|trickster":[0.0,1],"trickster|mocobomb":[0.0,1],"mocobomb|trickster":[1.0,1],"trickster|coco":[0.0,1],"coco|trickster":[1.0,1],"cheater|sukuna":[0.0,1],"sukuna|cheater":[1.0,1],"cheater|mocobomb":[0.0,2],"mocobomb|cheater":[2.0,2],"cheater|guardian":[0.0,1],"guardian|cheater":[1.0,1],"cheater|aoni":[0.0,1],"aoni|cheater":[1.0,1],"cheater|infinity_detector":[1.0,1],"infinity_detector|cheater":[0.0,1],"cheater|gojo":[0.0,1],"gojo|cheater":[1.0,1],"cheater|trapper":[0.0,1],"trapper|cheater":[1.0,1],"cheater|perfect_face":[1.0,1],"perfect_face|cheater":[0.0,1],"aizo|oblivion":[0.0,1],"oblivion|aizo":[1.0,1],"aizo|ranger":[1.0,1],"ranger|aizo":[0.0,1],"aizo|psyker":[0.0,1],"psyker|aizo":[1.0,1],"aizo|reguard":[1.0,1],"reguard|aizo":[0.0,1],"aizo|hakari":[0.0,1],"hakari|aizo":[1.0,1],"aizo|yoin":[1.0,1],"yoin|aizo":[0.0,1],"aizo|alea":[0.0,1],"alea|aizo":[1.0,1],"aizo|inferno":[0.0,1],"inferno|aizo":[1.0,1],"nebula|infinity_detector":[2.0,2],"infinity_detector|nebula":[0.0,2],"nebula|yokai":[0.0,1],"yokai|nebula":[1.0,1],"nebula|magma":[1.0,1],"magma|nebula":[0.0,1],"nebula|nebulloid":[0.0,1],"nebulloid|nebula":[1.0,1],"nebula|trapper":[0.0,1],"trapper|nebula":[1.0,1],"nebula|makima":[0.0,1],"makima|nebula":[1.0,1],"nebula|gojo":[0.0,1],"gojo|nebula":[1.0,1],"soul_master|sheep_eat_human":[2.0,2],"sheep_eat_human|soul_master":[0.0,2],"soul_master|gundevil":[1.0,1],"gundevil|soul_master":[0.0,1],"soul_master|shield_counter":[1.0,1],"shield_counter|soul_master":[0.0,1],"soul_master|yuta":[1.0,1],"yuta|soul_master":[0.0,1],"soul_master|shironi":[1.0,1],"shironi|soul_master":[0.0,1],"soul_master|sukuna":[0.0,1],"sukuna|soul_master":[1.0,1],"soul_master|mogger":[0.0,1],"mogger|soul_master":[1.0,1],"warigari|corrupted_toxic":[1.0,2],"corrupted_toxic|warigari":[1.0,2],"warigari|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|warigari":[1.0,1],"warigari|chunram":[1.0,1],"chunram|warigari":[0.0,1],"warigari|reguard":[2.0,2],"reguard|warigari":[0.0,2],"warigari|leesin_corrupted":[1.0,1],"leesin_corrupted|warigari":[0.0,1],"warigari|despair":[1.0,1],"despair|warigari":[0.0,1],"warigari|gojo":[0.0,1],"gojo|warigari":[1.0,1],"warigari|bunnyhop":[1.0,1],"bunnyhop|warigari":[0.0,1],"alea|frost":[0.0,1],"frost|alea":[1.0,1],"alea|warden":[0.0,2],"warden|alea":[2.0,2],"alea|aoni":[0.0,2],"aoni|alea":[2.0,2],"alea|leesin":[1.0,1],"leesin|alea":[0.0,1],"alea|avantgarde":[0.0,1],"avantgarde|alea":[1.0,1],"alea|sacrifice":[0.0,1],"sacrifice|alea":[1.0,1],"alea|infinity_detector":[1.0,1],"infinity_detector|alea":[0.0,1],"alea|chunram":[1.0,1],"chunram|alea":[0.0,1],"aoni|saitama":[0.0,1],"saitama|aoni":[1.0,1],"aoni|reinhard":[0.0,1],"reinhard|aoni":[1.0,1],"aoni|shadow":[0.0,1],"shadow|aoni":[1.0,1],"aoni|ember":[1.0,1],"ember|aoni":[0.0,1],"aoni|midorini":[2.0,2],"midorini|aoni":[0.0,2],"aoni|magma":[1.0,2],"magma|aoni":[1.0,2],"aoni|mocobomb":[1.0,1],"mocobomb|aoni":[0.0,1],"aoni|shield_counter":[1.0,1],"shield_counter|aoni":[0.0,1],"akani|yokai":[0.0,1],"yokai|akani":[1.0,1],"akani|grenadier":[0.0,1],"grenadier|akani":[1.0,1],"akani|baldwin_iv":[0.0,1],"baldwin_iv|akani":[1.0,1],"akani|jogo":[0.0,1],"jogo|akani":[1.0,1],"akani|toji":[0.0,1],"toji|akani":[1.0,1],"akani|aizen":[0.0,1],"aizen|akani":[1.0,1],"akani|full_rage":[0.0,1],"full_rage|akani":[1.0,1],"akani|perfect_face":[0.0,1],"perfect_face|akani":[1.0,1],"midorini|tokyo_madness":[1.0,1],"tokyo_madness|midorini":[0.0,1],"midorini|okinawa":[1.0,1],"okinawa|midorini":[0.0,1],"midorini|denji":[2.0,2],"denji|midorini":[0.0,2],"midorini|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|midorini":[0.0,1],"midorini|warigari":[1.0,2],"warigari|midorini":[1.0,2],"midorini|toxic":[0.0,1],"toxic|midorini":[1.0,1],"midorini|erceus":[1.0,1],"erceus|midorini":[0.0,1],"shironi|subaru":[1.0,1],"subaru|shironi":[0.0,1],"shironi|cheater":[1.0,1],"cheater|shironi":[0.0,1],"shironi|medic":[0.0,1],"medic|shironi":[1.0,1],"shironi|inferno":[1.0,1],"inferno|shironi":[0.0,1],"shironi|denji":[0.0,1],"denji|shironi":[1.0,1],"shironi|gojo_shibuya":[0.0,1],"gojo_shibuya|shironi":[1.0,1],"marionettist|shironi":[1.0,1],"shironi|marionettist":[0.0,1],"marionettist|charger":[0.0,1],"charger|marionettist":[1.0,1],"marionettist|rewinder":[1.0,1],"rewinder|marionettist":[0.0,1],"marionettist|akani":[1.0,1],"akani|marionettist":[0.0,1],"marionettist|indominus":[0.0,1],"indominus|marionettist":[1.0,1],"marionettist|spiderman":[0.0,1],"spiderman|marionettist":[1.0,1],"marionettist|corrupted_toxic":[0.0,1],"corrupted_toxic|marionettist":[1.0,1],"sheep_eat_human|saitama":[0.0,1],"saitama|sheep_eat_human":[1.0,1],"sheep_eat_human|mahoraga":[0.0,1],"mahoraga|sheep_eat_human":[1.0,1],"sheep_eat_human|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|sheep_eat_human":[1.0,1],"sheep_eat_human|shockworld":[0.0,1],"shockworld|sheep_eat_human":[1.0,1],"sheep_eat_human|denji":[0.0,1],"denji|sheep_eat_human":[1.0,1],"sheep_eat_human|yokai":[0.0,1],"yokai|sheep_eat_human":[1.0,1],"baldwin_iv|oblivion":[0.0,1],"oblivion|baldwin_iv":[1.0,1],"baldwin_iv|assassin":[1.0,1],"assassin|baldwin_iv":[0.0,1],"baldwin_iv|corrupted_toxic":[1.0,1],"corrupted_toxic|baldwin_iv":[0.0,1],"baldwin_iv|shield_counter":[1.0,1],"shield_counter|baldwin_iv":[0.0,1],"baldwin_iv|ember":[1.0,1],"ember|baldwin_iv":[0.0,1],"baldwin_iv|psyker":[0.0,2],"psyker|baldwin_iv":[2.0,2],"baldwin_iv|tank":[1.0,1],"tank|baldwin_iv":[0.0,1],"baldwin_iv|erceus":[1.0,1],"erceus|baldwin_iv":[0.0,1],"corrupted_toxic|okinawa":[0.0,1],"okinawa|corrupted_toxic":[1.0,1],"corrupted_toxic|rewinder":[0.0,1],"rewinder|corrupted_toxic":[1.0,1],"corrupted_toxic|psyker":[0.0,1],"psyker|corrupted_toxic":[1.0,1],"corrupted_toxic|reze":[1.0,1],"reze|corrupted_toxic":[0.0,1],"corrupted_toxic|gundevil":[1.0,1],"gundevil|corrupted_toxic":[0.0,1],"corrupted_toxic|yoin":[0.0,1],"yoin|corrupted_toxic":[1.0,1],"leesin_corrupted|shironi":[1.0,1],"shironi|leesin_corrupted":[0.0,1],"leesin_corrupted|oblivion":[1.0,1],"oblivion|leesin_corrupted":[0.0,1],"leesin_corrupted|yoru":[0.0,1],"yoru|leesin_corrupted":[1.0,1],"leesin_corrupted|chunram":[1.0,1],"chunram|leesin_corrupted":[0.0,1],"leesin_corrupted|midorini":[0.0,1],"midorini|leesin_corrupted":[1.0,1],"leesin_corrupted|shadow":[1.0,1],"shadow|leesin_corrupted":[0.0,1],"leesin_corrupted|magma":[0.0,1],"magma|leesin_corrupted":[1.0,1],"leesin_corrupted|higuruma":[1.0,1],"higuruma|leesin_corrupted":[0.0,1],"gojo_shibuya|reinhard":[1.0,1],"reinhard|gojo_shibuya":[0.0,1],"gojo_shibuya|ember":[1.0,1],"ember|gojo_shibuya":[0.0,1],"gojo_shibuya|spiderman":[1.0,1],"spiderman|gojo_shibuya":[0.0,1],"gojo_shibuya|yuta":[1.0,1],"yuta|gojo_shibuya":[0.0,1],"gojo_shibuya|inferno":[1.0,1],"inferno|gojo_shibuya":[0.0,1],"gojo_shibuya|infinity_detector":[1.0,1],"infinity_detector|gojo_shibuya":[0.0,1],"gojo_shibuya|grabber":[0.0,1],"grabber|gojo_shibuya":[1.0,1],"gojo_shibuya|toxic":[1.0,1],"toxic|gojo_shibuya":[0.0,1],"saitama|inferno":[1.0,1],"inferno|saitama":[0.0,1],"saitama|full_rage":[1.0,1],"full_rage|saitama":[0.0,1],"saitama|ember":[1.0,1],"ember|saitama":[0.0,1],"saitama|rewinder":[0.0,1],"rewinder|saitama":[1.0,1],"saitama|guardian":[1.0,1],"guardian|saitama":[0.0,1],"saitama|higuruma":[1.0,1],"higuruma|saitama":[0.0,1],"saitama|despair":[1.0,1],"despair|saitama":[0.0,1],"saitama|shield_counter":[2.0,2],"shield_counter|saitama":[0.0,2],"coco|leesin":[1.0,1],"leesin|coco":[0.0,1],"coco|yokai":[0.0,1],"yokai|coco":[1.0,1],"coco|makima":[0.0,1],"makima|coco":[1.0,1],"coco|scout":[0.0,1],"scout|coco":[1.0,1],"coco|infinity_detector":[1.0,1],"infinity_detector|coco":[0.0,1],"coco|magma":[0.0,1],"magma|coco":[1.0,1],"coco|eclipse":[1.0,1],"eclipse|coco":[0.0,1],"coco|crashno":[1.0,1],"crashno|coco":[0.0,1],"inferno|mogger":[0.0,1],"mogger|inferno":[1.0,1],"inferno|ranger":[1.0,1],"ranger|inferno":[0.0,1],"inferno|full_rage":[0.0,1],"full_rage|inferno":[1.0,1],"inferno|chunram":[1.0,1],"chunram|inferno":[0.0,1],"inferno|makima":[0.0,1],"makima|inferno":[1.0,1],"inferno|trickster":[1.0,1],"trickster|inferno":[0.0,1],"inferno|storm":[0.0,1],"storm|inferno":[1.0,1],"charger|gojo_shibuya":[1.0,1],"gojo_shibuya|charger":[0.0,1],"charger|denji":[1.0,1],"denji|charger":[0.0,1],"charger|reze":[1.0,1],"reze|charger":[0.0,1],"charger|okinawa":[1.0,1],"okinawa|charger":[0.0,1],"charger|magma":[1.0,1],"magma|charger":[0.0,1],"charger|reinhard":[0.0,1],"reinhard|charger":[1.0,1],"charger|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|charger":[1.0,1],"charger|nebula":[1.0,1],"nebula|charger":[0.0,1],"yoin|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|yoin":[0.0,1],"yoin|yoru":[1.0,1],"yoru|yoin":[0.0,1],"yoin|despair":[1.0,1],"despair|yoin":[0.0,1],"yoin|eclipse":[1.0,1],"eclipse|yoin":[0.0,1],"yoin|avantgarde":[1.0,1],"avantgarde|yoin":[0.0,1],"yoin|tokyo_madness":[0.0,1],"tokyo_madness|yoin":[1.0,1],"yoin|toxic":[0.0,2],"toxic|yoin":[2.0,2],"yoin|chunram":[1.0,1],"chunram|yoin":[0.0,1],"sans|grabber":[1.0,1],"grabber|sans":[0.0,1],"sans|eclipse":[1.0,1],"eclipse|sans":[0.0,1],"sans|bruiser":[1.0,1],"bruiser|sans":[0.0,1],"sans|okinawa":[1.0,1],"okinawa|sans":[0.0,1],"sans|aizo":[1.0,1],"aizo|sans":[0.0,1],"sans|tank":[1.0,1],"tank|sans":[0.0,1],"full_rage|medic":[1.0,1],"medic|full_rage":[0.0,1],"full_rage|reze":[1.0,1],"reze|full_rage":[0.0,1],"full_rage|yokai":[2.0,2],"yokai|full_rage":[0.0,2],"full_rage|alphamale":[1.0,1],"alphamale|full_rage":[0.0,1],"full_rage|cheater":[1.0,1],"cheater|full_rage":[0.0,1],"full_rage|ranger":[1.0,1],"ranger|full_rage":[0.0,1],"full_rage|grabber":[1.0,1],"grabber|full_rage":[0.0,1],"full_rage|shadow":[1.0,1],"shadow|full_rage":[0.0,1],"tokyo_madness|infinity_detector":[1.0,1],"infinity_detector|tokyo_madness":[0.0,1],"tokyo_madness|warden":[0.0,1],"warden|tokyo_madness":[1.0,1],"tokyo_madness|psyker":[1.0,1],"psyker|tokyo_madness":[0.0,1],"tokyo_madness|shironi":[1.0,1],"shironi|tokyo_madness":[0.0,1],"tokyo_madness|baldwin_iv":[1.0,1],"baldwin_iv|tokyo_madness":[0.0,1],"tokyo_madness|vanguard":[0.0,1],"vanguard|tokyo_madness":[1.0,1],"tokyo_madness|reguard":[1.0,1],"reguard|tokyo_madness":[0.0,1],"tokyo_madness|makima":[1.0,1],"makima|tokyo_madness":[0.0,1],"yoru|charger":[0.0,1],"charger|yoru":[1.0,1],"yoru|artillery":[0.0,2],"artillery|yoru":[2.0,2],"yoru|medic":[1.0,1],"medic|yoru":[0.0,1],"yoru|coco":[1.0,1],"coco|yoru":[0.0,1],"yoru|scout":[1.0,1],"scout|yoru":[0.0,1],"yoru|nebulloid":[1.0,1],"nebulloid|yoru":[0.0,1],"yoru|aizen":[1.0,1],"aizen|yoru":[0.0,1],"yoon_suk_yeol|assassin":[1.0,1],"assassin|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|aizo":[1.0,1],"aizo|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|grenadier":[0.0,1],"grenadier|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|mahoraga":[0.0,1],"mahoraga|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|bunnyhop":[1.0,1],"bunnyhop|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|yuta":[1.0,1],"yuta|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|toji":[1.0,1],"toji|yoon_suk_yeol":[0.0,1],"villain|mogger":[0.0,1],"mogger|villain":[1.0,1],"villain|despair":[1.0,1],"despair|villain":[0.0,1],"villain|jogo":[0.0,1],"jogo|villain":[1.0,1],"villain|inferno":[0.0,1],"inferno|villain":[1.0,1],"villain|cheater":[1.0,1],"cheater|villain":[0.0,1],"villain|frost":[1.0,1],"frost|villain":[0.0,1],"villain|aoni":[0.0,2],"aoni|villain":[2.0,2],"villain|reguard":[1.0,1],"reguard|villain":[0.0,1],"alphamale|grabber":[0.0,1],"grabber|alphamale":[1.0,1],"alphamale|sans":[0.0,1],"sans|alphamale":[1.0,1],"alphamale|chunram":[1.0,1],"chunram|alphamale":[0.0,1],"alphamale|makima":[0.0,2],"makima|alphamale":[2.0,2],"alphamale|marionettist":[0.0,1],"marionettist|alphamale":[1.0,1],"alphamale|vanguard":[0.0,1],"vanguard|alphamale":[1.0,1],"alphamale|jogo":[0.0,1],"jogo|alphamale":[1.0,1],"alphamale|saber":[1.0,1],"saber|alphamale":[0.0,1],"shield_counter|trickster":[1.0,1],"trickster|shield_counter":[0.0,1],"shield_counter|charger":[0.0,2],"charger|shield_counter":[2.0,2],"shield_counter|shadow":[0.0,1],"shadow|shield_counter":[1.0,1],"shield_counter|ranger":[1.0,1],"ranger|shield_counter":[0.0,1],"shield_counter|sans":[1.0,1],"sans|shield_counter":[0.0,1],"shield_counter|reinhard":[0.0,2],"reinhard|shield_counter":[2.0,2],"shield_counter|claude":[0.0,1],"claude|shield_counter":[1.0,1],"shield_counter|voltrix":[0.0,1],"voltrix|shield_counter":[1.0,1],"death_creator|gojo":[0.0,1],"gojo|death_creator":[1.0,1],"death_creator|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|death_creator":[1.0,1],"death_creator|ranger":[0.0,1],"ranger|death_creator":[1.0,1],"death_creator|sukuna":[0.0,1],"sukuna|death_creator":[1.0,1],"death_creator|yokai":[0.0,1],"yokai|death_creator":[1.0,1],"death_creator|sacrifice":[0.0,1],"sacrifice|death_creator":[1.0,1],"death_creator|higuruma":[1.0,1],"higuruma|death_creator":[0.0,1],"hitman|voltrix":[0.0,1],"voltrix|hitman":[1.0,1],"hitman|aizen":[0.0,1],"aizen|hitman":[1.0,1],"hitman|gojo":[0.0,1],"gojo|hitman":[1.0,1],"hitman|erceus":[0.0,1],"erceus|hitman":[1.0,1],"hitman|makima":[1.0,1],"makima|hitman":[0.0,1],"hitman|baldwin_iv":[0.0,1],"baldwin_iv|hitman":[1.0,1],"hitman|villain":[0.0,1],"villain|hitman":[1.0,1],"avantgarde|storm":[0.0,1],"storm|avantgarde":[1.0,1],"avantgarde|vanguard":[0.0,1],"vanguard|avantgarde":[1.0,1],"avantgarde|saitama":[0.0,1],"saitama|avantgarde":[1.0,1],"avantgarde|yokai":[0.0,1],"yokai|avantgarde":[1.0,1],"avantgarde|coco":[1.0,2],"coco|avantgarde":[1.0,2],"avantgarde|full_rage":[0.0,1],"full_rage|avantgarde":[1.0,1],"avantgarde|mocobomb":[0.0,1],"mocobomb|avantgarde":[1.0,1],"avantgarde|ranger":[1.0,1],"ranger|avantgarde":[0.0,1],"indominus|leesin_corrupted":[0.0,1],"leesin_corrupted|indominus":[1.0,1],"indominus|yoru":[1.0,1],"yoru|indominus":[0.0,1],"indominus|soul_master":[1.0,1],"soul_master|indominus":[0.0,1],"indominus|villain":[1.0,1],"villain|indominus":[0.0,1],"indominus|claude":[2.0,2],"claude|indominus":[0.0,2],"indominus|red_dragon_apocalypse":[1.0,2],"red_dragon_apocalypse|indominus":[1.0,2],"indominus|yoin":[0.0,1],"yoin|indominus":[1.0,1],"indominus|medic":[1.0,1],"medic|indominus":[0.0,1],"saber|shield_counter":[1.0,1],"shield_counter|saber":[0.0,1],"saber|despair":[1.0,1],"despair|saber":[0.0,1],"saber|vanguard":[1.0,1],"vanguard|saber":[0.0,1],"saber|coco":[1.0,1],"coco|saber":[0.0,1],"saber|akani":[1.0,1],"akani|saber":[0.0,1],"saber|villain":[2.0,2],"villain|saber":[0.0,2],"saber|artillery":[1.0,1],"artillery|saber":[0.0,1],"claude|sacrifice":[1.0,1],"sacrifice|claude":[0.0,1],"claude|jogo":[1.0,1],"jogo|claude":[0.0,1],"claude|trapper":[1.0,1],"trapper|claude":[0.0,1],"claude|cheater":[1.0,1],"cheater|claude":[0.0,1],"claude|medic":[0.0,1],"medic|claude":[1.0,1],"claude|voltrix":[0.0,1],"voltrix|claude":[1.0,1],"eclipse|full_rage":[0.0,1],"full_rage|eclipse":[1.0,1],"eclipse|voltrix":[0.0,2],"voltrix|eclipse":[2.0,2],"eclipse|saitama":[0.0,1],"saitama|eclipse":[1.0,1],"eclipse|sukuna":[0.0,1],"sukuna|eclipse":[1.0,1],"eclipse|leesin":[0.0,1],"leesin|eclipse":[1.0,1],"eclipse|reaper":[0.0,1],"reaper|eclipse":[1.0,1],"eclipse|ember":[0.0,1],"ember|eclipse":[1.0,1],"eclipse|yoru":[0.0,1],"yoru|eclipse":[1.0,1],"ranger|grabber":[0.0,1],"grabber|ranger":[1.0,1],"ranger|shadow":[0.0,1],"shadow|ranger":[1.0,1],"ranger|reze":[0.0,1],"reze|ranger":[1.0,1],"ranger|midorini":[0.0,1],"midorini|ranger":[1.0,1],"ranger|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|ranger":[1.0,1],"ranger|marionettist":[0.0,1],"marionettist|ranger":[1.0,1],"ranger|saitama":[0.0,1],"saitama|ranger":[1.0,1],"ranger|ember":[0.0,1],"ember|ranger":[1.0,1],"tank|shield_counter":[0.0,1],"shield_counter|tank":[1.0,1],"tank|naoya":[0.0,1],"naoya|tank":[1.0,1],"tank|claude":[0.0,1],"claude|tank":[1.0,1],"tank|full_rage":[0.0,1],"full_rage|tank":[1.0,1],"tank|yuta":[0.0,1],"yuta|tank":[1.0,1],"tank|leesin_corrupted":[0.0,1],"leesin_corrupted|tank":[1.0,1],"tank|yoin":[0.0,1],"yoin|tank":[1.0,1],"tank|psyker":[0.0,1],"psyker|tank":[1.0,1],"assassin|warigari":[0.0,1],"warigari|assassin":[1.0,1],"assassin|perfect_face":[1.0,1],"perfect_face|assassin":[0.0,1],"assassin|grenadier":[0.5,1],"grenadier|assassin":[0.5,1],"assassin|inferno":[1.0,1],"inferno|assassin":[0.0,1],"assassin|corrupted_toxic":[0.0,1],"corrupted_toxic|assassin":[1.0,1],"assassin|storm":[0.0,1],"storm|assassin":[1.0,1],"assassin|yoru":[1.0,1],"yoru|assassin":[0.0,1],"assassin|shield_counter":[1.0,1],"shield_counter|assassin":[0.0,1],"toji|toxic":[0.0,1],"toxic|toji":[1.0,1],"toji|oblivion":[0.0,1],"oblivion|toji":[1.0,1],"toji|tank":[1.0,1],"tank|toji":[0.0,1],"toji|yoru":[1.0,1],"yoru|toji":[0.0,1],"toji|gundevil":[2.0,2],"gundevil|toji":[0.0,2],"toji|aizen":[1.0,1],"aizen|toji":[0.0,1],"toji|aizo":[1.0,1],"aizo|toji":[0.0,1],"medic|trapper":[0.0,1],"trapper|medic":[1.0,1],"medic|yokai":[0.0,1],"yokai|medic":[1.0,1],"medic|jogo":[0.0,1],"jogo|medic":[1.0,1],"medic|reaper":[0.0,1],"reaper|medic":[1.0,1],"medic|gojo":[0.0,1],"gojo|medic":[1.0,1],"medic|marionettist":[1.0,1],"marionettist|medic":[0.0,1],"medic|grenadier":[0.0,1],"grenadier|medic":[1.0,1],"medic|cheater":[1.0,1],"cheater|medic":[0.0,1],"grenadier|shockworld":[0.0,1],"shockworld|grenadier":[1.0,1],"grenadier|reze":[2.0,2],"reze|grenadier":[0.0,2],"grenadier|nebulloid":[0.0,1],"nebulloid|grenadier":[1.0,1],"grenadier|ember":[1.0,1],"ember|grenadier":[0.0,1],"grenadier|gundevil":[1.0,1],"gundevil|grenadier":[0.0,1],"grenadier|yoru":[1.0,1],"yoru|grenadier":[0.0,1],"grenadier|subaru":[1.0,1],"subaru|grenadier":[0.0,1],"grenadier|yuta":[1.0,1],"yuta|grenadier":[0.0,1],"guardian|villain":[0.0,1],"villain|guardian":[1.0,1],"guardian|yoin":[0.0,1],"yoin|guardian":[1.0,1],"guardian|denji":[0.0,1],"denji|guardian":[1.0,1],"guardian|coco":[0.0,2],"coco|guardian":[2.0,2],"guardian|artillery":[0.0,1],"artillery|guardian":[1.0,1],"guardian|shadow":[1.0,1],"shadow|guardian":[0.0,1],"guardian|leesin_corrupted":[0.0,1],"leesin_corrupted|guardian":[1.0,1],"guardian|death_creator":[0.0,1],"death_creator|guardian":[1.0,1],"artillery|mocobomb":[0.0,1],"mocobomb|artillery":[1.0,1],"artillery|magma":[1.0,1],"magma|artillery":[0.0,1],"artillery|alphamale":[1.0,1],"alphamale|artillery":[0.0,1],"artillery|tank":[1.0,1],"tank|artillery":[0.0,1],"artillery|denji":[1.0,1],"denji|artillery":[0.0,1],"artillery|sans":[1.0,1],"sans|artillery":[0.0,1],"artillery|crashno":[1.0,1],"crashno|artillery":[0.0,1],"vanguard|magma":[1.0,1],"magma|vanguard":[0.0,1],"vanguard|chunram":[1.0,1],"chunram|vanguard":[0.0,1],"vanguard|crashno":[1.0,1],"crashno|vanguard":[0.0,1],"vanguard|gojo_shibuya":[0.0,1],"gojo_shibuya|vanguard":[1.0,1],"vanguard|baldwin_iv":[1.0,1],"baldwin_iv|vanguard":[0.0,1],"vanguard|bruiser":[1.0,1],"bruiser|vanguard":[0.0,1],"vanguard|storm":[1.0,1],"storm|vanguard":[0.0,1],"trapper|toxic":[0.0,1],"toxic|trapper":[1.0,1],"trapper|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|trapper":[0.0,1],"trapper|eclipse":[1.0,1],"eclipse|trapper":[0.0,1],"trapper|inferno":[0.0,1],"inferno|trapper":[1.0,1],"trapper|full_rage":[0.0,1],"full_rage|trapper":[1.0,1],"trapper|despair":[1.0,1],"despair|trapper":[0.0,1],"trapper|yoru":[0.0,1],"yoru|trapper":[1.0,1],"trapper|infinity_detector":[0.0,1],"infinity_detector|trapper":[1.0,1],"storm|alphamale":[1.0,1],"alphamale|storm":[0.0,1],"storm|erceus":[1.0,1],"erceus|storm":[0.0,1],"storm|nebulloid":[1.0,1],"nebulloid|storm":[0.0,1],"storm|soul_master":[1.0,1],"soul_master|storm":[0.0,1],"storm|reinhard":[2.0,2],"reinhard|storm":[0.0,2],"storm|villain":[0.0,1],"villain|storm":[1.0,1],"scout|tokyo_madness":[0.0,1],"tokyo_madness|scout":[1.0,1],"scout|cheater":[2.0,2],"cheater|scout":[0.0,2],"scout|artillery":[0.0,1],"artillery|scout":[1.0,1],"scout|nytrom":[1.0,1],"nytrom|scout":[0.0,1],"scout|aoni":[0.0,1],"aoni|scout":[1.0,1],"scout|zeropang":[0.0,1],"zeropang|scout":[1.0,1],"scout|bruiser":[0.0,1],"bruiser|scout":[1.0,1],"bruiser|gojo":[0.0,1],"gojo|bruiser":[1.0,1],"bruiser|baldwin_iv":[1.0,1],"baldwin_iv|bruiser":[0.0,1],"bruiser|mahoraga":[1.0,1],"mahoraga|bruiser":[0.0,1],"bruiser|magma":[1.0,1],"magma|bruiser":[0.0,1],"bruiser|artillery":[0.0,1],"artillery|bruiser":[1.0,1],"bruiser|marionettist":[2.0,2],"marionettist|bruiser":[0.0,2],"bruiser|psyker":[0.0,1],"psyker|bruiser":[1.0,1],"bruiser|bunnyhop":[0.0,1],"bunnyhop|bruiser":[1.0,1],"toxic|gundevil":[1.0,1],"gundevil|toxic":[0.0,1],"toxic|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|toxic":[0.0,1],"toxic|reze":[1.0,1],"reze|toxic":[0.0,1],"toxic|cheater":[1.0,1],"cheater|toxic":[0.0,1],"toxic|subaru":[1.0,1],"subaru|toxic":[0.0,1],"toxic|assassin":[1.0,1],"assassin|toxic":[0.0,1],"frost|bunnyhop":[1.0,1],"bunnyhop|frost":[0.0,1],"frost|akani":[1.0,1],"akani|frost":[0.0,1],"frost|aizo":[1.0,1],"aizo|frost":[0.0,1],"frost|warigari":[1.0,1],"warigari|frost":[0.0,1],"frost|vanguard":[0.0,1],"vanguard|frost":[1.0,1],"frost|erceus":[1.0,1],"erceus|frost":[0.0,1],"frost|eclipse":[2.0,2],"eclipse|frost":[0.0,2],"frost|leesin":[1.0,1],"leesin|frost":[0.0,1],"warden|oblivion":[1.0,1],"oblivion|warden":[0.0,1],"warden|death_creator":[2.0,2],"death_creator|warden":[0.0,2],"warden|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|warden":[0.0,1],"warden|crashno":[1.0,1],"crashno|warden":[0.0,1],"warden|reze":[1.0,1],"reze|warden":[0.0,1],"warden|claude":[1.0,1],"claude|warden":[0.0,1],"ember|yokai":[0.0,1],"yokai|ember":[1.0,1],"ember|erceus":[0.0,1],"erceus|ember":[1.0,1],"ember|crashno":[0.0,1],"crashno|ember":[1.0,1],"ember|vanguard":[1.0,1],"vanguard|ember":[0.0,1],"ember|shadow":[2.0,2],"shadow|ember":[0.0,2],"ember|oblivion":[0.0,1],"oblivion|ember":[1.0,1],"ember|magma":[0.0,1],"magma|ember":[1.0,1],"zeropang|soul_master":[1.0,1],"soul_master|zeropang":[0.0,1],"zeropang|coco":[1.0,1],"coco|zeropang":[0.0,1],"zeropang|aizo":[1.0,1],"aizo|zeropang":[0.0,1],"zeropang|makima":[1.0,1],"makima|zeropang":[0.0,1],"zeropang|yoon_suk_yeol":[2.0,2],"yoon_suk_yeol|zeropang":[0.0,2],"zeropang|cheater":[1.0,1],"cheater|zeropang":[0.0,1],"zeropang|denji":[1.0,1],"denji|zeropang":[0.0,1],"zeropang|psyker":[0.0,1],"psyker|zeropang":[1.0,1],"voltrix|trickster":[1.0,1],"trickster|voltrix":[0.0,1],"voltrix|alphamale":[1.0,1],"alphamale|voltrix":[0.0,1],"voltrix|grabber":[1.0,1],"grabber|voltrix":[0.0,1],"voltrix|vanguard":[1.0,1],"vanguard|voltrix":[0.0,1],"voltrix|corrupted_toxic":[0.0,2],"corrupted_toxic|voltrix":[2.0,2],"voltrix|nebula":[1.0,1],"nebula|voltrix":[0.0,1],"voltrix|yoru":[1.0,1],"yoru|voltrix":[0.0,1],"spiderman|yoin":[1.0,1],"yoin|spiderman":[0.0,1],"spiderman|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|spiderman":[1.0,1],"spiderman|trapper":[1.0,1],"trapper|spiderman":[0.0,1],"spiderman|saber":[0.0,1],"saber|spiderman":[1.0,1],"spiderman|mahoraga":[0.0,1],"mahoraga|spiderman":[1.0,1],"spiderman|leesin":[1.0,1],"leesin|spiderman":[0.0,1],"spiderman|aizen":[2.0,2],"aizen|spiderman":[0.0,2],"mocobomb|baldwin_iv":[0.0,1],"baldwin_iv|mocobomb":[1.0,1],"mocobomb|assassin":[0.0,1],"assassin|mocobomb":[1.0,1],"mocobomb|oblivion":[1.0,1],"oblivion|mocobomb":[0.0,1],"mocobomb|yoin":[0.0,1],"yoin|mocobomb":[1.0,1],"mocobomb|medic":[0.0,1],"medic|mocobomb":[1.0,1],"mocobomb|frost":[0.0,1],"frost|mocobomb":[1.0,1],"mocobomb|sukuna":[1.0,1],"sukuna|mocobomb":[0.0,1],"crashno|nebula":[1.0,1],"nebula|crashno":[0.0,1],"crashno|gojo":[0.0,1],"gojo|crashno":[1.0,1],"crashno|villain":[0.0,1],"villain|crashno":[1.0,1],"crashno|reguard":[1.0,1],"reguard|crashno":[0.0,1],"crashno|yoru":[1.0,1],"yoru|crashno":[0.0,1],"crashno|voltrix":[1.0,1],"voltrix|crashno":[0.0,1],"crashno|inferno":[0.0,1],"inferno|crashno":[1.0,1],"crashno|spiderman":[0.0,1],"spiderman|crashno":[1.0,1],"nebulloid|baldwin_iv":[1.0,1],"baldwin_iv|nebulloid":[0.0,1],"nebulloid|subaru":[1.0,1],"subaru|nebulloid":[0.0,1],"nebulloid|midorini":[1.0,1],"midorini|nebulloid":[0.0,1],"nebulloid|scout":[1.0,1],"scout|nebulloid":[0.0,1],"nebulloid|sukuna":[1.0,1],"sukuna|nebulloid":[0.0,1],"nebulloid|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|nebulloid":[0.0,1],"nebulloid|bruiser":[1.0,1],"bruiser|nebulloid":[0.0,1],"gojo|alphamale":[0.0,1],"alphamale|gojo":[1.0,1],"gojo|sheep_eat_human":[1.0,1],"sheep_eat_human|gojo":[0.0,1],"gojo|shadow":[1.0,1],"shadow|gojo":[0.0,1],"gojo|shield_counter":[1.0,1],"shield_counter|gojo":[0.0,1],"gojo|full_rage":[1.0,1],"full_rage|gojo":[0.0,1],"gojo|midorini":[0.0,1],"midorini|gojo":[1.0,1],"gojo|naoya":[0.0,1],"naoya|gojo":[1.0,1],"gojo|subaru":[1.0,1],"subaru|gojo":[0.0,1],"sukuna|trapper":[1.0,1],"trapper|sukuna":[0.0,1],"sukuna|tokyo_madness":[1.0,1],"tokyo_madness|sukuna":[0.0,1],"sukuna|grabber":[0.0,2],"grabber|sukuna":[2.0,2],"sukuna|hitman":[1.0,1],"hitman|sukuna":[0.0,1],"sukuna|higuruma":[1.0,1],"higuruma|sukuna":[0.0,1],"sukuna|aoni":[2.0,2],"aoni|sukuna":[0.0,2],"sukuna|warden":[0.0,1],"warden|sukuna":[1.0,1],"sukuna|warigari":[0.0,1],"warigari|sukuna":[1.0,1],"reaper|perfect_face":[1.0,1],"perfect_face|reaper":[0.0,1],"reaper|gojo_shibuya":[1.0,1],"gojo_shibuya|reaper":[0.0,1],"reaper|reguard":[1.0,1],"reguard|reaper":[0.0,1],"reaper|zeropang":[0.0,1],"zeropang|reaper":[1.0,1],"reaper|death_creator":[1.0,1],"death_creator|reaper":[0.0,1],"reaper|saber":[1.0,1],"saber|reaper":[0.0,1],"reaper|reze":[1.0,1],"reze|reaper":[0.0,1],"reaper|aoni":[1.0,1],"aoni|reaper":[0.0,1],"leesin|yoru":[0.0,1],"yoru|leesin":[1.0,1],"leesin|shield_counter":[0.0,1],"shield_counter|leesin":[1.0,1],"leesin|bunnyhop":[0.0,1],"bunnyhop|leesin":[1.0,1],"leesin|villain":[1.0,2],"villain|leesin":[1.0,2],"leesin|denji":[1.0,1],"denji|leesin":[0.0,1],"leesin|grabber":[0.0,1],"grabber|leesin":[1.0,1],"leesin|mahoraga":[0.0,1],"mahoraga|leesin":[1.0,1],"leesin|sans":[0.0,1],"sans|leesin":[1.0,1],"psyker|saber":[1.0,1],"saber|psyker":[0.0,1],"psyker|voltrix":[1.0,1],"voltrix|psyker":[0.0,1],"psyker|oblivion":[1.0,1],"oblivion|psyker":[0.0,1],"psyker|nytrom":[1.0,1],"nytrom|psyker":[0.0,1],"psyker|hitman":[1.0,1],"hitman|psyker":[0.0,1],"psyker|death_creator":[1.0,1],"death_creator|psyker":[0.0,1],"psyker|red_dragon_apocalypse":[2.0,2],"red_dragon_apocalypse|psyker":[0.0,2],"higuruma|tokyo_madness":[0.0,1],"tokyo_madness|higuruma":[1.0,1],"higuruma|ranger":[1.0,1],"ranger|higuruma":[0.0,1],"higuruma|mocobomb":[0.0,1],"mocobomb|higuruma":[1.0,1],"higuruma|bunnyhop":[1.0,1],"bunnyhop|higuruma":[0.0,1],"higuruma|claude":[0.0,1],"claude|higuruma":[1.0,1],"higuruma|reinhard":[0.0,1],"reinhard|higuruma":[1.0,1],"higuruma|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|higuruma":[1.0,1],"higuruma|tank":[0.0,1],"tank|higuruma":[1.0,1],"hakari|death_creator":[0.0,1],"death_creator|hakari":[1.0,1],"hakari|tank":[1.0,1],"tank|hakari":[0.0,1],"hakari|reinhard":[1.0,1],"reinhard|hakari":[0.0,1],"hakari|jogo":[0.0,1],"jogo|hakari":[1.0,1],"hakari|zeropang":[0.0,1],"zeropang|hakari":[1.0,1],"hakari|shadow":[1.0,1],"shadow|hakari":[0.0,1],"hakari|toji":[1.0,1],"toji|hakari":[0.0,1],"grabber|inferno":[0.0,1],"inferno|grabber":[1.0,1],"grabber|yoru":[1.0,2],"yoru|grabber":[1.0,2],"grabber|death_creator":[1.0,1],"death_creator|grabber":[0.0,1],"grabber|trickster":[2.0,2],"trickster|grabber":[0.0,2],"grabber|higuruma":[1.0,1],"higuruma|grabber":[0.0,1],"grabber|naoya":[0.0,1],"naoya|grabber":[1.0,1],"grabber|eclipse":[2.0,2],"eclipse|grabber":[0.0,2],"rewinder|aizen":[0.0,2],"aizen|rewinder":[2.0,2],"rewinder|hitman":[2.0,2],"hitman|rewinder":[0.0,2],"rewinder|gojo":[0.0,1],"gojo|rewinder":[1.0,1],"rewinder|trapper":[0.0,1],"trapper|rewinder":[1.0,1],"rewinder|gojo_shibuya":[0.0,1],"gojo_shibuya|rewinder":[1.0,1],"rewinder|grabber":[0.0,1],"grabber|rewinder":[1.0,1],"rewinder|sukuna":[0.0,1],"sukuna|rewinder":[1.0,1],"bunnyhop|mahoraga":[1.0,1],"mahoraga|bunnyhop":[0.0,1],"bunnyhop|crashno":[1.0,1],"crashno|bunnyhop":[0.0,1],"bunnyhop|saitama":[0.0,1],"saitama|bunnyhop":[1.0,1],"bunnyhop|aizen":[1.0,1],"aizen|bunnyhop":[0.0,1],"bunnyhop|despair":[1.0,1],"despair|bunnyhop":[0.0,1],"bunnyhop|alphamale":[2.0,2],"alphamale|bunnyhop":[0.0,2],"bunnyhop|yoin":[0.0,1],"yoin|bunnyhop":[1.0,1],"sacrifice|medic":[1.0,1],"medic|sacrifice":[0.0,1],"sacrifice|full_rage":[0.0,1],"full_rage|sacrifice":[1.0,1],"sacrifice|nebulloid":[0.0,1],"nebulloid|sacrifice":[1.0,1],"sacrifice|gojo":[1.0,1],"gojo|sacrifice":[0.0,1],"sacrifice|soul_master":[1.0,1],"soul_master|sacrifice":[0.0,1],"sacrifice|gundevil":[1.0,1],"gundevil|sacrifice":[0.0,1],"sacrifice|corrupted_toxic":[0.0,1],"corrupted_toxic|sacrifice":[1.0,1],"sacrifice|okinawa":[0.0,1],"okinawa|sacrifice":[1.0,1],"shockworld|artillery":[0.0,1],"artillery|shockworld":[1.0,1],"shockworld|perfect_face":[1.0,1],"perfect_face|shockworld":[0.0,1],"shockworld|warden":[0.0,1],"warden|shockworld":[1.0,1],"shockworld|yokai":[0.0,1],"yokai|shockworld":[1.0,1],"shockworld|higuruma":[1.0,1],"higuruma|shockworld":[0.0,1],"shockworld|yoru":[1.0,1],"yoru|shockworld":[0.0,1],"shockworld|nebula":[1.0,1],"nebula|shockworld":[0.0,1],"shockworld|infinity_detector":[1.0,1],"infinity_detector|shockworld":[0.0,1],"reze|yokai":[0.0,1],"yokai|reze":[1.0,1],"reze|gojo_shibuya":[0.0,1],"gojo_shibuya|reze":[1.0,1],"reze|shield_counter":[0.0,1],"shield_counter|reze":[1.0,1],"reze|shockworld":[0.0,1],"shockworld|reze":[1.0,1],"reze|gundevil":[0.0,1],"gundevil|reze":[1.0,1],"reze|claude":[0.0,1],"claude|reze":[1.0,1],"reze|nebulloid":[0.0,1],"nebulloid|reze":[1.0,1],"nytrom|trapper":[0.0,1],"trapper|nytrom":[1.0,1],"nytrom|rewinder":[0.0,1],"rewinder|nytrom":[1.0,1],"nytrom|infinity_detector":[1.0,1],"infinity_detector|nytrom":[0.0,1],"nytrom|vanguard":[0.0,1],"vanguard|nytrom":[1.0,1],"nytrom|reaper":[0.0,1],"reaper|nytrom":[1.0,1],"nytrom|mogger":[0.0,1],"mogger|nytrom":[1.0,1],"nytrom|erceus":[1.0,1],"erceus|nytrom":[0.0,1],"nytrom|jogo":[0.0,1],"jogo|nytrom":[1.0,1],"magma|yoru":[0.0,1],"yoru|magma":[1.0,1],"magma|hakari":[0.0,1],"hakari|magma":[1.0,1],"magma|hitman":[1.0,1],"hitman|magma":[0.0,1],"magma|baldwin_iv":[0.0,1],"baldwin_iv|magma":[1.0,1],"magma|midorini":[0.0,1],"midorini|magma":[1.0,1],"magma|mogger":[1.0,1],"mogger|magma":[0.0,1],"despair|marionettist":[1.0,1],"marionettist|despair":[0.0,1],"despair|mahoraga":[0.0,1],"mahoraga|despair":[1.0,1],"despair|midorini":[0.0,1],"midorini|despair":[1.0,1],"despair|sans":[0.0,1],"sans|despair":[1.0,1],"despair|perfect_face":[0.0,2],"perfect_face|despair":[2.0,2],"despair|ember":[1.0,1],"ember|despair":[0.0,1],"despair|yokai":[0.0,1],"yokai|despair":[1.0,1],"chunram|shadow":[0.0,1],"shadow|chunram":[1.0,1],"chunram|yoru":[0.0,1],"yoru|chunram":[1.0,1],"chunram|gundevil":[1.0,2],"gundevil|chunram":[1.0,2],"chunram|perfect_face":[1.0,1],"perfect_face|chunram":[0.0,1],"chunram|toxic":[0.0,1],"toxic|chunram":[1.0,1],"chunram|coco":[0.0,1],"coco|chunram":[1.0,1],"chunram|sans":[0.0,1],"sans|chunram":[1.0,1],"mahoraga|warden":[0.0,1],"warden|mahoraga":[1.0,1],"mahoraga|frost":[1.0,1],"frost|mahoraga":[0.0,1],"mahoraga|erceus":[1.0,1],"erceus|mahoraga":[0.0,1],"mahoraga|sacrifice":[1.0,1],"sacrifice|mahoraga":[0.0,1],"mahoraga|hakari":[0.0,1],"hakari|mahoraga":[1.0,1],"mahoraga|eclipse":[1.0,1],"eclipse|mahoraga":[0.0,1],"jogo|bruiser":[1.0,1],"bruiser|jogo":[0.0,1],"jogo|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|jogo":[1.0,1],"jogo|yokai":[1.0,1],"yokai|jogo":[0.0,1],"jogo|nebulloid":[0.0,1],"nebulloid|jogo":[1.0,1],"jogo|leesin":[1.0,1],"leesin|jogo":[0.0,1],"jogo|makima":[0.0,2],"makima|jogo":[2.0,2],"jogo|psyker":[1.0,1],"psyker|jogo":[0.0,1],"makima|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|makima":[1.0,1],"makima|reinhard":[0.0,1],"reinhard|makima":[1.0,1],"makima|yuta":[0.0,1],"yuta|makima":[1.0,1],"makima|sheep_eat_human":[0.0,1],"sheep_eat_human|makima":[1.0,1],"makima|oblivion":[1.0,1],"oblivion|makima":[0.0,1],"makima|crashno":[0.0,1],"crashno|makima":[1.0,1],"naoya|mogger":[0.0,2],"mogger|naoya":[2.0,2],"naoya|alphamale":[0.0,1],"alphamale|naoya":[1.0,1],"naoya|warigari":[1.0,1],"warigari|naoya":[0.0,1],"naoya|baldwin_iv":[0.0,1],"baldwin_iv|naoya":[1.0,1],"naoya|aoni":[0.0,1],"aoni|naoya":[1.0,1],"naoya|charger":[0.0,1],"charger|naoya":[1.0,1],"naoya|frost":[0.0,1],"frost|naoya":[1.0,1],"yuta|inferno":[0.0,1],"inferno|yuta":[1.0,1],"yuta|scout":[1.0,1],"scout|yuta":[0.0,1],"yuta|hakari":[0.0,1],"hakari|yuta":[1.0,1],"yuta|reguard":[1.0,1],"reguard|yuta":[0.0,1],"yuta|crashno":[1.0,1],"crashno|yuta":[0.0,1],"yuta|coco":[1.0,1],"coco|yuta":[0.0,1],"yuta|higuruma":[1.0,1],"higuruma|yuta":[0.0,1],"yuta|midorini":[0.0,1],"midorini|yuta":[1.0,1],"erceus|claude":[0.0,1],"claude|erceus":[1.0,1],"erceus|sacrifice":[0.0,1],"sacrifice|erceus":[1.0,1],"erceus|death_creator":[1.0,1],"death_creator|erceus":[0.0,1],"erceus|charger":[0.0,1],"charger|erceus":[1.0,1],"erceus|okinawa":[0.0,1],"okinawa|erceus":[1.0,1],"erceus|sukuna":[0.0,1],"sukuna|erceus":[1.0,1],"erceus|trapper":[0.0,1],"trapper|erceus":[1.0,1],"erceus|villain":[0.0,2],"villain|erceus":[2.0,2],"denji|saitama":[0.0,1],"saitama|denji":[1.0,1],"denji|aoni":[0.0,1],"aoni|denji":[1.0,1],"denji|akani":[2.0,2],"akani|denji":[0.0,2],"denji|shadow":[1.0,1],"shadow|denji":[0.0,1],"denji|storm":[0.0,1],"storm|denji":[1.0,1],"denji|subaru":[1.0,1],"subaru|denji":[0.0,1],"denji|full_rage":[0.0,1],"full_rage|denji":[1.0,1],"reinhard|zeropang":[0.0,1],"zeropang|reinhard":[1.0,1],"reinhard|leesin":[1.0,1],"leesin|reinhard":[0.0,1],"reinhard|reguard":[1.0,1],"reguard|reinhard":[0.0,1],"reinhard|yokai":[1.0,1],"yokai|reinhard":[0.0,1],"reinhard|avantgarde":[1.0,1],"avantgarde|reinhard":[0.0,1],"reinhard|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|reinhard":[1.0,1],"shadow|corrupted_toxic":[1.0,1],"corrupted_toxic|shadow":[0.0,1],"shadow|nytrom":[1.0,1],"nytrom|shadow":[0.0,1],"shadow|frost":[0.0,1],"frost|shadow":[1.0,1],"shadow|aizen":[0.0,1],"aizen|shadow":[1.0,1],"shadow|villain":[0.0,1],"villain|shadow":[1.0,1],"shadow|sans":[0.0,1],"sans|shadow":[1.0,1],"shadow|infinity_detector":[1.0,1],"infinity_detector|shadow":[0.0,1],"aizen|grabber":[0.0,1],"grabber|aizen":[1.0,1],"aizen|claude":[0.0,1],"claude|aizen":[1.0,1],"aizen|coco":[0.0,1],"coco|aizen":[1.0,1],"aizen|sacrifice":[0.0,1],"sacrifice|aizen":[1.0,1],"aizen|reze":[1.0,1],"reze|aizen":[0.0,1],"aizen|naoya":[0.0,1],"naoya|aizen":[1.0,1],"gundevil|infinity_detector":[0.0,1],"infinity_detector|gundevil":[1.0,1],"gundevil|yoin":[0.0,1],"yoin|gundevil":[1.0,1],"gundevil|scout":[0.0,1],"scout|gundevil":[1.0,1],"gundevil|zeropang":[0.0,1],"zeropang|gundevil":[1.0,1],"gundevil|naoya":[0.0,1],"naoya|gundevil":[1.0,1],"gundevil|akani":[0.0,1],"akani|gundevil":[1.0,1],"yokai|assassin":[0.0,1],"assassin|yokai":[1.0,1],"yokai|shadow":[1.0,1],"shadow|yokai":[0.0,1],"yokai|infinity_detector":[1.0,1],"infinity_detector|yokai":[0.0,1],"yokai|erceus":[1.0,1],"erceus|yokai":[0.0,1],"yokai|sukuna":[0.0,1],"sukuna|yokai":[1.0,1],"yokai|tank":[1.0,1],"tank|yokai":[0.0,1],"yokai|grabber":[1.0,1],"grabber|yokai":[0.0,1],"reguard|full_rage":[0.0,1],"full_rage|reguard":[1.0,1],"reguard|sukuna":[0.0,1],"sukuna|reguard":[1.0,1],"reguard|inferno":[0.0,2],"inferno|reguard":[2.0,2],"reguard|soul_master":[1.0,1],"soul_master|reguard":[0.0,1],"reguard|midorini":[0.0,1],"midorini|reguard":[1.0,1],"reguard|okinawa":[0.0,1],"okinawa|reguard":[1.0,1],"reguard|infinity_detector":[1.0,1],"infinity_detector|reguard":[0.0,1],"okinawa|guardian":[0.0,1],"guardian|okinawa":[1.0,1],"okinawa|grenadier":[0.0,1],"grenadier|okinawa":[1.0,1],"okinawa|zeropang":[0.0,1],"zeropang|okinawa":[1.0,1],"okinawa|leesin":[0.0,1],"leesin|okinawa":[1.0,1],"okinawa|shield_counter":[1.0,1],"shield_counter|okinawa":[0.0,1],"okinawa|inferno":[0.0,2],"inferno|okinawa":[2.0,2],"okinawa|chunram":[1.0,1],"chunram|okinawa":[0.0,1],"okinawa|soul_master":[0.0,1],"soul_master|okinawa":[1.0,1],"perfect_face|trapper":[0.0,1],"trapper|perfect_face":[1.0,1],"perfect_face|jogo":[0.0,1],"jogo|perfect_face":[1.0,1],"perfect_face|okinawa":[1.0,1],"okinawa|perfect_face":[0.0,1],"perfect_face|spiderman":[0.0,1],"spiderman|perfect_face":[1.0,1],"perfect_face|storm":[0.0,1],"storm|perfect_face":[1.0,1],"perfect_face|saber":[0.0,2],"saber|perfect_face":[2.0,2],"subaru|claude":[0.0,1],"claude|subaru":[1.0,1],"subaru|alea":[1.0,1],"alea|subaru":[0.0,1],"subaru|yokai":[0.0,1],"yokai|subaru":[1.0,1],"subaru|aoni":[0.0,1],"aoni|subaru":[1.0,1],"subaru|aizo":[1.0,1],"aizo|subaru":[0.0,1],"subaru|reaper":[0.0,1],"reaper|subaru":[1.0,1],"subaru|trapper":[0.0,1],"trapper|subaru":[1.0,1],"subaru|reguard":[0.0,1],"reguard|subaru":[1.0,1],"infinity_detector|voltrix":[0.0,1],"voltrix|infinity_detector":[1.0,1],"infinity_detector|erceus":[1.0,1],"erceus|infinity_detector":[0.0,1],"infinity_detector|leesin_corrupted":[0.0,1],"leesin_corrupted|infinity_detector":[1.0,1],"infinity_detector|saitama":[0.0,2],"saitama|infinity_detector":[2.0,2],"infinity_detector|inferno":[0.0,1],"inferno|infinity_detector":[1.0,1],"infinity_detector|yoin":[0.0,1],"yoin|infinity_detector":[1.0,1],"infinity_detector|gojo":[0.0,1],"gojo|infinity_detector":[1.0,1],"mogger|scout":[1.0,1],"scout|mogger":[0.0,1],"mogger|zeropang":[1.0,1],"zeropang|mogger":[0.0,1],"mogger|reinhard":[0.0,1],"reinhard|mogger":[1.0,1],"mogger|okinawa":[1.0,1],"okinawa|mogger":[0.0,1],"mogger|coco":[1.0,1],"coco|mogger":[0.0,1],"mogger|hitman":[1.0,1],"hitman|mogger":[0.0,1],"mogger|leesin":[0.0,1],"leesin|mogger":[1.0,1],"oblivion|tokyo_madness":[0.0,1],"tokyo_madness|oblivion":[1.0,1],"oblivion|corrupted_toxic":[1.0,1],"corrupted_toxic|oblivion":[0.0,1],"oblivion|reaper":[0.0,1],"reaper|oblivion":[1.0,1],"oblivion|warigari":[0.0,1],"warigari|oblivion":[1.0,1],"oblivion|sheep_eat_human":[1.0,1],"sheep_eat_human|oblivion":[0.0,1],"oblivion|perfect_face":[1.0,1],"perfect_face|oblivion":[0.0,1],"red_dragon_apocalypse|claude":[1.0,1],"claude|red_dragon_apocalypse":[0.0,1],"red_dragon_apocalypse|voltrix":[0.0,1],"voltrix|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|shockworld":[0.0,1],"shockworld|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|bunnyhop":[0.0,1],"bunnyhop|red_dragon_apocalypse":[1.0,1],"red_dragon_apocalypse|medic":[1.0,1],"medic|red_dragon_apocalypse":[0.0,1],"trickster|villain":[0.0,1],"villain|trickster":[1.0,1],"trickster|subaru":[0.0,1],"subaru|trickster":[1.0,1],"trickster|claude":[0.0,1],"claude|trickster":[1.0,1],"trickster|charger":[0.0,1],"charger|trickster":[1.0,1],"trickster|marionettist":[0.0,1],"marionettist|trickster":[1.0,1],"cheater|death_creator":[0.0,2],"death_creator|cheater":[2.0,2],"cheater|akani":[1.0,1],"akani|cheater":[0.0,1],"cheater|gojo_shibuya":[0.0,2],"gojo_shibuya|cheater":[2.0,2],"cheater|ember":[0.0,1],"ember|cheater":[1.0,1],"cheater|aizo":[0.0,1],"aizo|cheater":[1.0,1],"cheater|bruiser":[0.0,1],"bruiser|cheater":[1.0,1],"cheater|assassin":[0.0,1],"assassin|cheater":[1.0,1],"aizo|warden":[0.0,1],"warden|aizo":[1.0,1],"aizo|hitman":[1.0,1],"hitman|aizo":[0.0,1],"aizo|midorini":[0.0,1],"midorini|aizo":[1.0,1],"aizo|guardian":[1.0,1],"guardian|aizo":[0.0,1],"aizo|sacrifice":[1.0,1],"sacrifice|aizo":[0.0,1],"aizo|spiderman":[0.0,1],"spiderman|aizo":[1.0,1],"aizo|ember":[0.0,1],"ember|aizo":[1.0,1],"aizo|avantgarde":[0.0,1],"avantgarde|aizo":[1.0,1],"nebula|denji":[0.0,1],"denji|nebula":[1.0,1],"nebula|yuta":[1.0,1],"yuta|nebula":[0.0,1],"nebula|coco":[1.0,1],"coco|nebula":[0.0,1],"nebula|hitman":[1.0,1],"hitman|nebula":[0.0,1],"nebula|aizo":[1.0,1],"aizo|nebula":[0.0,1],"nebula|reaper":[0.0,1],"reaper|nebula":[1.0,1],"nebula|reguard":[1.0,1],"reguard|nebula":[0.0,1],"soul_master|midorini":[0.0,1],"midorini|soul_master":[1.0,1],"soul_master|perfect_face":[1.0,1],"perfect_face|soul_master":[0.0,1],"soul_master|tokyo_madness":[0.0,1],"tokyo_madness|soul_master":[1.0,1],"soul_master|coco":[1.0,1],"coco|soul_master":[0.0,1],"soul_master|gojo_shibuya":[0.0,1],"gojo_shibuya|soul_master":[1.0,1],"soul_master|hitman":[1.0,1],"hitman|soul_master":[0.0,1],"soul_master|nebula":[0.0,1],"nebula|soul_master":[1.0,1],"warigari|grabber":[1.0,1],"grabber|warigari":[0.0,1],"warigari|soul_master":[1.0,1],"soul_master|warigari":[0.0,1],"warigari|shironi":[0.0,1],"shironi|warigari":[1.0,1],"warigari|yuta":[1.0,1],"yuta|warigari":[0.0,1],"warigari|yoin":[0.0,1],"yoin|warigari":[1.0,1],"warigari|nebula":[1.0,1],"nebula|warigari":[0.0,1],"alea|naoya":[1.0,1],"naoya|alea":[0.0,1],"alea|yuta":[0.0,1],"yuta|alea":[1.0,1],"alea|vanguard":[0.0,1],"vanguard|alea":[1.0,1],"alea|magma":[0.0,1],"magma|alea":[1.0,1],"alea|inferno":[0.0,1],"inferno|alea":[1.0,1],"alea|yoin":[0.0,1],"yoin|alea":[1.0,1],"alea|grenadier":[0.0,1],"grenadier|alea":[1.0,1],"aoni|eclipse":[1.0,1],"eclipse|aoni":[0.0,1],"aoni|makima":[1.0,1],"makima|aoni":[0.0,1],"aoni|aizo":[1.0,1],"aizo|aoni":[0.0,1],"aoni|nytrom":[1.0,1],"nytrom|aoni":[0.0,1],"aoni|sacrifice":[1.0,1],"sacrifice|aoni":[0.0,1],"akani|trapper":[0.0,1],"trapper|akani":[1.0,1],"akani|grabber":[0.0,1],"grabber|akani":[1.0,1],"akani|erceus":[0.0,1],"erceus|akani":[1.0,1],"akani|charger":[0.0,1],"charger|akani":[1.0,1],"akani|alphamale":[0.0,1],"alphamale|akani":[1.0,1],"akani|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|akani":[1.0,1],"akani|saitama":[0.0,1],"saitama|akani":[1.0,1],"midorini|guardian":[1.0,1],"guardian|midorini":[0.0,1],"midorini|saber":[0.0,1],"saber|midorini":[1.0,1],"midorini|perfect_face":[1.0,1],"perfect_face|midorini":[0.0,1],"midorini|mahoraga":[1.0,1],"mahoraga|midorini":[0.0,1],"midorini|mocobomb":[0.0,1],"mocobomb|midorini":[1.0,1],"midorini|assassin":[1.0,1],"assassin|midorini":[0.0,1],"midorini|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|midorini":[0.0,1],"shironi|spiderman":[0.0,1],"spiderman|shironi":[1.0,1],"shironi|ember":[1.0,1],"ember|shironi":[0.0,1],"shironi|rewinder":[0.0,1],"rewinder|shironi":[1.0,1],"shironi|scout":[1.0,1],"scout|shironi":[0.0,1],"shironi|hakari":[0.0,1],"hakari|shironi":[1.0,1],"shironi|villain":[1.0,1],"villain|shironi":[0.0,1],"shironi|shield_counter":[1.0,1],"shield_counter|shironi":[0.0,1],"shironi|yoin":[0.0,1],"yoin|shironi":[1.0,1],"marionettist|zeropang":[0.0,1],"zeropang|marionettist":[1.0,1],"marionettist|sukuna":[0.0,1],"sukuna|marionettist":[1.0,1],"marionettist|full_rage":[0.0,1],"full_rage|marionettist":[1.0,1],"marionettist|reguard":[1.0,1],"reguard|marionettist":[0.0,1],"marionettist|shockworld":[0.0,1],"shockworld|marionettist":[1.0,1],"marionettist|oblivion":[0.0,1],"oblivion|marionettist":[1.0,1],"marionettist|cheater":[1.0,1],"cheater|marionettist":[0.0,1],"sheep_eat_human|akani":[0.0,1],"akani|sheep_eat_human":[1.0,1],"sheep_eat_human|trickster":[0.0,1],"trickster|sheep_eat_human":[1.0,1],"sheep_eat_human|tokyo_madness":[0.0,1],"tokyo_madness|sheep_eat_human":[1.0,1],"sheep_eat_human|avantgarde":[1.0,1],"avantgarde|sheep_eat_human":[0.0,1],"sheep_eat_human|claude":[0.0,1],"claude|sheep_eat_human":[1.0,1],"sheep_eat_human|nebulloid":[0.0,1],"nebulloid|sheep_eat_human":[1.0,1],"sheep_eat_human|bruiser":[0.0,1],"bruiser|sheep_eat_human":[1.0,1],"sheep_eat_human|toxic":[0.0,1],"toxic|sheep_eat_human":[1.0,1],"baldwin_iv|death_creator":[0.0,1],"death_creator|baldwin_iv":[1.0,1],"baldwin_iv|eclipse":[1.0,1],"eclipse|baldwin_iv":[0.0,1],"baldwin_iv|infinity_detector":[1.0,1],"infinity_detector|baldwin_iv":[0.0,1],"baldwin_iv|villain":[1.0,1],"villain|baldwin_iv":[0.0,1],"baldwin_iv|reaper":[0.0,1],"reaper|baldwin_iv":[1.0,1],"baldwin_iv|saitama":[0.0,1],"saitama|baldwin_iv":[1.0,1],"corrupted_toxic|storm":[0.0,1],"storm|corrupted_toxic":[1.0,1],"corrupted_toxic|perfect_face":[1.0,1],"perfect_face|corrupted_toxic":[0.0,1],"corrupted_toxic|grenadier":[0.0,1],"grenadier|corrupted_toxic":[1.0,1],"corrupted_toxic|sukuna":[0.0,1],"sukuna|corrupted_toxic":[1.0,1],"corrupted_toxic|shironi":[0.0,1],"shironi|corrupted_toxic":[1.0,1],"corrupted_toxic|reinhard":[0.0,1],"reinhard|corrupted_toxic":[1.0,1],"leesin_corrupted|villain":[1.0,1],"villain|leesin_corrupted":[0.0,1],"leesin_corrupted|denji":[0.0,1],"denji|leesin_corrupted":[1.0,1],"leesin_corrupted|shockworld":[0.0,1],"shockworld|leesin_corrupted":[1.0,1],"leesin_corrupted|mocobomb":[0.0,1],"mocobomb|leesin_corrupted":[1.0,1],"leesin_corrupted|nebula":[1.0,1],"nebula|leesin_corrupted":[0.0,1],"leesin_corrupted|mahoraga":[1.0,1],"mahoraga|leesin_corrupted":[0.0,1],"gojo_shibuya|storm":[1.0,1],"storm|gojo_shibuya":[0.0,1],"gojo_shibuya|death_creator":[1.0,1],"death_creator|gojo_shibuya":[0.0,1],"gojo_shibuya|makima":[1.0,1],"makima|gojo_shibuya":[0.0,1],"gojo_shibuya|gojo":[0.0,1],"gojo|gojo_shibuya":[1.0,1],"gojo_shibuya|yoin":[1.0,1],"yoin|gojo_shibuya":[0.0,1],"gojo_shibuya|naoya":[1.0,1],"naoya|gojo_shibuya":[0.0,1],"gojo_shibuya|mahoraga":[0.0,1],"mahoraga|gojo_shibuya":[1.0,1],"saitama|medic":[1.0,1],"medic|saitama":[0.0,1],"saitama|mahoraga":[1.0,1],"mahoraga|saitama":[0.0,1],"saitama|nebulloid":[0.0,1],"nebulloid|saitama":[1.0,1],"saitama|mocobomb":[1.0,1],"mocobomb|saitama":[0.0,1],"saitama|saber":[1.0,1],"saber|saitama":[0.0,1],"saitama|artillery":[0.0,1],"artillery|saitama":[1.0,1],"saitama|naoya":[1.0,1],"naoya|saitama":[0.0,1],"coco|assassin":[0.0,1],"assassin|coco":[1.0,1],"coco|medic":[1.0,1],"medic|coco":[0.0,1],"coco|mocobomb":[0.0,1],"mocobomb|coco":[1.0,1],"coco|subaru":[1.0,1],"subaru|coco":[0.0,1],"coco|warden":[0.0,1],"warden|coco":[1.0,1],"coco|sans":[0.0,1],"sans|coco":[1.0,1],"inferno|mocobomb":[0.0,1],"mocobomb|inferno":[1.0,1],"inferno|zeropang":[0.0,1],"zeropang|inferno":[1.0,1],"inferno|perfect_face":[1.0,1],"perfect_face|inferno":[0.0,1],"inferno|indominus":[0.0,1],"indominus|inferno":[1.0,1],"inferno|yoru":[1.0,1],"yoru|inferno":[0.0,1],"charger|indominus":[1.0,1],"indominus|charger":[0.0,1],"charger|leesin":[1.0,1],"leesin|charger":[0.0,1],"charger|scout":[1.0,1],"scout|charger":[0.0,1],"charger|mogger":[1.0,1],"mogger|charger":[0.0,1],"charger|midorini":[1.0,1],"midorini|charger":[0.0,1],"charger|yuta":[1.0,1],"yuta|charger":[0.0,1],"yoin|aizen":[1.0,1],"aizen|yoin":[0.0,1],"yoin|mahoraga":[0.0,1],"mahoraga|yoin":[1.0,1],"yoin|scout":[1.0,1],"scout|yoin":[0.0,1],"yoin|soul_master":[1.0,1],"soul_master|yoin":[0.0,1],"yoin|higuruma":[1.0,1],"higuruma|yoin":[0.0,1],"yoin|sans":[0.0,1],"sans|yoin":[1.0,1],"yoin|sukuna":[0.0,1],"sukuna|yoin":[1.0,1],"yoin|assassin":[1.0,1],"assassin|yoin":[0.0,1],"sans|reinhard":[1.0,1],"reinhard|sans":[0.0,1],"sans|shironi":[1.0,1],"shironi|sans":[0.0,1],"sans|cheater":[1.0,1],"cheater|sans":[0.0,1],"sans|death_creator":[1.0,1],"death_creator|sans":[0.0,1],"sans|avantgarde":[1.0,1],"avantgarde|sans":[0.0,1],"sans|tokyo_madness":[2.0,2],"tokyo_madness|sans":[0.0,2],"sans|gojo":[1.0,1],"gojo|sans":[0.0,1],"full_rage|nebulloid":[0.0,1],"nebulloid|full_rage":[1.0,1],"full_rage|shield_counter":[1.0,1],"shield_counter|full_rage":[0.0,1],"full_rage|chunram":[1.0,1],"chunram|full_rage":[0.0,1],"full_rage|aoni":[0.0,1],"aoni|full_rage":[1.0,1],"full_rage|corrupted_toxic":[1.0,1],"corrupted_toxic|full_rage":[0.0,1],"full_rage|psyker":[0.0,1],"psyker|full_rage":[1.0,1],"full_rage|rewinder":[1.0,1],"rewinder|full_rage":[0.0,1],"full_rage|coco":[1.0,1],"coco|full_rage":[0.0,1],"tokyo_madness|chunram":[1.0,1],"chunram|tokyo_madness":[0.0,1],"tokyo_madness|spiderman":[1.0,1],"spiderman|tokyo_madness":[0.0,1],"tokyo_madness|tank":[1.0,1],"tank|tokyo_madness":[0.0,1],"tokyo_madness|hakari":[0.0,1],"hakari|tokyo_madness":[1.0,1],"tokyo_madness|yuta":[1.0,1],"yuta|tokyo_madness":[0.0,1],"tokyo_madness|jogo":[0.0,1],"jogo|tokyo_madness":[1.0,1],"tokyo_madness|avantgarde":[1.0,1],"avantgarde|tokyo_madness":[0.0,1],"yoru|rewinder":[1.0,1],"rewinder|yoru":[0.0,1],"yoru|avantgarde":[1.0,1],"avantgarde|yoru":[0.0,1],"yoru|jogo":[0.0,1],"jogo|yoru":[1.0,1],"yoru|alea":[1.0,1],"alea|yoru":[0.0,1],"yoru|yokai":[0.0,1],"yokai|yoru":[1.0,1],"yoru|bunnyhop":[0.0,1],"bunnyhop|yoru":[1.0,1],"yoru|death_creator":[2.0,2],"death_creator|yoru":[0.0,2],"yoon_suk_yeol|tokyo_madness":[0.0,1],"tokyo_madness|yoon_suk_yeol":[1.0,1],"yoon_suk_yeol|gundevil":[1.0,1],"gundevil|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|guardian":[1.0,1],"guardian|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|vanguard":[1.0,1],"vanguard|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|alea":[1.0,1],"alea|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|baldwin_iv":[1.0,1],"baldwin_iv|yoon_suk_yeol":[0.0,1],"yoon_suk_yeol|soul_master":[1.0,1],"soul_master|yoon_suk_yeol":[0.0,1],"villain|alea":[1.0,1],"alea|villain":[0.0,1],"villain|gojo":[0.0,1],"gojo|villain":[1.0,1],"villain|chunram":[1.0,1],"chunram|villain":[0.0,1],"villain|hakari":[1.0,1],"hakari|villain":[0.0,1],"villain|bruiser":[1.0,1],"bruiser|villain":[0.0,1],"alphamale|erceus":[0.0,1],"erceus|alphamale":[1.0,1],"alphamale|ranger":[1.0,1],"ranger|alphamale":[0.0,1],"alphamale|toxic":[0.0,1],"toxic|alphamale":[1.0,1],"alphamale|spiderman":[0.0,1],"spiderman|alphamale":[1.0,1],"alphamale|zeropang":[0.0,1],"zeropang|alphamale":[1.0,1],"alphamale|hitman":[1.0,1],"hitman|alphamale":[0.0,1],"alphamale|ember":[1.0,1],"ember|alphamale":[0.0,1],"shield_counter|tokyo_madness":[0.0,1],"tokyo_madness|shield_counter":[1.0,1],"shield_counter|avantgarde":[0.0,1],"avantgarde|shield_counter":[1.0,1],"shield_counter|coco":[0.0,1],"coco|shield_counter":[1.0,1],"shield_counter|bunnyhop":[0.0,1],"bunnyhop|shield_counter":[1.0,1],"shield_counter|higuruma":[0.0,1],"higuruma|shield_counter":[1.0,1],"shield_counter|villain":[0.0,1],"villain|shield_counter":[1.0,1],"death_creator|frost":[1.0,1],"frost|death_creator":[0.0,1],"death_creator|artillery":[1.0,1],"artillery|death_creator":[0.0,1],"death_creator|claude":[0.0,1],"claude|death_creator":[1.0,1],"death_creator|full_rage":[0.0,1],"full_rage|death_creator":[1.0,1],"death_creator|assassin":[0.0,1],"assassin|death_creator":[1.0,1],"hitman|alea":[0.0,1],"alea|hitman":[1.0,1],"hitman|aoni":[0.0,1],"aoni|hitman":[1.0,1],"hitman|bruiser":[0.0,1],"bruiser|hitman":[1.0,1],"hitman|marionettist":[0.0,1],"marionettist|hitman":[1.0,1],"hitman|reaper":[0.0,1],"reaper|hitman":[1.0,1],"avantgarde|akani":[1.0,1],"akani|avantgarde":[0.0,1],"avantgarde|gojo_shibuya":[0.0,1],"gojo_shibuya|avantgarde":[1.0,1],"avantgarde|aoni":[0.0,1],"aoni|avantgarde":[1.0,1],"avantgarde|cheater":[1.0,1],"cheater|avantgarde":[0.0,1],"avantgarde|toxic":[0.0,1],"toxic|avantgarde":[1.0,1],"avantgarde|ember":[1.0,1],"ember|avantgarde":[0.0,1],"avantgarde|zeropang":[0.0,1],"zeropang|avantgarde":[1.0,1],"avantgarde|eclipse":[1.0,1],"eclipse|avantgarde":[0.0,1],"indominus|cheater":[1.0,1],"cheater|indominus":[0.0,1],"indominus|full_rage":[0.0,1],"full_rage|indominus":[1.0,1],"indominus|nebula":[1.0,1],"nebula|indominus":[0.0,1],"indominus|ember":[1.0,1],"ember|indominus":[0.0,1],"indominus|toji":[1.0,1],"toji|indominus":[0.0,1],"indominus|bunnyhop":[0.0,1],"bunnyhop|indominus":[1.0,1],"indominus|eclipse":[1.0,1],"eclipse|indominus":[0.0,1],"indominus|mocobomb":[1.0,1],"mocobomb|indominus":[0.0,1],"saber|scout":[1.0,1],"scout|saber":[0.0,1],"saber|subaru":[1.0,1],"subaru|saber":[0.0,1],"saber|aizen":[1.0,1],"aizen|saber":[0.0,1],"saber|sheep_eat_human":[1.0,1],"sheep_eat_human|saber":[0.0,1],"saber|tokyo_madness":[0.0,1],"tokyo_madness|saber":[1.0,1],"saber|tank":[1.0,1],"tank|saber":[0.0,1],"claude|akani":[1.0,1],"akani|claude":[0.0,1],"claude|scout":[1.0,1],"scout|claude":[0.0,1],"claude|guardian":[1.0,1],"guardian|claude":[0.0,1],"claude|mogger":[0.0,1],"mogger|claude":[1.0,1],"claude|frost":[0.0,1],"frost|claude":[1.0,1],"claude|charger":[0.0,1],"charger|claude":[1.0,1],"claude|toxic":[0.0,1],"toxic|claude":[1.0,1],"claude|ember":[1.0,1],"ember|claude":[0.0,1],"eclipse|denji":[0.0,1],"denji|eclipse":[1.0,1],"eclipse|tank":[1.0,1],"tank|eclipse":[0.0,1],"eclipse|assassin":[1.0,1],"assassin|eclipse":[0.0,1],"eclipse|reinhard":[0.0,1],"reinhard|eclipse":[1.0,1],"eclipse|grenadier":[0.0,1],"grenadier|eclipse":[1.0,1]},"mode":{"knockout":{"sacrifice":[30.0,59],"magma":[23.0,54],"villain":[25.0,48],"gojo":[28.0,52],"full_rage":[28.0,49],"hakari":[34.0,58],"warigari":[34.0,53],"yoin":[28.0,50],"alphamale":[16.0,51],"trickster":[20.0,55],"shockworld":[37.0,56],"reguard":[25.5,58],"death_creator":[31.0,56],"storm":[38.0,60],"nytrom":[24.0,55],"eclipse":[25.0,62],"subaru":[25.0,50],"rainbowking":[35.0,57],"saber":[34.0,54],"okinawa":[20.0,56],"sukuna":[28.0,58],"bunnyhop":[33.0,53],"cheater":[20.0,60],"aoni":[17.0,42],"aizen":[29.5,53],"reze":[19.0,48],"denji":[25.5,52],"coco":[26.0,58],"spiderman":[28.0,47],"higuruma":[21.0,53],"yuta":[24.5,57],"shadow":[27.0,63],"ranger":[21.0,48],"alea":[23.0,51],"nonbreath":[28.0,52],"claude":[26.0,59],"jogo":[37.0,50],"yokai":[28.0,56],"sans":[30.0,54],"trapper":[30.5,54],"crashno":[22.0,59],"leesin_corrupted":[23.0,50],"frost":[23.0,40],"soul_master":[28.0,51],"akani":[16.0,44],"medic":[27.0,52],"zeropang":[43.0,67],"baldwin_iv":[30.5,48],"marionettist":[21.0,50],"ragdoller":[27.0,51],"slasher":[29.0,46],"bibimmyeon":[28.0,47],"nebulloid":[29.0,46],"gojo_shibuya":[24.0,54],"infinity_detector":[23.0,53],"grenadier":[21.0,44],"reaper":[28.0,55],"tokyo_madness":[27.5,50],"avantgarde":[23.0,61],"voltrix":[36.0,48],"makima":[22.0,55],"warden":[30.5,48],"ember":[24.0,48],"gundevil":[20.0,57],"bruiser":[22.0,50],"rewinder":[22.0,49],"charger":[24.0,42],"hitman":[22.5,63],"tank":[21.0,51],"perfect_face":[25.0,59],"shield_counter":[21.0,47],"red_dragon_apocalypse":[25.5,57],"yoon_suk_yeol":[31.0,49],"scout":[14.0,42],"aizo":[28.0,61],"oblivion":[25.0,51],"psyker":[33.0,53],"guardian":[22.0,48],"inferno":[30.0,54],"yoru":[30.0,58],"sheep_eat_human":[19.0,44],"assassin":[28.0,56],"naoya":[35.0,57],"saitama":[36.0,59],"reinhard":[22.0,45],"indominus":[25.0,48],"mahoraga":[21.0,38],"midorini":[37.5,54],"artillery":[27.0,45],"mocobomb":[25.0,48],"despair":[21.0,46],"toji":[23.0,48],"corrupted_toxic":[19.0,45],"grabber":[28.0,53],"mogger":[22.0,47],"vanguard":[24.5,41],"nebula":[32.0,65],"leesin":[15.0,41],"erceus":[17.0,49],"toxic":[28.0,49],"shironi":[24.0,54],"chunram":[13.0,41]},"hotzone":{"yokai":[26.0,53],"denji":[30.5,60],"artillery":[29.0,52],"villain":[30.0,50],"magma":[36.0,64],"psyker":[33.5,60],"saitama":[22.5,42],"higuruma":[28.5,67],"grabber":[19.5,39],"claude":[19.0,53],"slasher":[21.5,47],"assassin":[28.5,54],"alphamale":[22.5,48],"subaru":[20.5,42],"nytrom":[34.5,66],"infinity_detector":[31.5,69],"zeropang":[44.0,59],"sukuna":[19.5,53],"yoon_suk_yeol":[38.5,48],"coco":[29.0,54],"shironi":[36.0,61],"trickster":[20.0,50],"yoru":[23.5,47],"nonbreath":[28.0,56],"tank":[26.5,53],"despair":[16.0,42],"saber":[24.5,50],"guardian":[28.0,65],"aizo":[22.0,48],"hakari":[32.5,64],"cheater":[16.5,48],"ember":[32.0,60],"charger":[29.5,50],"okinawa":[27.5,53],"shadow":[20.0,45],"sans":[33.5,53],"gundevil":[22.5,59],"death_creator":[26.5,53],"yuta":[29.5,52],"spiderman":[28.5,52],"red_dragon_apocalypse":[21.5,47],"mogger":[32.0,56],"chunram":[26.5,54],"rainbowking":[25.0,54],"akani":[23.0,47],"aoni":[39.0,74],"yoin":[29.5,63],"sacrifice":[28.5,61],"perfect_face":[27.5,59],"bruiser":[30.5,49],"warigari":[26.0,45],"gojo_shibuya":[27.5,51],"medic":[23.0,48],"nebula":[35.0,62],"corrupted_toxic":[18.0,42],"eclipse":[25.0,57],"soul_master":[30.0,70],"mocobomb":[26.0,52],"baldwin_iv":[24.5,49],"scout":[22.5,49],"gojo":[33.5,61],"nebulloid":[37.5,67],"storm":[35.0,54],"avantgarde":[23.0,50],"inferno":[28.0,48],"reaper":[23.5,48],"vanguard":[24.0,53],"warden":[21.5,37],"trapper":[27.5,49],"shockworld":[22.0,45],"mahoraga":[30.5,56],"full_rage":[21.5,38],"marionettist":[25.0,46],"reguard":[24.0,51],"leesin_corrupted":[23.0,51],"oblivion":[24.0,49],"crashno":[24.0,64],"hitman":[20.5,58],"ragdoller":[11.0,32],"jogo":[22.5,56],"grenadier":[26.5,51],"midorini":[21.5,40],"makima":[17.5,45],"reinhard":[30.0,44],"shield_counter":[25.5,55],"bunnyhop":[25.5,46],"indominus":[20.5,54],"reze":[24.0,51],"naoya":[20.0,45],"tokyo_madness":[30.5,55],"aizen":[24.0,47],"ranger":[22.0,53],"alea":[26.5,59],"sheep_eat_human":[17.0,46],"erceus":[28.5,52],"bibimmyeon":[22.5,46],"toxic":[29.5,49],"leesin":[15.5,42],"rewinder":[15.0,37],"frost":[32.0,43],"voltrix":[22.5,45],"toji":[17.0,38]},"gemgrab":{"hakari":[24.0,32],"toji":[13.5,24],"red_dragon_apocalypse":[11.5,29],"reze":[16.0,29],"corrupted_toxic":[16.5,32],"gojo":[21.0,37],"assassin":[15.5,28],"scout":[18.5,35],"magma":[17.5,30],"sans":[18.5,31],"villain":[18.0,32],"grabber":[13.5,22],"okinawa":[13.0,30],"higuruma":[10.5,33],"akani":[20.0,38],"alea":[9.0,20],"shockworld":[17.0,23],"grenadier":[14.0,36],"indominus":[15.5,26],"aizen":[12.5,25],"spiderman":[13.5,23],"shield_counter":[10.5,30],"sheep_eat_human":[14.0,33],"slasher":[12.0,24],"toxic":[17.5,22],"psyker":[20.0,31],"coco":[13.5,30],"saitama":[12.5,28],"sacrifice":[12.0,27],"yuta":[15.5,38],"aizo":[6.5,20],"inferno":[16.5,35],"despair":[12.5,26],"nytrom":[12.5,28],"ranger":[7.0,21],"erceus":[12.0,24],"voltrix":[15.5,27],"gojo_shibuya":[13.0,28],"ragdoller":[20.5,35],"shironi":[12.0,25],"tokyo_madness":[13.0,25],"bibimmyeon":[23.0,39],"yokai":[13.5,29],"denji":[8.0,22],"jogo":[14.5,29],"infinity_detector":[16.5,33],"nebulloid":[24.5,36],"yoon_suk_yeol":[15.0,25],"claude":[19.0,41],"perfect_face":[19.5,35],"midorini":[8.5,19],"avantgarde":[17.5,34],"reaper":[16.0,30],"marionettist":[17.5,33],"bunnyhop":[11.0,26],"gundevil":[11.5,33],"baldwin_iv":[16.0,36],"rainbowking":[12.5,33],"leesin_corrupted":[21.5,41],"oblivion":[19.5,29],"crashno":[8.5,21],"soul_master":[13.5,29],"warigari":[21.0,32],"hitman":[14.0,30],"trapper":[17.0,30],"yoin":[9.5,22],"mogger":[13.5,23],"medic":[16.0,29],"death_creator":[12.5,27],"eclipse":[10.5,21],"frost":[14.0,30],"sukuna":[14.5,25],"chunram":[8.5,26],"trickster":[8.0,27],"naoya":[11.0,27],"aoni":[11.0,32],"charger":[15.0,31],"makima":[11.5,26],"ember":[13.5,34],"saber":[13.0,31],"bruiser":[15.0,25],"reguard":[16.5,29],"alphamale":[16.0,31],"vanguard":[17.0,27],"rewinder":[14.5,31],"artillery":[13.0,20],"subaru":[9.5,21],"zeropang":[23.0,34],"leesin":[11.5,29],"yoru":[12.5,27],"guardian":[9.5,24],"cheater":[13.0,38],"mahoraga":[11.0,26],"full_rage":[15.0,32],"shadow":[14.5,31],"mocobomb":[16.5,31],"storm":[17.5,33],"nonbreath":[18.0,32],"warden":[20.0,34],"nebula":[13.0,28],"reinhard":[14.5,27],"tank":[9.5,20]},"heist":{"oblivion":[15.0,29],"death_creator":[12.5,30],"cheater":[9.0,23],"inferno":[17.0,33],"warden":[18.0,28],"baldwin_iv":[16.0,25],"gojo_shibuya":[13.5,29],"okinawa":[10.0,25],"yokai":[16.5,30],"ranger":[11.0,30],"jogo":[18.5,40],"midorini":[22.5,25],"medic":[12.0,20],"grabber":[14.0,32],"makima":[5.0,20],"gundevil":[12.0,24],"subaru":[17.5,40],"full_rage":[18.5,27],"denji":[15.5,25],"saber":[13.0,27],"claude":[9.5,29],"guardian":[12.5,31],"nebulloid":[25.0,36],"infinity_detector":[11.0,25],"reaper":[26.0,35],"reinhard":[12.5,28],"nonbreath":[9.0,24],"sans":[23.5,32],"spiderman":[8.0,20],"tank":[15.0,28],"coco":[15.0,34],"mocobomb":[20.5,35],"yoin":[11.5,23],"yuta":[10.0,30],"shadow":[13.0,29],"zeropang":[19.5,26],"yoru":[10.5,22],"crashno":[13.5,33],"magma":[19.0,39],"tokyo_madness":[14.0,29],"grenadier":[22.0,37],"despair":[15.0,35],"hakari":[14.5,30],"storm":[11.5,29],"ragdoller":[16.0,28],"ember":[11.0,33],"hitman":[14.5,34],"shockworld":[15.5,30],"sukuna":[11.0,25],"reguard":[14.0,32],"rewinder":[11.5,31],"indominus":[15.0,28],"trapper":[16.5,28],"psyker":[16.5,29],"eclipse":[11.0,24],"corrupted_toxic":[21.0,38],"villain":[21.0,38],"leesin_corrupted":[16.5,29],"slasher":[19.0,28],"yoon_suk_yeol":[23.0,33],"scout":[13.0,24],"perfect_face":[18.0,29],"gojo":[13.0,30],"chunram":[12.0,32],"bruiser":[22.5,36],"artillery":[12.5,24],"toxic":[19.5,28],"reze":[10.0,26],"alea":[14.0,27],"shironi":[12.5,26],"akani":[14.0,33],"toji":[11.0,35],"alphamale":[14.5,28],"mogger":[15.0,27],"vanguard":[14.5,32],"assassin":[9.5,31],"charger":[9.5,23],"voltrix":[17.0,27],"bibimmyeon":[11.0,23],"mahoraga":[19.5,31],"trickster":[8.5,23],"nebula":[22.5,42],"erceus":[11.0,25],"bunnyhop":[15.5,32],"aoni":[19.5,34],"higuruma":[16.5,32],"shield_counter":[9.0,21],"warigari":[11.5,21],"aizen":[10.0,25],"rainbowking":[10.0,26],"nytrom":[11.0,31],"aizo":[12.5,25],"saitama":[22.5,33],"frost":[11.0,19],"red_dragon_apocalypse":[8.0,30],"sheep_eat_human":[17.0,30],"leesin":[18.0,34],"avantgarde":[14.0,28],"naoya":[10.5,24],"soul_master":[12.5,31],"sacrifice":[12.0,27],"marionettist":[9.0,18]}},"solo":{"ranger":[6.0,30],"oblivion":[19.0,32],"corrupted_toxic":[10.0,28],"yuta":[12.0,35],"guardian":[5.0,30],"charger":[26.0,30],"gundevil":[2.0,30],"magma":[21.0,36],"warden":[31.0,34],"tank":[2.0,36],"storm":[22.0,28],"frost":[23.0,28],"reze":[4.5,32],"yoon_suk_yeol":[25.0,35],"mahoraga":[25.0,35],"assassin":[16.5,34],"zeropang":[32.0,35],"gojo_shibuya":[28.0,33],"erceus":[10.0,35],"spiderman":[22.0,34],"akani":[5.0,32],"shironi":[14.0,32],"nytrom":[5.0,24],"soul_master":[11.0,33],"toji":[14.0,28],"marionettist":[15.0,28],"nebulloid":[28.0,32],"mogger":[24.0,35],"higuruma":[6.0,30],"baldwin_iv":[17.0,30],"bruiser":[19.0,33],"gojo":[28.0,39],"eclipse":[4.0,34],"medic":[9.0,29],"midorini":[28.0,37],"sheep_eat_human":[6.0,30],"toxic":[31.0,33],"ember":[13.0,38],"leesin_corrupted":[20.0,31],"grenadier":[21.5,31],"full_rage":[32.0,37],"death_creator":[11.0,35],"tokyo_madness":[21.0,30],"reguard":[5.0,33],"sans":[27.0,36],"warigari":[17.0,25],"inferno":[22.0,38],"alea":[8.0,31],"infinity_detector":[5.0,34],"artillery":[25.0,28],"villain":[20.0,35],"hitman":[3.0,34],"nebula":[12.0,30],"yokai":[27.0,37],"aoni":[23.0,32],"aizo":[8.0,29],"voltrix":[21.0,32],"vanguard":[23.0,32],"scout":[9.0,38],"subaru":[6.0,31],"trickster":[3.0,27],"trapper":[24.5,37],"coco":[13.0,33],"leesin":[10.0,33],"claude":[18.0,34],"perfect_face":[8.0,34],"sacrifice":[16.0,31],"naoya":[11.0,30],"alphamale":[10.0,29],"yoru":[20.0,38],"reaper":[26.0,31],"makima":[11.0,32],"red_dragon_apocalypse":[12.0,28],"saber":[22.0,29],"aizen":[10.0,31],"despair":[3.0,31],"crashno":[11.0,28],"yoin":[24.0,35],"shadow":[10.0,33],"rewinder":[15.0,33],"indominus":[18.0,26],"jogo":[23.0,31],"mocobomb":[20.0,29],"chunram":[3.0,32],"saitama":[25.0,29],"avantgarde":[11.0,30],"sukuna":[27.0,34],"denji":[14.0,32],"psyker":[27.0,30],"bunnyhop":[24.0,36],"okinawa":[10.0,30],"hakari":[17.0,25],"grabber":[21.0,33],"cheater":[4.0,36],"shockworld":[21.0,25],"shield_counter":[7.0,35],"reinhard":[17.0,28]}}


def _v70_lg(p):
    p = min(0.97, max(0.03, p))
    return math.log(p / (1 - p))


def _v70_solo(a):
    w, n = _V70_T["solo"].get(a, [0, 0])
    return (w + 5 * 0.5) / (n + 10)


def _v70_str(a, mode):
    w, n = _V70_T["mode"].get(mode, {}).get(a, [0, 0])
    return (w + 10 * _v70_solo(a)) / (n + 10)


def _v70_pwin(a, b, mode):
    base = 1.0 / (1.0 + math.exp(-(_v70_lg(_v70_str(a, mode)) - _v70_lg(_v70_str(b, mode)))))
    w, n = _V70_T["pair"].get(a + "|" + b, [0, 0])
    return (w + 6 * base) / (n + 6)


def _v70_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        mode = _BS_CUR_MODE[0]
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default
        if ban:
            return max(av, key=lambda a: _v70_str(a, mode))
        ke = 3 - len(enemy)

        def val(c):
            s = _v70_str(c, mode)
            m = sum(_v70_pwin(c, e, mode) for e in enemy) / len(enemy) if enemy else s
            v = 0.5 * s + 0.5 * m
            if ke > 0:
                top = sorted((_v70_pwin(x, c, mode) for x in av if x != c), reverse=True)[:ke]
                v -= 0.25 * (sum(top) / len(top) - 0.5)
            return v
        return max(av, key=val)
    except Exception:
        return default

"""
rep("def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key", _V70_SRC + "\n\ndef _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key")
rep("commit_selection(_bs_ai_pick(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0]), fx_t=0.9, _remote=True)",
    "commit_selection(_v70_pick(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0]), fx_t=0.9, _remote=True)")


# ============ 61. V71 릴레이 출전 순서: 상대 라인업(공개된 픽 순서)을 보고 이어싸움 모델로 승률 최대 순서 ============
_V71_SRC = r"""
def _v71_relay_p(my, en, mode, carry=0.72):
    memo = {}

    def f(i, j, who):
        if i >= len(my):
            return 0.0
        if j >= len(en):
            return 1.0
        k = (i, j, who)
        if k in memo:
            return memo[k]
        p = _v70_pwin(my[i], en[j], mode)
        if who == 0:
            p *= carry
        elif who == 1:
            p = 1 - (1 - p) * carry
        r = p * f(i, j + 1, 0) + (1 - p) * f(i + 1, j, 1)
        memo[k] = r
        return r
    return f(0, 0, -1)


def _v71_order(my, en, mode):
    try:
        import itertools
        return list(max(itertools.permutations(list(my)), key=lambda o: _v71_relay_p(o, list(en), mode)))
    except Exception:
        return _v69_order(my, mode)

"""
rep("def _bs_pro_target(self, target, enemies):", _V71_SRC + "\ndef _bs_pro_target(self, target, enemies):")
# V71 출전 순서는 편향 제거 후 재측정에서 강한 순보다 열세(24승 35패) → 폐기, V69 강한 순 유지


# ============ 62. V72 조준: 이동 예측 99% → 50% (실제 맵 미러 A/B 재검증 통과) + 실험용 개별 가중치 훅 ============
# 조준 50%는 편향 제거 후 220판 재측정에서 차이 없음(109대105) → 보류, 99% 유지
rep("        if dodge.length_squared() > 0:\n            move_vec += dodge * 1.4\n", "        if dodge.length_squared() > 0:\n            move_vec += dodge * getattr(self, '_bs_dodge_w', 1.4)\n")
src = src.replace("        if (t - since > 1.2 and 10 < L < self.range * 0.95 and _v69_skill_ok(self, target, t))", "        if (t - since > getattr(self, '_bs_skill_wait', 1.2) and 10 < L < self.range * 0.95 and _v69_skill_ok(self, target, t))")


# ---- 63. 실험 훅: 목표 끌림 세기 (기본 1.0 = 동작 변화 없음) ----
src = src.replace("        sw = s_fight if fight else s_idle\n        vn = v.normalize()\n", "        sw = min(0.98, (s_fight if fight else s_idle) * getattr(self, '_bs_obj_k', 1.0))\n        vn = v.normalize()\n")


# ---- 64. 버그 수정: 월드 생성 후 맵을 바꿔 끼우면 스폰·금고가 옛 맵 기준이라 벽 안에 끼임 (하이스트 맵1 등에서 첫 캐릭터가 아예 못 움직임) ----
_RELOC_SRC = """
def _bs_relocate(w):
    try:
        g = w.grid
        ox = getattr(g, 'map_offset_x', 0)
        oy = getattr(g, 'map_offset_y', 0)
        mw = getattr(g, 'map_w', MAP_W)
        mh = getattr(g, 'map_h', MAP_H)
        for p in w.players:
            if not p.alive:
                continue
            if p.archetype == 'heist_safe':
                if p.team == 0:
                    p.pos = g.grid_to_world_center(ox + 1, oy + mh // 2)
                elif p.team == 1:
                    p.pos = g.grid_to_world_center(ox + mw - 2, oy + mh // 2)
                else:
                    p.pos = g.grid_to_world_center(ox + mw // 2, oy + 2)
            elif p.archetype not in ('sandbag',):
                p.pos = w.spawn_for_team(p.team)
            if hasattr(p, 'last_pos_for_stuck'):
                p.last_pos_for_stuck = p.pos.copy()
            if hasattr(p, 'path'):
                p.path = []
    except Exception:
        pass

"""
rep("def _bs_pro_target(self, target, enemies):", _RELOC_SRC + "\ndef _bs_pro_target(self, target, enemies):")
import re as _re
_n0 = src.count("world.grid = GridMap(mode=target_mode, map_data=map_data_to_use)\n")
src = _re.sub(r"(?m)^( *)world\.grid = GridMap\(mode=target_mode, map_data=map_data_to_use\)\n", lambda m: m.group(0) + m.group(1) + "_bs_relocate(world)\n", src)
assert _n0 == 2, _n0


# ---- 65. 목표 이동에 길찾기: 목표까지 직선이 벽에 막히면 경로를 따라감 (하이스트 등에서 벽에 붙어 멈추던 문제) ----
_OBJPATH_DEF = r"""
_BS_OBJPATH_DEFAULT = [False]


def _bs_obj_waypoint(self, goal):
    w = self.world
    try:
        if w.grid.los((self.pos.x, self.pos.y), (goal.x, goal.y)):
            return goal
        t = w.time
        gc = w.grid.world_to_grid(goal)
        if getattr(self, '_og_key', None) != gc or t >= getattr(self, '_og_t', 0.0) or not getattr(self, '_og_path', None):
            self._og_path = w.grid.find_path(w.grid.world_to_grid(self.pos), gc) or []
            self._og_i = 0
            self._og_key = gc
            self._og_t = t + 0.6
        P = self._og_path
        if not P:
            return goal
        i = min(self._og_i, len(P) - 1)
        while i < len(P) - 1 and (w.grid.grid_to_world_center(*P[i]) - self.pos).length() < TILE * 0.5:
            i += 1
        j = i
        for k in range(i + 1, min(len(P), i + 4)):
            q = w.grid.grid_to_world_center(*P[k])
            if w.grid.los((self.pos.x, self.pos.y), (q.x, q.y)):
                j = k
        self._og_i = i
        return w.grid.grid_to_world_center(*P[j])
    except Exception:
        return goal

"""
rep("def _bs_obj_move(self, mv, target, dist, enemies):", _OBJPATH_DEF + "\ndef _bs_obj_move(self, mv, target, dist, enemies):")
src = src.replace("        if goal is None:\n            return mv\n        v = goal - self.pos\n        if v.length_squared() < 4:\n            return mv\n        sw = min(0.98",
                  "        if goal is None:\n            return mv\n        if getattr(self, '_bs_objpath', _BS_OBJPATH_DEFAULT[0]):\n            goal = _bs_obj_waypoint(self, goal)\n        v = goal - self.pos\n        if v.length_squared() < 4:\n            return mv\n        sw = min(0.98", 1)


# ============ 66. V71 밴픽: evo 파이프라인의 모드별 1대1 실측(Bradley–Terry + 쌍별 보정) 표 사용 ============
# 표는 빌드할 때 game/ai_tables.json 을 그대로 문자열로 넣음 (evo/fit.py 가 생성). 표에 없는 신규 브롤러는 평균(1.0)으로 취급.
import os as _os66, json as _json66
_p66 = "/home/claude/bsapk/game/ai_tables.json"
if not _os66.path.exists(_p66):
    _p66 = "ai_tables.json"
_t66 = open(_p66, encoding="utf-8").read() if _os66.path.exists(_p66) else "{}"
_V71_SRC = r'''
_V71_JSON = %s
_V71_T = [None]
_V71_USE = [True]
_V71_W = {"m": 0.5, "rk": 0.25}


def _v72_relay_p(my, en, mode, carry=0.72):
    memo = {}

    def f(i, j, who):
        if i >= len(my):
            return 0.0
        if j >= len(en):
            return 1.0
        k = (i, j, who)
        if k in memo:
            return memo[k]
        p = _v71_pwin(my[i], en[j], mode)
        if who == 0:
            p *= carry
        elif who == 1:
            p = 1 - (1 - p) * carry
        r = p * f(i, j + 1, 0) + (1 - p) * f(i + 1, j, 1)
        memo[k] = r
        return r
    return f(0, 0, -1)


def _v72_order(my, en, mode):
    try:
        import itertools
        return list(max(itertools.permutations(list(my)), key=lambda o: _v72_relay_p(o, list(en), mode)))
    except Exception:
        return list(my)
   # A/B 채택: V70 대비 256판 170승 86패


def _v71_table():
    if _V71_T[0] is None:
        try:
            _V71_T[0] = __import__("json").loads(_V71_JSON)
        except Exception:
            _V71_T[0] = {}
    return _V71_T[0]


def _v71_g(a, mode):
    t = _v71_table().get("modes", {})
    m = t.get(mode) or t.get("knockout") or {}
    return float(m.get("g", {}).get(a, 1.0))


def _v71_pwin(a, b, mode):
    T = _v71_table()
    m = T.get("modes", {}).get(mode) or T.get("modes", {}).get("knockout") or {}
    ga, gb = _v71_g(a, mode), _v71_g(b, mode)
    base = ga / (ga + gb)
    w, n = m.get("pair", {}).get(a + "|" + b, [0, 0])
    k = float(T.get("k", 3.0))
    return (w + k * base) / (n + k)


def _v71_str(a, mode):
    g = _v71_g(a, mode)
    return g / (g + 1.0)


def _v71_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        if not _v71_table().get("modes"):
            return _v70_pick(ban, unavailable, archetypes, my, enemy, default)
        mode = _BS_CUR_MODE[0]
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default
        if ban:
            return max(av, key=lambda a: _v71_str(a, mode))
        ke = 3 - len(enemy)

        W = _V71_W
        def val(c):
            s = _v71_str(c, mode)
            m = sum(_v71_pwin(c, e, mode) for e in enemy) / len(enemy) if enemy else s
            v = (1.0 - W["m"]) * s + W["m"] * m
            if ke > 0 and W["rk"] > 0:
                top = sorted((_v71_pwin(x, c, mode) for x in av if x != c), reverse=True)[:ke]
                v -= W["rk"] * (sum(top) / len(top) - 0.5)
            return v
        return max(av, key=val)
    except Exception:
        return default

''' % repr(_t66)
rep("def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key", _V71_SRC + "\n\ndef _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n    mode_key")
rep("commit_selection(_v70_pick(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0]), fx_t=0.9, _remote=True)",
    "commit_selection((_v71_pick if _V71_USE[0] else _v70_pick)(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0]), fx_t=0.9, _remote=True)")


# ============ 67. V73 보스 사냥 AI: 막타 기대값 판단 + 밴픽이 보스 사냥을 따로 인식 ============
_BOSSAI_SRC = r"""
_BS_BOSSAI_DEFAULT = [True]   # A/B 채택: 보스 사냥 미러 280판 165승 35무 80패


def _bs_boss_target(self, target, enemies):
    w = self.world
    if not getattr(w, 'boss_hunt', False) or not getattr(self, '_bs_bossai', _BS_BOSSAI_DEFAULT[0]):
        return target
    boss = None
    for p in w.players:
        if getattr(p, 'is_boss', False) and p.alive:
            boss = p
            break
    if boss is None:
        return target
    foes = [e for e in w.players if e.alive and e.team in (0, 1) and e.team != self.team and not getattr(e, 'is_boss', False)]
    nf = min(((e.pos - self.pos).length() for e in foes), default=1e9)
    low = boss.hp < boss.max_hp * getattr(self, '_bs_boss_low', 0.28)
    if low or nf > self.range * getattr(self, '_bs_boss_rf', 1.1):
        return boss
    return target

"""
rep("def _bs_pro_target(self, target, enemies):", _BOSSAI_SRC + "\ndef _bs_pro_target(self, target, enemies):")
rep("        target = _bs_obj_target(self, _bs_pro_target(self, target, enemies), enemies)\n",
    "        target = _bs_boss_target(self, _bs_obj_target(self, _bs_pro_target(self, target, enemies), enemies), enemies)\n")
src = src.replace("                    _BS_CUR_MODE[0] = (comp_mode if comp_mode in ('knockout', 'gemgrab', 'hotzone', 'heist') else 'knockout')\n",
                  "                    _BS_CUR_MODE[0] = (comp_mode if comp_mode in ('knockout', 'gemgrab', 'hotzone', 'heist') else 'knockout')\n"
                  "                    if _BS_CUR_MODE[0] == 'hotzone' and globals().get('_BOSS_NEXT') and _V73_BOSSDRAFT[0]:\n"
                  "                        _BS_CUR_MODE[0] = 'boss'\n", 1)
rep("_V71_USE = [True]", "_V73_BOSSDRAFT = [True]   # A/B 채택: 보스 사냥 전용 표로 밴픽 160경기 112승 2무 46패\n_V71_USE = [True]")


# ============ 68. V73 전투 AI 후보 (전부 손잡이로 꺼둔 채 A/B, 로컬 전용) ============
# 캐릭터 하드코딩 없음: 관측(위치 변화·탄 궤적)만으로 판단
_CMB_SRC = r"""
def _bs_kv(self, name, default=0.0):
    if _CN() is not None:
        return default
    return getattr(self, name, _BS_KDEF.get(name, default))


_BS_KDEF = {'_bs_k_safe': 0.5, '_bs_k_safe_keep': 0.45, '_bs_k_defr': 120.0, '_bs_k_defhp': 0.3,   # A/B 채택(하이스트): 미러 297판 180승 3무 117패
            '_bs_k_vel': 0.08}   # A/B 채택(전 모드 조준): 클라우드 미러 1,200판 53.3% (탐색 54.2 / 재검증 52.4)


def _bs_tvel(self, target):
    # 조준용 상대 속도: 위치 변화의 지수평균 (프레임 단위 지그재그는 상쇄, 꾸준한 이동만 예측)
    tau = _bs_kv(self, '_bs_k_vel')
    if not tau:
        return target.vel
    t = self.world.time
    m = getattr(self, '_bs_tvm', None)
    if m is None or m[0] is not target or t - m[2] > 0.5:
        self._bs_tvm = [target, vec2(target.pos.x, target.pos.y), t, vec2(0, 0)]
        return vec2(0, 0)
    dt = t - m[2]
    if dt <= 1e-6:
        return m[3]
    v = (target.pos - m[1]) / dt
    if v.length_squared() > 810000:
        v.scale_to_length(900)
    a = min(1.0, dt / tau)
    m[3] = m[3] + (v - m[3]) * a
    m[1] = vec2(target.pos.x, target.pos.y)
    m[2] = t
    return m[3]


def _bs_side(self, side):
    # 좌우 무빙: 매 프레임 무작위(제자리 떨림) 대신 일정 시간 한 방향 유지
    k = _bs_kv(self, '_bs_k_strafe')
    if not k:
        return -side if random.random() < 0.5 else side
    t = self.world.time
    if t >= getattr(self, '_bs_sd_until', 0.0):
        sd = getattr(self, '_bs_sd', 1.0)
        self._bs_sd = -sd if random.random() < 0.75 else sd
        self._bs_sd_until = t + random.uniform(0.2, 0.7) * k
    return side * getattr(self, '_bs_sd', 1.0)


_BS_DIRS = [vec2(math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)) for i in range(12)]


def _bs_dodge2(self, mv):
    # 탄 궤적 시뮬: 후보 방향(12방향+정지+원래 방향)마다 앞으로 H초 동안 맞을 피해를 계산해서 가장 안전한 쪽
    H = _bs_kv(self, '_bs_k_dodge')
    if not H:
        return mv
    w = self.world
    p0 = self.pos
    rr = float(getattr(self, 'radius', 20)) + 3.0
    bl = []
    for b in w.bullets:
        if not b.alive or not b.owner or b.owner.team == self.team:
            continue
        v = b.vel
        if v.length_squared() < 400:
            continue
        d = p0 - b.pos
        if d.length_squared() > 230400:
            continue
        if d.dot(v) <= 0 and d.length_squared() > (rr + b.radius + 30) ** 2:
            continue
        bl.append((b.pos, v, (rr + float(b.radius)) ** 2, float(getattr(b, 'damage', 1.0)) or 1.0))
    if not bl:
        return mv
    sp = float(getattr(self, 'speed', 250.0))
    ts = (H * 0.25, H * 0.5, H * 0.75, H)
    g = w.grid

    def danger(dv):
        tot = 0.0
        for bp, bv, r2, dm in bl:
            for t in ts:
                q = bp + bv * t - (p0 + dv * (sp * t))
                if q.length_squared() < r2:
                    tot += dm * (1.0 + (H - t) / H)
                    break
        return tot

    want = mv.normalize() if mv.length_squared() > 0 else vec2(0, 0)
    cands = [want, vec2(0, 0)] + _BS_DIRS
    best, bs = None, 1e18
    for dv in cands:
        if dv.length_squared() > 0:
            pp = p0 + dv * (sp * H * 0.5 + 18)
            if g.blocked(int(pp.x // TILE), int(pp.y // TILE)):
                continue
        s = danger(dv) * 4.0 - (dv.dot(want) if want.length_squared() > 0 else 0.0)
        if s < bs:
            bs, best = s, dv
    if best is None or best is want:
        return mv
    if best.length_squared() == 0:
        return vec2(0, 0) if danger(want) > 0 else mv
    return best * max(1.0, mv.length())

"""
rep("def _bs_pro_target(self, target, enemies):", _CMB_SRC + "\ndef _bs_pro_target(self, target, enemies):")
rep("        predicted_aim = smart_aim(self.pos, target.pos, target.vel, bullet_speed)\n",
    "        predicted_aim = smart_aim(self.pos, target.pos, _bs_tvel(self, target), bullet_speed)\n")
rep("""                side = vec2(-dir_to.y, dir_to.x)
                if random.random() < 0.5:
                    side = -side
""", """                side = _bs_side(self, vec2(-dir_to.y, dir_to.x))
""")
rep("        move_vec = _v69_move(self, move_vec, target, dist, los_to_target)\n        self.move(dt, self.world.grid, move_vec)\n",
    "        move_vec = _v69_move(self, move_vec, target, dist, los_to_target)\n        move_vec = _bs_dodge2(self, move_vec)\n        self.move(dt, self.world.grid, move_vec)\n")
# 체력 기준 후퇴/추격 임계값을 손잡이로 (기본값 = 현재 값)
rep("        if thp < 0.35 or adv >= 1 or (shp - thp) > 0.25:\n",
    "        if thp < _bs_kv(self, '_bs_k_push', 0.35) or adv >= 1 or (shp - thp) > 0.25:\n")
rep("        elif shp < 0.3 and adv <= 0 and mode not in (\"hotzone\",):\n",
    "        elif shp < _bs_kv(self, '_bs_k_retreat', 0.3) and adv <= 0 and mode not in (\"hotzone\",):\n")
# 교전 거리 띠(가까움/멀어짐 기준)를 비율로 조절하는 손잡이 + 스킬 사거리 비율 손잡이
rep("""                    if dist > far:
                        move_vec = dir_to*0.55 + side*0.85
""", """                    _bk = _bs_kv(self, '_bs_k_band', 1.0)
                    near, far = near * _bk, far * _bk
                    if dist > far:
                        move_vec = dir_to*0.55 + side*0.85
""")
rep("(t - since > getattr(self, '_bs_skill_wait', 1.2) and 10 < L < self.range * 0.95 and _v69_skill_ok(self, target, t)) or (t - since > 4.5 and 10 < L < self.range * 0.95)",
    "(t - since > getattr(self, '_bs_skill_wait', 1.2) and 10 < L < self.range * _bs_kv(self, '_bs_k_skillr', 0.95) and _v69_skill_ok(self, target, t)) or (t - since > 4.5 and 10 < L < self.range * _bs_kv(self, '_bs_k_skillr', 0.95))")
# 하이스트: 금고 공격/수비 전환 기준을 손잡이로 (기본값 = 현재 값)
rep("""                if target.archetype == "heist_safe":
                    if nf is not None and nfd < reach * 0.9:
                        return nf
                elif nfd > reach * 1.25:
                    return es
""", """                if target.archetype == "heist_safe":
                    if nf is not None and nfd < reach * _bs_kv(self, '_bs_k_safe_keep', 0.9):
                        return nf
                elif nfd > reach * _bs_kv(self, '_bs_k_safe', 1.25):
                    return es
""")
rep("""            if ms is not None and threat is not None and (defender or ms.hp < ms.max_hp * 0.5 or (threat.pos - ms.pos).length() < 300):
""", """            if ms is not None and threat is not None and (defender or ms.hp < ms.max_hp * _bs_kv(self, '_bs_k_defhp', 0.5) or (threat.pos - ms.pos).length() < _bs_kv(self, '_bs_k_defr', 300.0)):
""")
# 핫존 위치 선정 / 젬그랩 젬 줍기 적극성 손잡이 (기본값 = 현재 값)
rep("""            elif dz > R * 0.55:
                goal, s_idle, s_fight = c, 0.95, (0.75 if dz > R * 1.0 else 0.5)
""", """            elif dz > R * _bs_kv(self, '_bs_k_hzgo', 0.55):
                goal, s_idle, s_fight = c, 0.95, (0.75 if dz > R * 1.0 else 0.5)
""")
rep("""            elif fight and dz > R * 0.8:
                goal, s_idle, s_fight = c, 0.9, 0.55
""", """            elif fight and dz > R * _bs_kv(self, '_bs_k_hzr', 0.8):
                goal, s_idle, s_fight = c, 0.9, _bs_kv(self, '_bs_k_hzw', 0.55)
""")
rep("""                    if mine_d < en_d + 170 or ne > reach * 2:
""", """                    if mine_d < en_d + _bs_kv(self, '_bs_k_gem', 170.0) or ne > reach * 2:
""")


# ================= 69. 신캐 메모리패쳐 (정수 오버플로 · 변수 고정 · 값 덮어쓰기) =================
# 컨셉: 게임 메모리를 직접 고쳐 쓰는 해커. 평타 = 상대 메모리에 0x40 씩 써넣기 → 0x100 에서 오버플로.
rep('    "rainbowking",\n]\nBRAWLER_SKILL_NAMES', '    "rainbowking",\n    "memory_patcher",\n]\nBRAWLER_SKILL_NAMES')
rep('    "rainbowking": {"Q": "무지개 행차", "E": "왕의 포고", "DASH": "런웨이 워킹"},',
    '    "rainbowking": {"Q": "무지개 행차", "E": "왕의 포고", "DASH": "런웨이 워킹"},\n    "memory_patcher": {"Q": "변수 고정", "E": "값 덮어쓰기", "DASH": "포인터 점프"},')
rep('    "rainbowking": "명명백백한 동성애의 왕",\n', '    "rainbowking": "명명백백한 동성애의 왕",\n    "memory_patcher": "메모리패쳐",\n')
rep('    "rainbowking": "fighter",\n    "shield_counter": "special",\n', '    "rainbowking": "fighter",\n    "memory_patcher": "controller",\n    "shield_counter": "special",\n')
rep('    "rainbowking": "fighter",\n    "shield_counter": "melee",\n', '    "rainbowking": "fighter",\n    "memory_patcher": "fighter",\n    "shield_counter": "melee",\n')
rep('    "rainbowking": (2400, 120, 0.38, 360, 225),', '    "rainbowking": (2400, 120, 0.38, 360, 225),\n    "memory_patcher": (2250, 130, 0.42, 430, 228),')
rep('        elif self.archetype == "rainbowking":\n            self.max_hp = 2400\n',
    '        elif self.archetype == "memory_patcher":\n            self.max_hp = 2250\n            self.speed = 228\n            self.damage = 130\n            self.fire_rate = 0.42\n            self.range = 430\n            self.bullet_speed = 1050\n'
    '        elif self.archetype == "rainbowking":\n            self.max_hp = 2400\n')
rep('        if self.archetype == "rainbowking":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "memory_patcher":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(12.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "rainbowking":\n            self.skill_q = Skill(9.0)')
# Q 변수 고정: 포인터 탄 → 맞으면 좌표 고정(속박) + 쿨타임 중인 스킬 +3초 / E 값 덮어쓰기: 최근 2.5초 피해 되돌림 + 강제 오버플로
rep("        if a == 'rainbowking':\n            if not self.can_use(t):\n",
    "        if a == 'memory_patcher':\n"
    "            if not self.can_use(t):\n                return\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            if mode == 'e':\n"
    "                _gain, _tg = user._mp_e_value()\n"
    "                if (not user.is_human or getattr(user, 'net_ai', False)) and _gain < user.max_hp * 0.12 and _tg is None:\n"
    "                    return\n"
    "                self.ready_at = t + self.cooldown\n"
    "                user._mp_overwrite(_gain, _tg)\n"
    "                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            user._aim_d = d\n"
    "            _pb = Bullet(user, user.pos + d * (user.radius + 10), d * 1500, user.damage * 1.4, radius=12, max_dist=600)\n"
    "            _pb.color_override = (120, 230, 255)\n"
    "            _pb.mp_ptr = True\n"
    "            bullets.append(_pb)\n"
    "            w.damage_texts.append([user.pos.copy() + vec2(0, -44), 'freeze(*ptr);', (150, 235, 255), 0.8])\n"
    "            return\n"
    "        if a == 'rainbowking':\n            if not self.can_use(t):\n")
rep("        elif self.archetype == 'rainbowking':\n            self._rk_tick(dt)\n",
    "        elif self.archetype == 'memory_patcher':\n            self._mp_tick(dt)\n        elif self.archetype == 'rainbowking':\n            self._rk_tick(dt)\n")
rep("    def _rk_tick(self, dt):\n", r'''    def _mp_tick(self, dt):
        w = self.world
        now = w.time
        h = getattr(self, 'mp_hist', None)
        if h is None:
            h = self.mp_hist = []
            self.mp_hist_t = -1.0
        if now - self.mp_hist_t >= 0.1:
            self.mp_hist_t = now
            h.append((now, self.hp))
            while h and now - h[0][0] > 3.0:
                h.pop(0)
        for e in w.players:
            if getattr(e, 'mp_cnt_owner', None) is self and getattr(e, 'mp_cnt', 0) > 0 and now - getattr(e, 'mp_cnt_t', 0.0) > 3.0:
                e.mp_cnt = 0

    def _mp_hit(self, e, b):
        # 평타 적중: 상대 메모리에 0x40 써넣기. 0x100 이 되면 정수 오버플로 (3초 동안 다시 안 쌓임). 금고·보스도 오버플로(피해만)
        if not e.alive:
            return
        now = self.world.time
        if now < getattr(e, 'mp_guard_until', 0.0):
            return
        if getattr(e, 'mp_cnt_owner', None) is not self:
            e.mp_cnt_owner = self
            e.mp_cnt = 0
        e.mp_cnt = getattr(e, 'mp_cnt', 0) + 1
        e.mp_cnt_t = now
        if e.mp_cnt >= 4:
            self._mp_overflow(e)

    def _mp_overflow(self, e):
        w = self.world
        now = w.time
        e.mp_cnt = 0
        e.mp_guard_until = now + 3.0
        e.take_damage(self.damage * 1.6, self)
        if e.archetype != 'heist_safe' and not getattr(e, 'is_boss', False):
            e.mp_glitch_until = now + 0.6
        w.damage_texts.append([e.pos.copy() + vec2(0, -48), '0xFF+1 = 0x00 오버플로!', (120, 255, 170), 1.0])
        for k in range(3):
            w.skill_fx.append([e.pos.copy(), 0.0, 40.0 + k * 30, (90, 255, 160), 0.3 + k * 0.06])
        if hasattr(w, 'trigger_shake'):
            w.trigger_shake(5, 0.15)

    def _mp_freeze(self, e):
        # 변수 고정: 좌표 고정(속박) 1초 (0x80 이상 써둔 상대면 1.6초) + 쿨타임 도는 스킬 +3초
        if not e.alive or e.archetype == 'heist_safe' or getattr(e, 'is_boss', False):
            return
        w = self.world
        now = w.time
        lk = 1.6 if getattr(e, 'mp_cnt_owner', None) is self and getattr(e, 'mp_cnt', 0) >= 2 else 1.0
        e.mp_root_until = max(getattr(e, 'mp_root_until', 0.0), now + lk)
        _seen = set()
        _n = 0
        for s in (getattr(e, 'skill_q', None), getattr(e, 'skill_e', None), getattr(e, 'skill', None)):
            if s is not None and id(s) not in _seen and hasattr(s, 'ready_at'):
                _seen.add(id(s))
                if s.ready_at > now:
                    s.ready_at += 3.0
                    _n += 1
        w.damage_texts.append([e.pos.copy() + vec2(0, -48), ('FREEZE  cd += 3.0' if _n else 'FREEZE (x, y)'), (150, 235, 255), 1.0])
        w.skill_fx.append([e.pos.copy(), 0.0, 70.0, (120, 220, 255), 0.35])

    def _mp_e_value(self):
        # E 가치: 최근 2.5초 안 최고 체력까지 되돌릴 양 (최대 체력의 30%까지) + 강제 오버플로 시킬 상대
        w = self.world
        now = w.time
        old = self.hp
        for tt, hp in getattr(self, 'mp_hist', []):
            if now - tt <= 2.5 and hp > old:
                old = hp
        gain = max(0.0, min(old - self.hp, self.max_hp * 0.3))
        tg = None
        bd = 650.0
        for e in w.players:
            if e.alive and e.team != self.team and getattr(e, 'mp_cnt_owner', None) is self and getattr(e, 'mp_cnt', 0) > 0 and now >= getattr(e, 'mp_guard_until', 0.0):
                L = (e.pos - self.pos).length()
                if L < bd:
                    bd, tg = L, e
        return gain, tg

    def _mp_overwrite(self, gain, tg):
        w = self.world
        now = w.time
        if gain > 0:
            self.hp = min(self.max_hp, self.hp + gain)
            w.damage_texts.append([self.pos.copy() + vec2(0, -52), 'mov [hp], 0x%X' % int(self.hp), (120, 255, 190), 1.0])
            w.damage_texts.append([self.pos.copy() + vec2(0, -30), '+%d' % int(gain), (150, 255, 190), 0.8])
        else:
            w.damage_texts.append([self.pos.copy() + vec2(0, -52), 'mov [hp], 0x%X' % int(self.hp), (120, 255, 190), 0.8])
        self.mp_hist = [(now, self.hp)]
        for k in range(4):
            w.skill_fx.append([self.pos.copy(), 0.0, 60.0 + k * 45, (90, 255, 160), 0.35 + k * 0.05])
        if tg is not None:
            self._mp_overflow(tg)

    def _rk_tick(self, dt):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'rainbowking':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'memory_patcher':\n"
    "            self.mp_shot = getattr(self, 'mp_shot', 0) + 1\n"
    "            _bl0 = list(self.world.bullets[_nb0:])\n"
    "            for _b in _bl0:\n"
    "                _b.mp_pkt = True\n"
    "                _b.mp_hex = '%02X' % ((self.mp_shot * 73 + 0x3F) & 0xFF)\n"
    "                _b.color_override = (80, 255, 160)\n"
    "                _b.radius = 11\n"
    "                _b.damage *= 0.5\n"
    "            for _b in _bl0[:1]:\n"
    "                for _k, _sg in enumerate((-0.13, 0.13)):\n"
    "                    _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                    _v2 = vec2(_b.vel.x * _c - _b.vel.y * _s, _b.vel.x * _s + _b.vel.y * _c)\n"
    "                    _nbu = Bullet(self, _b.pos.copy(), _v2, _b.damage, radius=11, life=_b.life, max_dist=_b.max_dist)\n"
    "                    _nbu.color_override = (80, 255, 160)\n"
    "                    _nbu.mp_pkt = True\n"
    "                    _nbu.mp_hex = '%02X' % ((self.mp_shot * 73 + 0x3F + (_k + 1) * 0x55) & 0xFF)\n"
    "                    self.world.bullets.append(_nbu)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'rainbowking':\n")
rep("                if getattr(self, 'rk_heal', False) and self.owner is not None and self.owner.alive:\n",
    "                if getattr(self, 'mp_pkt', False) and self.owner is not None and self.owner.alive and hasattr(self.owner, '_mp_hit'):\n"
    "                    self.owner._mp_hit(p, self)\n"
    "                if getattr(self, 'mp_ptr', False) and self.owner is not None and self.owner.alive and hasattr(self.owner, '_mp_freeze'):\n"
    "                    self.owner._mp_freeze(p)\n"
    "                if getattr(self, 'rk_heal', False) and self.owner is not None and self.owner.alive:\n")
# 좌표 고정 = 이동 속도 0 / 오버플로 버그 = 0.6초 이동 방향 반전 (사람·AI 똑같이)
rep('            # Generic slow effect\n            if self.world.time < getattr(self, "slow_until", 0.0):\n',
    '            if self.world.time < getattr(self, "mp_root_until", 0.0):\n                speed *= 0.0\n'
    '            # Generic slow effect\n            if self.world.time < getattr(self, "slow_until", 0.0):\n')
rep("        if getattr(self, 'slide_until', 0.0) > self.world.time or getattr(self, '_bs_skipmove', False):\n            return\n",
    "        if getattr(self, 'slide_until', 0.0) > self.world.time or getattr(self, '_bs_skipmove', False):\n            return\n"
    "        if input_vec is not None and self.world.time < getattr(self, 'mp_glitch_until', 0.0):\n"
    "            input_vec = vec2(-input_vec[0], -input_vec[1])\n")
# 평타 = 헥스 바이트 패킷 (사각 패킷 안에 두 자리 16진수)
rep('        if getattr(self, "reaper_core", False):\n            pygame.draw.circle(surf, (245,245,255), (cx, cy), self.radius + 2)\n',
    '        if getattr(self, "mp_hex", None):\n'
    '            pygame.draw.rect(surf, (10, 40, 26), (cx - 12, cy - 9, 24, 18), border_radius=3)\n'
    '            pygame.draw.rect(surf, col, (cx - 12, cy - 9, 24, 18), 2, border_radius=3)\n'
    '            try:\n'
    '                _w = self.owner.world\n'
    '                _hs = _w.get_cached_text(self.mp_hex, col, _w.get_font(13, True))\n'
    '                surf.blit(_hs, (cx - _hs.get_width() // 2, cy - _hs.get_height() // 2))\n'
    '            except Exception:\n'
    '                pass\n'
    '            return\n'
    '        if getattr(self, "mp_ptr", False):\n'
    '            pygame.draw.polygon(surf, col, [(cx, cy - 13), (cx + 13, cy), (cx, cy + 13), (cx - 13, cy)])\n'
    '            pygame.draw.polygon(surf, (20, 40, 60), [(cx, cy - 7), (cx + 7, cy), (cx, cy + 7), (cx - 7, cy)])\n'
    '        if getattr(self, "reaper_core", False):\n            pygame.draw.circle(surf, (245,245,255), (cx, cy), self.radius + 2)\n')
rep('        if self.alive and self.archetype == "rainbowking":\n',
    '        if self.alive and self.archetype == "memory_patcher":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            _wd = self.world\n'
    '            pygame.draw.circle(surf, (24, 30, 40), (x, y), r + 5)\n'
    '            pygame.draw.circle(surf, (46, 54, 70), (x, y), r)\n'
    '            pygame.draw.arc(surf, (70, 230, 150), (x - r - 5, y - r - 5, 2 * r + 10, 2 * r + 10), 0.4, 2.74, 3)\n'
    '            pygame.draw.ellipse(surf, (14, 18, 26), (x - int(r * 0.72), y - int(r * 0.5), int(r * 1.44), int(r * 1.05)))\n'
    '            _vh = max(5, int(r * 0.3))\n'
    '            pygame.draw.rect(surf, (40, 255, 150), (x - int(r * 0.64), y - int(r * 0.24), int(r * 1.28), _vh), border_radius=3)\n'
    '            _bits = "0110100111"\n'
    '            _o = int(_now * 10) % 10\n'
    '            _bt = _wd.get_cached_text((_bits[_o:] + _bits[:_o])[:5], (8, 70, 34), _wd.get_font(max(9, _vh), True))\n'
    '            surf.blit(_bt, (x - _bt.get_width() // 2, y - int(r * 0.24) + _vh // 2 - _bt.get_height() // 2))\n'
    '            pygame.draw.rect(surf, (28, 36, 46), (x - int(r * 0.6), y + int(r * 0.42), int(r * 1.2), int(r * 0.38)), border_radius=3)\n'
    '            pygame.draw.line(surf, (70, 230, 150), (x - int(r * 0.48), y + int(r * 0.6)), (x + int(r * 0.48), y + int(r * 0.6)), 2)\n'
    '            _gf = _wd.get_font(13, True)\n'
    '            for _k, _g in enumerate(("0x", "FF", "7F", "&p")):\n'
    '                _an = _now * 1.6 + _k * 1.5708\n'
    '                _gs = _wd.get_cached_text(_g, (90, 255, 170), _gf)\n'
    '                surf.blit(_gs, (int(x + math.cos(_an) * (r + 18)) - _gs.get_width() // 2, int(y + math.sin(_an) * (r + 14)) - _gs.get_height() // 2))\n'
    '        if self.alive and self.archetype == "rainbowking":\n')

# 메모리패쳐가 상대에게 남긴 표시: 몸통·체력바 위에 오게 월드 오버레이로 그림
rep("        self.draw_reze_marks()\n", "        self.draw_reze_marks()\n        self.draw_mp_marks()\n")
rep("    def draw_reze_marks(self):\n", """    def draw_mp_marks(self):
        sc = self.screen
        _now = self.time
        for _e in self.players:
            if not _e.alive:
                continue
            _ow = getattr(_e, "mp_cnt_owner", None)
            _c = getattr(_e, "mp_cnt", 0)
            _rt = _now < getattr(_e, "mp_root_until", 0.0)
            _gl = _now < getattr(_e, "mp_glitch_until", 0.0)
            if not (_rt or _gl or (_ow is not None and _c > 0)):
                continue
            ex, ey, er = int(_e.pos.x), int(_e.pos.y), int(_e.radius)
            if _ow is not None and _c > 0 and getattr(_ow, "alive", False):
                _ct = self.get_cached_text("0x%02X" % min(0xFF, _c * 0x40), (120, 255, 170), self.get_font(16, True))
                _bw = _ct.get_width() + 12
                bx, by = ex - _bw // 2, ey - er - 92
                pygame.draw.rect(sc, (12, 26, 18), (bx, by, _bw, _ct.get_height() + 10), border_radius=5)
                pygame.draw.rect(sc, (70, 230, 150), (bx, by, _bw, _ct.get_height() + 10), 2, border_radius=5)
                sc.blit(_ct, (bx + 6, by + 1))
                _sw = (_bw - 6) // 4
                for _k in range(4):
                    pygame.draw.rect(sc, (90, 255, 160) if _k < _c else (40, 70, 55), (bx + 3 + _k * _sw, by + _ct.get_height() + 3, max(2, _sw - 2), 4))
            if _rt:
                _q = er + 10
                for _sx, _sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    _cx2, _cy2 = ex + _sx * _q, ey + _sy * _q
                    pygame.draw.line(sc, (150, 235, 255), (_cx2, _cy2), (_cx2 - _sx * 14, _cy2), 4)
                    pygame.draw.line(sc, (150, 235, 255), (_cx2, _cy2), (_cx2, _cy2 - _sy * 14), 4)
                pygame.draw.rect(sc, (150, 235, 255), (ex - 9, ey - 8, 18, 14), border_radius=3)
                pygame.draw.arc(sc, (150, 235, 255), (ex - 7, ey - 19, 14, 18), 0, 3.1416, 3)
            if _gl:
                _j = int(_now * 40) % 3
                for _k, _cl in enumerate(((255, 60, 90), (60, 255, 140), (80, 140, 255))):
                    _off = (_k - 1) * 8 + (_j - 1) * 3
                    pygame.draw.rect(sc, _cl, (ex - er + _off, ey - er // 2 + _k * 10, 2 * er, 4))
                _gt = self.get_cached_text("SEGFAULT", (255, 90, 120), self.get_font(14, True))
                sc.blit(_gt, (ex - _gt.get_width() // 2, ey + er + 4))

    def draw_reze_marks(self):
""")


# ================= 70. 밸패 (치터·탱커·불꽃병·리기어드·히트맨·수호자·춘람·절망·마키마) =================
_V74_SRC = r'''
_V74S = {   # 체력, 평타, 공속, 이속, Q쿨, E쿨 (None = 그대로)
    'cheater': (1300, None, None, None, None, None),
    'ember': (2000, None, None, None, None, None),
    'tank': (2400, None, None, None, 9.0, 11.0),
    'reguard': (1600, 140, None, None, None, None),
    'hitman': (None, None, 0.55, None, None, None),
    'guardian': (2600, None, None, 190, 9.0, 12.0),
    'chunram': (1500, 120, None, None, None, None),
    'despair': (None, None, None, 210, None, None),
    'makima': (None, None, None, 190, 9.0, None),
}


def _v74_stats(p):
    s = _V74S.get(p.archetype)
    if s is None:
        return
    hp, dm, fr, sp, qc, ec = s
    if not getattr(p, '_v74_ok', False) or (hp and p.max_hp != hp):
        p._v74_ok = True
        if hp and p.max_hp != hp:
            r = p.hp / max(1, p.max_hp)
            p.max_hp = hp
            p.hp = max(1, hp * r)
        if dm:
            p.damage = dm
        if fr:
            p.fire_rate = fr
        if sp:
            p.speed = sp
    for sk, c in ((getattr(p, 'skill_q', None), qc), (getattr(p, 'skill_e', None), ec)):
        if c and sk is not None:
            sk.cooldown = c


def _v74_foes(p):
    return [e for e in p.world.players if e.alive and e.team != p.team and e.archetype not in ('heist_safe', 'zeropang_summon')]


def _v74_tick(p, dt):
    w = p.world
    now = w.time
    _v74_stats(p)
    a = p.archetype
    # 절망 '희망 상실': 받는 회복 절반
    if now < getattr(p, '_v74_hcut', 0.0):
        lh = getattr(p, '_v74_lhp', p.hp)
        if p.hp > lh:
            p.hp = lh + (p.hp - lh) * 0.5
    p._v74_lhp = p.hp
    # 불꽃병 '번지는 불': 화상 2.5초 유지되면 바닥에 불길
    by = getattr(p, '_v74_burn_by', None)
    if by is not None:
        if now < getattr(p, 'burn_until', 0.0):
            if now - getattr(p, '_v74_burn_t', now) >= 2.5:
                p._v74_burn_t = now
                w.hazards.append([p.pos.copy(), 110.0, by.damage * 0.35, by.team, 3.5, (255, 120, 40), 0])
                fl = getattr(by, '_v74_fires', [])
                fl.append((p.pos.copy(), now + 3.5))
                by._v74_fires = [f for f in fl if f[1] > now][-6:]
                w.damage_texts.append([p.pos.copy() + vec2(0, -40), '불이 번진다!', (255, 150, 60), 0.7])
        else:
            p._v74_burn_by = None
    if a == 'ember':
        for f in getattr(p, '_v74_fires', []):
            if f[1] > now and (p.pos - f[0]).length() < 120:
                p.speed_boost_until = max(getattr(p, 'speed_boost_until', 0.0), now + 0.15)
                break
    elif a == 'cheater':
        fo = _v74_foes(p)
        if fo:
            for b in w.bullets:
                if b.alive and b.owner is p and getattr(b, '_v74_home', False) and b.vel.length_squared() > 1:
                    tg = min(fo, key=lambda e: (e.pos - b.pos).length_squared())
                    want = tg.pos - b.pos
                    if want.length_squared() < 1 or want.length() > 520:
                        continue
                    sp = b.vel.length()
                    ang = math.atan2(b.vel.y, b.vel.x)
                    dd = (math.atan2(want.y, want.x) - ang + math.pi) % (2 * math.pi) - math.pi
                    mx = 2.4 * dt
                    ang += max(-mx, min(mx, dd))
                    b.vel = vec2(math.cos(ang), math.sin(ang)) * sp
    elif a == 'hitman':
        for b in w.bullets:
            if b.owner is p and getattr(b, 'hm_headshot', False) and not getattr(b, '_v74_b', False):
                b._v74_b = True
                b.damage *= 1.0 + 0.3 * getattr(p, '_v74_ct', 0)
                p._v74_hs = b
        hs = getattr(p, '_v74_hs', None)
        if hs is not None and not hs.alive:
            if not getattr(hs, '_v74_hit', False):
                p._v74_ct = 0
            p._v74_hs = None
    elif a == 'guardian':
        sc = getattr(p, '_v74_sanc', None)
        if sc is not None and now < sc[1]:
            if (p.pos - sc[0]).length() < 210:
                p.hp = min(p.max_hp, p.hp + p.max_hp * 0.05 * dt)
            for b in w.bullets:
                if b.alive and b.owner is not None and b.owner.team != p.team and not getattr(b, '_v74_sl', False) and (b.pos - sc[0]).length() < 210:
                    b._v74_sl = True
                    b.vel = b.vel * 0.7
    elif a == 'tank':
        if now - getattr(p, '_v74_arm_t', 0.0) > 3.0:
            p._v74_arm = 0


def _v74_pre_hit(b, p):
    # 리기어드 '역학 반사': 척력 방패 중 들어온 탄을 되튕김
    o = b.owner
    if p.archetype == 'reguard' and o is not None and o.team != p.team and p.world.time < getattr(p, 'shield_until', 0.0) and not getattr(b, 'explosive', False):
        b.owner = p
        b.vel = b.vel * -1
        b.origin = b.pos.copy()
        b.hit_targets = set()
        b.color_override = (0, 255, 255)
        p._v74_refl = min(12, getattr(p, '_v74_refl', 0) + 1)
        p.world.damage_texts.append([p.pos.copy() + vec2(0, -40), '반사!', (0, 255, 255), 0.5])
        return True
    return False


def _v74_dmg(b, p, dmg):
    o = b.owner
    if o is None:
        return dmg
    now = p.world.time
    a = o.archetype
    if a == 'hitman' and getattr(b, 'hm_headshot', False):
        b._v74_hit = True
        if p.hp < p.max_hp * 0.25 and p.archetype != 'heist_safe':
            dmg *= 2.0
            p.world.damage_texts.append([p.pos.copy() + vec2(0, -52), '처형!', (255, 60, 60), 0.9])
        o._v74_ct = min(3, getattr(o, '_v74_ct', 0) + 1)
        q = getattr(o, 'skill_q', None)
        if q is not None and q.ready_at > now:
            q.ready_at = now + (q.ready_at - now) * 0.5
        p.world.damage_texts.append([o.pos.copy() + vec2(0, -46), '연속 계약 x%d' % o._v74_ct, (255, 120, 120), 0.8])
    elif a == 'ember' and getattr(b, '_v74_ember', False) and p.archetype != 'heist_safe':
        p.burn_dps_stack = max(getattr(p, 'burn_dps_stack', 0.0), o.damage * 0.4)
        if now >= getattr(p, 'burn_until', 0.0):
            p._v74_burn_t = now
        p.burn_until = max(getattr(p, 'burn_until', 0.0), now + 2.5)
        p._v74_burn_by = o
    elif a == 'despair' and getattr(b, '_v74_hope', False):
        if now >= getattr(p, '_v74_hcut', 0.0):
            p.world.damage_texts.append([p.pos.copy() + vec2(0, -40), '희망 상실', (140, 60, 200), 0.7])
        p._v74_hcut = now + 2.0
    elif a == 'chunram' and getattr(b, '_v74_cr', False) and p.archetype not in ('heist_safe',) and not getattr(p, 'is_boss', False):
        p._v74_wind = getattr(p, '_v74_wind', 0) + 1
        if p._v74_wind >= 5:
            p._v74_wind = 0
            p.frozen_until = max(getattr(p, 'frozen_until', 0.0), now + 0.6)
            p.world.skill_fx.append([p.pos.copy(), 0.0, 70.0, (170, 240, 230), 0.4])
            p.world.damage_texts.append([p.pos.copy() + vec2(0, -46), '회오리!', (170, 240, 230), 0.8])
    return dmg


_Player_take_v74 = Player.take_damage


def _v74_take(self, dmg, attacker):
    w = self.world
    now = w.time
    if getattr(self, '_v74_in', False) or dmg <= 0:
        return _Player_take_v74(self, dmg, attacker)
    a = self.archetype
    foe = attacker is not None and getattr(attacker, 'team', None) not in (None, self.team)
    if a == 'cheater' and foe and dmg >= 40 and now >= getattr(self, '_v74_dg', 0.0):
        self._v74_dg = now + 6.0
        w.damage_texts.append([self.pos.copy() + vec2(0, -46), 'MISS (핵 회피)', (120, 255, 120), 0.8])
        return 0.0
    if a == 'tank' and foe:
        st = getattr(self, '_v74_arm', 0)
        dmg *= 1.0 - 0.03 * st
        self._v74_arm = min(10, st + 1)
        self._v74_arm_t = now
        if now < getattr(attacker, 'tank_taunt_until', 0.0) and getattr(attacker, 'alive', False):
            attacker._v74_in = True
            try:
                _Player_take_v74(attacker, dmg * 0.3, self)
            finally:
                attacker._v74_in = False
    if a == 'makima' and foe:
        for e in w.players:
            if e.alive and getattr(e, '_v74_obey_by', None) is self and now < getattr(e, '_v74_obey_until', 0.0):
                sh = dmg * 0.5
                dmg -= sh
                e._v74_in = True
                try:
                    _Player_take_v74(e, sh, self)
                finally:
                    e._v74_in = False
                break
    hp0 = self.hp
    r = _Player_take_v74(self, dmg, attacker)
    lost = max(0.0, hp0 - self.hp)
    if lost > 0 and foe:
        for d in w.players:
            if d.alive and d.archetype == 'despair' and d.team != self.team:
                ab = getattr(d, '_v74_abyss', None)
                if ab is not None and now < ab[1] and (self.pos - ab[0]).length() < 320 + self.radius:
                    d.hp = min(d.max_hp, d.hp + lost * 0.2)
    return r


Player.take_damage = _v74_take

_Skill_use_v74 = Skill._use_internal


def _v74_use(self, user, t, bullets, aim_dir):
    a = user.archetype
    mode = getattr(self, 'mode', 'q')
    w = user.world
    now = w.time
    rdy = self.ready_at
    if a == 'ember' and mode == 'e':
        bt = [e for e in _v74_foes(user) if now < getattr(e, 'burn_until', 0.0)]
        if bt:
            tg = min(bt, key=lambda e: (e.pos - user.pos).length_squared())
            if (tg.pos - user.pos).length_squared() > 1:
                aim_dir = tg.pos - user.pos
    fo = _v74_foes(user)
    hp0 = {id(e): e.hp for e in fo}
    nb0 = len(bullets)
    r = _Skill_use_v74(self, user, t, bullets, aim_dir)
    if self.ready_at == rdy:
        return r       # 실제로 안 쓰임
    hit = [e for e in fo if e.hp < hp0.get(id(e), e.hp)]
    if a == 'guardian' and mode == 'q':
        d = aim_dir.normalize() if aim_dir.length_squared() > 0 else vec2(1, 0)
        user._v74_sanc = (user.pos - d * 70, now + 5.0)
        w.skill_fx.append([user.pos - d * 70, 0.0, 210.0, (255, 230, 150), 0.6])
        w.damage_texts.append([user.pos.copy() + vec2(0, -50), '성역!', (255, 230, 150), 0.9])
    elif a == 'guardian' and mode == 'e':
        sc = getattr(user, '_v74_sanc', None)
        if sc is not None and now < sc[1] and (user.pos - sc[0]).length() < 210:
            for b in bullets[nb0:]:
                if getattr(b, 'max_dist', None):
                    b.max_dist *= 2.0
    elif a == 'reguard' and mode == 'e':
        n = getattr(user, '_v74_refl', 0)
        if n:
            user._v74_refl = 0
            for e in fo:
                if (e.pos - user.pos).length() < 300 + e.radius:
                    e.take_damage(user.damage * 0.6 * n, user)
            w.skill_fx.append([user.pos.copy(), 0.0, 300.0, (0, 255, 255), 0.5])
            w.damage_texts.append([user.pos.copy() + vec2(0, -50), '반사 %d발 폭발!' % n, (0, 255, 255), 0.9])
    elif a == 'chunram' and mode == 'e':
        w.hazards.append([user.pos.copy(), 180.0, user.damage * 0.6, user.team, 3.0, (170, 240, 230), 4])
    elif a == 'despair':
        if mode == 'e':
            user._v74_abyss = (user.pos.copy(), now + 5.0)
        else:
            for b in bullets[nb0:]:
                b._v74_hope = True
            for e in hit:
                e._v74_hcut = now + 2.0
                w.damage_texts.append([e.pos.copy() + vec2(0, -40), '희망 상실', (140, 60, 200), 0.7])
    elif a == 'makima':
        if mode == 'q':
            for e in hit:
                e._v74_obey_by = user
                e._v74_obey_until = now + 3.0
                w.damage_texts.append([e.pos.copy() + vec2(0, -54), '복종', (255, 60, 60), 0.9])
        else:
            for e in hit:
                if getattr(e, '_v74_obey_by', None) is user and now < getattr(e, '_v74_obey_until', 0.0):
                    e._v74_in = True
                    try:
                        _Player_take_v74(e, hp0[id(e)] - e.hp, user)
                    finally:
                        e._v74_in = False
                    if getattr(user, 'skill_q', None) is not None:
                        user.skill_q.ready_at = now
                    w.damage_texts.append([e.pos.copy() + vec2(0, -54), '빵!! x2', (255, 60, 60), 0.9])
    return r


Skill._use_internal = _v74_use

_Player_fire_v74 = Player.fire


def _v74_fire(self, t, aim_dir):
    nf = self.next_fire
    w = self.world
    n0 = len(w.bullets)
    _Player_fire_v74(self, t, aim_dir)
    if self.next_fire == nf:
        return
    a = self.archetype
    nb = w.bullets[n0:]
    if a == 'cheater':
        for b in nb:
            b._v74_home = True
    elif a == 'chunram':
        for b in nb:
            b._v74_cr = True
    elif a == 'ember' and nb:
        # 불꽃 난사: 원래 탄 대신 폭죽처럼 터지는 불씨 5발
        b0 = nb[0]
        for b in nb:
            b.alive = False
        k = getattr(self, '_v74_es', 0) + 1
        self._v74_es = k
        sp0 = b0.vel.length()
        cols = ((255, 90, 40), (255, 170, 50), (255, 230, 90), (255, 120, 200), (255, 200, 120))
        for i in range(7):
            sg = (i - 3) * 0.1 + ((k * 7 + i * 3) % 5 - 2) * 0.02
            c, s = math.cos(sg), math.sin(sg)
            v = vec2(b0.vel.x * c - b0.vel.y * s, b0.vel.x * s + b0.vel.y * c) * (0.85 + ((k + i) % 4) * 0.08)
            e = Bullet(self, b0.pos.copy(), v, self.damage * 0.45, radius=9, explosive=True, max_dist=self.range * (0.85 + ((k + i * 2) % 3) * 0.08))
            e.explosion_radius = 60.0
            e.explosion_damage = self.damage * 0.25
            e.color_override = cols[(k + i) % 5]
            e._v74_ember = True
            w.bullets.append(e)


Player.fire = _v74_fire
'''
rep("def _bs_pro_target(self, target, enemies):", _V74_SRC + "\n\ndef _bs_pro_target(self, target, enemies):")
rep("        if input_vec is not None and self.world.time < getattr(self, 'mp_glitch_until', 0.0):\n",
    "        try:\n            _v74_tick(self, dt)\n        except Exception:\n            pass\n"
    "        if input_vec is not None and self.world.time < getattr(self, 'mp_glitch_until', 0.0):\n")
rep("                # 빌런 패시브 '안티 에임'",
    "                if _v74_pre_hit(self, p):\n                    continue\n                # 빌런 패시브 '안티 에임'")
rep("                if getattr(self, 'mp_pkt', False) and self.owner is not None and self.owner.alive and hasattr(self.owner, '_mp_hit'):\n",
    "                dmg = _v74_dmg(self, p, dmg)\n"
    "                if getattr(self, 'mp_pkt', False) and self.owner is not None and self.owner.alive and hasattr(self.owner, '_mp_hit'):\n")


# ================= 71. 신캐 삽티푸쓰 (삽질 · 구덩이 파기 · 생매장) =================
rep('    "memory_patcher",\n]\nBRAWLER_SKILL_NAMES', '    "memory_patcher",\n    "saptipus",\n]\nBRAWLER_SKILL_NAMES')
rep('    "memory_patcher": {"Q": "변수 고정", "E": "값 덮어쓰기", "DASH": "포인터 점프"},',
    '    "memory_patcher": {"Q": "변수 고정", "E": "값 덮어쓰기", "DASH": "포인터 점프"},\n    "saptipus": {"Q": "구덩이 파기", "E": "생매장", "DASH": "땅굴 파기"},')
rep('    "memory_patcher": "메모리패쳐",\n', '    "memory_patcher": "메모리패쳐",\n    "saptipus": "삽티푸쓰",\n')
rep('    "memory_patcher": "controller",\n', '    "memory_patcher": "controller",\n    "saptipus": "fighter",\n')
rep('    "memory_patcher": "fighter",\n', '    "memory_patcher": "fighter",\n    "saptipus": "fighter",\n')
rep('    "memory_patcher": (2250, 130, 0.42, 430, 228),', '    "memory_patcher": (2250, 130, 0.42, 430, 228),\n    "saptipus": (2400, 120, 0.5, 360, 230),')
rep('        elif self.archetype == "memory_patcher":\n            self.max_hp = 2250\n',
    '        elif self.archetype == "saptipus":\n            self.max_hp = 2400\n            self.speed = 230\n            self.damage = 120\n            self.fire_rate = 0.5\n            self.range = 360\n            self.bullet_speed = 820\n'
    '        elif self.archetype == "memory_patcher":\n            self.max_hp = 2250\n')
rep('        if self.archetype == "memory_patcher":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "saptipus":\n            self.skill_q = Skill(8.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(11.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "memory_patcher":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'memory_patcher':\n            if not self.can_use(t):\n                return\n",
    "        if a == 'saptipus':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            user._aim_d = d\n"
    "            if mode == 'q':\n"
    "                L = min(320.0, max(80.0, aim_dir.length())) if aim_dir.length_squared() > 0 else 220.0\n"
    "                pp = user.pos + d * L\n"
    "                gx, gy = int(pp.x // TILE), int(pp.y // TILE)\n"
    "                if w.grid.blocked(gx, gy):\n                    pp = user.pos + d * 60\n"
    "                pits = [x for x in getattr(w, 'sp_pits', []) if x[2] is not user or x[1] > w.time]\n"
    "                mine = [x for x in pits if x[2] is user]\n"
    "                if len(mine) >= 2:\n                    pits.remove(mine[0])\n"
    "                pits.append([pp, w.time + 7.0, user, w.time + 0.5])\n"
    "                w.sp_pits = pits\n"
    "                w.damage_texts.append([pp.copy() + vec2(0, -30), '삽질 삽질...', (200, 160, 100), 0.8])\n"
    "            else:\n"
    "                user.sp_dash_until = w.time + 0.3\n                user.sp_dash_dir = d\n                user.sp_dash_done = False\n"
    "                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 0.3)\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '생매장!', (200, 150, 90), 0.8])\n"
    "            return\n"
    "        if a == 'memory_patcher':\n            if not self.can_use(t):\n                return\n")
rep("        elif self.archetype == 'memory_patcher':\n            self._mp_tick(dt)\n",
    "        elif self.archetype == 'saptipus':\n            self._sp_tick(dt)\n        elif self.archetype == 'memory_patcher':\n            self._mp_tick(dt)\n")
rep("    def _mp_tick(self, dt):\n", r'''    def _sp_bury(self, e, big):
        w = self.world
        now = w.time
        dur = 2.0 if big else 1.2
        e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + dur * 0.6)
        e.mp_root_until = max(getattr(e, 'mp_root_until', 0.0), now + dur)
        e.sp_buried_until = now + dur
        e.take_damage(self.damage * (3.2 if big else 1.6), self)
        w.skill_fx.append([e.pos.copy(), 0.0, 80.0, (150, 110, 60), 0.4])
        w.damage_texts.append([e.pos.copy() + vec2(0, -48), '구덩이 콤보! 생매장' if big else '파묻힘!', (220, 170, 100), 1.0])
        if hasattr(w, 'trigger_shake'):
            w.trigger_shake(7 if big else 4, 0.2)

    def _sp_tick(self, dt):
        w = self.world
        now = w.time
        pits = getattr(w, 'sp_pits', [])
        for pt in list(pits):
            if pt[2] is not self:
                continue
            if now >= pt[1]:
                pits.remove(pt)
                continue
            if now < pt[3]:
                continue
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype not in ('heist_safe',) and not getattr(e, 'is_boss', False) and (e.pos - pt[0]).length() < 80 + e.radius * 0.5 and now >= getattr(e, 'sp_fall_cd', 0.0):
                    e.sp_fall_cd = now + 2.5
                    e.sp_inpit_until = now + 1.2
                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.8)
                    e.take_damage(self.damage * 1.2, self)
                    w.damage_texts.append([e.pos.copy() + vec2(0, -44), '쿵! 구덩이', (200, 160, 100), 0.9])
                    if pt in pits:
                        pits.remove(pt)
                    break
        if now < getattr(self, 'sp_dash_until', 0.0):
            self.knockback_dir = self.sp_dash_dir
            self.knockback_speed = 1150.0
            self.knockback_until = now + 0.08
            if not self.sp_dash_done:
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < self.radius + e.radius + 26:
                        self.sp_dash_done = True
                        self._sp_bury(e, now < getattr(e, 'sp_inpit_until', 0.0) or any(pp[2] is self and (e.pos - pp[0]).length() < 95 for pp in pits))
                        self.sp_dash_until = now
                        break
        # 패시브 삽질 근성: 체력 40% 아래면 흙 갑옷 (받는 피해 감소는 흙 소모)
        if self.hp < self.max_hp * 0.4 and now >= getattr(self, 'sp_armor_cd', 0.0):
            self.sp_armor_cd = now + 14.0
            self.shield = max(getattr(self, 'shield', 0.0), self.max_hp * 0.2)
            w.damage_texts.append([self.pos.copy() + vec2(0, -50), '흙 갑옷!', (190, 150, 90), 0.9])

    def _mp_tick(self, dt):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'memory_patcher':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'saptipus':\n"
    "            _bl0 = list(self.world.bullets[_nb0:])\n"
    "            for _b in _bl0:\n"
    "                _b.alive = False\n"
    "            if _bl0:\n"
    "                _b0 = _bl0[0]\n"
    "                for _sg in (-0.16, 0.0, 0.16):\n"
    "                    _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                    _v2 = vec2(_b0.vel.x * _c - _b0.vel.y * _s, _b0.vel.x * _s + _b0.vel.y * _c)\n"
    "                    _nbu = Bullet(self, _b0.pos.copy(), _v2, self.damage * 0.5, radius=11, max_dist=self.range)\n"
    "                    _nbu.color_override = (150, 105, 60)\n"
    "                    _nbu.sp_dirt = True\n"
    "                    self.world.bullets.append(_nbu)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'memory_patcher':\n")
rep("    elif a == 'despair' and getattr(b, '_v74_hope', False):\n",
    "    elif a == 'saptipus' and getattr(b, 'sp_dirt', False) and p.archetype != 'heist_safe':\n"
    "        p.slow_until = max(getattr(p, 'slow_until', 0.0), now + 0.8)\n"
    "        p.slow_amount = max(getattr(p, 'slow_amount', 0.0) if now < getattr(p, 'slow_until', 0.0) else 0.0, 0.2)\n"
    "        q = getattr(o, 'skill_q', None)\n"
    "        if q is not None and q.ready_at > now:\n            q.ready_at -= 0.25\n"
    "    elif a == 'despair' and getattr(b, '_v74_hope', False):\n")
rep('        if self.alive and self.archetype == "memory_patcher":\n',
    '        if self.alive and self.archetype == "saptipus":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            for _pt in getattr(self.world, "sp_pits", []):\n'
    '                if _pt[2] is self and _now < _pt[1]:\n'
    '                    _px, _py = int(_pt[0].x), int(_pt[0].y)\n'
    '                    _rdy = _now >= _pt[3]\n'
    '                    pygame.draw.ellipse(surf, (60, 40, 25) if _rdy else (110, 80, 50), (_px - 80, _py - 40, 160, 80))\n'
    '                    pygame.draw.ellipse(surf, (25, 15, 10), (_px - 60, _py - 28, 120, 56))\n'
    '                    pygame.draw.ellipse(surf, (140, 100, 60), (_px - 80, _py - 40, 160, 80), 3)\n'
    '            pygame.draw.circle(surf, (120, 85, 50), (x, y), r + 3)\n'
    '            pygame.draw.circle(surf, (230, 200, 160), (x, y), r)\n'
    '            pygame.draw.ellipse(surf, (200, 170, 40), (x - r - 4, y - r - 6, 2 * r + 8, r))\n'
    '            pygame.draw.rect(surf, (200, 170, 40), (x - int(r * 0.55), y - r - 14, int(r * 1.1), 12), border_radius=4)\n'
    '            for _sx in (-1, 1):\n'
    '                pygame.draw.circle(surf, (40, 30, 20), (x + _sx * int(r * 0.35), y + 2), 3)\n'
    '            pygame.draw.arc(surf, (120, 60, 40), (x - 7, y + 5, 14, 9), 3.4, 6.0, 2)\n'
    '            _ad = getattr(self, "_aim_d", None) or vec2(1, 0)\n'
    '            _sw = math.sin(_now * 9) * 0.35\n'
    '            _ca, _sa = math.cos(_sw), math.sin(_sw)\n'
    '            _dv = vec2(_ad.x * _ca - _ad.y * _sa, _ad.x * _sa + _ad.y * _ca)\n'
    '            _h0 = (x + int(_dv.x * (r - 4)), y + int(_dv.y * (r - 4)))\n'
    '            _h1 = (x + int(_dv.x * (r + 30)), y + int(_dv.y * (r + 30)))\n'
    '            pygame.draw.line(surf, (130, 90, 50), _h0, _h1, 5)\n'
    '            _pv = vec2(-_dv.y, _dv.x)\n'
    '            pygame.draw.polygon(surf, (175, 180, 190), [(_h1[0] + int(_pv.x * 10), _h1[1] + int(_pv.y * 10)), (_h1[0] - int(_pv.x * 10), _h1[1] - int(_pv.y * 10)), (_h1[0] + int(_dv.x * 18), _h1[1] + int(_dv.y * 18))])\n'
    '        if self.alive and self.archetype == "memory_patcher":\n')

# ================= 72. 신캐 마르쿠스 (혁명가 · 시민 방패 · 호외 돌진 · 선동) =================
rep('    "saptipus",\n]\nBRAWLER_SKILL_NAMES', '    "saptipus",\n    "marcus",\n]\nBRAWLER_SKILL_NAMES')
rep('    "saptipus": {"Q": "구덩이 파기", "E": "생매장", "DASH": "땅굴 파기"},',
    '    "saptipus": {"Q": "구덩이 파기", "E": "생매장", "DASH": "땅굴 파기"},\n    "marcus": {"Q": "시민 방패", "E": "호외 돌진", "DASH": "전단지 질주"},')
rep('    "saptipus": "삽티푸쓰",\n', '    "saptipus": "삽티푸쓰",\n    "marcus": "마르쿠스",\n')
rep('    "memory_patcher": "controller",\n    "saptipus": "fighter",\n',
    '    "memory_patcher": "controller",\n    "saptipus": "fighter",\n    "marcus": "fighter",\n')
rep('    "memory_patcher": "fighter",\n    "saptipus": "fighter",\n',
    '    "memory_patcher": "fighter",\n    "saptipus": "fighter",\n    "marcus": "fighter",\n')
rep('    "saptipus": (2400, 120, 0.5, 360, 230),', '    "saptipus": (2400, 120, 0.5, 360, 230),\n    "marcus": (2200, 115, 0.42, 400, 225),')
rep('        elif self.archetype == "saptipus":\n            self.max_hp = 2400\n',
    '        elif self.archetype == "marcus":\n            self.max_hp = 2200\n            self.speed = 225\n            self.damage = 115\n            self.fire_rate = 0.42\n            self.range = 400\n            self.bullet_speed = 800\n'
    '        elif self.archetype == "saptipus":\n            self.max_hp = 2400\n')
rep('        if self.archetype == "saptipus":\n            self.skill_q = Skill(8.0)',
    '        if self.archetype == "marcus":\n            self.skill_q = Skill(8.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(10.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "saptipus":\n            self.skill_q = Skill(8.0)')
rep("        if a == 'saptipus':\n", r'''        if a == 'marcus':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            if mode == 'q':
                user.shield = max(getattr(user, 'shield', 0.0), user.max_hp * 0.25)
                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '시민 방패!', (120, 170, 255), 0.9])
            else:
                d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
                user._aim_d = d
                user.mc_dash_until = w.time + 0.35
                user.mc_dash_dir = d
                user.mc_dash_done = False
                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 0.35)
                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '호외!!', (255, 90, 90), 0.8])
            return
        if a == 'saptipus':
''')
rep("        elif self.archetype == 'saptipus':\n            self._sp_tick(dt)\n",
    "        elif self.archetype == 'marcus':\n            self._mc_tick(dt)\n        elif self.archetype == 'saptipus':\n            self._sp_tick(dt)\n")
rep("    def _sp_bury(self, e, big):\n", r'''    def _mc_tick(self, dt):
        w = self.world
        now = w.time
        if now < getattr(self, 'mc_dash_until', 0.0):
            self.knockback_dir = self.mc_dash_dir
            self.knockback_speed = 1000.0
            self.knockback_until = now + 0.08
            if not self.mc_dash_done:
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < self.radius + e.radius + 24:
                        self.mc_dash_done = True
                        e.mc_mark_until = now + 4.0
                        e.take_damage(self.damage * 0.6, self)
                        w.skill_fx.append([e.pos.copy(), 0.0, 70.0, (255, 90, 90), 0.35])
                        w.damage_texts.append([e.pos.copy() + vec2(0, -48), '호외! 표적', (255, 120, 120), 1.0])
                        self.mc_dash_until = now
                        break

    def _sp_bury(self, e, big):
''')
rep('        if self.alive and self.archetype == "saptipus":\n', r'''        if self.alive and self.archetype == "marcus":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            pygame.draw.circle(surf, (30, 45, 90), (x, y), r + 3)
            pygame.draw.circle(surf, (235, 205, 175), (x, y), r)
            pygame.draw.ellipse(surf, (25, 30, 40), (x - r, y - r - 2, 2 * r, r))
            pygame.draw.line(surf, (200, 40, 50), (x - r + 4, y + 2), (x + r - 4, y + 2), 4)
            for _sx in (-1, 1):
                pygame.draw.circle(surf, (40, 30, 25), (x + _sx * int(r * 0.35), y - 1), 3)
            _ad = getattr(self, "_aim_d", None) or vec2(1, 0)
            _h0 = (x + int(_ad.x * (r - 2)), y + int(_ad.y * (r - 2)))
            _h1 = (x + int(_ad.x * (r + 16)), y + int(_ad.y * (r + 16)))
            pygame.draw.line(surf, (60, 60, 70), _h0, _h1, 2)
            pygame.draw.rect(surf, (245, 240, 220), (_h1[0] - 9, _h1[1] - 6, 18, 12))
        if self.alive and self.archetype == "saptipus":
''')

rep("Player.take_damage = _v74_take\n", r'''Player.take_damage = _v74_take
# 마르쿠스 피격 보정: 호외 표적은 받는 피해 +30%, 마르쿠스는 표적을 때리면 체력 4% 회복 (선동)
_mc_prev_take = Player.take_damage
def _mc_take(self, dmg, attacker):
    try:
        if attacker is not None and getattr(attacker, 'archetype', '') == 'marcus' and self.world.time < getattr(self, 'mc_mark_until', 0.0):
            dmg *= 1.3
            attacker.hp = min(attacker.max_hp, attacker.hp + attacker.max_hp * 0.04)
    except Exception:
        pass
    return _mc_prev_take(self, dmg, attacker)
Player.take_damage = _mc_take
''')

# ================= 73. 마르쿠스 개성 강화 (바리케이드 · 호외 폭탄 · 자유 아니면 죽음 · 삼색기) =================
rep('    "marcus": {"Q": "시민 방패", "E": "호외 돌진", "DASH": "전단지 질주"},',
    '    "marcus": {"Q": "바리케이드", "E": "호외 돌진", "DASH": "전단지 질주"},')
rep("                user.shield = max(getattr(user, 'shield', 0.0), user.max_hp * 0.25)\n                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '시민 방패!', (120, 170, 255), 0.9])\n",
    "                user.shield = max(getattr(user, 'shield', 0.0), user.max_hp * 0.15)\n"
    "                _d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "                bars = [x for x in getattr(w, 'mc_bars', []) if x[1] > w.time and x[2] is not user]\n"
    "                bars.append([user.pos + _d * 70, w.time + 5.0, user, _d])\n"
    "                w.mc_bars = bars\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '바리케이드를 쌓아라!', (120, 170, 255), 1.0])\n")
rep("    def _mc_tick(self, dt):\n        w = self.world\n        now = w.time\n",
    "    def _mc_tick(self, dt):\n        w = self.world\n        now = w.time\n"
    "        for _bar in getattr(w, 'mc_bars', []):\n"
    "            if _bar[2] is self and now < _bar[1]:\n"
    "                for _b in w.bullets:\n"
    "                    if _b.alive and _b.owner is not None and getattr(_b.owner, 'team', None) != self.team and (_b.pos - _bar[0]).length() < 62:\n"
    "                        _b.alive = False\n"
    "                        w.skill_fx.append([_b.pos.copy(), 0.0, 22.0, (200, 200, 220), 0.2])\n"
    "        if self.hp < self.max_hp * 0.3 and now >= getattr(self, 'mc_lib_cd', 0.0):\n"
    "            self.mc_lib_cd = now + 18.0\n"
    "            self.mc_lib_until = now + 5.0\n"
    "            self.bs_inv_until = max(getattr(self, 'bs_inv_until', 0.0), now + 1.0)\n"
    "            for _al in w.players:\n"
    "                if _al.alive and _al.team == self.team and (_al.pos - self.pos).length() < 360:\n"
    "                    _al.hp = min(_al.max_hp, _al.hp + _al.max_hp * 0.12)\n"
    "            w.damage_texts.append([self.pos.copy() + vec2(0, -56), '자유 아니면 죽음을!', (255, 220, 80), 1.3])\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(5, 0.2)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'saptipus':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'marcus':\n"
    "            self.mc_shots = getattr(self, 'mc_shots', 0) + 1\n"
    "            _lib = self.world.time < getattr(self, 'mc_lib_until', 0.0)\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.color_override = (245, 240, 220)\n"
    "                if _lib:\n                    _b.damage *= 1.4\n"
    "                if self.mc_shots % 4 == 0:\n"
    "                    _b.damage *= 1.8\n                    _b.radius = 14\n                    _b.color_override = (230, 60, 60)\n"
    "                    _b.mc_bomb = True\n"
    "            if self.mc_shots % 4 == 0:\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '호외 폭탄!', (255, 80, 80), 0.7])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'saptipus':\n")
rep("    elif a == 'saptipus' and getattr(b, 'sp_dirt', False) and p.archetype != 'heist_safe':\n",
    "    elif a == 'marcus' and getattr(b, 'mc_bomb', False) and p.archetype != 'heist_safe':\n"
    "        p.mc_mark_until = max(getattr(p, 'mc_mark_until', 0.0), now + 2.0)\n"
    "        p.slow_until = max(getattr(p, 'slow_until', 0.0), now + 0.6)\n"
    "        p.slow_amount = 0.25\n"
    "    elif a == 'saptipus' and getattr(b, 'sp_dirt', False) and p.archetype != 'heist_safe':\n")
rep('        if self.alive and self.archetype == "marcus":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n',
    '        if self.alive and self.archetype == "marcus":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            for _bar in getattr(self.world, "mc_bars", []):\n'
    '                if _bar[2] is self and _now < _bar[1]:\n'
    '                    _bx, _by = _bar[0].x, _bar[0].y\n'
    '                    _pv = vec2(-_bar[3].y, _bar[3].x)\n'
    '                    for _k in range(-2, 3):\n'
    '                        _c = (_bx + _pv.x * _k * 22, _by + _pv.y * _k * 22)\n'
    '                        pygame.draw.circle(surf, (110, 75, 45), (int(_c[0]), int(_c[1])), 14)\n'
    '                        pygame.draw.circle(surf, (70, 45, 25), (int(_c[0]), int(_c[1])), 14, 2)\n'
    '                    _fp = (int(_bx), int(_by) - 30)\n'
    '                    pygame.draw.line(surf, (60, 50, 40), (int(_bx), int(_by)), _fp, 3)\n'
    '                    for _i, _cc in enumerate(((30, 60, 170), (245, 245, 245), (210, 40, 50))):\n'
    '                        pygame.draw.rect(surf, _cc, (_fp[0] + _i * 8, _fp[1], 8, 14))\n'
    '            if _now < getattr(self, "mc_lib_until", 0.0):\n'
    '                pygame.draw.circle(surf, (255, 210, 70), (x, y), r + 10, 3)\n'
    '            pygame.draw.line(surf, (60, 50, 40), (x + r - 2, y - r + 2), (x + r + 6, y - r - 26), 3)\n'
    '            for _i, _cc in enumerate(((30, 60, 170), (245, 245, 245), (210, 40, 50))):\n'
    '                pygame.draw.rect(surf, _cc, (x + r + 6 + _i * 7, y - r - 26, 7, 12))\n')

# ================= 74. 마르쿠스 타격감·시인성 (회전 신문탄 · 호외 폭발 · 돌진 잔상 · 이각모) =================
rep("    elif a == 'marcus' and getattr(b, 'mc_bomb', False) and p.archetype != 'heist_safe':\n",
    "    elif a == 'marcus' and p.archetype != 'heist_safe' and not getattr(b, 'mc_bomb', False):\n"
    "        w = o.world\n"
    "        w.skill_fx.append([p.pos.copy(), 0.0, 34.0, (245, 240, 220), 0.18])\n"
    "        if hasattr(w, 'trigger_shake'):\n            w.trigger_shake(2, 0.06)\n"
    "    elif a == 'marcus' and getattr(b, 'mc_bomb', False) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        w.skill_fx.append([p.pos.copy(), 0.0, 120.0, (230, 60, 60), 0.35])\n"
    "        w.skill_fx.append([p.pos.copy(), 0.0, 80.0, (255, 230, 120), 0.25])\n"
    "        w.damage_texts.append([p.pos.copy() + vec2(0, -60), '쾅! 호외!!', (255, 70, 70), 1.0])\n"
    "        if hasattr(w, 'trigger_shake'):\n            w.trigger_shake(7, 0.18)\n"
    "        for _e in w.players:\n"
    "            if _e is not p and _e.alive and _e.team != o.team and _e.archetype != 'heist_safe' and (_e.pos - p.pos).length() < 120:\n"
    "                _e.take_damage(o.damage * 0.6, o)\n"
    "                _e.mc_mark_until = max(getattr(_e, 'mc_mark_until', 0.0), now + 2.0)\n")
rep("                        e.take_damage(self.damage * 0.6, self)\n                        w.skill_fx.append([e.pos.copy(), 0.0, 70.0, (255, 90, 90), 0.35])\n",
    "                        e.take_damage(self.damage * 0.6, self)\n                        w.skill_fx.append([e.pos.copy(), 0.0, 110.0, (255, 90, 90), 0.4])\n"
    "                        e.knockback_dir = self.mc_dash_dir\n                        e.knockback_speed = 700.0\n                        e.knockback_until = now + 0.15\n"
    "                        if hasattr(w, 'trigger_shake'):\n                            w.trigger_shake(8, 0.2)\n")
rep("            self.knockback_dir = self.mc_dash_dir\n            self.knockback_speed = 1000.0\n",
    "            self.knockback_dir = self.mc_dash_dir\n            self.knockback_speed = 1000.0\n"
    "            w.skill_fx.append([self.pos.copy(), 0.0, 26.0, (245, 240, 220), 0.25])\n")
rep("Bullet.draw = _bs_bullet_draw_hy\n", r'''Bullet.draw = _bs_bullet_draw_hy
_mc_bdraw_prev = Bullet.draw
def _mc_bdraw(self, surf):
    o = self.owner
    if o is not None and getattr(o, 'archetype', '') == 'marcus':
        try:
            t = o.world.time * 14 + id(self) % 7
            big = getattr(self, 'mc_bomb', False)
            s = 16 if big else 10
            ca, sa = math.cos(t), math.sin(t)
            pts = []
            for dx, dy in ((-s, -s * 0.7), (s, -s * 0.7), (s, s * 0.7), (-s, s * 0.7)):
                pts.append((int(self.pos.x + dx * ca - dy * sa), int(self.pos.y + dx * sa + dy * ca)))
            if big:
                pygame.draw.circle(surf, (255, 120, 60), (int(self.pos.x), int(self.pos.y)), s + 8, 3)
            pygame.draw.polygon(surf, (230, 60, 60) if big else (248, 244, 228), pts)
            pygame.draw.polygon(surf, (40, 40, 50), pts, 2)
            pygame.draw.line(surf, (60, 60, 70), pts[0], pts[2], 1)
            return
        except Exception:
            pass
    _mc_bdraw_prev(self, surf)
Bullet.draw = _mc_bdraw
''')
rep('            pygame.draw.circle(surf, (30, 45, 90), (x, y), r + 3)\n            pygame.draw.circle(surf, (235, 205, 175), (x, y), r)\n            pygame.draw.ellipse(surf, (25, 30, 40), (x - r, y - r - 2, 2 * r, r))\n',
    '            pygame.draw.circle(surf, (20, 40, 120), (x, y), r + 6)\n'
    '            pygame.draw.circle(surf, (210, 40, 50), (x, y), r + 6, 3)\n'
    '            pygame.draw.circle(surf, (235, 205, 175), (x, y), r)\n'
    '            pygame.draw.polygon(surf, (20, 20, 30), [(x - r - 12, y - r + 4), (x + r + 12, y - r + 4), (x, y - r - 16)])\n'
    '            pygame.draw.circle(surf, (245, 245, 245), (x, y - r - 2), 5)\n'
    '            pygame.draw.circle(surf, (30, 60, 170), (x, y - r - 2), 3)\n'
    '            pygame.draw.circle(surf, (210, 40, 50), (x, y - r - 2), 1)\n')

# ================= 75. 신캐 EXCUSEMESIR (영국 신사 · 잠시만요 · 우산 반사 · 신사의 품격) =================
rep('    "marcus",\n]\nBRAWLER_SKILL_NAMES', '    "marcus",\n    "excusemesir",\n]\nBRAWLER_SKILL_NAMES')
rep('    "marcus": {"Q": "바리케이드", "E": "호외 돌진", "DASH": "전단지 질주"},',
    '    "marcus": {"Q": "바리케이드", "E": "호외 돌진", "DASH": "전단지 질주"},\n    "excusemesir": {"Q": "잠시만요, 선생님?", "E": "우산 반사", "DASH": "정중한 비켜섬"},')
rep('    "marcus": "마르쿠스",\n', '    "marcus": "마르쿠스",\n    "excusemesir": "EXCUSEMESIR",\n')
rep('    "marcus": "fighter",\n', '    "marcus": "fighter",\n    "excusemesir": "controller",\n', 2)
rep('    "marcus": (2200, 115, 0.42, 400, 225),', '    "marcus": (2200, 115, 0.42, 400, 225),\n    "excusemesir": (2100, 125, 0.45, 420, 230),')
rep('        elif self.archetype == "marcus":\n            self.max_hp = 2200\n',
    '        elif self.archetype == "excusemesir":\n            self.max_hp = 2100\n            self.speed = 230\n            self.damage = 125\n            self.fire_rate = 0.45\n            self.range = 420\n            self.bullet_speed = 850\n'
    '        elif self.archetype == "marcus":\n            self.max_hp = 2200\n')
rep('        if self.archetype == "marcus":\n            self.skill_q = Skill(8.0)',
    '        if self.archetype == "excusemesir":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(10.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "marcus":\n            self.skill_q = Skill(8.0)')
rep("        if a == 'marcus':\n            if not self.can_use(t):\n", r'''        if a == 'excusemesir':
            if not self.can_use(t):
                return
            if mode == 'q':
                tg = None; bd = 340.0
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe' and not getattr(e, 'is_boss', False):
                        dd = (e.pos - user.pos).length()
                        if dd < bd:
                            bd, tg = dd, e
                if tg is None:
                    return
                self.ready_at = t + self.cooldown
                tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), w.time + 1.1)
                tg.em_rude_until = w.time + 4.0
                tg.take_damage(user.damage * 0.6, user)
                w.skill_fx.append([tg.pos.copy(), 0.0, 90.0, (210, 190, 140), 0.4])
                w.damage_texts.append([tg.pos.copy() + vec2(0, -60), 'Excuse me, sir?', (240, 220, 160), 1.3])
                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '*톡톡*', (220, 220, 220), 0.7])
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(4, 0.12)
            else:
                self.ready_at = t + self.cooldown
                d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
                user._aim_d = d
                user.em_umb_until = w.time + 2.2
                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '우산을 펼치지요', (180, 200, 255), 0.9])
            return
        if a == 'marcus':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'marcus':\n            self._mc_tick(dt)\n",
    "        elif self.archetype == 'excusemesir':\n            self._em_tick(dt)\n        elif self.archetype == 'marcus':\n            self._mc_tick(dt)\n")
rep("    def _mc_tick(self, dt):\n", r'''    def _em_tick(self, dt):
        w = self.world
        now = w.time
        if now < getattr(self, 'em_umb_until', 0.0):
            d = getattr(self, '_aim_d', None) or vec2(1, 0)
            for b in list(w.bullets):
                if b.alive and b.owner is not None and getattr(b.owner, 'team', None) != self.team and (b.pos - self.pos).length() < self.radius + 60:
                    rel = b.pos - self.pos
                    if rel.length_squared() > 0 and rel.normalize().dot(d) > -0.2:
                        b.alive = False
                        nb = Bullet(self, b.pos.copy(), d * 900, max(b.damage, self.damage) * 0.9, radius=10, max_dist=self.range)
                        nb.em_tea = True
                        w.bullets.append(nb)
                        w.skill_fx.append([b.pos.copy(), 0.0, 40.0, (180, 200, 255), 0.2])
                        w.damage_texts.append([b.pos.copy() + vec2(0, -20), '실례!', (180, 200, 255), 0.5])
        if not getattr(self, 'em_ready', False) and now - getattr(self, 'em_last_hit', -99.0) > 3.0:
            self.em_ready = True
            w.damage_texts.append([self.pos.copy() + vec2(0, -54), '*차 한 모금*', (220, 190, 140), 0.8])

    def _mc_tick(self, dt):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'marcus':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'excusemesir':\n"
    "            _gr = getattr(self, 'em_ready', False)\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.em_tea = True\n"
    "                if _gr:\n                    _b.damage *= 2.0\n                    _b.radius = 13\n                    _b.em_big = True\n"
    "            if _gr:\n                self.em_ready = False\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -44), 'Pardon!', (255, 215, 120), 0.8])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'marcus':\n")
rep("    elif a == 'marcus' and p.archetype != 'heist_safe' and not getattr(b, 'mc_bomb', False):\n",
    "    elif a == 'excusemesir' and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        w.skill_fx.append([p.pos.copy(), 0.0, 70.0 if getattr(b, 'em_big', False) else 30.0, (220, 190, 140), 0.25])\n"
    "        if getattr(b, 'em_big', False):\n"
    "            p.slow_until = max(getattr(p, 'slow_until', 0.0), now + 1.0)\n            p.slow_amount = 0.3\n"
    "            w.damage_texts.append([p.pos.copy() + vec2(0, -56), '무례하군요!', (255, 200, 110), 0.9])\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(5, 0.12)\n"
    "        if now < getattr(p, 'em_rude_until', 0.0) and o.skill_e.ready_at > now:\n"
    "            o.skill_e.ready_at -= 0.5\n"
    "    elif a == 'marcus' and p.archetype != 'heist_safe' and not getattr(b, 'mc_bomb', False):\n")
rep("Player.take_damage = _mc_take\n", r'''Player.take_damage = _mc_take
_em_prev_take = Player.take_damage
def _em_take(self, dmg, attacker):
    if getattr(self, 'archetype', '') == 'excusemesir' and dmg > 0:
        try:
            self.em_last_hit = self.world.time
            self.em_ready = False
        except Exception:
            pass
    return _em_prev_take(self, dmg, attacker)
Player.take_damage = _em_take
''')
rep("Bullet.draw = _mc_bdraw\n", r'''Bullet.draw = _mc_bdraw
_em_bdraw_prev = Bullet.draw
def _em_bdraw(self, surf):
    if getattr(self, 'em_tea', False):
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            big = getattr(self, 'em_big', False)
            s = 12 if big else 8
            if big:
                pygame.draw.circle(surf, (255, 215, 120), (x, y), s + 7, 3)
            pygame.draw.circle(surf, (250, 250, 250), (x, y), s)
            pygame.draw.circle(surf, (60, 90, 170), (x, y), s, 2)
            pygame.draw.circle(surf, (150, 90, 40), (x, y), s - 4)
            pygame.draw.circle(surf, (60, 90, 170), (x + s, y), 4, 2)
            return
        except Exception:
            pass
    _em_bdraw_prev(self, surf)
Bullet.draw = _em_bdraw
''')
rep('        if self.alive and self.archetype == "marcus":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n', r'''        if self.alive and self.archetype == "excusemesir":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _now = self.world.time
            pygame.draw.circle(surf, (25, 25, 35), (x, y), r + 5)
            pygame.draw.circle(surf, (225, 195, 165), (x, y), r)
            pygame.draw.rect(surf, (15, 15, 20), (x - r - 6, y - r - 2, 2 * r + 12, 6))
            pygame.draw.rect(surf, (15, 15, 20), (x - int(r * 0.65), y - r - 26, int(r * 1.3), 26))
            pygame.draw.rect(surf, (150, 30, 40), (x - int(r * 0.65), y - r - 8, int(r * 1.3), 5))
            pygame.draw.circle(surf, (40, 30, 25), (x - int(r * 0.35), y - 2), 3)
            pygame.draw.circle(surf, (230, 200, 80), (x + int(r * 0.35), y - 2), 7, 2)
            pygame.draw.circle(surf, (40, 30, 25), (x + int(r * 0.35), y - 2), 3)
            pygame.draw.line(surf, (230, 200, 80), (x + int(r * 0.35) + 5, y + 3), (x + int(r * 0.35) + 9, y + 14), 1)
            pygame.draw.arc(surf, (60, 40, 25), (x - 14, y + 2, 14, 10), 0.2, 3.0, 4)
            pygame.draw.arc(surf, (60, 40, 25), (x, y + 2, 14, 10), 0.2, 3.0, 4)
            _ad = getattr(self, "_aim_d", None) or vec2(1, 0)
            if _now < getattr(self, "em_umb_until", 0.0):
                _c = (x + int(_ad.x * (r + 22)), y + int(_ad.y * (r + 22)))
                _ang = math.atan2(_ad.y, _ad.x)
                pygame.draw.arc(surf, (20, 20, 30), (_c[0] - 46, _c[1] - 46, 92, 92), -_ang - 1.3, -_ang + 1.3, 12)
                pygame.draw.arc(surf, (150, 30, 40), (_c[0] - 46, _c[1] - 46, 92, 92), -_ang - 1.3, -_ang + 1.3, 3)
            else:
                _h1 = (x + int(_ad.x * (r + 26)), y + int(_ad.y * (r + 26)))
                pygame.draw.line(surf, (20, 20, 30), (x + int(_ad.x * r), y + int(_ad.y * r)), _h1, 4)
                pygame.draw.circle(surf, (120, 80, 40), _h1, 4)
            if getattr(self, "em_ready", False):
                pygame.draw.circle(surf, (255, 215, 120), (x, y), r + 9, 2)
        if self.alive and self.archetype == "marcus":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
''')

# ================= 76. 시그니처: 마르쿠스 혁명 게이지·단두대 / EXCUSEMESIR 티타임·장갑 따귀 =================
rep("    elif a == 'excusemesir' and p.archetype != 'heist_safe':\n        w = o.world\n",
    "    elif a == 'excusemesir' and p.archetype != 'heist_safe':\n        w = o.world\n"
    "        o.em_hits = getattr(o, 'em_hits', 0) + 1\n"
    "        if o.em_hits % 5 == 0:\n"
    "            _kd = (p.pos - o.pos)\n"
    "            if _kd.length_squared() > 0:\n"
    "                p.knockback_dir = _kd.normalize(); p.knockback_speed = 950.0; p.knockback_until = now + 0.22\n"
    "            p.frozen_until = max(getattr(p, 'frozen_until', 0.0), now + 0.5)\n"
    "            p.take_damage(o.damage * 0.8, o)\n"
    "            w.skill_fx.append([p.pos.copy(), 0.0, 100.0, (255, 255, 255), 0.3])\n"
    "            w.damage_texts.append([p.pos.copy() + vec2(0, -70), '*찰싹* 결투를 신청하오!', (255, 255, 255), 1.2])\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(9, 0.2)\n")
rep("    elif a == 'marcus' and p.archetype != 'heist_safe' and not getattr(b, 'mc_bomb', False):\n        w = o.world\n",
    "    elif a == 'marcus' and p.archetype != 'heist_safe' and not getattr(b, 'mc_bomb', False):\n        w = o.world\n"
    "        o.mc_rev = min(100.0, getattr(o, 'mc_rev', 0.0) + 9.0)\n")
rep("    elif a == 'marcus' and getattr(b, 'mc_bomb', False) and p.archetype != 'heist_safe':\n        w = o.world\n",
    "    elif a == 'marcus' and getattr(b, 'mc_bomb', False) and p.archetype != 'heist_safe':\n        w = o.world\n"
    "        o.mc_rev = min(100.0, getattr(o, 'mc_rev', 0.0) + 22.0)\n")
rep("    def _mc_tick(self, dt):\n        w = self.world\n        now = w.time\n", r'''    def _mc_tick(self, dt):
        w = self.world
        now = w.time
        if now >= getattr(self, 'mc_talk', 0.0):
            self.mc_talk = now + random.uniform(5.0, 8.0)
            w.damage_texts.append([self.pos.copy() + vec2(0, -66), random.choice(['빵을 달라!', 'Vive la France!', '압제자를 타도하라!', '자유! 평등! 박애!', '바스티유로!']), (255, 255, 255), 1.1])
        if getattr(self, 'mc_rev', 0.0) >= 100.0:
            tg = None; best = 9.0
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < 480:
                    f = e.hp / max(1.0, e.max_hp)
                    if f < best:
                        best, tg = f, e
            if tg is not None:
                self.mc_rev = 0.0
                w.mc_guil = [x for x in getattr(w, 'mc_guil', []) if now - x[1] < 0.9] + [[tg.pos.copy(), now, self]]
                if best < 0.3 and not getattr(tg, 'is_boss', False):
                    tg.take_damage(tg.hp + tg.max_hp, self)
                    w.damage_texts.append([tg.pos.copy() + vec2(0, -80), '단두대 처형!!', (255, 40, 40), 1.6])
                else:
                    tg.take_damage(self.damage * 3.5, self)
                    tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), now + 0.7)
                    w.damage_texts.append([tg.pos.copy() + vec2(0, -80), '단두대!', (255, 60, 60), 1.3])
                w.skill_fx.append([tg.pos.copy(), 0.0, 140.0, (200, 200, 210), 0.45])
                w.damage_texts.append([self.pos.copy() + vec2(0, -70), '민중이여 봉기하라!', (255, 220, 80), 1.3])
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(12, 0.3)
''')
rep("    def _em_tick(self, dt):\n        w = self.world\n        now = w.time\n", r'''    def _em_tick(self, dt):
        w = self.world
        now = w.time
        _lp = getattr(self, 'em_lp', None)
        if _lp is not None and (self.pos - _lp).length() < 1.5 and now - getattr(self, 'em_last_hit', -99.0) > 1.5:
            self.em_still = getattr(self, 'em_still', 0.0) + dt
        else:
            self.em_still = 0.0
        self.em_lp = self.pos.copy()
        if self.em_still > 0.8 and self.hp < self.max_hp:
            self.hp = min(self.max_hp, self.hp + self.max_hp * 0.07 * dt)
            if now >= getattr(self, 'em_tea_txt', 0.0):
                self.em_tea_txt = now + 1.2
                w.damage_texts.append([self.pos.copy() + vec2(0, -60), random.choice(['티타임이군요', '*후루룩*', '스콘도 곁들이죠']), (220, 190, 140), 1.0])
''')
rep('        if self.alive and self.archetype == "marcus":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n            _now = self.world.time\n',
    '        if self.alive and self.archetype == "marcus":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n            _now = self.world.time\n'
    '            for _g in getattr(self.world, "mc_guil", []):\n'
    '                _tt = _now - _g[1]\n'
    '                if _g[2] is self and _tt < 0.9:\n'
    '                    _gx, _gy = int(_g[0].x), int(_g[0].y)\n'
    '                    pygame.draw.rect(surf, (110, 70, 40), (_gx - 46, _gy - 150, 10, 160))\n'
    '                    pygame.draw.rect(surf, (110, 70, 40), (_gx + 36, _gy - 150, 10, 160))\n'
    '                    pygame.draw.rect(surf, (110, 70, 40), (_gx - 46, _gy - 160, 92, 12))\n'
    '                    _by = _gy - 140 + int(min(1.0, _tt / 0.18) * 130)\n'
    '                    pygame.draw.polygon(surf, (210, 215, 225), [(_gx - 36, _by), (_gx + 36, _by - 18), (_gx + 36, _by + 10), (_gx - 36, _by + 10)])\n'
    '                    pygame.draw.polygon(surf, (90, 90, 100), [(_gx - 36, _by), (_gx + 36, _by - 18), (_gx + 36, _by + 10), (_gx - 36, _by + 10)], 2)\n'
    '            _rv = getattr(self, "mc_rev", 0.0)\n'
    '            pygame.draw.rect(surf, (30, 30, 30), (x - 26, y + r + 8, 52, 7))\n'
    '            pygame.draw.rect(surf, (230, 50, 50) if _rv >= 100 else (255, 200, 60), (x - 25, y + r + 9, int(50 * _rv / 100.0), 5))\n')
rep('            if getattr(self, "em_ready", False):\n                pygame.draw.circle(surf, (255, 215, 120), (x, y), r + 9, 2)\n',
    '            if getattr(self, "em_ready", False):\n                pygame.draw.circle(surf, (255, 215, 120), (x, y), r + 9, 2)\n'
    '            if getattr(self, "em_still", 0.0) > 0.8:\n'
    '                pygame.draw.rect(surf, (250, 250, 250), (x - r - 18, y - 6, 14, 12), border_radius=3)\n'
    '                pygame.draw.circle(surf, (250, 250, 250), (x - r - 3, y), 4, 2)\n'
    '                for _i in range(3):\n'
    '                    _sy = y - 12 - int(((_now * 30 + _i * 9) % 26))\n'
    '                    pygame.draw.circle(surf, (230, 230, 230), (x - r - 11 + _i * 3 - 3, _sy), 2)\n')

# ================= 77. 신캐 보이드 벌레 (몸통 마디 · 공허 잠행 · 집어삼키기 · 공허 침식) =================
rep('    "excusemesir",\n]\nBRAWLER_SKILL_NAMES', '    "excusemesir",\n    "void_worm",\n]\nBRAWLER_SKILL_NAMES')
rep('    "excusemesir": {"Q": "잠시만요, 선생님?", "E": "우산 반사", "DASH": "정중한 비켜섬"},',
    '    "excusemesir": {"Q": "잠시만요, 선생님?", "E": "우산 반사", "DASH": "정중한 비켜섬"},\n    "void_worm": {"Q": "공허 잠행", "E": "집어삼키기", "DASH": "꿈틀 돌진"},')
rep('    "excusemesir": "EXCUSEMESIR",\n', '    "excusemesir": "EXCUSEMESIR",\n    "void_worm": "보이드 벌레",\n')
rep('    "excusemesir": "controller",\n', '    "excusemesir": "controller",\n    "void_worm": "fighter",\n', 2)
rep('    "excusemesir": (2100, 125, 0.45, 420, 230),', '    "excusemesir": (2100, 125, 0.45, 420, 230),\n    "void_worm": (2600, 110, 0.5, 340, 240),')
rep('        elif self.archetype == "excusemesir":\n            self.max_hp = 2100\n',
    '        elif self.archetype == "void_worm":\n            self.max_hp = 2600\n            self.speed = 240\n            self.damage = 110\n            self.fire_rate = 0.5\n            self.range = 340\n            self.bullet_speed = 760\n'
    '        elif self.archetype == "excusemesir":\n            self.max_hp = 2100\n')
rep('        if self.archetype == "excusemesir":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "void_worm":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(11.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "excusemesir":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'excusemesir':\n            if not self.can_use(t):\n", r'''        if a == 'void_worm':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            if mode == 'q':
                user.vw_burrow_until = w.time + 2.2
                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 2.2)
                w.skill_fx.append([user.pos.copy(), 0.0, 90.0, (120, 40, 200), 0.4])
                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '...공허 속으로', (170, 90, 255), 0.9])
            else:
                d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
                user._aim_d = d
                user.vw_lunge_until = w.time + 0.32
                user.vw_lunge_dir = d
                user.vw_lunge_done = False
                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '꾸에에엑!!', (200, 120, 255), 0.8])
            return
        if a == 'excusemesir':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'excusemesir':\n            self._em_tick(dt)\n",
    "        elif self.archetype == 'void_worm':\n            self._vw_tick(dt)\n        elif self.archetype == 'excusemesir':\n            self._em_tick(dt)\n")
rep("    def _em_tick(self, dt):\n", r'''    def _vw_segs(self):
        tr = getattr(self, 'vw_trail', [])
        n = getattr(self, 'vw_len', 6)
        out = []
        for i in range(1, n + 1):
            k = len(tr) - 1 - i * 2
            if k < 0:
                break
            out.append(tr[k])
        return out

    def _vw_tick(self, dt):
        w = self.world
        now = w.time
        tr = getattr(self, 'vw_trail', None)
        if tr is None:
            tr = self.vw_trail = [self.pos.copy()]
            self.vw_len = 6
        if (self.pos - tr[-1]).length() > 14:
            tr.append(self.pos.copy())
            if len(tr) > 40:
                del tr[0]
        bur = now < getattr(self, 'vw_burrow_until', 0.0)
        if not bur:
            for s in self._vw_segs():
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - s).length() < e.radius + 18 and now >= getattr(e, 'vw_seg_cd', 0.0):
                        e.vw_seg_cd = now + 0.4
                        e.take_damage(self.damage * 0.45, self)
                        e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.5)
                        e.slow_amount = 0.3
                        w.skill_fx.append([s.copy(), 0.0, 26.0, (150, 60, 230), 0.2])
        if getattr(self, 'vw_burrow_until', 0.0) > 0 and not bur:
            self.vw_burrow_until = 0.0
            w.skill_fx.append([self.pos.copy(), 0.0, 150.0, (130, 40, 220), 0.45])
            w.damage_texts.append([self.pos.copy() + vec2(0, -60), '튀어나왔다!!', (200, 120, 255), 1.0])
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(8, 0.2)
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < 150:
                    e.take_damage(self.damage * 2.0, self)
                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.6)
                    e.vw_stack = getattr(e, 'vw_stack', 0) + 1
        if now < getattr(self, 'vw_lunge_until', 0.0):
            self.knockback_dir = self.vw_lunge_dir
            self.knockback_speed = 1100.0
            self.knockback_until = now + 0.08
            if not self.vw_lunge_done:
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < self.radius + e.radius + 26:
                        self.vw_lunge_done = True
                        self.vw_lunge_until = now
                        self.vw_eat = e
                        self.vw_eat_until = now + 1.3
                        e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 1.3)
                        e.take_damage(self.damage * 1.5, self)
                        w.damage_texts.append([e.pos.copy() + vec2(0, -60), '삼켜짐!', (190, 100, 255), 1.1])
                        if hasattr(w, 'trigger_shake'):
                            w.trigger_shake(6, 0.15)
                        break
        e = getattr(self, 'vw_eat', None)
        if e is not None:
            if not e.alive or now >= getattr(self, 'vw_eat_until', 0.0):
                self.vw_eat = None
                if e.alive:
                    d = getattr(self, '_aim_d', None) or vec2(1, 0)
                    e.pos = self.pos + d * (self.radius + e.radius + 6)
                    e.knockback_dir = d; e.knockback_speed = 1000.0; e.knockback_until = now + 0.25
                    e.take_damage(self.damage * 1.5, self)
                    w.skill_fx.append([e.pos.copy(), 0.0, 100.0, (170, 80, 255), 0.35])
                    w.damage_texts.append([e.pos.copy() + vec2(0, -60), '퉤!', (200, 140, 255), 1.0])
                    if hasattr(w, 'trigger_shake'):
                        w.trigger_shake(7, 0.18)
            else:
                e.pos = self.pos.copy()
                e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.1)
                self.hp = min(self.max_hp, self.hp + self.max_hp * 0.06 * dt)

    def _em_tick(self, dt):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'excusemesir':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'void_worm':\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.vw_spit = True\n"
    "                _b.radius = 11\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'excusemesir':\n")
rep("    elif a == 'excusemesir' and p.archetype != 'heist_safe':\n",
    "    elif a == 'void_worm' and getattr(b, 'vw_spit', False) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        p.vw_stack = getattr(p, 'vw_stack', 0) + 1\n"
    "        w.skill_fx.append([p.pos.copy(), 0.0, 30.0, (140, 50, 220), 0.2])\n"
    "        if p.vw_stack >= 3:\n"
    "            p.vw_stack = 0\n"
    "            dmg += o.damage * 1.4\n"
    "            o.vw_len = min(14, getattr(o, 'vw_len', 6) + 1)\n"
    "            w.skill_fx.append([p.pos.copy(), 0.0, 90.0, (90, 0, 160), 0.35])\n"
    "            w.damage_texts.append([p.pos.copy() + vec2(0, -60), '공허 침식!', (180, 90, 255), 1.0])\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(5, 0.12)\n"
    "    elif a == 'excusemesir' and p.archetype != 'heist_safe':\n")
rep("Bullet.draw = _em_bdraw\n", r'''Bullet.draw = _em_bdraw
_vw_bdraw_prev = Bullet.draw
def _vw_bdraw(self, surf):
    if getattr(self, 'vw_spit', False):
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            pygame.draw.circle(surf, (60, 0, 110), (x, y), 13)
            pygame.draw.circle(surf, (170, 80, 255), (x, y), 9)
            pygame.draw.circle(surf, (15, 0, 30), (x, y), 5)
            return
        except Exception:
            pass
    _vw_bdraw_prev(self, surf)
Bullet.draw = _vw_bdraw
''')
rep('        if self.alive and self.archetype == "excusemesir":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n', r'''        if self.alive and self.archetype == "void_worm":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _now = self.world.time
            if _now < getattr(self, "vw_burrow_until", 0.0):
                for _k in range(3):
                    _rr = r + 6 + int(((_now * 40) + _k * 12) % 36)
                    pygame.draw.circle(surf, (110, 40, 190), (x, y), _rr, 2)
                pygame.draw.circle(surf, (20, 0, 40), (x, y), r)
            else:
                _sg = self._vw_segs()
                for _i in range(len(_sg) - 1, -1, -1):
                    _s = _sg[_i]
                    _sr = max(9, r - 2 - _i)
                    pygame.draw.circle(surf, (40, 0, 80), (int(_s.x), int(_s.y)), _sr + 3)
                    pygame.draw.circle(surf, (95, 30, 160), (int(_s.x), int(_s.y)), _sr)
                    pygame.draw.circle(surf, (170, 90, 255), (int(_s.x), int(_s.y)), max(2, _sr // 3))
                _ad = getattr(self, "_aim_d", None) or vec2(1, 0)
                _pv = vec2(-_ad.y, _ad.x)
                _op = abs(math.sin(_now * 8)) * 0.5 + 0.3
                for _sx in (-1, 1):
                    _m0 = (x + int(_ad.x * r * 0.7 + _pv.x * _sx * r * 0.5), y + int(_ad.y * r * 0.7 + _pv.y * _sx * r * 0.5))
                    _m1 = (x + int(_ad.x * (r + 14) + _pv.x * _sx * r * _op), y + int(_ad.y * (r + 14) + _pv.y * _sx * r * _op))
                    pygame.draw.line(surf, (230, 220, 240), _m0, _m1, 4)
                pygame.draw.circle(surf, (40, 0, 80), (x, y), r + 4)
                pygame.draw.circle(surf, (120, 40, 200), (x, y), r)
                pygame.draw.circle(surf, (10, 0, 20), (x + int(_ad.x * 5), y + int(_ad.y * 5)), int(r * 0.55))
                for _sx in (-1, 1):
                    pygame.draw.circle(surf, (255, 60, 200), (x + int(_pv.x * _sx * r * 0.45 - _ad.x * 4), y + int(_pv.y * _sx * r * 0.45 - _ad.y * 4)), 3)
        if self.alive and self.archetype == "excusemesir":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
''')

# ================= 78. 시작 정리: 패치노트 카드 제거 · 지난 경기 강제 종료 결과 팝업 제거 =================
rep("        if _pr is not None:\n            _rt0.show_blocking(screen, _pr, 6.0)\n", "        pass\n")

# ================= 79. 신캐 기술 설명 (경기 시작 때 머리 위 3줄 안내) =================
rep("    def _vw_segs(self):\n", "    def _vw_segs(self):\n", 1)
_NEW_KIT = {
    'marcus': ['[패시브] 게이지 100 → 단두대 처형', '[Q] 바리케이드: 총알 막음', '[E] 호외 돌진: 표적 지정'],
    'excusemesir': ['[패시브] 가만히 서면 티타임 회복', '[Q] Excuse me, sir? 기절', '[E] 우산: 총알 반사'],
    'void_worm': ['[패시브] 몸통 마디에 닿으면 피해', '[Q] 공허 잠행 → 튀어나와 기절', '[E] 삼켰다가 퉤! 뱉기'],
}
def _new_kit_intro(self):
    if getattr(self, '_kit_shown', False):
        return
    self._kit_shown = True
    w = self.world
    ln = _NEW_KIT.get(self.archetype)
    if not ln:
        return
    for i, s in enumerate(ln):
        w.damage_texts.append([self.pos.copy() + vec2(0, -130 + i * 32), s, (255, 240, 150), 4.0])
rep("        elif self.archetype == 'void_worm':\n            self._vw_tick(dt)\n",
    "        elif self.archetype == 'void_worm':\n            _new_kit_intro(self)\n            self._vw_tick(dt)\n")
rep("        elif self.archetype == 'excusemesir':\n            self._em_tick(dt)\n",
    "        elif self.archetype == 'excusemesir':\n            _new_kit_intro(self)\n            self._em_tick(dt)\n")
rep("        elif self.archetype == 'marcus':\n            self._mc_tick(dt)\n",
    "        elif self.archetype == 'marcus':\n            _new_kit_intro(self)\n            self._mc_tick(dt)\n")
rep("def main():\n", "_NEW_KIT = %r\n%s\ndef main():\n" % (_NEW_KIT, "def _new_kit_intro(self):\n    if getattr(self, '_kit_shown', False):\n        return\n    self._kit_shown = True\n    w = self.world\n    ln = _NEW_KIT.get(self.archetype)\n    if not ln:\n        return\n    for i, s in enumerate(ln):\n        w.damage_texts.append([self.pos.copy() + vec2(0, -130 + i * 32), s, (255, 240, 150), 4.0])\n"))

# ================= 80. 신캐 전용 큰 스킬 이펙트 레이어 (말풍선 · 장갑 · 삼색기 · 공허 포털 · 가시 · 턱) =================
rep("def main():\n", r'''def _nfx(w, kind, pos, dur, **kw):
    try:
        L = getattr(w, 'nfx', None)
        if L is None:
            L = w.nfx = []
        d = {'k': kind, 'p': pos, 't0': w.time, 'd': dur}
        d.update(kw)
        L.append(d)
    except Exception:
        pass


def _nfx_draw(w):
    L = getattr(w, 'nfx', None)
    if not L:
        return
    sc = w.screen
    now = w.time
    keep = []
    for f in L:
        u = (now - f['t0']) / f['d']
        if u >= 1.0 or u < 0:
            continue
        keep.append(f)
        fo = f.get('follow')
        p = fo.pos if fo is not None and fo.alive else f['p']
        x, y = int(p.x), int(p.y)
        k = f['k']
        a = int(255 * (1 - u) ** 0.6)
        try:
            if k == 'bubble':
                s = min(1.0, u / 0.12)
                s = 1.25 - 0.25 * s if u < 0.12 else 1.0
                fnt = _ui_font_big(int(34 * s))
                tx = fnt.render(f['txt'], True, (20, 20, 20))
                bw, bh = tx.get_width() + 34, tx.get_height() + 22
                bx, by = x - bw // 2, y - 120 - bh
                pygame.draw.polygon(sc, (255, 255, 255), [(x - 14, by + bh - 2), (x + 14, by + bh - 2), (x, by + bh + 26)])
                pygame.draw.rect(sc, (255, 255, 255), (bx, by, bw, bh), border_radius=18)
                pygame.draw.rect(sc, (20, 20, 20), (bx, by, bw, bh), 4, border_radius=18)
                sc.blit(tx, (bx + 17, by + 11))
            elif k == 'ring':
                R = int(f.get('r0', 20) + (f.get('r1', 160) - f.get('r0', 20)) * (1 - (1 - u) ** 2))
                srf = pygame.Surface((R * 2 + 20, R * 2 + 20), pygame.SRCALPHA)
                c = f.get('c', (255, 255, 255))
                pygame.draw.circle(srf, c + (int(a * 0.35),), (R + 10, R + 10), R)
                pygame.draw.circle(srf, c + (a,), (R + 10, R + 10), R, max(3, int(14 * (1 - u))))
                sc.blit(srf, (x - R - 10, y - R - 10))
            elif k == 'flag':
                R = int(60 + 150 * (1 - (1 - u) ** 3))
                srf = pygame.Surface((R * 2, R * 2), pygame.SRCALPHA)
                for i, c in enumerate(((30, 60, 200), (255, 255, 255), (220, 30, 45))):
                    pygame.draw.rect(srf, c + (int(a * 0.55),), (i * R * 2 // 3, 0, R * 2 // 3 + 1, R * 2))
                m = pygame.Surface((R * 2, R * 2), pygame.SRCALPHA)
                pygame.draw.circle(m, (255, 255, 255, 255), (R, R), R)
                srf.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                sc.blit(srf, (x - R, y - R))
                pygame.draw.circle(sc, (255, 215, 80), (x, y), R, 4)
            elif k == 'glove':
                ang = f.get('ang', 0.0) + (u - 0.5) * 2.2
                L2 = 70
                hx, hy = x + int(math.cos(ang) * L2), y + int(math.sin(ang) * L2)
                pygame.draw.line(sc, (255, 255, 255), (x, y), (hx, hy), 18)
                pygame.draw.circle(sc, (255, 255, 255), (hx, hy), 30)
                pygame.draw.circle(sc, (30, 30, 30), (hx, hy), 30, 4)
                for j in range(4):
                    fa = ang - 0.6 + j * 0.4
                    pygame.draw.circle(sc, (255, 255, 255), (hx + int(math.cos(fa) * 32), hy + int(math.sin(fa) * 32)), 11)
                    pygame.draw.circle(sc, (30, 30, 30), (hx + int(math.cos(fa) * 32), hy + int(math.sin(fa) * 32)), 11, 3)
                fnt = _ui_font_big(56)
                tx = fnt.render('찰싹!', True, (255, 255, 255))
                sc.blit(tx, (x - tx.get_width() // 2, y - 150 - int(u * 30)))
            elif k == 'void':
                R = 95
                srf = pygame.Surface((R * 2 + 40, R * 2 + 40), pygame.SRCALPHA)
                cx = R + 20
                pygame.draw.circle(srf, (20, 0, 40, 210), (cx, cx), R)
                for j in range(5):
                    rr = int(R * (1 - ((now * 0.9 + j / 5.0) % 1.0)))
                    pygame.draw.circle(srf, (170, 80, 255, 200), (cx, cx), max(4, rr), 3)
                for j in range(8):
                    aa = now * 3 + j * 0.785
                    pygame.draw.line(srf, (210, 140, 255, 180), (cx, cx), (cx + int(math.cos(aa) * R), cx + int(math.sin(aa) * R)), 2)
                sc.blit(srf, (x - cx, y - cx))
            elif k == 'spikes':
                for j in range(14):
                    aa = j * 0.4488 + f.get('rot', 0)
                    Lsp = int((60 + 130 * min(1.0, u / 0.25)) * (1 - max(0.0, u - 0.6) / 0.4))
                    b0 = (x + int(math.cos(aa - 0.12) * 30), y + int(math.sin(aa - 0.12) * 30))
                    b1 = (x + int(math.cos(aa + 0.12) * 30), y + int(math.sin(aa + 0.12) * 30))
                    tip = (x + int(math.cos(aa) * Lsp), y + int(math.sin(aa) * Lsp))
                    pygame.draw.polygon(sc, (110, 30, 200), [b0, b1, tip])
                    pygame.draw.polygon(sc, (220, 160, 255), [b0, b1, tip], 2)
            elif k == 'chomp':
                op = 1.0 - min(1.0, u / 0.35)
                R = 85
                for sgn in (-1, 1):
                    cy = y + sgn * int(20 + 60 * op)
                    pygame.draw.ellipse(sc, (60, 10, 110), (x - R, cy - 30, R * 2, 60))
                    for j in range(7):
                        tx0 = x - R + 15 + j * 24
                        pygame.draw.polygon(sc, (245, 240, 250), [(tx0, cy - sgn * 4), (tx0 + 18, cy - sgn * 4), (tx0 + 9, cy - sgn * 34)])
            elif k == 'shout':
                fnt = _ui_font_big(int(64 + 20 * (1 - u)))
                tx = fnt.render(f['txt'], True, f.get('c', (255, 220, 80)))
                ol = fnt.render(f['txt'], True, (0, 0, 0))
                px, py = x - tx.get_width() // 2, y - 190 - int(u * 40)
                for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                    sc.blit(ol, (px + dx, py + dy))
                sc.blit(tx, (px, py))
        except Exception:
            pass
    w.nfx = keep


def main():
''')
rep("        self.draw_mp_marks()\n", "        self.draw_mp_marks()\n        _nfx_draw(self)\n")
# --- 마르쿠스
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '바리케이드를 쌓아라!', (120, 170, 255), 1.0])\n",
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '바리케이드를 쌓아라!', (120, 170, 255), 1.0])\n"
    "                _nfx(w, 'flag', user.pos + _d * 70, 0.5)\n                _nfx(w, 'shout', user.pos.copy(), 0.9, txt='바리케이드!', c=(120, 170, 255))\n")
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '호외!!', (255, 90, 90), 0.8])\n",
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '호외!!', (255, 90, 90), 0.8])\n"
    "                _nfx(w, 'shout', user.pos.copy(), 0.8, txt='호외!!', c=(255, 80, 80))\n")
rep("                        w.damage_texts.append([e.pos.copy() + vec2(0, -48), '호외! 표적', (255, 120, 120), 1.0])\n",
    "                        w.damage_texts.append([e.pos.copy() + vec2(0, -48), '호외! 표적', (255, 120, 120), 1.0])\n"
    "                        _nfx(w, 'ring', e.pos.copy(), 0.45, r0=20, r1=150, c=(230, 50, 60))\n")
rep("                w.damage_texts.append([self.pos.copy() + vec2(0, -70), '민중이여 봉기하라!', (255, 220, 80), 1.3])\n",
    "                w.damage_texts.append([self.pos.copy() + vec2(0, -70), '민중이여 봉기하라!', (255, 220, 80), 1.3])\n"
    "                _nfx(w, 'flag', tg.pos.copy(), 0.7)\n                _nfx(w, 'shout', tg.pos.copy(), 1.2, txt='단두대!!', c=(255, 60, 60))\n")
rep("            w.damage_texts.append([self.pos.copy() + vec2(0, -56), '자유 아니면 죽음을!', (255, 220, 80), 1.3])\n",
    "            w.damage_texts.append([self.pos.copy() + vec2(0, -56), '자유 아니면 죽음을!', (255, 220, 80), 1.3])\n"
    "            _nfx(w, 'flag', self.pos.copy(), 0.8, follow=self)\n            _nfx(w, 'shout', self.pos.copy(), 1.2, txt='자유 아니면 죽음을!', c=(255, 220, 80), follow=self)\n")
rep("        w.damage_texts.append([p.pos.copy() + vec2(0, -60), '쾅! 호외!!', (255, 70, 70), 1.0])\n",
    "        w.damage_texts.append([p.pos.copy() + vec2(0, -60), '쾅! 호외!!', (255, 70, 70), 1.0])\n"
    "        _nfx(w, 'ring', p.pos.copy(), 0.4, r0=20, r1=125, c=(255, 90, 40))\n")
# --- EXCUSEMESIR
rep("                w.damage_texts.append([tg.pos.copy() + vec2(0, -60), 'Excuse me, sir?', (240, 220, 160), 1.3])\n",
    "                _nfx(w, 'bubble', tg.pos.copy(), 1.4, txt='Excuse me, sir?', follow=tg)\n"
    "                _nfx(w, 'ring', tg.pos.copy(), 0.4, r0=10, r1=90, c=(255, 255, 255))\n")
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '우산을 펼치지요', (180, 200, 255), 0.9])\n",
    "                _nfx(w, 'bubble', user.pos.copy(), 1.0, txt='우산을 펼치지요', follow=user)\n")
rep("            w.damage_texts.append([p.pos.copy() + vec2(0, -70), '*찰싹* 결투를 신청하오!', (255, 255, 255), 1.2])\n",
    "            _nfx(w, 'glove', p.pos.copy(), 0.45, ang=math.atan2(p.pos.y - o.pos.y, p.pos.x - o.pos.x) + 3.14)\n"
    "            _nfx(w, 'bubble', o.pos.copy(), 1.2, txt='결투를 신청하오!', follow=o)\n")
rep("                w.damage_texts.append([self.pos.copy() + vec2(0, -60), random.choice(['티타임이군요', '*후루룩*', '스콘도 곁들이죠']), (220, 190, 140), 1.0])\n",
    "                _nfx(w, 'bubble', self.pos.copy(), 1.1, txt=random.choice(['티타임이군요', '*후루룩*', '스콘도 곁들이죠']), follow=self)\n")
rep("            w.damage_texts.append([p.pos.copy() + vec2(0, -56), '무례하군요!', (255, 200, 110), 0.9])\n",
    "            _nfx(w, 'bubble', p.pos.copy(), 0.9, txt='무례하군요!', follow=p)\n")
# --- 보이드 벌레
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '...공허 속으로', (170, 90, 255), 0.9])\n",
    "                _nfx(w, 'void', user.pos.copy(), 2.2, follow=user)\n                _nfx(w, 'shout', user.pos.copy(), 0.8, txt='공허 잠행', c=(190, 110, 255))\n")
rep("            w.damage_texts.append([self.pos.copy() + vec2(0, -60), '튀어나왔다!!', (200, 120, 255), 1.0])\n",
    "            _nfx(w, 'spikes', self.pos.copy(), 0.6, rot=now)\n            _nfx(w, 'ring', self.pos.copy(), 0.45, r0=30, r1=170, c=(150, 60, 255))\n"
    "            _nfx(w, 'shout', self.pos.copy(), 0.9, txt='튀어나왔다!!', c=(210, 130, 255))\n")
rep("                        w.damage_texts.append([e.pos.copy() + vec2(0, -60), '삼켜짐!', (190, 100, 255), 1.1])\n",
    "                        _nfx(w, 'chomp', e.pos.copy(), 0.5, follow=self)\n                        _nfx(w, 'shout', e.pos.copy(), 1.0, txt='꿀꺽!', c=(200, 120, 255))\n")
rep("                    w.damage_texts.append([e.pos.copy() + vec2(0, -60), '퉤!', (200, 140, 255), 1.0])\n",
    "                    _nfx(w, 'ring', e.pos.copy(), 0.4, r0=20, r1=130, c=(170, 80, 255))\n                    _nfx(w, 'shout', e.pos.copy(), 0.9, txt='퉤!', c=(210, 150, 255))\n")
rep("            w.damage_texts.append([p.pos.copy() + vec2(0, -60), '공허 침식!', (180, 90, 255), 1.0])\n",
    "            _nfx(w, 'spikes', p.pos.copy(), 0.45, rot=now)\n")
# 겹치는 옛 글자 제거
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '바리케이드를 쌓아라!', (120, 170, 255), 1.0])\n", "")
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '호외!!', (255, 90, 90), 0.8])\n", "")
rep("                w.damage_texts.append([self.pos.copy() + vec2(0, -70), '민중이여 봉기하라!', (255, 220, 80), 1.3])\n", "")
rep("            w.damage_texts.append([self.pos.copy() + vec2(0, -56), '자유 아니면 죽음을!', (255, 220, 80), 1.3])\n", "")
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -50), '꾸에에엑!!', (200, 120, 255), 0.8])\n",
    "                _nfx(w, 'shout', user.pos.copy(), 0.7, txt='꾸에에엑!!', c=(200, 120, 255))\n")

# ================= 81. 신캐 라인전의 악마와 폭딜의 악마 (두 얼굴 · 폼 교대 · 압박 스택 · 원콤) =================
rep('    "void_worm",\n]\nBRAWLER_SKILL_NAMES', '    "void_worm",\n    "lane_devil",\n]\nBRAWLER_SKILL_NAMES')
rep('    "void_worm": {"Q": "공허 잠행", "E": "집어삼키기", "DASH": "꿈틀 돌진"},',
    '    "void_worm": {"Q": "공허 잠행", "E": "집어삼키기", "DASH": "꿈틀 돌진"},\n    "lane_devil": {"Q": "악마 교대", "E": "라인 긋기 / 원콤", "DASH": "악마의 걸음"},')
rep('    "void_worm": "보이드 벌레",\n', '    "void_worm": "보이드 벌레",\n    "lane_devil": "라인전의 악마와 폭딜의 악마",\n')
rep('    "void_worm": "fighter",\n', '    "void_worm": "fighter",\n    "lane_devil": "assassin",\n', 2)
rep('    "void_worm": (2600, 110, 0.5, 340, 240),', '    "void_worm": (2600, 110, 0.5, 340, 240),\n    "lane_devil": (2300, 95, 0.4, 520, 230),')
rep('        elif self.archetype == "void_worm":\n            self.max_hp = 2600\n',
    '        elif self.archetype == "lane_devil":\n            self.max_hp = 2300\n            self.speed = 230\n            self.damage = 95\n            self.fire_rate = 0.4\n            self.range = 520\n            self.bullet_speed = 950\n'
    '        elif self.archetype == "void_worm":\n            self.max_hp = 2600\n')
rep('        if self.archetype == "void_worm":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "lane_devil":\n            self.skill_q = Skill(3.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(9.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "void_worm":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'void_worm':\n            if not self.can_use(t):\n", r'''        if a == 'lane_devil':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
            user._aim_d = d
            if mode == 'q':
                _ld_set_form(user, not getattr(user, 'ld_burst', False))
                bu = user.ld_burst
                _nfx(w, 'swap', user.pos.copy(), 0.55, follow=user, burst=bu)
                _nfx(w, 'shout', user.pos.copy(), 0.8, txt='폭딜의 악마!' if bu else '라인전의 악마', c=(255, 60, 60) if bu else (80, 170, 255), follow=user)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(5, 0.12)
            elif not getattr(user, 'ld_burst', False):
                p0 = user.pos + d * 40
                p1 = user.pos + d * 620
                w.ld_lines = [x for x in getattr(w, 'ld_lines', []) if x[2] > w.time and x[3] is not user] + [[p0, p1, w.time + 4.5, user, w.time]]
                _nfx(w, 'shout', user.pos.copy(), 0.8, txt='여기가 라인이다', c=(80, 170, 255))
            else:
                user.ld_dash_until = w.time + 0.28
                user.ld_dash_dir = d
                user.ld_dash_done = False
                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 0.28)
                _nfx(w, 'shout', user.pos.copy(), 0.7, txt='원콤!!', c=(255, 50, 50))
            return
        if a == 'void_worm':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'void_worm':\n            _new_kit_intro(self)\n",
    "        elif self.archetype == 'lane_devil':\n            _new_kit_intro(self)\n            self._ld_tick(dt)\n"
    "        elif self.archetype == 'void_worm':\n            _new_kit_intro(self)\n")
rep("    def _vw_segs(self):\n", r'''    def _ld_boom(self, e):
        w = self.world
        now = w.time
        st = getattr(e, 'ld_press', 0)
        e.ld_press = 0
        e.take_damage(self.damage * (2.6 + 0.6 * st), self)
        e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.4)
        _nfx(w, 'boom', e.pos.copy(), 0.55, st=st)
        _nfx(w, 'shout', e.pos.copy(), 1.0, txt=('압박 %d스택 폭발!!' % st) if st else '쾅!!', c=(255, 70, 50))
        if hasattr(w, 'trigger_shake'):
            w.trigger_shake(10 + st * 2, 0.25)
        if not e.alive and self.skill_e is not None:
            self.skill_e.ready_at = now
            _nfx(w, 'shout', self.pos.copy(), 1.0, txt='원콤 리셋!', c=(255, 220, 80), follow=self)

    def _ld_tick(self, dt):
        w = self.world
        now = w.time
        if not hasattr(self, 'ld_burst'):
            _ld_set_form(self, False)
        for ln in getattr(w, 'ld_lines', []):
            if ln[3] is not self or now >= ln[2] or now - ln[4] < 0.25:
                continue
            a, b = ln[0], ln[1]
            ab = b - a
            L2 = max(1.0, ab.length_squared())
            for e in w.players:
                if not e.alive or e.team == self.team or e.archetype == 'heist_safe':
                    continue
                tt = max(0.0, min(1.0, (e.pos - a).dot(ab) / L2))
                if (e.pos - (a + ab * tt)).length() < e.radius + 20 and now >= getattr(e, 'ld_line_cd', 0.0):
                    e.ld_line_cd = now + 0.6
                    e.take_damage(self.damage * 0.8, self)
                    e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.8)
                    e.slow_amount = 0.35
                    e.ld_press = min(5, getattr(e, 'ld_press', 0) + 1)
                    _nfx(w, 'ring', e.pos.copy(), 0.3, r0=10, r1=70, c=(80, 170, 255))
        if now < getattr(self, 'ld_dash_until', 0.0):
            self.knockback_dir = self.ld_dash_dir
            self.knockback_speed = 1300.0
            self.knockback_until = now + 0.08
            _nfx(w, 'ring', self.pos.copy(), 0.25, r0=10, r1=40, c=(255, 60, 60))
            if not self.ld_dash_done:
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < self.radius + e.radius + 28:
                        self.ld_dash_done = True
                        self.ld_dash_until = now
                        self._ld_boom(e)
                        break

    def _vw_segs(self):
''')
rep("def _nfx(w, kind, pos, dur, **kw):\n", r'''def _ld_set_form(p, burst):
    p.ld_burst = burst
    if burst:
        p.damage = 230; p.fire_rate = 0.32; p.range = 270; p.bullet_speed = 1000
    else:
        p.damage = 95; p.fire_rate = 0.4; p.range = 520; p.bullet_speed = 950


def _nfx(w, kind, pos, dur, **kw):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'void_worm':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'lane_devil':\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.ld_shot = 2 if getattr(self, 'ld_burst', False) else 1\n"
    "                _b.radius = 13 if _b.ld_shot == 2 else 8\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'void_worm':\n")
rep("    elif a == 'void_worm' and getattr(b, 'vw_spit', False) and p.archetype != 'heist_safe':\n",
    "    elif a == 'lane_devil' and getattr(b, 'ld_shot', 0) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        if b.ld_shot == 1:\n"
    "            p.ld_press = min(5, getattr(p, 'ld_press', 0) + 1)\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.25, r0=8, r1=50, c=(80, 170, 255))\n"
    "        else:\n"
    "            st = getattr(p, 'ld_press', 0)\n"
    "            if st:\n"
    "                dmg *= 1.0 + 0.25 * st\n"
    "                p.ld_press = 0\n"
    "                _nfx(w, 'boom', p.pos.copy(), 0.4, st=st)\n"
    "            else:\n"
    "                _nfx(w, 'ring', p.pos.copy(), 0.25, r0=10, r1=70, c=(255, 60, 60))\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(3 + st, 0.08)\n"
    "    elif a == 'void_worm' and getattr(b, 'vw_spit', False) and p.archetype != 'heist_safe':\n")
rep("        except Exception:\n            pass\n    w.nfx = keep\n", r'''            elif k == 'swap':
                R = int(70 + 30 * u)
                ang = u * 6.28
                c1, c2 = ((80, 170, 255), (255, 50, 50)) if f.get('burst') else ((255, 50, 50), (80, 170, 255))
                srf = pygame.Surface((R * 2 + 4, R * 2 + 4), pygame.SRCALPHA)
                rc = pygame.Rect(2, 2, R * 2, R * 2)
                pygame.draw.arc(srf, c1 + (a,), rc, ang, ang + 3.14, 18)
                pygame.draw.arc(srf, c2 + (a,), rc, ang + 3.14, ang + 6.28, 18)
                sc.blit(srf, (x - R - 2, y - R - 2))
            elif k == 'boom':
                st = f.get('st', 0)
                R = int((70 + st * 22) * (0.4 + 0.6 * min(1.0, u / 0.2)))
                srf = pygame.Surface((R * 2 + 40, R * 2 + 40), pygame.SRCALPHA)
                cx = R + 20
                pygame.draw.circle(srf, (255, 60, 30, int(a * 0.7)), (cx, cx), R)
                pygame.draw.circle(srf, (255, 220, 120, a), (cx, cx), int(R * 0.55))
                for j in range(10):
                    aa = j * 0.628 + st
                    pygame.draw.line(srf, (255, 240, 200, a), (cx, cx), (cx + int(math.cos(aa) * (R + 18)), cx + int(math.sin(aa) * (R + 18))), 4)
                sc.blit(srf, (x - cx, y - cx))
        except Exception:
            pass
    w.nfx = keep
    for ln in getattr(w, 'ld_lines', []):
        if now < ln[2]:
            gr = now - ln[4] < 0.25
            p0 = (int(ln[0].x), int(ln[0].y)); p1 = (int(ln[1].x), int(ln[1].y))
            pygame.draw.line(sc, (20, 60, 140), p0, p1, 30)
            pygame.draw.line(sc, (255, 255, 255) if gr else (80, 170, 255), p0, p1, 10)
            for j in range(12):
                q = ((now * 1.5 + j / 12.0) % 1.0)
                pygame.draw.circle(sc, (200, 230, 255), (int(p0[0] + (p1[0] - p0[0]) * q), int(p0[1] + (p1[1] - p0[1]) * q)), 5)
    for e in w.players:
        st = getattr(e, 'ld_press', 0)
        if e.alive and st:
            for j in range(st):
                pygame.draw.polygon(sc, (255, 60, 60), [(int(e.pos.x) - 30 + j * 15, int(e.pos.y) - 74), (int(e.pos.x) - 22 + j * 15, int(e.pos.y) - 74), (int(e.pos.x) - 26 + j * 15, int(e.pos.y) - 62)])
''')
rep("Bullet.draw = _vw_bdraw\n", r'''Bullet.draw = _vw_bdraw
_ld_bdraw_prev = Bullet.draw
def _ld_bdraw(self, surf):
    k = getattr(self, 'ld_shot', 0)
    if k:
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            if k == 1:
                pygame.draw.line(surf, (40, 100, 220), (x - int(v.x * 34), y - int(v.y * 34)), (x, y), 8)
                pygame.draw.line(surf, (200, 235, 255), (x - int(v.x * 30), y - int(v.y * 30)), (x, y), 3)
            else:
                pygame.draw.circle(surf, (120, 0, 0), (x, y), 17)
                pygame.draw.circle(surf, (255, 60, 40), (x, y), 13)
                pygame.draw.circle(surf, (255, 220, 120), (x, y), 6)
            return
        except Exception:
            pass
    _ld_bdraw_prev(self, surf)
Bullet.draw = _ld_bdraw
''')
rep('        if self.alive and self.archetype == "void_worm":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n', r'''        if self.alive and self.archetype == "lane_devil":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _bu = getattr(self, "ld_burst", False)
            _now = self.world.time
            _ac = (255, 50, 50) if _bu else (80, 170, 255)
            pygame.draw.circle(surf, _ac, (x, y), r + 8 + int(abs(math.sin(_now * 6)) * 4), 3)
            pygame.draw.circle(surf, (20, 10, 20), (x, y), r + 4)
            pygame.draw.rect(surf, (60, 120, 230), (x - r, y - r, r, 2 * r), border_top_left_radius=r, border_bottom_left_radius=r)
            pygame.draw.rect(surf, (220, 40, 40), (x, y - r, r, 2 * r), border_top_right_radius=r, border_bottom_right_radius=r)
            pygame.draw.line(surf, (20, 10, 20), (x, y - r), (x, y + r), 3)
            pygame.draw.polygon(surf, (30, 60, 140), [(x - r + 2, y - r + 8), (x - r - 10, y - r - 18), (x - 4, y - r + 2)])
            pygame.draw.polygon(surf, (150, 0, 0), [(x + r - 2, y - r + 8), (x + r + 10, y - r - 18), (x + 4, y - r + 2)])
            pygame.draw.circle(surf, (200, 240, 255), (x - int(r * 0.45), y - 3), 4)
            pygame.draw.circle(surf, (255, 230, 80), (x + int(r * 0.45), y - 3), 5 if _bu else 3)
            pygame.draw.line(surf, (255, 255, 255), (x - 10, y + 9), (x, y + 6), 2)
            pygame.draw.polygon(surf, (255, 255, 255), [(x, y + 5), (x + 12, y + 5), (x + 6, y + 13)])
        if self.alive and self.archetype == "void_worm":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
''')
rep("_NEW_KIT = {", "_NEW_KIT = {'lane_devil': ['[Q] 악마 교대: 파랑(장거리) ↔ 빨강(근접 폭딜)', '[파랑] 맞히면 압박 스택 / E 라인 긋기', '[빨강] 압박 터뜨림 / E 원콤 돌진 (처치 시 리셋)'], ")

# ================= 82. 라인/폭딜 악마 리워크 (진짜 창 · 통과 불가 라인 벽 · 악마의 손 · 교대 충격파) =================
# E 폭딜: 돌진 → 악마의 손 (예고 원 → 하늘에서 거대 손 낙하, 압박 스택 적 끌어당김)
rep("            else:\n                user.ld_dash_until = w.time + 0.28\n                user.ld_dash_dir = d\n                user.ld_dash_done = False\n                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 0.28)\n                _nfx(w, 'shout', user.pos.copy(), 0.7, txt='원콤!!', c=(255, 50, 50))\n",
    "            else:\n"
    "                tg = None; bd = 520.0\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != user.team and e.archetype != 'heist_safe':\n"
    "                        dd = (e.pos - user.pos).length()\n"
    "                        if dd < bd and (dd < 80 or (e.pos - user.pos).normalize().dot(d) > 0.3):\n"
    "                            bd, tg = dd, e\n"
    "                pt = tg.pos.copy() if tg is not None else user.pos + d * 320\n"
    "                user.ld_hand = [pt, w.time + 0.5]\n"
    "                _nfx(w, 'warn', pt, 0.5)\n"
    "                _nfx(w, 'shout', user.pos.copy(), 0.8, txt='악마의 손!!', c=(255, 50, 50), follow=user)\n")
# 라인: 통과 불가 벽 (적 이동·총알 차단)
rep("        for ln in getattr(w, 'ld_lines', []):\n            if ln[3] is not self or now >= ln[2] or now - ln[4] < 0.25:\n                continue\n",
    "        _hd = getattr(self, 'ld_hand', None)\n"
    "        if _hd is not None and now >= _hd[1]:\n"
    "            self.ld_hand = None\n"
    "            pt = _hd[0]\n"
    "            hit = 0\n"
    "            for e in w.players:\n"
    "                if not e.alive or e.team == self.team or e.archetype == 'heist_safe':\n                    continue\n"
    "                dd = (e.pos - pt).length()\n"
    "                st = getattr(e, 'ld_press', 0)\n"
    "                if st and dd < 330 and dd > 1 and not getattr(e, 'is_boss', False):\n"
    "                    e.pos = pt + (e.pos - pt).normalize() * min(dd, 40)\n"
    "                    dd = (e.pos - pt).length()\n"
    "                if dd < 120:\n"
    "                    hit += 1\n"
    "                    e.ld_press = 0\n"
    "                    e.take_damage(self.damage * (1.4 + 0.45 * st), self)\n"
    "                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.6)\n"
    "                    _nfx(w, 'shout', e.pos.copy(), 1.0, txt=('압박 %d스택 처형!!' % st) if st else '쾅!!', c=(255, 70, 50))\n"
    "                    if not e.alive:\n                        self.skill_e.ready_at = now\n"
    "                        _nfx(w, 'shout', self.pos.copy(), 1.0, txt='손맛 리셋!', c=(255, 220, 80), follow=self)\n"
    "            _nfx(w, 'hand', pt, 0.6)\n"
    "            _nfx(w, 'boom', pt, 0.55, st=3)\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(14, 0.3)\n"
    "        for ln in getattr(w, 'ld_lines', []):\n"
    "            if ln[3] is not self or now >= ln[2]:\n                continue\n"
    "            _a, _b2 = ln[0], ln[1]\n"
    "            _ab = _b2 - _a\n"
    "            _L2 = max(1.0, _ab.length_squared())\n"
    "            _n = vec2(-_ab.y, _ab.x).normalize()\n"
    "            for e in w.players:\n"
    "                if not e.alive or e.team == self.team or e.archetype == 'heist_safe' or getattr(e, 'is_boss', False):\n                    continue\n"
    "                _tt = (e.pos - _a).dot(_ab) / _L2\n"
    "                if _tt < 0 or _tt > 1:\n                    e.ld_side = None\n                    continue\n"
    "                _sd = (e.pos - _a).dot(_n)\n"
    "                _ps = getattr(e, 'ld_side', None)\n"
    "                if _ps is None or abs(_sd) > e.radius + 60:\n                    e.ld_side = 1 if _sd >= 0 else -1\n"
    "                _s = e.ld_side\n"
    "                if _s * _sd < e.radius + 12:\n"
    "                    e.pos = e.pos + _n * (_s * (e.radius + 12) - _sd)\n"
    "                    e.knockback_dir = _n * _s; e.knockback_speed = 500.0; e.knockback_until = now + 0.1\n"
    "                    if now >= getattr(e, 'ld_block_fx', 0.0):\n"
    "                        e.ld_block_fx = now + 0.5\n"
    "                        _nfx(w, 'spark', e.pos - _n * _s * (e.radius + 6), 0.35)\n"
    "                        _nfx(w, 'shout', e.pos.copy(), 0.6, txt='막힘!', c=(120, 200, 255))\n"
    "            for _bb in w.bullets:\n"
    "                if _bb.alive and _bb.owner is not None and getattr(_bb.owner, 'team', None) != self.team:\n"
    "                    _tt = (_bb.pos - _a).dot(_ab) / _L2\n"
    "                    if 0 <= _tt <= 1 and abs((_bb.pos - _a).dot(_n)) < 16:\n"
    "                        _bb.alive = False\n"
    "                        _nfx(w, 'spark', _bb.pos.copy(), 0.25)\n"
    "        for ln in getattr(w, 'ld_lines', []):\n            if ln[3] is not self or now >= ln[2] or now - ln[4] < 0.25:\n                continue\n")
# 교대 충격파
rep("                _ld_set_form(user, not getattr(user, 'ld_burst', False))\n                bu = user.ld_burst\n",
    "                _ld_set_form(user, not getattr(user, 'ld_burst', False))\n                bu = user.ld_burst\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != user.team and e.archetype != 'heist_safe' and (e.pos - user.pos).length() < 190:\n"
    "                        _kd = e.pos - user.pos\n"
    "                        if bu:\n"
    "                            e.take_damage(user.damage * 0.5, user)\n"
    "                        elif _kd.length_squared() > 0:\n"
    "                            e.knockback_dir = _kd.normalize(); e.knockback_speed = 900.0; e.knockback_until = w.time + 0.2\n"
    "                _nfx(w, 'ring', user.pos.copy(), 0.4, r0=30, r1=190, c=(255, 50, 50) if bu else (80, 170, 255))\n")
rep("_NEW_KIT = {'lane_devil': ['[Q] 악마 교대: 파랑(장거리) ↔ 빨강(근접 폭딜)', '[파랑] 맞히면 압박 스택 / E 라인 긋기', '[빨강] 압박 터뜨림 / E 원콤 돌진 (처치 시 리셋)'], ",
    "_NEW_KIT = {'lane_devil': ['[Q] 악마 교대 + 충격파 (파랑 밀치기 · 빨강 피해)', '[파랑] 창으로 압박 스택 / E 통과 불가 라인 벽', '[빨강] 스택 폭발 / E 악마의 손: 스택 적 끌어와 내려찍기'], ")
# 진짜 창
rep("            if k == 1:\n                pygame.draw.line(surf, (40, 100, 220), (x - int(v.x * 34), y - int(v.y * 34)), (x, y), 8)\n                pygame.draw.line(surf, (200, 235, 255), (x - int(v.x * 30), y - int(v.y * 30)), (x, y), 3)\n",
    "            if k == 1:\n"
    "                pv = vec2(-v.y, v.x)\n"
    "                tl = (x - int(v.x * 70), y - int(v.y * 70))\n"
    "                pygame.draw.line(surf, (30, 70, 170), (x - int(v.x * 110), y - int(v.y * 110)), tl, 3)\n"
    "                pygame.draw.line(surf, (120, 80, 40), tl, (x - int(v.x * 14), y - int(v.y * 14)), 6)\n"
    "                pygame.draw.line(surf, (60, 140, 255), (x - int(v.x * 40), y - int(v.y * 40)) , (x - int(v.x * 36), y - int(v.y * 36)), 9)\n"
    "                hd = [(x + int(v.x * 22), y + int(v.y * 22)), (x - int(v.x * 14) + int(pv.x * 10), y - int(v.y * 14) + int(pv.y * 10)), (x - int(v.x * 6), y - int(v.y * 6)), (x - int(v.x * 14) - int(pv.x * 10), y - int(v.y * 14) - int(pv.y * 10))]\n"
    "                pygame.draw.polygon(surf, (190, 230, 255), hd)\n"
    "                pygame.draw.polygon(surf, (40, 110, 240), hd, 3)\n")
# 라인 그리기: 전기 울타리 벽
rep("            pygame.draw.line(sc, (20, 60, 140), p0, p1, 30)\n            pygame.draw.line(sc, (255, 255, 255) if gr else (80, 170, 255), p0, p1, 10)\n",
    "            pygame.draw.line(sc, (10, 30, 80), p0, p1, 34)\n"
    "            pygame.draw.line(sc, (255, 255, 255) if gr else (80, 170, 255), p0, p1, 12)\n"
    "            _dx, _dy = p1[0] - p0[0], p1[1] - p0[1]\n"
    "            _ll = max(1.0, math.hypot(_dx, _dy))\n"
    "            _nx, _ny = -_dy / _ll, _dx / _ll\n"
    "            for j in range(0, int(_ll) + 1, 62):\n"
    "                _px, _py = int(p0[0] + _dx * j / _ll), int(p0[1] + _dy * j / _ll)\n"
    "                pygame.draw.rect(sc, (30, 50, 110), (_px - 9, _py - 40, 18, 52), border_radius=4)\n"
    "                pygame.draw.rect(sc, (140, 200, 255), (_px - 9, _py - 40, 18, 52), 2, border_radius=4)\n"
    "                pygame.draw.circle(sc, (200, 240, 255), (_px, _py - 40), 6)\n"
    "            _zz = []\n"
    "            for j in range(0, int(_ll) + 1, 18):\n"
    "                _o = random.uniform(-14, 14)\n"
    "                _zz.append((int(p0[0] + _dx * j / _ll + _nx * _o), int(p0[1] + _dy * j / _ll + _ny * _o) - 30))\n"
    "            if len(_zz) > 1:\n                pygame.draw.lines(sc, (220, 245, 255), False, _zz, 2)\n")
# 새 이펙트 종류: 예고 원 · 거대 손 · 스파크
rep("            elif k == 'swap':\n", r'''            elif k == 'warn':
                R = 120
                srf = pygame.Surface((R * 2 + 8, R * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(srf, (255, 30, 30, 70 + int(80 * u)), (R + 4, R + 4), R)
                pygame.draw.circle(srf, (255, 60, 60, 255), (R + 4, R + 4), R, 5)
                pygame.draw.circle(srf, (255, 200, 200, 255), (R + 4, R + 4), int(R * u), 3)
                sc.blit(srf, (x - R - 4, y - R - 4))
                hy = y - int(420 * (1 - u))
                pygame.draw.ellipse(sc, (0, 0, 0), (x - 60, y - 20, 120, 40))
                pygame.draw.circle(sc, (150, 0, 0), (x, hy - 80), 50)
            elif k == 'hand':
                s = 1.0 + 0.2 * (1 - u)
                for j in range(5):
                    aa = -2.6 + j * 0.55
                    fx = x + int(math.cos(aa) * 70 * s); fy = y - 40 + int(math.sin(aa) * 70 * s)
                    pygame.draw.line(sc, (120, 0, 0), (x, y - 30), (fx, fy), 24)
                    pygame.draw.polygon(sc, (255, 230, 220), [(fx - 8, fy), (fx + 8, fy), (fx + int(math.cos(aa) * 30), fy + int(math.sin(aa) * 30))])
                pygame.draw.circle(sc, (150, 0, 0), (x, y - 30), int(62 * s))
                pygame.draw.circle(sc, (60, 0, 0), (x, y - 30), int(62 * s), 5)
                for j in range(6):
                    aa = j * 1.047 + u
                    pygame.draw.line(sc, (90, 50, 40), (x, y), (x + int(math.cos(aa) * 150), y + int(math.sin(aa) * 60)), 3)
            elif k == 'spark':
                for j in range(8):
                    aa = j * 0.785 + u * 3
                    L3 = int(10 + 30 * u)
                    pygame.draw.line(sc, (200, 240, 255), (x, y), (x + int(math.cos(aa) * L3), y + int(math.sin(aa) * L3)), 3)
                pygame.draw.circle(sc, (255, 255, 255), (x, y), max(2, int(10 * (1 - u))))
            elif k == 'swap':
''')

# ================= 83. 폭딜의 악마 강화 (3연 손톱 베기 · 연타 가속 · 흡혈 · 이속) =================
rep("        p.damage = 230; p.fire_rate = 0.32; p.range = 270; p.bullet_speed = 1000\n    else:\n        p.damage = 95; p.fire_rate = 0.4; p.range = 520; p.bullet_speed = 950\n",
    "        p.damage = 210; p.fire_rate = 0.3; p.range = 270; p.bullet_speed = 1000; p.speed = 285\n    else:\n        p.damage = 95; p.fire_rate = 0.4; p.range = 520; p.bullet_speed = 950; p.speed = 230\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'lane_devil':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'lane_devil' and getattr(self, 'ld_burst', False):\n"
    "            _bl0 = list(self.world.bullets[_nb0:])\n"
    "            for _b in _bl0:\n                _b.alive = False\n"
    "            if _bl0:\n"
    "                _ld_slash(self, _bl0[0].vel.normalize() if _bl0[0].vel.length_squared() > 0 else vec2(1, 0))\n"
    "        elif _ok and self.next_fire != _nf and self.archetype == 'lane_devil':\n")
rep("def _ld_set_form(p, burst):\n", r'''def _ld_slash(o, d):
    w = o.world
    now = w.time
    if now - getattr(o, 'ld_last_hit', -9) > 2.0:
        o.ld_rush = 0
    o.ld_combo = getattr(o, 'ld_combo', 0) % 3 + 1
    big = o.ld_combo == 3
    rush = getattr(o, 'ld_rush', 0)
    R = 250 if big else 220
    arc = 1.2 if big else 0.95
    hit = False
    for e in w.players:
        if not e.alive or e.team == o.team or e.archetype == 'heist_safe':
            continue
        rel = e.pos - o.pos
        dd = rel.length()
        if dd > R + e.radius or dd < 1:
            continue
        if rel.normalize().dot(d) < math.cos(arc):
            continue
        st = getattr(e, 'ld_press', 0)
        dm = o.damage * (1.8 if big else 1.0) * (1.0 + 0.15 * rush) * (1.0 + 0.3 * st)
        if st:
            e.ld_press = 0
            _nfx(w, 'boom', e.pos.copy(), 0.45, st=st)
            _nfx(w, 'shout', e.pos.copy(), 0.8, txt='압박 %d 폭발!' % st, c=(255, 80, 60))
        e.take_damage(dm, o)
        o.hp = min(o.max_hp, o.hp + dm * 0.2)
        if big:
            e.knockback_dir = rel.normalize(); e.knockback_speed = 800.0; e.knockback_until = now + 0.18
        hit = True
    if hit:
        o.ld_last_hit = now
        o.ld_rush = min(5, rush + 1)
        if hasattr(w, 'trigger_shake'):
            w.trigger_shake(8 if big else 3, 0.12 if big else 0.06)
    _nfx(w, 'slash', o.pos.copy(), 0.22 if not big else 0.3, ang=math.atan2(d.y, d.x), R=R, arc=arc, big=big, side=(1 if o.ld_combo == 1 else -1), follow=o)
    if big:
        _nfx(w, 'shout', o.pos.copy(), 0.6, txt='찢어발긴다!!', c=(255, 60, 60), follow=o)


def _ld_set_form(p, burst):
''')
rep("            elif k == 'swap':\n", r'''            elif k == 'slash':
                ang = f['ang']; R = f['R']; arc = f['arc']; side = f.get('side', 1)
                sw = -arc + 2 * arc * min(1.0, u / 0.5)
                srf = pygame.Surface((R * 2 + 20, R * 2 + 20), pygame.SRCALPHA)
                cx = R + 10
                n = 3 if f.get('big') else 2
                for j in range(n):
                    off = (j - (n - 1) / 2.0) * 22
                    pts = []
                    for q in range(13):
                        t = -arc + (sw + arc) * q / 12.0
                        aa = ang + side * t
                        rr = R - 30 + off
                        pts.append((cx + int(math.cos(aa) * rr), cx + int(math.sin(aa) * rr)))
                    if len(pts) > 1:
                        pygame.draw.lines(srf, (255, 40, 40, a), False, pts, 16 if f.get('big') else 11)
                        pygame.draw.lines(srf, (255, 230, 220, a), False, pts, 4)
                sc.blit(srf, (x - cx, y - cx))
            elif k == 'swap':
''')
# 빨강 폼 겉모습: 손톱 + 연타 게이지
rep('            pygame.draw.polygon(surf, (255, 255, 255), [(x, y + 5), (x + 12, y + 5), (x + 6, y + 13)])\n',
    '            pygame.draw.polygon(surf, (255, 255, 255), [(x, y + 5), (x + 12, y + 5), (x + 6, y + 13)])\n'
    '            if _bu:\n'
    '                _ad = getattr(self, "_aim_d", None) or vec2(1, 0)\n'
    '                _pv = vec2(-_ad.y, _ad.x)\n'
    '                for _k in (-1, 0, 1):\n'
    '                    _b0 = (x + int(_ad.x * r + _pv.x * _k * 9), y + int(_ad.y * r + _pv.y * _k * 9))\n'
    '                    _b1 = (x + int(_ad.x * (r + 22) + _pv.x * _k * 14), y + int(_ad.y * (r + 22) + _pv.y * _k * 14))\n'
    '                    pygame.draw.line(surf, (255, 230, 230), _b0, _b1, 4)\n'
    '                _rs = getattr(self, "ld_rush", 0) if _now - getattr(self, "ld_last_hit", -9) < 2.0 else 0\n'
    '                for _k in range(_rs):\n'
    '                    pygame.draw.circle(surf, (255, 80 + _k * 30, 40), (x - 24 + _k * 12, y + r + 14), 5)\n')
rep("'[빨강] 스택 폭발 / E 악마의 손: 스택 적 끌어와 내려찍기']", "'[빨강] 3연 손톱 베기·흡혈·이속↑ / E 악마의 손']")

# ================= 84. 라인/폭딜 악마: 가로 벽 · 악마의 손 피해↑ · 낙인/광폭화/방패/약화 =================
rep("                p0 = user.pos + d * 40\n                p1 = user.pos + d * 620\n",
    "                _pv = vec2(-d.y, d.x)\n                _c0 = user.pos + d * 200\n                p0 = _c0 - _pv * 240\n                p1 = _c0 + _pv * 240\n")
rep("                    e.take_damage(self.damage * (1.4 + 0.45 * st), self)\n",
    "                    e.ld_brand_until = now + 5.0\n"
    "                    e.take_damage(self.damage * (3.0 + 0.8 * st), self)\n")
rep("            _nfx(w, 'hand', pt, 0.6)\n",
    "            _nfx(w, 'hand', pt, 0.6)\n"
    "            if hit:\n"
    "                self.ld_frenzy_until = now + 4.0\n"
    "                _nfx(w, 'shout', self.pos.copy(), 1.0, txt='광폭화!', c=(255, 120, 40), follow=self)\n")
# 교대 버프: 파랑=방패, 빨강=질주
rep("                _nfx(w, 'ring', user.pos.copy(), 0.4, r0=30, r1=190, c=(255, 50, 50) if bu else (80, 170, 255))\n",
    "                _nfx(w, 'ring', user.pos.copy(), 0.4, r0=30, r1=190, c=(255, 50, 50) if bu else (80, 170, 255))\n"
    "                if bu:\n                    user.ld_haste_until = w.time + 2.0\n"
    "                else:\n                    user.shield = max(getattr(user, 'shield', 0.0), user.max_hp * 0.15)\n")
# 파랑 창: 약화 디버프
rep("        if b.ld_shot == 1:\n            p.ld_press = min(5, getattr(p, 'ld_press', 0) + 1)\n",
    "        if b.ld_shot == 1:\n            p.ld_press = min(5, getattr(p, 'ld_press', 0) + 1)\n"
    "            p.ld_weak_until = now + 3.0\n")
# 매 프레임 스탯: 광폭화(공속·피해) · 질주
rep("    def _ld_tick(self, dt):\n        w = self.world\n        now = w.time\n        if not hasattr(self, 'ld_burst'):\n            _ld_set_form(self, False)\n",
    "    def _ld_tick(self, dt):\n        w = self.world\n        now = w.time\n        if not hasattr(self, 'ld_burst'):\n            _ld_set_form(self, False)\n"
    "        if self.ld_burst:\n"
    "            _fz = now < getattr(self, 'ld_frenzy_until', 0.0)\n"
    "            self.fire_rate = 0.19 if _fz else 0.3\n"
    "            self.damage = 250 if _fz else 210\n"
    "            self.speed = 330 if now < getattr(self, 'ld_haste_until', 0.0) else 285\n")
rep("Player.take_damage = _em_take\n", r'''Player.take_damage = _em_take
_ld_prev_take = Player.take_damage
def _ld_take(self, dmg, attacker):
    try:
        now = self.world.time
        if now < getattr(self, 'ld_brand_until', 0.0):
            dmg *= 1.25
        if attacker is not None and now < getattr(attacker, 'ld_weak_until', 0.0):
            dmg *= 0.85
    except Exception:
        pass
    return _ld_prev_take(self, dmg, attacker)
Player.take_damage = _ld_take
''')
# 표시: 낙인 · 약화 · 광폭화 오라
rep("    for e in w.players:\n        st = getattr(e, 'ld_press', 0)\n",
    "    for e in w.players:\n"
    "        if not e.alive:\n            continue\n"
    "        ex, ey = int(e.pos.x), int(e.pos.y)\n"
    "        if now < getattr(e, 'ld_brand_until', 0.0):\n"
    "            pygame.draw.circle(sc, (255, 30, 30), (ex, ey), int(e.radius) + 14, 3)\n"
    "            for j in range(4):\n"
    "                aa = now * 2 + j * 1.57\n"
    "                pygame.draw.circle(sc, (255, 60, 60), (ex + int(math.cos(aa) * (e.radius + 14)), ey + int(math.sin(aa) * (e.radius + 14))), 5)\n"
    "            fnt = _ui_font_big(24)\n"
    "            tx = fnt.render('낙인 +25%', True, (255, 90, 90))\n"
    "            sc.blit(tx, (ex - tx.get_width() // 2, ey + int(e.radius) + 18))\n"
    "        if now < getattr(e, 'ld_weak_until', 0.0):\n"
    "            fnt = _ui_font_big(22)\n"
    "            tx = fnt.render('약화 -15%', True, (120, 190, 255))\n"
    "            sc.blit(tx, (ex - tx.get_width() // 2, ey + int(e.radius) + 42))\n"
    "        if e.archetype == 'lane_devil' and getattr(e, 'ld_burst', False) and now < getattr(e, 'ld_frenzy_until', 0.0):\n"
    "            for j in range(10):\n"
    "                aa = j * 0.628 + now * 4\n"
    "                hh = 14 + int(abs(math.sin(now * 9 + j)) * 18)\n"
    "                bx2, by2 = ex + int(math.cos(aa) * (e.radius + 8)), ey + int(math.sin(aa) * (e.radius + 8))\n"
    "                pygame.draw.polygon(sc, (255, 120, 30), [(bx2 - 5, by2), (bx2 + 5, by2), (bx2, by2 - hh)])\n"
    "    for e in w.players:\n        st = getattr(e, 'ld_press', 0)\n")
rep("'[파랑] 창으로 압박 스택 / E 통과 불가 라인 벽'", "'[파랑] 창: 압박+약화 / E 앞을 가로막는 벽 / 교대시 방패'")
rep("'[빨강] 3연 손톱 베기·흡혈·이속↑ / E 악마의 손']", "'[빨강] 3연 베기·흡혈·질주 / E 악마의 손: 낙인+광폭화']")

# ================= 85. 상태이상 시각화 (기절 별 · 둔화 · 호외 표적 · 무례한 자 · 공허 침식 · 파묻힘 · 구덩이 낙하) =================
rep("    for e in w.players:\n        if not e.alive:\n            continue\n        ex, ey = int(e.pos.x), int(e.pos.y)\n",
    "    for e in w.players:\n        if not e.alive:\n            continue\n        ex, ey = int(e.pos.x), int(e.pos.y)\n"
    "        er = int(e.radius)\n"
    "        if now < getattr(e, 'frozen_until', 0.0) and not getattr(e, 'is_boss', False):\n"
    "            for j in range(3):\n"
    "                aa = now * 5 + j * 2.09\n"
    "                sx2, sy2 = ex + int(math.cos(aa) * (er + 4)), ey - er - 16 + int(math.sin(aa) * 6)\n"
    "                pygame.draw.polygon(sc, (255, 230, 60), [(sx2, sy2 - 7), (sx2 + 2, sy2 - 2), (sx2 + 7, sy2), (sx2 + 2, sy2 + 2), (sx2, sy2 + 7), (sx2 - 2, sy2 + 2), (sx2 - 7, sy2), (sx2 - 2, sy2 - 2)])\n"
    "        if now < getattr(e, 'slow_until', 0.0):\n"
    "            for j in range(3):\n"
    "                yy = ey + er + 6 + j * 6\n"
    "                pygame.draw.lines(sc, (110, 200, 255), False, [(ex - 10, yy), (ex, yy + 5), (ex + 10, yy)], 3)\n"
    "        if now < getattr(e, 'mc_mark_until', 0.0):\n"
    "            pygame.draw.circle(sc, (230, 40, 50), (ex, ey), er + 10, 3)\n"
    "            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n"
    "                pygame.draw.line(sc, (230, 40, 50), (ex + dx * (er + 4), ey + dy * (er + 4)), (ex + dx * (er + 18), ey + dy * (er + 18)), 3)\n"
    "            pygame.draw.rect(sc, (245, 240, 220), (ex - 18, ey - er - 44, 36, 20))\n"
    "            pygame.draw.rect(sc, (200, 30, 40), (ex - 18, ey - er - 44, 36, 20), 2)\n"
    "            _tx = _ui_font_big(15).render('호외', True, (200, 30, 40))\n"
    "            sc.blit(_tx, (ex - _tx.get_width() // 2, ey - er - 43))\n"
    "        if now < getattr(e, 'em_rude_until', 0.0):\n"
    "            _tx = _ui_font_big(20).render('무례한 자', True, (255, 215, 120))\n"
    "            pygame.draw.rect(sc, (40, 30, 20), (ex - _tx.get_width() // 2 - 6, ey - er - 70, _tx.get_width() + 12, 26), border_radius=8)\n"
    "            sc.blit(_tx, (ex - _tx.get_width() // 2, ey - er - 68))\n"
    "        _vs = getattr(e, 'vw_stack', 0)\n"
    "        if _vs:\n"
    "            for j in range(3):\n"
    "                pygame.draw.circle(sc, (170, 80, 255) if j < _vs else (60, 40, 80), (ex - 14 + j * 14, ey + er + 30), 6)\n"
    "        if now < getattr(e, 'sp_buried_until', 0.0):\n"
    "            pygame.draw.ellipse(sc, (110, 75, 40), (ex - er - 14, ey - 4, 2 * er + 28, er + 14))\n"
    "            pygame.draw.ellipse(sc, (70, 45, 25), (ex - er - 14, ey - 4, 2 * er + 28, er + 14), 3)\n"
    "        if now < getattr(e, 'sp_inpit_until', 0.0):\n"
    "            pygame.draw.circle(sc, (200, 160, 100), (ex, ey), er + 12, 3)\n"
    "        if now < getattr(e, 'mp_root_until', 0.0):\n"
    "            for j in range(4):\n"
    "                aa = j * 1.57 + 0.78\n"
    "                pygame.draw.line(sc, (0, 255, 140), (ex + int(math.cos(aa) * (er + 2)), ey + int(math.sin(aa) * (er + 2))), (ex + int(math.cos(aa) * (er + 20)), ey + int(math.sin(aa) * (er + 20))), 4)\n")

# ================= 86. 신캐 그릭기프터 (트로이 목마 · 함정 선물 · 리본 포장) =================
rep('    "lane_devil",\n]\nBRAWLER_SKILL_NAMES', '    "lane_devil",\n    "greek_gifter",\n]\nBRAWLER_SKILL_NAMES')
rep('    "lane_devil": {"Q": "악마 교대", "E": "라인 긋기 / 원콤", "DASH": "악마의 걸음"},',
    '    "lane_devil": {"Q": "악마 교대", "E": "라인 긋기 / 원콤", "DASH": "악마의 걸음"},\n    "greek_gifter": {"Q": "수상한 선물", "E": "트로이 목마", "DASH": "선물 배달"},')
rep('    "lane_devil": "라인전의 악마와 폭딜의 악마",\n', '    "lane_devil": "라인전의 악마와 폭딜의 악마",\n    "greek_gifter": "그릭기프터",\n')
rep('    "lane_devil": "assassin",\n', '    "lane_devil": "assassin",\n    "greek_gifter": "controller",\n', 2)
rep('    "lane_devil": (2300, 95, 0.4, 520, 230),', '    "lane_devil": (2300, 95, 0.4, 520, 230),\n    "greek_gifter": (2400, 105, 0.45, 430, 225),')
rep('        elif self.archetype == "lane_devil":\n            self.max_hp = 2300\n',
    '        elif self.archetype == "greek_gifter":\n            self.max_hp = 2400\n            self.speed = 225\n            self.damage = 105\n            self.fire_rate = 0.45\n            self.range = 430\n            self.bullet_speed = 780\n'
    '        elif self.archetype == "lane_devil":\n            self.max_hp = 2300\n')
rep('        if self.archetype == "lane_devil":\n            self.skill_q = Skill(3.0)',
    '        if self.archetype == "greek_gifter":\n            self.skill_q = Skill(5.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(13.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "lane_devil":\n            self.skill_q = Skill(3.0)')
rep("        if a == 'lane_devil':\n            if not self.can_use(t):\n", r'''        if a == 'greek_gifter':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
            user._aim_d = d
            if mode == 'q':
                L = min(340.0, max(90.0, aim_dir.length())) if aim_dir.length_squared() > 0 else 220.0
                pp = user.pos + d * L
                gx, gy = int(pp.x // TILE), int(pp.y // TILE)
                if w.grid.blocked(gx, gy):
                    pp = user.pos + d * 70
                gs = [x for x in getattr(w, 'gg_gifts', []) if x[1] > w.time]
                mine = [x for x in gs if x[2] is user]
                if len(mine) >= 3:
                    gs.remove(mine[0])
                gs.append([pp, w.time + 14.0, user, w.time + 0.4, random.choice(('boom', 'soldier', 'curse'))])
                w.gg_gifts = gs
                _nfx(w, 'ring', pp.copy(), 0.35, r0=10, r1=80, c=(255, 215, 80))
                _nfx(w, 'bubble', user.pos.copy(), 0.9, txt='선물이에요~', follow=user)
            else:
                user.gg_horse_until = w.time + 3.0
                _nfx(w, 'ring', user.pos.copy(), 0.5, r0=20, r1=160, c=(170, 120, 60))
                _nfx(w, 'shout', user.pos.copy(), 0.9, txt='트로이 목마!', c=(230, 180, 90), follow=user)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(5, 0.15)
            return
        if a == 'lane_devil':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'lane_devil':\n            _new_kit_intro(self)\n",
    "        elif self.archetype == 'greek_gifter':\n            _new_kit_intro(self)\n            self._gg_tick(dt)\n"
    "        elif self.archetype == 'lane_devil':\n            _new_kit_intro(self)\n")
rep("    def _ld_boom(self, e):\n", r'''    def _gg_open(self, g, e):
        w = self.world
        now = w.time
        kind = g[4]
        pt = g[0]
        _nfx(w, 'giftpop', pt.copy(), 0.6)
        if kind == 'boom':
            for o in w.players:
                if o.alive and o.team != self.team and o.archetype != 'heist_safe' and (o.pos - pt).length() < 150:
                    o.take_damage(self.damage * 3.2, self)
                    kd = o.pos - pt
                    if kd.length_squared() > 0:
                        o.knockback_dir = kd.normalize(); o.knockback_speed = 850.0; o.knockback_until = now + 0.2
            _nfx(w, 'boom', pt.copy(), 0.55, st=3)
            _nfx(w, 'shout', pt.copy(), 1.0, txt='깜짝 폭탄!!', c=(255, 90, 50))
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(11, 0.25)
        elif kind == 'soldier':
            for o in w.players:
                if o.alive and o.team != self.team and o.archetype != 'heist_safe' and (o.pos - pt).length() < 140:
                    o.take_damage(self.damage * 1.8, self)
                    o.frozen_until = max(getattr(o, 'frozen_until', 0.0), now + 1.4)
            _nfx(w, 'spears', pt.copy(), 0.7)
            _nfx(w, 'shout', pt.copy(), 1.0, txt='스파르타!!', c=(255, 200, 80))
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(8, 0.2)
        else:
            e.gg_curse_until = now + 6.0
            e.take_damage(self.damage * 1.0, self)
            _nfx(w, 'ring', pt.copy(), 0.6, r0=10, r1=140, c=(150, 60, 200))
            _nfx(w, 'shout', pt.copy(), 1.0, txt='판도라의 저주!', c=(190, 110, 255))

    def _gg_tick(self, dt):
        w = self.world
        now = w.time
        gs = getattr(w, 'gg_gifts', [])
        for g in list(gs):
            if g[2] is not self:
                continue
            if now >= g[1]:
                gs.remove(g)
                continue
            if now < g[3]:
                continue
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - g[0]).length() < e.radius + 40:
                    if g in gs:
                        gs.remove(g)
                    self._gg_open(g, e)
                    break
        hu = getattr(self, 'gg_horse_until', 0.0)
        if hu > 0 and now >= hu:
            self.gg_horse_until = 0.0
            for i in range(10):
                aa = i * 0.628
                dv = vec2(math.cos(aa), math.sin(aa))
                nb = Bullet(self, self.pos + dv * 30, dv * 900, self.damage * 1.1, radius=10, max_dist=320)
                nb.gg_spear = True
                w.bullets.append(nb)
            for o in w.players:
                if o.alive and o.team != self.team and o.archetype != 'heist_safe' and (o.pos - self.pos).length() < 170:
                    o.frozen_until = max(getattr(o, 'frozen_until', 0.0), now + 0.9)
                    o.take_damage(self.damage * 1.5, self)
            _nfx(w, 'spears', self.pos.copy(), 0.8)
            _nfx(w, 'shout', self.pos.copy(), 1.1, txt='목마에서 병사들이!!', c=(255, 210, 90))
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(12, 0.3)

    def _ld_boom(self, e):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'lane_devil' and getattr(self, 'ld_burst', False):\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'greek_gifter':\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.gg_ribbon = True\n                _b.radius = 12\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'lane_devil' and getattr(self, 'ld_burst', False):\n")
rep("    elif a == 'lane_devil' and getattr(b, 'ld_shot', 0) and p.archetype != 'heist_safe':\n",
    "    elif a == 'greek_gifter' and getattr(b, 'gg_ribbon', False) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        p.gg_wrap = getattr(p, 'gg_wrap', 0) + 1\n"
    "        _nfx(w, 'ring', p.pos.copy(), 0.25, r0=8, r1=50, c=(255, 80, 120))\n"
    "        if p.gg_wrap >= 4:\n"
    "            p.gg_wrap = 0\n"
    "            p.gg_wrapped_until = now + 1.2\n"
    "            p.frozen_until = max(getattr(p, 'frozen_until', 0.0), now + 1.2)\n"
    "            dmg += o.damage * 0.8\n"
    "            _nfx(w, 'shout', p.pos.copy(), 1.0, txt='포장 완료!', c=(255, 100, 150))\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(6, 0.15)\n"
    "    elif a == 'lane_devil' and getattr(b, 'ld_shot', 0) and p.archetype != 'heist_safe':\n")
# 목마: 받는 피해 60% 감소 + 이동 느림
rep("Player.take_damage = _ld_take\n", r'''Player.take_damage = _ld_take
_gg_prev_take = Player.take_damage
def _gg_take(self, dmg, attacker):
    try:
        now = self.world.time
        if now < getattr(self, 'gg_horse_until', 0.0):
            dmg *= 0.4
        if attacker is not None and now < getattr(attacker, 'gg_curse_until', 0.0):
            dmg *= 0.7
    except Exception:
        pass
    return _gg_prev_take(self, dmg, attacker)
Player.take_damage = _gg_take
''')
rep("    def _gg_tick(self, dt):\n        w = self.world\n        now = w.time\n",
    "    def _gg_tick(self, dt):\n        w = self.world\n        now = w.time\n"
    "        self.speed = 150 if now < getattr(self, 'gg_horse_until', 0.0) else 225\n")
rep("Bullet.draw = _ld_bdraw\n", r'''Bullet.draw = _ld_bdraw
_gg_bdraw_prev = Bullet.draw
def _gg_bdraw(self, surf):
    if getattr(self, 'gg_ribbon', False) or getattr(self, 'gg_spear', False):
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            if getattr(self, 'gg_spear', False):
                v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
                pygame.draw.line(surf, (120, 80, 40), (x - int(v.x * 40), y - int(v.y * 40)), (x, y), 5)
                pygame.draw.polygon(surf, (220, 170, 70), [(x + int(v.x * 16), y + int(v.y * 16)), (x - int(v.y * 7), y + int(v.x * 7)), (x + int(v.y * 7), y - int(v.x * 7))])
                return
            t = self.owner.world.time * 10 if self.owner is not None else 0
            pygame.draw.rect(surf, (255, 255, 255), (x - 10, y - 10, 20, 20), border_radius=3)
            pygame.draw.rect(surf, (230, 50, 90), (x - 10, y - 10, 20, 20), 3, border_radius=3)
            pygame.draw.line(surf, (230, 50, 90), (x, y - 10), (x, y + 10), 4)
            pygame.draw.line(surf, (230, 50, 90), (x - 10, y), (x + 10, y), 4)
            for s in (-1, 1):
                pygame.draw.ellipse(surf, (255, 90, 130), (x + (s * 9 if s > 0 else -17), y - 18 + int(math.sin(t) * 2), 9, 8))
            return
        except Exception:
            pass
    _gg_bdraw_prev(self, surf)
Bullet.draw = _gg_bdraw
''')
rep("            elif k == 'swap':\n", r'''            elif k == 'giftpop':
                s = 1.0 + u * 1.5
                for sx2 in (-1, 1):
                    lx = x + sx2 * int(30 + 90 * u)
                    ly = y - int(120 * u) + int(200 * u * u)
                    pygame.draw.rect(sc, (230, 50, 90), (lx - 22, ly - 8, 44, 16))
                    pygame.draw.rect(sc, (255, 215, 80), (lx - 4, ly - 8, 8, 16))
                for j in range(12):
                    aa = j * 0.5236
                    rr = int(20 + 140 * u)
                    c = ((255, 215, 80), (230, 50, 90), (90, 200, 255))[j % 3]
                    pygame.draw.rect(sc, c, (x + int(math.cos(aa) * rr) - 5, y + int(math.sin(aa) * rr) - 3, 10, 6))
            elif k == 'spears':
                for j in range(12):
                    aa = j * 0.5236
                    L4 = int(40 + 150 * min(1.0, u / 0.3))
                    tip = (x + int(math.cos(aa) * L4), y + int(math.sin(aa) * L4))
                    base = (x + int(math.cos(aa) * 30), y + int(math.sin(aa) * 30))
                    pygame.draw.line(sc, (120, 80, 40), base, tip, 6)
                    pygame.draw.polygon(sc, (230, 180, 70), [(tip[0] + int(math.cos(aa) * 20), tip[1] + int(math.sin(aa) * 20)), (tip[0] - int(math.sin(aa) * 9), tip[1] + int(math.cos(aa) * 9)), (tip[0] + int(math.sin(aa) * 9), tip[1] - int(math.cos(aa) * 9))])
                for j in range(6):
                    aa = j * 1.047 + 0.5
                    hx, hy = x + int(math.cos(aa) * 95), y + int(math.sin(aa) * 95)
                    pygame.draw.circle(sc, (200, 150, 60), (hx, hy), 20)
                    pygame.draw.circle(sc, (120, 80, 30), (hx, hy), 20, 3)
                    pygame.draw.rect(sc, (200, 30, 30), (hx - 4, hy - 30, 8, 14))
            elif k == 'swap':
''')
# 바닥 선물 + 저주 / 포장 표시
rep("    for e in w.players:\n        if not e.alive:\n            continue\n        ex, ey = int(e.pos.x), int(e.pos.y)\n        er = int(e.radius)\n",
    "    for g in getattr(w, 'gg_gifts', []):\n"
    "        if now < g[1]:\n"
    "            gx2, gy2 = int(g[0].x), int(g[0].y) + int(math.sin(now * 3 + gx2 if False else now * 3) * 3)\n"
    "            pygame.draw.ellipse(sc, (0, 0, 0), (gx2 - 30, gy2 + 18, 60, 16))\n"
    "            pygame.draw.rect(sc, (60, 170, 255), (gx2 - 26, gy2 - 20, 52, 42), border_radius=5)\n"
    "            pygame.draw.rect(sc, (20, 60, 140), (gx2 - 26, gy2 - 20, 52, 42), 3, border_radius=5)\n"
    "            pygame.draw.rect(sc, (255, 215, 80), (gx2 - 5, gy2 - 20, 10, 42))\n"
    "            pygame.draw.rect(sc, (255, 215, 80), (gx2 - 26, gy2 - 4, 52, 10))\n"
    "            pygame.draw.ellipse(sc, (255, 215, 80), (gx2 - 22, gy2 - 36, 20, 16))\n"
    "            pygame.draw.ellipse(sc, (255, 215, 80), (gx2 + 2, gy2 - 36, 20, 16))\n"
    "            _tq = _ui_font_big(22).render('?', True, (255, 255, 255))\n"
    "            sc.blit(_tq, (gx2 + 14, gy2 - 52))\n"
    "    for e in w.players:\n        if not e.alive:\n            continue\n        ex, ey = int(e.pos.x), int(e.pos.y)\n        er = int(e.radius)\n"
    "        if now < getattr(e, 'gg_curse_until', 0.0):\n"
    "            for j in range(3):\n"
    "                aa = now * 1.5 + j * 2.09\n"
    "                pygame.draw.circle(sc, (150, 60, 200), (ex + int(math.cos(aa) * (er + 16)), ey + int(math.sin(aa) * (er + 16))), 7)\n"
    "            _tx = _ui_font_big(20).render('저주 -30%', True, (190, 110, 255))\n"
    "            sc.blit(_tx, (ex - _tx.get_width() // 2, ey + er + 62))\n"
    "        if now < getattr(e, 'gg_wrapped_until', 0.0):\n"
    "            pygame.draw.rect(sc, (255, 100, 150), (ex - er - 4, ey - er - 4, 2 * er + 8, 2 * er + 8), 4, border_radius=6)\n"
    "            pygame.draw.line(sc, (255, 100, 150), (ex, ey - er - 4), (ex, ey + er + 4), 5)\n"
    "            pygame.draw.line(sc, (255, 100, 150), (ex - er - 4, ey), (ex + er + 4, ey), 5)\n"
    "            pygame.draw.ellipse(sc, (255, 130, 170), (ex - 18, ey - er - 20, 16, 14))\n"
    "            pygame.draw.ellipse(sc, (255, 130, 170), (ex + 2, ey - er - 20, 16, 14))\n"
    "        _gw = getattr(e, 'gg_wrap', 0)\n"
    "        if _gw:\n"
    "            for j in range(4):\n"
    "                pygame.draw.rect(sc, (255, 100, 150) if j < _gw else (70, 40, 50), (ex - 26 + j * 14, ey + er + 44, 10, 10))\n")
rep('        if self.alive and self.archetype == "lane_devil":\n', r'''        if self.alive and self.archetype == "greek_gifter":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _now = self.world.time
            if _now < getattr(self, "gg_horse_until", 0.0):
                _bob = int(math.sin(_now * 8) * 3)
                pygame.draw.rect(surf, (150, 100, 50), (x - 46, y - 18 + _bob, 92, 40), border_radius=10)
                pygame.draw.rect(surf, (90, 55, 25), (x - 46, y - 18 + _bob, 92, 40), 3, border_radius=10)
                for _lx in (-34, -14, 14, 34):
                    pygame.draw.rect(surf, (120, 80, 40), (x + _lx - 5, y + 20 + _bob, 10, 22))
                pygame.draw.rect(surf, (150, 100, 50), (x + 30, y - 52 + _bob, 20, 42), border_radius=6)
                pygame.draw.rect(surf, (150, 100, 50), (x + 30, y - 62 + _bob, 40, 22), border_radius=8)
                pygame.draw.circle(surf, (20, 10, 5), (x + 58, y - 54 + _bob), 3)
                pygame.draw.polygon(surf, (200, 40, 40), [(x + 30, y - 62 + _bob), (x + 20, y - 40 + _bob), (x + 34, y - 46 + _bob)])
                for _wx in (-30, 30):
                    pygame.draw.circle(surf, (90, 55, 25), (x + _wx, y + 44 + _bob), 9)
                _rem = getattr(self, "gg_horse_until", 0.0) - _now
                pygame.draw.rect(surf, (30, 30, 30), (x - 30, y - 34 + _bob, 60, 6))
                pygame.draw.rect(surf, (255, 210, 90), (x - 30, y - 34 + _bob, int(60 * _rem / 3.0), 6))
            else:
                pygame.draw.circle(surf, (120, 80, 30), (x, y), r + 4)
                pygame.draw.circle(surf, (230, 200, 170), (x, y), r)
                pygame.draw.ellipse(surf, (200, 150, 60), (x - r - 2, y - r - 6, 2 * r + 4, r + 4))
                pygame.draw.rect(surf, (200, 150, 60), (x - r - 2, y - r * 0.4, 8, r))
                pygame.draw.rect(surf, (200, 150, 60), (x + r - 6, y - r * 0.4, 8, r))
                for _k in range(9):
                    pygame.draw.circle(surf, (210, 30, 30), (x - 16 + _k * 4, y - r - 10 - int(math.sin(_k * 0.39) * 10)), 5)
                pygame.draw.circle(surf, (40, 30, 20), (x - 6, y + 2), 3)
                pygame.draw.circle(surf, (40, 30, 20), (x + 6, y + 2), 3)
                pygame.draw.arc(surf, (120, 50, 30), (x - 8, y + 4, 16, 10), 3.5, 6.0, 2)
                _ad = getattr(self, "_aim_d", None) or vec2(1, 0)
                _gx, _gy = x + int(_ad.x * (r + 14)), y + int(_ad.y * (r + 14))
                pygame.draw.rect(surf, (60, 170, 255), (_gx - 11, _gy - 11, 22, 22), border_radius=3)
                pygame.draw.rect(surf, (255, 215, 80), (_gx - 3, _gy - 11, 6, 22))
                pygame.draw.rect(surf, (255, 215, 80), (_gx - 11, _gy - 3, 22, 6))
        if self.alive and self.archetype == "lane_devil":
''')
rep("_NEW_KIT = {", "_NEW_KIT = {'greek_gifter': ['[평타] 선물 투척: 4번 맞히면 포장(묶기)', '[Q] 수상한 선물: 밟으면 폭탄/스파르타 병사/저주', '[E] 트로이 목마: 3초 단단해진 뒤 병사 폭발'], ")

# ================= 87. 그릭기프터: 진짜 스파르타 병사 소환 · 선물 무한 유지 =================
rep("                gs.append([pp, w.time + 14.0, user, w.time + 0.4, random.choice(('boom', 'soldier', 'curse'))])\n",
    "                gs.append([pp, w.time + 1e9, user, w.time + 0.4, random.choice(('boom', 'soldier', 'curse'))])\n")
rep("'[Q] 수상한 선물: 밟으면 폭탄/스파르타 병사/저주'", "'[Q] 수상한 선물(무한 유지, 3개): 폭탄/병사 소환/저주'")
rep("'[E] 트로이 목마: 3초 단단해진 뒤 병사 폭발'", "'[E] 트로이 목마: 3초 버틴 뒤 병사 3명 출격'")
rep("            _nfx(w, 'spears', pt.copy(), 0.7)\n            _nfx(w, 'shout', pt.copy(), 1.0, txt='스파르타!!', c=(255, 200, 80))\n",
    "            _nfx(w, 'spears', pt.copy(), 0.7)\n            _nfx(w, 'shout', pt.copy(), 1.0, txt='스파르타!!', c=(255, 200, 80))\n"
    "            _gg_spawn(self, pt, 2)\n")
rep("            _nfx(w, 'shout', self.pos.copy(), 1.1, txt='목마에서 병사들이!!', c=(255, 210, 90))\n",
    "            _nfx(w, 'shout', self.pos.copy(), 1.1, txt='목마에서 병사들이!!', c=(255, 210, 90))\n"
    "            _gg_spawn(self, self.pos, 3)\n")
rep("def _ld_slash(o, d):\n", r'''def _gg_spawn(o, pt, n):
    w = o.world
    L = [s for s in getattr(w, 'gg_sold', []) if s['hp'] > 0 and w.time < s['until']]
    for i in range(n):
        aa = random.uniform(0, 6.28)
        L.append({'pos': pt + vec2(math.cos(aa), math.sin(aa)) * 40, 'hp': 450.0, 'mhp': 450.0, 'o': o, 'until': w.time + 9.0, 'cd': 0.0, 'stab': -9.0, 'dir': vec2(1, 0)})
    mine = [s for s in L if s['o'] is o]
    while len(mine) > 5:
        L.remove(mine[0]); mine.pop(0)
    w.gg_sold = L


def _gg_sold_tick(o, dt):
    w = o.world
    now = w.time
    L = getattr(w, 'gg_sold', [])
    if not L:
        return
    for s in list(L):
        if s['o'] is not o:
            continue
        if s['hp'] <= 0 or now >= s['until'] or not o.alive:
            L.remove(s)
            _nfx(w, 'ring', s['pos'].copy(), 0.35, r0=10, r1=60, c=(200, 150, 60))
            continue
        tg = None; bd = 600.0
        for e in w.players:
            if e.alive and e.team != o.team and e.archetype != 'heist_safe':
                dd = (e.pos - s['pos']).length()
                if dd < bd:
                    bd, tg = dd, e
        if tg is not None:
            dv = tg.pos - s['pos']
            if dv.length_squared() > 0:
                s['dir'] = dv.normalize()
            if bd > tg.radius + 44:
                np2 = s['pos'] + s['dir'] * 210 * dt
                gx, gy = int(np2.x // TILE), int(np2.y // TILE)
                if not w.grid.blocked(gx, gy):
                    s['pos'] = np2
            elif now >= s['cd']:
                s['cd'] = now + 0.7
                s['stab'] = now
                tg.take_damage(o.damage * 0.7, o)
                _nfx(w, 'ring', tg.pos.copy(), 0.2, r0=8, r1=40, c=(230, 180, 70))
        for b in w.bullets:
            if b.alive and b.owner is not None and getattr(b.owner, 'team', None) != o.team and (b.pos - s['pos']).length() < 24:
                b.alive = False
                s['hp'] -= getattr(b, 'damage', 100)
                _nfx(w, 'spark', s['pos'].copy(), 0.2)


def _ld_slash(o, d):
''')
rep("    def _gg_tick(self, dt):\n        w = self.world\n        now = w.time\n",
    "    def _gg_tick(self, dt):\n        w = self.world\n        now = w.time\n        _gg_sold_tick(self, dt)\n")
rep("    for g in getattr(w, 'gg_gifts', []):\n",
    "    for s in getattr(w, 'gg_sold', []):\n"
    "        if s['hp'] <= 0 or now >= s['until']:\n            continue\n"
    "        sx3, sy3 = int(s['pos'].x), int(s['pos'].y)\n"
    "        dv = s['dir']\n"
    "        st2 = now - s['stab']\n"
    "        th = 26 if st2 < 0.15 else 0\n"
    "        pygame.draw.ellipse(sc, (0, 0, 0), (sx3 - 18, sy3 + 12, 36, 12))\n"
    "        pygame.draw.circle(sc, (190, 140, 60), (sx3, sy3), 17)\n"
    "        pygame.draw.circle(sc, (110, 70, 25), (sx3, sy3), 17, 3)\n"
    "        for k2 in range(7):\n"
    "            pygame.draw.circle(sc, (210, 30, 30), (sx3 - 12 + k2 * 4, sy3 - 18 - int(math.sin(k2 * 0.5) * 7)), 4)\n"
    "        pygame.draw.rect(sc, (20, 15, 10), (sx3 - 7, sy3 - 3, 14, 4))\n"
    "        pv2 = vec2(-dv.y, dv.x)\n"
    "        shx, shy = sx3 - int(pv2.x * 18) + int(dv.x * 6), sy3 - int(pv2.y * 18) + int(dv.y * 6)\n"
    "        pygame.draw.circle(sc, (170, 30, 30), (shx, shy), 13)\n"
    "        pygame.draw.circle(sc, (230, 190, 80), (shx, shy), 13, 3)\n"
    "        b0 = (sx3 + int(pv2.x * 14), sy3 + int(pv2.y * 14))\n"
    "        b1 = (b0[0] + int(dv.x * (40 + th)), b0[1] + int(dv.y * (40 + th)))\n"
    "        pygame.draw.line(sc, (110, 70, 30), (b0[0] - int(dv.x * 14), b0[1] - int(dv.y * 14)), b1, 4)\n"
    "        pygame.draw.polygon(sc, (230, 190, 90), [(b1[0] + int(dv.x * 14), b1[1] + int(dv.y * 14)), (b1[0] - int(pv2.x * 6), b1[1] - int(pv2.y * 6)), (b1[0] + int(pv2.x * 6), b1[1] + int(pv2.y * 6))])\n"
    "        pygame.draw.rect(sc, (30, 30, 30), (sx3 - 18, sy3 - 32, 36, 5))\n"
    "        pygame.draw.rect(sc, (90, 220, 90) if s['o'].team == 0 else (230, 80, 80), (sx3 - 18, sy3 - 32, int(36 * max(0.0, s['hp']) / s['mhp']), 5))\n"
    "    for g in getattr(w, 'gg_gifts', []):\n")

# ================= 88. 신캐 옵디시언 (열기 게이지 · 용암탄 · 과열 · 급랭 결정 · 용암 균열) =================
rep('    "greek_gifter",\n]\nBRAWLER_SKILL_NAMES', '    "greek_gifter",\n    "obsidian",\n]\nBRAWLER_SKILL_NAMES')
rep('    "greek_gifter": {"Q": "수상한 선물", "E": "트로이 목마", "DASH": "선물 배달"},',
    '    "greek_gifter": {"Q": "수상한 선물", "E": "트로이 목마", "DASH": "선물 배달"},\n    "obsidian": {"Q": "급랭 결정", "E": "용암 균열", "DASH": "흑요석 미끄럼"},')
rep('    "greek_gifter": "그릭기프터",\n', '    "greek_gifter": "그릭기프터",\n    "obsidian": "옵디시언",\n')
rep('    "greek_gifter": "controller",\n', '    "greek_gifter": "controller",\n    "obsidian": "tank",\n', 2)
rep('    "greek_gifter": (2400, 105, 0.45, 430, 225),', '    "greek_gifter": (2400, 105, 0.45, 430, 225),\n    "obsidian": (2900, 100, 0.36, 400, 215),')
rep('        elif self.archetype == "greek_gifter":\n            self.max_hp = 2400\n',
    '        elif self.archetype == "obsidian":\n            self.max_hp = 2900\n            self.speed = 215\n            self.damage = 100\n            self.fire_rate = 0.36\n            self.range = 400\n            self.bullet_speed = 820\n'
    '        elif self.archetype == "greek_gifter":\n            self.max_hp = 2400\n')
rep('        if self.archetype == "greek_gifter":\n            self.skill_q = Skill(5.0)',
    '        if self.archetype == "obsidian":\n            self.skill_q = Skill(7.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(9.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "greek_gifter":\n            self.skill_q = Skill(5.0)')
rep("        if a == 'greek_gifter':\n            if not self.can_use(t):\n", r'''        if a == 'obsidian':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
            user._aim_d = d
            if mode == 'q':
                ht = getattr(user, 'ob_heat', 0.0)
                user.ob_heat = 0.0
                user.ob_over = False
                user.shield = max(getattr(user, 'shield', 0.0), 200 + ht * 9)
                user.ob_shell_until = w.time + 3.0
                R = 120 + ht * 1.3
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe' and (e.pos - user.pos).length() < R:
                        e.take_damage(user.damage * (1.0 + ht / 30.0), user)
                        e.slow_until = max(getattr(e, 'slow_until', 0.0), w.time + 1.5)
                        e.slow_amount = 0.4
                _nfx(w, 'shards', user.pos.copy(), 0.6, R=R)
                _nfx(w, 'ring', user.pos.copy(), 0.5, r0=30, r1=R, c=(120, 90, 200))
                _nfx(w, 'shout', user.pos.copy(), 0.9, txt='급랭!' if ht < 60 else '급랭 결정!!', c=(170, 140, 255), follow=user)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(4 + int(ht / 12), 0.2)
            else:
                user.ob_crack = [user.pos.copy(), d, w.time + 0.6, getattr(user, 'ob_heat', 0.0) >= 60]
                _nfx(w, 'crack', user.pos.copy(), 0.6, dv=d, hot=user.ob_crack[3])
            return
        if a == 'greek_gifter':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'greek_gifter':\n            _new_kit_intro(self)\n",
    "        elif self.archetype == 'obsidian':\n            self._ob_tick(dt)\n"
    "        elif self.archetype == 'greek_gifter':\n            _new_kit_intro(self)\n")
rep("    def _gg_open(self, g, e):\n", r'''    def _ob_tick(self, dt):
        w = self.world
        now = w.time
        ht = getattr(self, 'ob_heat', 0.0)
        if now - getattr(self, 'ob_last_shot', -9) > 0.8:
            ht = max(0.0, ht - 9.0 * dt)
        if ht >= 100 and not getattr(self, 'ob_over', False):
            self.ob_over = True
            _nfx(w, 'shout', self.pos.copy(), 1.0, txt='과열!!', c=(255, 90, 20), follow=self)
        if getattr(self, 'ob_over', False):
            if ht < 40:
                self.ob_over = False
            else:
                self.hp -= self.max_hp * 0.035 * dt
                if self.hp <= 1:
                    self.hp = 1
        self.ob_heat = ht
        self.fire_rate = 0.24 if ht >= 60 else 0.36
        for e in w.players:
            if e.alive and now < getattr(e, 'ob_burn_until', 0.0) and now >= getattr(e, 'ob_burn_tk', 0.0):
                e.ob_burn_tk = now + 0.5
                e.take_damage(28, self)
        cr = getattr(self, 'ob_crack', None)
        if cr is not None and now >= cr[2]:
            self.ob_crack = None
            p0, d, hot = cr[0], cr[1], cr[3]
            for i in range(1, 8):
                pp = p0 + d * (i * 62)
                _nfx(w, 'spike', pp, 0.7, hot=hot, s=1.0 + i * 0.06)
            for e in w.players:
                if not e.alive or e.team == self.team or e.archetype == 'heist_safe':
                    continue
                rel = e.pos - p0
                tt = rel.dot(d)
                if 20 < tt < 470 and abs(rel.x * d.y - rel.y * d.x) < 46 + e.radius:
                    e.take_damage(self.damage * (2.8 if hot else 2.0), self)
                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), w.time + 0.8)
                    if hot:
                        e.ob_burn_until = now + 3.0
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(9, 0.22)

    def _gg_open(self, g, e):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'greek_gifter':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'obsidian':\n"
    "            _hot = getattr(self, 'ob_heat', 0.0) >= 60\n"
    "            self.ob_heat = min(110.0, getattr(self, 'ob_heat', 0.0) + 11.0)\n"
    "            self.ob_last_shot = self.world.time\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.ob_shot = 2 if _hot else 1\n"
    "                if _hot:\n                    _b.damage *= 1.5\n                    _b.radius = 13\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'greek_gifter':\n")
rep("    elif a == 'greek_gifter' and getattr(b, 'gg_ribbon', False) and p.archetype != 'heist_safe':\n",
    "    elif a == 'obsidian' and getattr(b, 'ob_shot', 0) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        if b.ob_shot == 2:\n"
    "            p.ob_burn_until = now + 2.5\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.3, r0=10, r1=70, c=(255, 120, 30))\n"
    "        else:\n"
    "            _nfx(w, 'spark', p.pos.copy(), 0.25)\n"
    "    elif a == 'greek_gifter' and getattr(b, 'gg_ribbon', False) and p.archetype != 'heist_safe':\n")
rep("Bullet.draw = _gg_bdraw\n", r'''Bullet.draw = _gg_bdraw
_ob_bdraw_prev = Bullet.draw
def _ob_bdraw(self, surf):
    k = getattr(self, 'ob_shot', 0)
    if k:
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            pv = vec2(-v.y, v.x)
            pts = [(x + int(v.x * 16), y + int(v.y * 16)), (x + int(pv.x * 8), y + int(pv.y * 8)), (x - int(v.x * 12), y - int(v.y * 12)), (x - int(pv.x * 8), y - int(pv.y * 8))]
            if k == 2:
                pygame.draw.circle(surf, (255, 90, 20), (x - int(v.x * 10), y - int(v.y * 10)), 12)
                pygame.draw.circle(surf, (255, 200, 60), (x - int(v.x * 18), y - int(v.y * 18)), 6)
                pygame.draw.polygon(surf, (255, 140, 40), pts)
                pygame.draw.polygon(surf, (90, 20, 0), pts, 2)
            else:
                pygame.draw.polygon(surf, (25, 15, 40), pts)
                pygame.draw.polygon(surf, (160, 120, 255), pts, 2)
                pygame.draw.line(surf, (230, 220, 255), pts[0], pts[2], 1)
            return
        except Exception:
            pass
    _ob_bdraw_prev(self, surf)
Bullet.draw = _ob_bdraw
''')
rep("            elif k == 'giftpop':\n", r'''            elif k == 'shards':
                R = f.get('R', 150)
                for j in range(16):
                    aa = j * 0.3927
                    rr = int(R * min(1.0, u / 0.25))
                    tip = (x + int(math.cos(aa) * rr), y + int(math.sin(aa) * rr))
                    b0 = (x + int(math.cos(aa - 0.15) * 26), y + int(math.sin(aa - 0.15) * 26))
                    b1 = (x + int(math.cos(aa + 0.15) * 26), y + int(math.sin(aa + 0.15) * 26))
                    pygame.draw.polygon(sc, (30, 18, 50), [b0, b1, tip])
                    pygame.draw.polygon(sc, (170, 140, 255), [b0, b1, tip], 2)
            elif k == 'crack':
                d = f['dv']; hot = f.get('hot')
                L5 = int(470 * min(1.0, u / 0.8))
                pts = []
                for q in range(0, L5 + 1, 24):
                    o2 = ((q * 37) % 23 - 11)
                    pts.append((x + int(d.x * q - d.y * o2), y + int(d.y * q + d.x * o2)))
                if len(pts) > 1:
                    pygame.draw.lines(sc, (40, 10, 0), False, pts, 14)
                    pygame.draw.lines(sc, (255, 120, 30) if hot else (255, 70, 20), False, pts, 6)
                    pygame.draw.lines(sc, (255, 230, 120), False, pts, 2)
            elif k == 'spike':
                hot = f.get('hot'); s2 = f.get('s', 1.0)
                hh = int(80 * s2 * min(1.0, u / 0.15) * (1 - max(0.0, u - 0.7) / 0.3))
                for ox, sc2 in ((-18, 0.7), (0, 1.0), (18, 0.8)):
                    h2 = int(hh * sc2)
                    poly = [(x + ox - 13, y + 10), (x + ox + 13, y + 10), (x + ox, y + 10 - h2)]
                    pygame.draw.polygon(sc, (30, 18, 50), poly)
                    pygame.draw.polygon(sc, (255, 130, 40) if hot else (170, 140, 255), poly, 3)
                pygame.draw.ellipse(sc, (255, 90, 20) if hot else (80, 50, 120), (x - 34, y + 2, 68, 18))
            elif k == 'giftpop':
''')
rep("    for s in getattr(w, 'gg_sold', []):\n",
    "    for e in w.players:\n"
    "        if e.alive and now < getattr(e, 'ob_burn_until', 0.0):\n"
    "            for j in range(5):\n"
    "                aa = j * 1.256 + now * 3\n"
    "                fx2, fy2 = int(e.pos.x + math.cos(aa) * e.radius * 0.8), int(e.pos.y + math.sin(aa) * e.radius * 0.5)\n"
    "                hh2 = 10 + int(abs(math.sin(now * 11 + j)) * 14)\n"
    "                pygame.draw.polygon(sc, (255, 110, 20), [(fx2 - 5, fy2), (fx2 + 5, fy2), (fx2, fy2 - hh2)])\n"
    "                pygame.draw.polygon(sc, (255, 220, 80), [(fx2 - 2, fy2), (fx2 + 2, fy2), (fx2, fy2 - hh2 // 2)])\n"
    "    for s in getattr(w, 'gg_sold', []):\n")
rep('        if self.alive and self.archetype == "greek_gifter":\n', r'''        if self.alive and self.archetype == "obsidian":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _now = self.world.time
            _ht = getattr(self, "ob_heat", 0.0)
            _ov = getattr(self, "ob_over", False)
            _pts = []
            for _k in range(8):
                _aa = _k * 0.785 + 0.39
                _rr = r + 6 + (6 if _k % 2 else 0)
                _pts.append((x + int(math.cos(_aa) * _rr), y + int(math.sin(_aa) * _rr)))
            pygame.draw.polygon(surf, (22, 14, 34), _pts)
            pygame.draw.polygon(surf, (150, 120, 230), _pts, 3)
            _glow = min(255, int(80 + _ht * 1.7))
            _lc = (255, int(60 + _ht), 20) if _ht >= 60 else (_glow, int(_glow * 0.4), 10)
            for _a0, _a1 in ((0.3, 2.2), (2.6, 4.0), (4.4, 5.9)):
                pygame.draw.line(surf, _lc, (x + int(math.cos(_a0) * r * 0.2), y + int(math.sin(_a0) * r * 0.2)), (x + int(math.cos(_a1) * r * 0.9), y + int(math.sin(_a1) * r * 0.9)), 3 if _ht < 60 else 5)
            pygame.draw.polygon(surf, (90, 70, 150), [(x - 10, y - r + 2), (x - 2, y - r - 14), (x + 4, y - r + 2)])
            pygame.draw.polygon(surf, (90, 70, 150), [(x + 4, y - r + 2), (x + 12, y - r - 10), (x + 16, y - r + 4)])
            for _sx in (-1, 1):
                pygame.draw.circle(surf, (255, 150, 40) if _ht >= 60 else (200, 180, 255), (x + _sx * int(r * 0.35), y - 2), 4)
            if _ht >= 60:
                for _k in range(6):
                    _aa = _k * 1.047 + _now * 3
                    _fx, _fy = x + int(math.cos(_aa) * (r + 10)), y + int(math.sin(_aa) * (r + 10))
                    pygame.draw.circle(surf, (255, 110, 20), (_fx, _fy - int(abs(math.sin(_now * 8 + _k)) * 8)), 4)
            if _now < getattr(self, "ob_shell_until", 0.0):
                _sp = []
                for _k in range(10):
                    _aa = _k * 0.628
                    _rr = r + 18 + (8 if _k % 2 else 0)
                    _sp.append((x + int(math.cos(_aa) * _rr), y + int(math.sin(_aa) * _rr)))
                pygame.draw.polygon(surf, (170, 140, 255), _sp, 4)
            _bw = 54
            pygame.draw.rect(surf, (20, 20, 20), (x - _bw // 2, y + r + 12, _bw, 8))
            pygame.draw.rect(surf, (255, 60, 20) if _ov else ((255, 140, 30) if _ht >= 60 else (150, 120, 230)), (x - _bw // 2 + 1, y + r + 13, int((_bw - 2) * min(100.0, _ht) / 100.0), 6))
            pygame.draw.line(surf, (255, 255, 255), (x - _bw // 2 + int(_bw * 0.6), y + r + 11), (x - _bw // 2 + int(_bw * 0.6), y + r + 21), 1)
        if self.alive and self.archetype == "greek_gifter":
''')

# ================= 89. 옵디시언 강화 (3갈래 평타 · 용암탄 폭발 · 범위↑ · 열 흡수 · 용암 발자국) =================
rep('        elif self.archetype == "obsidian":\n            self.max_hp = 2900\n            self.speed = 215\n            self.damage = 100\n',
    '        elif self.archetype == "obsidian":\n            self.max_hp = 2900\n            self.speed = 215\n            self.damage = 135\n')
rep("            for _b in self.world.bullets[_nb0:]:\n                _b.ob_shot = 2 if _hot else 1\n                if _hot:\n                    _b.damage *= 1.5\n                    _b.radius = 13\n",
    "            _bl0 = list(self.world.bullets[_nb0:])\n"
    "            for _b in _bl0:\n                _b.ob_shot = 2 if _hot else 1\n                if _hot:\n                    _b.damage *= 1.5\n                    _b.radius = 13\n"
    "            if _bl0:\n"
    "                _b0 = _bl0[0]\n"
    "                for _sg in (-0.14, 0.14):\n"
    "                    _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                    _v2 = vec2(_b0.vel.x * _c - _b0.vel.y * _s, _b0.vel.x * _s + _b0.vel.y * _c)\n"
    "                    _nbu = Bullet(self, _b0.pos.copy(), _v2, _b0.damage * 0.55, radius=_b0.radius, max_dist=self.range)\n"
    "                    _nbu.ob_shot = _b0.ob_shot\n"
    "                    self.world.bullets.append(_nbu)\n")
rep("        if b.ob_shot == 2:\n            p.ob_burn_until = now + 2.5\n",
    "        if b.ob_shot == 2:\n            p.ob_burn_until = now + 2.5\n"
    "            for _e2 in w.players:\n"
    "                if _e2 is not p and _e2.alive and _e2.team != o.team and _e2.archetype != 'heist_safe' and (_e2.pos - p.pos).length() < 90:\n"
    "                    _e2.take_damage(dmg * 0.4, o)\n                    _e2.ob_burn_until = now + 2.0\n"
    "            _nfx(w, 'boom', p.pos.copy(), 0.3, st=0)\n")
rep("                R = 120 + ht * 1.3\n", "                R = 190 + ht * 1.9\n")
rep("            for i in range(1, 8):\n                pp = p0 + d * (i * 62)\n", "            for i in range(1, 12):\n                pp = p0 + d * (i * 64)\n")
rep("                if 20 < tt < 470 and abs(rel.x * d.y - rel.y * d.x) < 46 + e.radius:\n", "                if 20 < tt < 730 and abs(rel.x * d.y - rel.y * d.x) < 72 + e.radius:\n")
rep("                L5 = int(470 * min(1.0, u / 0.8))\n", "                L5 = int(730 * min(1.0, u / 0.8))\n")
# 패시브: 열 흡수 (맞으면 열기↑, 열기 60+ 받는 피해 -25%) · 용암 발자국
rep("Player.take_damage = _gg_take\n", r'''Player.take_damage = _gg_take
_ob_prev_take = Player.take_damage
def _ob_take(self, dmg, attacker):
    try:
        if getattr(self, 'archetype', '') == 'obsidian' and dmg > 0:
            if getattr(self, 'ob_heat', 0.0) >= 60:
                dmg *= 0.75
            self.ob_heat = min(110.0, getattr(self, 'ob_heat', 0.0) + dmg / 30.0)
    except Exception:
        pass
    return _ob_prev_take(self, dmg, attacker)
Player.take_damage = _ob_take
''')
rep("        self.ob_heat = ht\n        self.fire_rate = 0.24 if ht >= 60 else 0.36\n",
    "        self.ob_heat = ht\n        self.fire_rate = 0.24 if ht >= 60 else 0.36\n"
    "        tr = [x for x in getattr(w, 'ob_trail', []) if now < x[1]]\n"
    "        if ht >= 60 and (not tr or (tr[-1][0] - self.pos).length() > 34 or tr[-1][2] is not self):\n"
    "            tr.append([self.pos.copy(), now + 3.0, self])\n"
    "        w.ob_trail = tr\n"
    "        for x in tr:\n"
    "            if x[2] is not self:\n                continue\n"
    "            for e in w.players:\n"
    "                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - x[0]).length() < 30 + e.radius:\n"
    "                    e.ob_burn_until = max(getattr(e, 'ob_burn_until', 0.0), now + 1.5)\n")
rep("    for e in w.players:\n        if e.alive and now < getattr(e, 'ob_burn_until', 0.0):\n",
    "    for x in getattr(w, 'ob_trail', []):\n"
    "        if now < x[1]:\n"
    "            lf = (x[1] - now) / 3.0\n"
    "            tx2, ty2 = int(x[0].x), int(x[0].y)\n"
    "            pygame.draw.ellipse(sc, (90, 20, 0), (tx2 - 30, ty2 - 14, 60, 28))\n"
    "            pygame.draw.ellipse(sc, (255, int(80 + 80 * lf), 20), (tx2 - int(22 * lf) - 4, ty2 - int(9 * lf) - 2, int(44 * lf) + 8, int(18 * lf) + 4))\n"
    "    for e in w.players:\n        if e.alive and now < getattr(e, 'ob_burn_until', 0.0):\n")

# ================= 90. 밸패 V77 (마르쿠스·보이드·EXCUSEMESIR·절망·불꽃병·토지·히구루마·레인저·섀도우·트릭스터·데스크리에이터·클로드·제로팡·리퍼) =================
# 1 마르쿠스: 게이지 9→14, 바리케이드가 막은 총알마다 +5
rep("        o.mc_rev = min(100.0, getattr(o, 'mc_rev', 0.0) + 9.0)\n", "        o.mc_rev = min(100.0, getattr(o, 'mc_rev', 0.0) + 14.0)\n")
rep("                        _b.alive = False\n                        w.skill_fx.append([_b.pos.copy(), 0.0, 22.0, (200, 200, 220), 0.2])\n",
    "                        _b.alive = False\n                        w.skill_fx.append([_b.pos.copy(), 0.0, 22.0, (200, 200, 220), 0.2])\n"
    "                        self.mc_rev = min(100.0, getattr(self, 'mc_rev', 0.0) + 5.0)\n")
# 2 보이드 벌레: 시작 마디 9 + 똬리 틀기
rep("            tr = self.vw_trail = [self.pos.copy()]\n            self.vw_len = 6\n", "            tr = self.vw_trail = [self.pos.copy()]\n            self.vw_len = 9\n")
rep("        bur = now < getattr(self, 'vw_burrow_until', 0.0)\n",
    "        bur = now < getattr(self, 'vw_burrow_until', 0.0)\n"
    "        if not bur:\n"
    "            _sg = self._vw_segs()\n"
    "            for e in w.players:\n"
    "                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and not getattr(e, 'is_boss', False) and now >= getattr(e, 'vw_coil_cd', 0.0):\n"
    "                    near = [s for s in _sg if (s - e.pos).length() < 130]\n"
    "                    if len(near) >= 5:\n"
    "                        angs = sorted(math.atan2(s.y - e.pos.y, s.x - e.pos.x) for s in near)\n"
    "                        gap = max([angs[i + 1] - angs[i] for i in range(len(angs) - 1)] + [angs[0] + 6.283 - angs[-1]])\n"
    "                        if gap < 3.0:\n"
    "                            e.vw_coil_cd = now + 4.0\n"
    "                            e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 1.0)\n"
    "                            e.take_damage(self.damage * 1.2, self)\n"
    "                            _nfx(w, 'ring', e.pos.copy(), 0.5, r0=130, r1=30, c=(170, 80, 255))\n"
    "                            _nfx(w, 'shout', e.pos.copy(), 1.0, txt='똬리 틀기!', c=(200, 120, 255))\n")
# 3 EXCUSEMESIR: 반사하면 Pardon! 즉시 충전
rep("                        nb.em_tea = True\n                        w.bullets.append(nb)\n",
    "                        nb.em_tea = True\n                        w.bullets.append(nb)\n                        self.em_ready = True\n")
# 4 절망: 심연 범위 1.5배(320→480) + 심연 안 적 둔화 · 큰 표시
rep("                if ab is not None and now < ab[1] and (self.pos - ab[0]).length() < 320 + self.radius:\n",
    "                if ab is not None and now < ab[1] and (self.pos - ab[0]).length() < 480 + self.radius:\n")
# 5 불꽃병: 화상 2배
rep("        p.burn_until = max(getattr(p, 'burn_until', 0.0), now + 2.5)\n        p._v74_burn_by = o\n",
    "        p.burn_until = max(getattr(p, 'burn_until', 0.0), now + 5.0)\n        p._v74_burn_by = o\n")
# 6·11·12·15 체력/쿨 보정 (생성 직후)
_V77_INIT = '''
_v77_init_prev = Player.__init__
def _v77_init(self, *a, **k):
    _v77_init_prev(self, *a, **k)
    try:
        ar = self.archetype
        if ar == 'toji':
            self.max_hp = 2600; self.hp = self.max_hp
        elif ar == 'claude':
            self.max_hp += 400; self.hp = self.max_hp
            for _s in (getattr(self, 'skill_q', None), getattr(self, 'skill_e', None), getattr(self, 'skill', None)):
                if _s is not None and getattr(_s, 'cooldown', 0) and not getattr(_s, '_v77cd', False):
                    _s.cooldown *= 0.8; _s._v77cd = True
        elif ar == 'zeropang':
            self.max_hp = int(self.max_hp * 0.9); self.hp = self.max_hp
        elif ar == 'shadow':
            self.damage *= 1.15
            for _s in (getattr(self, 'skill_q', None), getattr(self, 'skill_e', None), getattr(self, 'skill', None)):
                if _s is not None and getattr(_s, 'cooldown', 0) and not getattr(_s, '_v77cd', False):
                    _s.cooldown *= 0.75; _s._v77cd = True
    except Exception:
        pass
Player.__init__ = _v77_init
'''
rep("Player.take_damage = _ob_take\n", "Player.take_damage = _ob_take\n" + _V77_INIT + r'''
_v77_prev_take = Player.take_damage
def _v77_take(self, dmg, attacker):
    try:
        w = self.world
        now = w.time
        aa = getattr(attacker, 'archetype', '') if attacker is not None else ''
        if aa == 'despair' and self.hp < self.max_hp * 0.3:
            dmg *= 1.5
        elif aa == 'ranger' and (self.pos - attacker.pos).length() > 400:
            dmg *= 1.4
        elif aa == 'death_creator':
            dmg *= 1.0 + 0.05 * getattr(attacker, 'v77_dc', 0)
    except Exception:
        pass
    alive0 = self.alive
    r = _v77_prev_take(self, dmg, attacker)
    try:
        if alive0 and not self.alive and attacker is not None:
            w = self.world; now = w.time
            aa = getattr(attacker, 'archetype', '')
            if aa == 'toji':
                attacker.bs_inv_until = max(getattr(attacker, 'bs_inv_until', 0.0), now + 1.5)
                attacker.speed_boost_until = max(getattr(attacker, 'speed_boost_until', 0.0), now + 3.0)
                attacker.v77_toji_until = now + 3.0
                _nfx(w, 'shout', attacker.pos.copy(), 1.0, txt='천여주박 — 사냥 개시', c=(200, 255, 200), follow=attacker)
                _nfx(w, 'ring', attacker.pos.copy(), 0.5, r0=20, r1=160, c=(120, 220, 120))
            elif aa == 'death_creator':
                attacker.v77_dc = min(5, getattr(attacker, 'v77_dc', 0) + 1)
                _nfx(w, 'shout', attacker.pos.copy(), 1.0, txt='죽음 수집 %d/5' % attacker.v77_dc, c=(200, 60, 255), follow=attacker)
            if now < getattr(self, 'burn_until', 0.0) and getattr(getattr(self, '_v74_burn_by', None), 'archetype', '') == 'ember':
                eb = self._v74_burn_by
                for e in w.players:
                    if e.alive and e.team != eb.team and (e.pos - self.pos).length() < 200:
                        e.burn_dps_stack = max(getattr(e, 'burn_dps_stack', 0.0), eb.damage * 0.4)
                        e.burn_until = max(getattr(e, 'burn_until', 0.0), now + 5.0)
                        e._v74_burn_by = eb
                _nfx(w, 'boom', self.pos.copy(), 0.5, st=2)
                _nfx(w, 'shout', self.pos.copy(), 0.9, txt='불길이 번진다!', c=(255, 140, 40))
    except Exception:
        pass
    return r
Player.take_damage = _v77_take
''')
# 7 히구루마: 유죄 판결 대상 스킬 5초 봉인
rep('                    world.damage_texts.append([user.pos.copy(), "유죄 판결", (255,230,120), 1.4])\n',
    '                    world.damage_texts.append([user.pos.copy(), "유죄 판결", (255,230,120), 1.4])\n'
    '                if (target.pos - user.pos).length() < 420:\n'
    '                    for _s in (getattr(target, "skill_q", None), getattr(target, "skill_e", None)):\n'
    '                        if _s is not None:\n'
    '                            _s.ready_at = max(_s.ready_at, world.time + 5.0)\n'
    '                    target.v77_seal_until = world.time + 5.0\n'
    '                    _nfx(world, "bubble", target.pos.copy(), 1.4, txt="유죄 — 스킬 봉인", follow=target)\n')
# 16 리퍼: 처형 없음 → 영혼 흡수 흡혈 보너스 0.35 → 0.22
rep("                user.reaper_lifesteal_bonus = 0.35\n", "                user.reaper_lifesteal_bonus = 0.22\n")
# 10 트릭스터: 포지션 스왑 후 바뀐 적 1초 혼란(기절)
_v77_use_prev_src = '''
_v77_use_prev = Skill._use_internal
def _v77_use(self, user, *a, **k):
    rd0 = self.ready_at
    r = _v77_use_prev(self, user, *a, **k)
    try:
        if getattr(user, 'archetype', '') == 'trickster' and getattr(self, 'mode', 'q') == 'q' and self.ready_at != rd0:
            w = user.world
            tg = None; bd = 9e9
            for e in w.players:
                if e.alive and e.team != user.team and e.archetype != 'heist_safe':
                    dd = (e.pos - user.pos).length()
                    if dd < bd:
                        bd, tg = dd, e
            if tg is not None and bd < 700:
                tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), w.time + 1.0)
                tg.v77_conf_until = w.time + 1.0
                _nfx(w, 'bubble', tg.pos.copy(), 1.0, txt='어...? 어디지?', follow=tg)
                _nfx(w, 'ring', tg.pos.copy(), 0.4, r0=10, r1=90, c=(255, 200, 255))
    except Exception:
        pass
    return r
Skill._use_internal = _v77_use
'''
rep("Bullet.draw = _ob_bdraw\n", "Bullet.draw = _ob_bdraw\n" + _v77_use_prev_src)
# 표시: 히구루마 봉인 · 토지 사냥 · 데스크리에이터 스택 · 절망 심연 확대
rep("    for x in getattr(w, 'ob_trail', []):\n",
    "    for e in w.players:\n"
    "        if not e.alive:\n            continue\n"
    "        ex3, ey3, er3 = int(e.pos.x), int(e.pos.y), int(e.radius)\n"
    "        if now < getattr(e, 'v77_seal_until', 0.0):\n"
    "            pygame.draw.rect(sc, (255, 230, 120), (ex3 - er3 - 8, ey3 - er3 - 8, 2 * er3 + 16, 2 * er3 + 16), 3)\n"
    "            pygame.draw.line(sc, (255, 230, 120), (ex3 - er3 - 8, ey3 - er3 - 8), (ex3 + er3 + 8, ey3 + er3 + 8), 3)\n"
    "            pygame.draw.line(sc, (255, 230, 120), (ex3 + er3 + 8, ey3 - er3 - 8), (ex3 - er3 - 8, ey3 + er3 + 8), 3)\n"
    "        if e.archetype == 'toji' and now < getattr(e, 'v77_toji_until', 0.0):\n"
    "            for j in range(6):\n"
    "                aa = j * 1.047 + now * 6\n"
    "                pygame.draw.line(sc, (140, 255, 140), (ex3 + int(math.cos(aa) * (er3 + 6)), ey3 + int(math.sin(aa) * (er3 + 6))), (ex3 + int(math.cos(aa) * (er3 + 22)), ey3 + int(math.sin(aa) * (er3 + 22))), 3)\n"
    "        if e.archetype == 'death_creator' and getattr(e, 'v77_dc', 0):\n"
    "            for j in range(e.v77_dc):\n"
    "                pygame.draw.circle(sc, (200, 60, 255), (ex3 - 24 + j * 12, ey3 - er3 - 26), 5)\n"
    "        if e.archetype == 'despair':\n"
    "            ab = getattr(e, '_v74_abyss', None)\n"
    "            if ab is not None and now < ab[1]:\n"
    "                srf = pygame.Surface((980, 980), pygame.SRCALPHA)\n"
    "                pygame.draw.circle(srf, (40, 0, 70, 70), (490, 490), 480)\n"
    "                pygame.draw.circle(srf, (150, 60, 220, 200), (490, 490), 480, 4)\n"
    "                sc.blit(srf, (int(ab[0].x) - 490, int(ab[0].y) - 490))\n"
    "    for x in getattr(w, 'ob_trail', []):\n")

# ================= 91. 신캐 BAD (리듬 박자 · Perfect 콤보 · 스포트라이트 · 킬링 파트 · 피버) =================
rep('    "obsidian",\n]\nBRAWLER_SKILL_NAMES', '    "obsidian",\n    "bad_idol",\n]\nBRAWLER_SKILL_NAMES')
rep('    "obsidian": {"Q": "급랭 결정", "E": "용암 균열", "DASH": "흑요석 미끄럼"},',
    '    "obsidian": {"Q": "급랭 결정", "E": "용암 균열", "DASH": "흑요석 미끄럼"},\n    "bad_idol": {"Q": "스포트라이트", "E": "킬링 파트", "DASH": "슬라이드 스텝"},')
rep('    "obsidian": "옵디시언",\n', '    "obsidian": "옵디시언",\n    "bad_idol": "BAD",\n')
rep('    "obsidian": "tank",\n', '    "obsidian": "tank",\n    "bad_idol": "fighter",\n', 2)
rep('    "obsidian": (2900, 100, 0.36, 400, 215),', '    "obsidian": (2900, 100, 0.36, 400, 215),\n    "bad_idol": (2250, 120, 0.4, 380, 240),')
rep('        elif self.archetype == "obsidian":\n            self.max_hp = 2900\n',
    '        elif self.archetype == "bad_idol":\n            self.max_hp = 2250\n            self.speed = 240\n            self.damage = 120\n            self.fire_rate = 0.4\n            self.range = 380\n            self.bullet_speed = 900\n'
    '        elif self.archetype == "obsidian":\n            self.max_hp = 2900\n')
rep('        if self.archetype == "obsidian":\n            self.skill_q = Skill(7.0)',
    '        if self.archetype == "bad_idol":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(11.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "obsidian":\n            self.skill_q = Skill(7.0)')
rep("        if a == 'obsidian':\n            if not self.can_use(t):\n", r'''        if a == 'bad_idol':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
            user._aim_d = d
            if mode == 'q':
                L = min(300.0, max(0.0, aim_dir.length())) if aim_dir.length_squared() > 0 else 0.0
                pp = user.pos + d * L
                w.bd_spots = [x for x in getattr(w, 'bd_spots', []) if x[1] > w.time and x[2] is not user] + [[pp, w.time + 5.0, user]]
                _nfx(w, 'ring', pp.copy(), 0.4, r0=20, r1=170, c=(255, 250, 220))
                _nfx(w, 'shout', pp.copy(), 0.9, txt='Spotlight!', c=(255, 245, 200))
            else:
                user.bd_kill_until = w.time + 1.6
                user.bd_kill_n = 0
                user.bd_kill_next = w.time
                _nfx(w, 'shout', user.pos.copy(), 1.0, txt='KILLING PART', c=(255, 40, 60), follow=user)
            return
        if a == 'obsidian':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'obsidian':\n            self._ob_tick(dt)\n",
    "        elif self.archetype == 'bad_idol':\n            self._bd_tick(dt)\n"
    "        elif self.archetype == 'obsidian':\n            self._ob_tick(dt)\n")
rep("    def _ob_tick(self, dt):\n", r'''    def _bd_tick(self, dt):
        w = self.world
        now = w.time
        fv = now < getattr(self, 'bd_fever_until', 0.0)
        insp = any(x[2] is self and now < x[1] and (self.pos - x[0]).length() < 170 for x in getattr(w, 'bd_spots', []))
        self.bd_insp = insp
        self.fire_rate = 0.26 if fv else 0.4
        self.speed = 290 if fv else (265 if insp else 240)
        if insp and self.hp < self.max_hp:
            self.hp = min(self.max_hp, self.hp + self.max_hp * 0.03 * dt)
        if now < getattr(self, 'bd_kill_until', 0.0):
            self.bs_inv_until = max(getattr(self, 'bs_inv_until', 0.0), now + 0.05)
            if now >= getattr(self, 'bd_kill_next', 0.0) and getattr(self, 'bd_kill_n', 0) < 3:
                self.bd_kill_n += 1
                self.bd_kill_next = now + 0.5
                big = self.bd_kill_n == 3
                R = 260 if big else 200
                cm = getattr(self, 'bd_combo', 0)
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < R + e.radius:
                        e.take_damage(self.damage * (1.6 if big else 1.0) * (1.0 + 0.06 * cm), self)
                        kd = e.pos - self.pos
                        if kd.length_squared() > 0:
                            e.knockback_dir = kd.normalize(); e.knockback_speed = 900.0 if big else 450.0; e.knockback_until = now + 0.18
                        if big:
                            e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.7)
                _nfx(w, 'beatwave', self.pos.copy(), 0.45, R=R, big=big)
                _nfx(w, 'shout', self.pos.copy(), 0.5, txt=('BAD!!' if big else ('ONE!', 'TWO!')[self.bd_kill_n - 1]), c=(255, 40, 60) if big else (255, 255, 255), follow=self)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(10 if big else 4, 0.15)

    def _ob_tick(self, dt):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'obsidian':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'bad_idol':\n"
    "            _w = self.world\n"
    "            _ph = (_w.time % 0.5) / 0.5\n"
    "            _perf = _ph < 0.2 or _ph > 0.8\n"
    "            if _perf:\n"
    "                self.bd_combo = getattr(self, 'bd_combo', 0) + 1\n"
    "                _nfx(_w, 'perfect', self.pos.copy(), 0.45, n=self.bd_combo, follow=self)\n"
    "                if self.bd_combo >= 8 and _w.time >= getattr(self, 'bd_fever_until', 0.0):\n"
    "                    self.bd_combo = 0\n"
    "                    self.bd_fever_until = _w.time + 5.0\n"
    "                    _nfx(_w, 'shout', self.pos.copy(), 1.2, txt='FEVER TIME', c=(255, 40, 60), follow=self)\n"
    "                    _nfx(_w, 'ring', self.pos.copy(), 0.6, r0=30, r1=260, c=(255, 40, 60))\n"
    "            else:\n"
    "                if getattr(self, 'bd_combo', 0) >= 2:\n"
    "                    _nfx(_w, 'shout', self.pos.copy(), 0.5, txt='Miss', c=(150, 150, 160), follow=self)\n"
    "                self.bd_combo = 0\n"
    "            _fv = _w.time < getattr(self, 'bd_fever_until', 0.0)\n"
    "            for _b in _w.bullets[_nb0:]:\n"
    "                _b.bd_note = 2 if (_perf or _fv) else 1\n"
    "                if _perf or _fv:\n                    _b.damage *= 1.6\n                    _b.radius = 14\n"
    "                if getattr(self, 'bd_insp', False):\n                    _b.damage *= 1.3\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'obsidian':\n")
rep("    elif a == 'obsidian' and getattr(b, 'ob_shot', 0) and p.archetype != 'heist_safe':\n",
    "    elif a == 'bad_idol' and getattr(b, 'bd_note', 0) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        if b.bd_note == 2:\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.3, r0=10, r1=80, c=(255, 40, 60))\n"
    "            p.slow_until = max(getattr(p, 'slow_until', 0.0), now + 0.5)\n            p.slow_amount = 0.25\n"
    "        else:\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.2, r0=6, r1=40, c=(200, 200, 220))\n"
    "    elif a == 'obsidian' and getattr(b, 'ob_shot', 0) and p.archetype != 'heist_safe':\n")
# 스포트라이트 속 적: 받는 피해 +20%
rep("Player.take_damage = _v77_take\n", r'''Player.take_damage = _v77_take
_bd_prev_take = Player.take_damage
def _bd_take(self, dmg, attacker):
    try:
        if attacker is not None and getattr(attacker, 'archetype', '') == 'bad_idol':
            now = self.world.time
            if any(x[2] is attacker and now < x[1] and (self.pos - x[0]).length() < 170 for x in getattr(self.world, 'bd_spots', [])):
                dmg *= 1.2
    except Exception:
        pass
    return _bd_prev_take(self, dmg, attacker)
Player.take_damage = _bd_take
''')
rep("Bullet.draw = _ob_bdraw\n", r'''Bullet.draw = _ob_bdraw
_bd_bdraw_prev = Bullet.draw
def _bd_bdraw(self, surf):
    k = getattr(self, 'bd_note', 0)
    if k:
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            ang = math.atan2(v.y, v.x)
            R = 20 if k == 2 else 14
            c = (255, 40, 60) if k == 2 else (230, 230, 245)
            rc = pygame.Rect(x - R, y - R, 2 * R, 2 * R)
            pygame.draw.arc(surf, c, rc, -ang - 0.9, -ang + 0.9, 5 if k == 2 else 3)
            rc2 = pygame.Rect(x - R + 7, y - R + 7, 2 * R - 14, 2 * R - 14)
            pygame.draw.arc(surf, c, rc2, -ang - 0.9, -ang + 0.9, 3)
            if k == 2:
                pygame.draw.circle(surf, (255, 255, 255), (x - int(v.x * 6), y - int(v.y * 6)), 5)
                pygame.draw.line(surf, (255, 255, 255), (x - int(v.x * 6) + 4, y - int(v.y * 6)), (x - int(v.x * 6) + 4, y - int(v.y * 6) - 16), 2)
            return
        except Exception:
            pass
    _bd_bdraw_prev(self, surf)
Bullet.draw = _bd_bdraw
''')
rep("            elif k == 'shards':\n", r'''            elif k == 'perfect':
                fnt = _ui_font_big(int(40 + 14 * (1 - u)))
                txt = 'PERFECT x%d' % f.get('n', 1)
                tx = fnt.render(txt, True, (255, 230, 80))
                ol = fnt.render(txt, True, (120, 0, 30))
                px, py = x - tx.get_width() // 2, y - 110 - int(u * 30)
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    sc.blit(ol, (px + dx, py + dy))
                sc.blit(tx, (px, py))
            elif k == 'beatwave':
                R = int(f.get('R', 200) * (1 - (1 - u) ** 2))
                srf = pygame.Surface((R * 2 + 20, R * 2 + 20), pygame.SRCALPHA)
                cx = R + 10
                col = (255, 40, 60) if f.get('big') else (255, 255, 255)
                pygame.draw.circle(srf, col + (int(a * 0.25),), (cx, cx), R)
                for j in range(3):
                    rr = max(4, R - j * 18)
                    pygame.draw.circle(srf, col + (a,), (cx, cx), rr, 6 - j * 2)
                for j in range(8):
                    aa = j * 0.785
                    pygame.draw.line(srf, (255, 230, 80, a), (cx + int(math.cos(aa) * R * 0.5), cx + int(math.sin(aa) * R * 0.5)), (cx + int(math.cos(aa) * R), cx + int(math.sin(aa) * R)), 3)
                sc.blit(srf, (x - cx, y - cx))
            elif k == 'shards':
''')
rep("    for x in getattr(w, 'ob_trail', []):\n", r'''    for x in getattr(w, 'bd_spots', []):
        if now < x[1]:
            sx4, sy4 = int(x[0].x), int(x[0].y)
            srf = pygame.Surface((360, 560), pygame.SRCALPHA)
            pygame.draw.polygon(srf, (255, 250, 210, 55), [(165, 0), (195, 0), (350, 390), (10, 390)])
            pygame.draw.ellipse(srf, (255, 250, 210, 90), (10, 320, 340, 140))
            pygame.draw.ellipse(srf, (255, 255, 240, 200), (10, 320, 340, 140), 4)
            sc.blit(srf, (sx4 - 180, sy4 - 390))
            for j in range(6):
                aa = now * 1.5 + j * 1.047
                pygame.draw.circle(sc, (255, 255, 230), (sx4 + int(math.cos(aa) * 150), sy4 + int(math.sin(aa) * 55)), 4)
    for e in w.players:
        if e.alive and e.archetype == 'bad_idol':
            ph = (now % 0.5) / 0.5
            ex5, ey5, er5 = int(e.pos.x), int(e.pos.y), int(e.radius)
            on = ph < 0.2 or ph > 0.8
            rr5 = er5 + 30 - int(ph * 20)
            pygame.draw.circle(sc, (255, 40, 60) if on else (120, 120, 140), (ex5, ey5), rr5, 4 if on else 2)
            if now < getattr(e, 'bd_fever_until', 0.0):
                for j in range(5):
                    aa = now * 2 + j * 1.256
                    bx5 = ex5 + int(math.cos(aa) * 220)
                    pygame.draw.line(sc, (255, 30, 60), (bx5, ey5 - 260), (ex5 + int(math.cos(aa) * 40), ey5 + 20), 3)
            cm = getattr(e, 'bd_combo', 0)
            for j in range(8):
                pygame.draw.rect(sc, (255, 40, 60) if j < cm else (60, 40, 50), (ex5 - 32 + j * 8, ey5 + er5 + 14, 6, 8))
    for x in getattr(w, 'ob_trail', []):
''')
rep('        if self.alive and self.archetype == "obsidian":\n', r'''        if self.alive and self.archetype == "bad_idol":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _now = self.world.time
            _kl = _now < getattr(self, "bd_kill_until", 0.0)
            _sp = _now * 14 if _kl else 0
            pygame.draw.circle(surf, (15, 15, 20), (x, y), r + 5)
            pygame.draw.circle(surf, (235, 210, 195), (x, y), r)
            pygame.draw.ellipse(surf, (20, 20, 25), (x - r - 2, y - r - 6, 2 * r + 4, r + 2))
            for _k in range(5):
                _aa = 3.4 + _k * 0.28 + _sp
                pygame.draw.line(surf, (20, 20, 25), (x, y - r + 2), (x + int(math.cos(_aa) * (r + 8)), y + int(math.sin(_aa) * (r + 8))), 4)
            pygame.draw.rect(surf, (200, 20, 40), (x - r + 2, y - 6, 2 * r - 4, 6))
            pygame.draw.circle(surf, (40, 20, 20), (x - int(r * 0.35), y + 4), 3)
            pygame.draw.circle(surf, (40, 20, 20), (x + int(r * 0.35), y + 4), 3)
            pygame.draw.line(surf, (120, 30, 40), (x - 5, y + 12), (x + 5, y + 11), 2)
            pygame.draw.circle(surf, (200, 200, 210), (x + r - 4, y + 6), 3)
            pygame.draw.line(surf, (180, 180, 190), (x + r - 4, y + 6), (x + 4, y + 13), 1)
            pygame.draw.circle(surf, (40, 40, 45), (x + 4, y + 13), 3)
        if self.alive and self.archetype == "obsidian":
''')

# ================= 92. BAD 킬링 파트 리워크 (암전 · 붉은 단독 조명 · 전원 표적 · 끌어당겨 일제 처형) =================
rep("                user.bd_kill_until = w.time + 1.6\n                user.bd_kill_n = 0\n                user.bd_kill_next = w.time\n",
    "                user.bd_kill_until = w.time + 2.4\n                user.bd_kill_n = 0\n                user.bd_kill_next = w.time + 0.8\n"
    "                user.bd_kill_t0 = w.time\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != user.team and e.archetype != 'heist_safe' and (e.pos - user.pos).length() < 650:\n"
    "                        e.bd_doom_until = w.time + 2.4\n"
    "                        e.slow_until = max(getattr(e, 'slow_until', 0.0), w.time + 2.4)\n"
    "                        e.slow_amount = 0.6\n"
    "                if hasattr(w, 'trigger_shake'):\n                    w.trigger_shake(6, 0.4)\n")
rep("                big = self.bd_kill_n == 3\n                R = 260 if big else 200\n",
    "                big = self.bd_kill_n == 3\n                R = 460 if big else (260 + self.bd_kill_n * 40)\n"
    "                if big:\n"
    "                    for e in w.players:\n"
    "                        if e.alive and e.team != self.team and now < getattr(e, 'bd_doom_until', 0.0) and not getattr(e, 'is_boss', False):\n"
    "                            dv = self.pos - e.pos\n"
    "                            if dv.length() > 90:\n                                e.pos = e.pos + dv.normalize() * (dv.length() - 90) * 0.7\n")
rep("                        e.take_damage(self.damage * (1.6 if big else 1.0) * (1.0 + 0.06 * cm), self)\n",
    "                        e.take_damage(self.damage * (3.2 if big else 1.1) * (1.0 + 0.06 * cm) * (1.25 if now < getattr(e, 'bd_doom_until', 0.0) else 1.0), self)\n")
rep("txt=('BAD!!' if big else ('ONE!', 'TWO!')[self.bd_kill_n - 1])", "txt=('ALL DOWN!!' if big else ('ONE', 'TWO')[self.bd_kill_n - 1])")
rep("                    w.trigger_shake(10 if big else 4, 0.15)\n",
    "                    w.trigger_shake(18 if big else 6, 0.35 if big else 0.15)\n"
    "                if big:\n                    _nfx(w, 'ring', self.pos.copy(), 0.7, r0=40, r1=520, c=(255, 20, 40))\n")
rep("    for x in getattr(w, 'bd_spots', []):\n", r'''    for e in w.players:
        if e.alive and e.archetype == 'bad_idol' and now < getattr(e, 'bd_kill_until', 0.0):
            el = now - getattr(e, 'bd_kill_t0', now)
            al = int(min(1.0, el / 0.25) * 185)
            W2, H2 = sc.get_size()
            dk = pygame.Surface((W2, H2), pygame.SRCALPHA)
            dk.fill((0, 0, 0, al))
            hx, hy = int(e.pos.x), int(e.pos.y)
            pygame.draw.circle(dk, (0, 0, 0, 0), (hx, hy), 170)
            sc.blit(dk, (0, 0))
            cone = pygame.Surface((420, 700), pygame.SRCALPHA)
            pygame.draw.polygon(cone, (255, 20, 40, 70), [(195, 0), (225, 0), (400, 560), (20, 560)])
            pygame.draw.ellipse(cone, (255, 20, 40, 110), (30, 500, 360, 120))
            sc.blit(cone, (hx - 210, hy - 560))
            if el < 0.8:
                fnt = _ui_font_big(int(70 + 30 * el))
                for txt3, yy in (('KILLING PART', -260),):
                    t3 = fnt.render(txt3, True, (255, 30, 50))
                    sc.blit(t3, (hx - t3.get_width() // 2, hy + yy))
    for e in w.players:
        if e.alive and now < getattr(e, 'bd_doom_until', 0.0):
            ex6, ey6, er6 = int(e.pos.x), int(e.pos.y), int(e.radius)
            pygame.draw.circle(sc, (255, 20, 40), (ex6, ey6), er6 + 14, 4)
            pygame.draw.line(sc, (255, 20, 40), (ex6 - er6 - 22, ey6), (ex6 + er6 + 22, ey6), 3)
            pygame.draw.line(sc, (255, 20, 40), (ex6, ey6 - er6 - 22), (ex6, ey6 + er6 + 22), 3)
            pygame.draw.polygon(sc, (255, 20, 40), [(ex6 - 10, ey6 - er6 - 44), (ex6 + 10, ey6 - er6 - 44), (ex6, ey6 - er6 - 28)])
    for x in getattr(w, 'bd_spots', []):
''')

# ================= 93. BAD 평타 리워크 (춤추는 음표 · Perfect 5연 부채 · 에코 · 음표 폭풍 · 비트 드롭) + 글자 중복 정리 =================
rep("                _nfx(w, 'shout', user.pos.copy(), 1.0, txt='KILLING PART', c=(255, 40, 60), follow=user)\n", "")
rep('        elif self.archetype == "bad_idol":\n            self.max_hp = 2250\n            self.speed = 240\n            self.damage = 120\n',
    '        elif self.archetype == "bad_idol":\n            self.max_hp = 2450\n            self.speed = 240\n            self.damage = 150\n')
rep("            _fv = _w.time < getattr(self, 'bd_fever_until', 0.0)\n            for _b in _w.bullets[_nb0:]:\n",
    "            _fv = _w.time < getattr(self, 'bd_fever_until', 0.0)\n"
    "            _bl0 = list(_w.bullets[_nb0:])\n"
    "            if _bl0:\n"
    "                _b0 = _bl0[0]\n"
    "                _angs = (-0.32, -0.16, 0.16, 0.32) if (_perf or _fv) else (0.0,)\n"
    "                for _sg in _angs:\n"
    "                    _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                    _v2 = vec2(_b0.vel.x * _c - _b0.vel.y * _s, _b0.vel.x * _s + _b0.vel.y * _c)\n"
    "                    _nbu = Bullet(self, _b0.pos.copy(), _v2, _b0.damage * (0.6 if _sg else 0.55), radius=_b0.radius, max_dist=self.range)\n"
    "                    _nbu.bd_ph = random.uniform(0, 6.28) if not _sg else _sg * 10\n"
    "                    _w.bullets.append(_nbu)\n"
    "                    _bl0.append(_nbu)\n"
    "                if (_perf or _fv) and getattr(self, 'bd_combo', 0) and self.bd_combo % 4 == 0:\n"
    "                    for _j in range(10):\n"
    "                        _aa = _j * 0.628\n"
    "                        _dv = vec2(math.cos(_aa), math.sin(_aa))\n"
    "                        _nbu = Bullet(self, self.pos + _dv * 30, _dv * 700, self.damage * 0.5, radius=12, max_dist=330)\n"
    "                        _w.bullets.append(_nbu)\n"
    "                        _bl0.append(_nbu)\n"
    "                    _nfx(_w, 'beatwave', self.pos.copy(), 0.4, R=200, big=False)\n"
    "                    _nfx(_w, 'shout', self.pos.copy(), 0.8, txt='NOTE STORM!', c=(255, 230, 80), follow=self)\n"
    "            for _b in _bl0:\n")
# 음표 춤추기: 자기 음표 속도를 사인파로 흔들기
rep("    def _bd_tick(self, dt):\n        w = self.world\n        now = w.time\n",
    "    def _bd_tick(self, dt):\n        w = self.world\n        now = w.time\n"
    "        for _b in w.bullets:\n"
    "            if _b.alive and _b.owner is self and getattr(_b, 'bd_note', 0) and getattr(_b, 'bd_ph', None) is not None:\n"
    "                _b.bd_ph += dt * 14\n"
    "                _r = math.cos(_b.bd_ph) * 5.0 * dt\n"
    "                _c, _s = math.cos(_r), math.sin(_r)\n"
    "                _b.vel = vec2(_b.vel.x * _c - _b.vel.y * _s, _b.vel.x * _s + _b.vel.y * _c)\n")
# 적중: 에코(Perfect) + 리듬 표식 3개 → 비트 드롭
rep("        if b.bd_note == 2:\n            _nfx(w, 'ring', p.pos.copy(), 0.3, r0=10, r1=80, c=(255, 40, 60))\n",
    "        p.bd_mark = getattr(p, 'bd_mark', 0) + 1\n"
    "        if p.bd_mark >= 3:\n"
    "            p.bd_mark = 0\n"
    "            for _e2 in w.players:\n"
    "                if _e2.alive and _e2.team != o.team and _e2.archetype != 'heist_safe' and (_e2.pos - p.pos).length() < 140:\n"
    "                    _e2.take_damage(o.damage * 1.3, o)\n"
    "            _nfx(w, 'beatwave', p.pos.copy(), 0.45, R=140, big=True)\n"
    "            _nfx(w, 'shout', p.pos.copy(), 0.8, txt='DROP!', c=(255, 60, 200))\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(7, 0.15)\n"
    "        if b.bd_note == 2 and not getattr(b, 'bd_echo', False):\n"
    "            for _j in range(4):\n"
    "                _aa = _j * 1.571 + now\n"
    "                _dv = vec2(math.cos(_aa), math.sin(_aa))\n"
    "                _eb = Bullet(o, p.pos + _dv * (p.radius + 14), _dv * 650, o.damage * 0.35, radius=9, max_dist=200)\n"
    "                _eb.bd_note = 2\n                _eb.bd_echo = True\n"
    "                w.bullets.append(_eb)\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.3, r0=10, r1=80, c=(255, 40, 60))\n"
    "        elif b.bd_note == 2:\n            _nfx(w, 'ring', p.pos.copy(), 0.2, r0=6, r1=40, c=(255, 40, 60))\n")
# 리듬 표식 표시
rep("    for e in w.players:\n        if e.alive and now < getattr(e, 'bd_doom_until', 0.0):\n",
    "    for e in w.players:\n"
    "        _bm = getattr(e, 'bd_mark', 0)\n"
    "        if e.alive and _bm:\n"
    "            for j in range(3):\n"
    "                nx7, ny7 = int(e.pos.x) - 20 + j * 20, int(e.pos.y) - int(e.radius) - 58\n"
    "                cc7 = (255, 60, 200) if j < _bm else (70, 50, 70)\n"
    "                pygame.draw.circle(sc, cc7, (nx7, ny7), 6)\n"
    "                pygame.draw.line(sc, cc7, (nx7 + 5, ny7), (nx7 + 5, ny7 - 16), 2)\n"
    "    for e in w.players:\n        if e.alive and now < getattr(e, 'bd_doom_until', 0.0):\n")

# ================= 94. 신캐 나는무작위적공격으로너를당황케하니까 (랜덤 평타 6종 · 룰렛 · 랜덤 순간이동 · 당황) =================
rep('    "bad_idol",\n]\nBRAWLER_SKILL_NAMES', '    "bad_idol",\n    "chaos_rand",\n]\nBRAWLER_SKILL_NAMES')
rep('    "bad_idol": {"Q": "스포트라이트", "E": "킬링 파트", "DASH": "슬라이드 스텝"},',
    '    "bad_idol": {"Q": "스포트라이트", "E": "킬링 파트", "DASH": "슬라이드 스텝"},\n    "chaos_rand": {"Q": "혼돈의 룰렛", "E": "아무데나 순간이동", "DASH": "갈지자 걸음"},')
rep('    "bad_idol": "BAD",\n', '    "bad_idol": "BAD",\n    "chaos_rand": "나는무작위적공격으로너를당황케하니까",\n')
rep('    "bad_idol": "fighter",\n', '    "bad_idol": "fighter",\n    "chaos_rand": "controller",\n', 2)
rep('    "bad_idol": (2250, 120, 0.4, 380, 240),', '    "bad_idol": (2250, 120, 0.4, 380, 240),\n    "chaos_rand": (2300, 125, 0.42, 420, 235),')
rep('        elif self.archetype == "bad_idol":\n            self.max_hp = 2450\n',
    '        elif self.archetype == "chaos_rand":\n            self.max_hp = 2300\n            self.speed = 235\n            self.damage = 125\n            self.fire_rate = 0.42\n            self.range = 420\n            self.bullet_speed = 820\n'
    '        elif self.archetype == "bad_idol":\n            self.max_hp = 2450\n')
rep('        if self.archetype == "bad_idol":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "chaos_rand":\n            self.skill_q = Skill(8.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(9.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "bad_idol":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'bad_idol':\n            if not self.can_use(t):\n", r'''        if a == 'chaos_rand':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            if mode == 'q':
                user.cr_roul = [w.time + 0.9, random.choice(('meteor', 'heal', 'swap', 'reverse', 'jackpot', 'meteor'))]
                _nfx(w, 'roulette', user.pos.copy(), 0.9, follow=user, res=user.cr_roul[1])
            else:
                tg = None; bd = 9e9
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe':
                        dd = (e.pos - user.pos).length()
                        if dd < bd:
                            bd, tg = dd, e
                base = tg.pos if tg is not None and bd < 900 else user.pos
                dst = None
                for _i in range(12):
                    aa = random.uniform(0, 6.283); rr = random.uniform(90, 260)
                    cand = base + vec2(math.cos(aa), math.sin(aa)) * rr
                    if not w.grid.blocked(int(cand.x // TILE), int(cand.y // TILE)):
                        dst = cand; break
                if dst is None:
                    dst = user.pos.copy()
                _nfx(w, 'confetti', user.pos.copy(), 0.7)
                user.pos = dst
                _nfx(w, 'confetti', dst.copy(), 0.7)
                _nfx(w, 'shout', dst.copy(), 0.9, txt=random.choice(('짜잔!', '여기지롱!', '놀랐지?', '???')), c=(255, 120, 255))
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe' and (e.pos - dst).length() < 170:
                        e.take_damage(user.damage * 1.4, user)
                        _cr_panic(user, e, 2)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(6, 0.15)
            return
        if a == 'bad_idol':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'bad_idol':\n            self._bd_tick(dt)\n",
    "        elif self.archetype == 'chaos_rand':\n            self._cr_tick(dt)\n"
    "        elif self.archetype == 'bad_idol':\n            self._bd_tick(dt)\n")
rep("    def _bd_tick(self, dt):\n", r'''    def _cr_tick(self, dt):
        w = self.world
        now = w.time
        for _b in w.bullets:
            if _b.alive and _b.owner is self and getattr(_b, 'cr_k', '') == 'boomer' and not getattr(_b, 'cr_back', False) and now - getattr(_b, 'cr_t0', now) > 0.35:
                _b.cr_back = True
                _b.vel = -_b.vel
                _b.max_dist = (_b.max_dist or 400) * 2.2
        rl = getattr(self, 'cr_roul', None)
        if rl is not None and now >= rl[0]:
            self.cr_roul = None
            res = rl[1]
            tg = None; bd = 9e9
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    dd = (e.pos - self.pos).length()
                    if dd < bd:
                        bd, tg = dd, e
            if res == 'meteor' and tg is not None:
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - tg.pos).length() < 160:
                        e.take_damage(self.damage * 3.5, self)
                        _cr_panic(self, e, 1)
                _nfx(w, 'boom', tg.pos.copy(), 0.6, st=4)
                _nfx(w, 'shout', tg.pos.copy(), 1.0, txt='운석 당첨!!', c=(255, 120, 40))
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(14, 0.3)
            elif res == 'heal':
                self.hp = min(self.max_hp, self.hp + self.max_hp * 0.3)
                self.shield = max(getattr(self, 'shield', 0.0), self.max_hp * 0.15)
                _nfx(w, 'ring', self.pos.copy(), 0.5, r0=20, r1=150, c=(120, 255, 140))
                _nfx(w, 'shout', self.pos.copy(), 1.0, txt='회복 당첨!', c=(120, 255, 140), follow=self)
            elif res == 'swap' and tg is not None and not getattr(tg, 'is_boss', False):
                p0 = self.pos.copy(); self.pos = tg.pos.copy(); tg.pos = p0
                tg.frozen_until = max(getattr(tg, 'frozen_until', 0.0), now + 1.0)
                _nfx(w, 'confetti', p0, 0.6); _nfx(w, 'confetti', self.pos.copy(), 0.6)
                _nfx(w, 'shout', tg.pos.copy(), 1.0, txt='자리 바꾸기!', c=(120, 200, 255))
            elif res == 'reverse':
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - self.pos).length() < 520:
                        e.mp_glitch_until = max(getattr(e, 'mp_glitch_until', 0.0), now + 2.5)
                        e.cr_rev_until = now + 2.5
                _nfx(w, 'ring', self.pos.copy(), 0.6, r0=30, r1=520, c=(255, 120, 255))
                _nfx(w, 'shout', self.pos.copy(), 1.0, txt='조작 반전 당첨!', c=(255, 120, 255), follow=self)
            else:
                self.cr_jack = 5
                if self.skill_q is not None:
                    self.skill_q.ready_at = now
                _nfx(w, 'ring', self.pos.copy(), 0.6, r0=20, r1=200, c=(255, 215, 60))
                _nfx(w, 'shout', self.pos.copy(), 1.2, txt='JACKPOT!!! 폭탄 5연발', c=(255, 215, 60), follow=self)

    def _bd_tick(self, dt):
''')
rep("def _gg_spawn(o, pt, n):\n", r'''def _cr_panic(o, e, n):
    w = o.world
    now = w.time
    if getattr(e, 'is_boss', False):
        return
    e.cr_pn = getattr(e, 'cr_pn', 0) + n
    if e.cr_pn >= 4:
        e.cr_pn = 0
        e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.7)
        e.mp_glitch_until = max(getattr(e, 'mp_glitch_until', 0.0), now + 1.6)
        e.cr_rev_until = now + 1.6
        _nfx(w, 'bubble', e.pos.copy(), 1.2, txt='뭐야?! 당황...', follow=e)
        _nfx(w, 'ring', e.pos.copy(), 0.4, r0=10, r1=100, c=(255, 120, 255))


def _gg_spawn(o, pt, n):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'bad_idol':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'chaos_rand':\n"
    "            _w = self.world\n"
    "            _bl0 = list(_w.bullets[_nb0:])\n"
    "            if _bl0:\n"
    "                _b0 = _bl0[0]\n"
    "                if getattr(self, 'cr_jack', 0) > 0:\n"
    "                    self.cr_jack -= 1\n                    _k = 'bomb'\n"
    "                else:\n"
    "                    _k = random.choice(('duck', 'shotgun', 'beam', 'bomb', 'boomer', 'banana'))\n"
    "                _d0 = _b0.vel.normalize() if _b0.vel.length_squared() > 0 else vec2(1, 0)\n"
    "                if _k == 'shotgun':\n"
    "                    _b0.alive = False\n"
    "                    for _sg in (-0.3, -0.15, 0.0, 0.15, 0.3):\n"
    "                        _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                        _v2 = vec2(_d0.x * _c - _d0.y * _s, _d0.x * _s + _d0.y * _c) * 900\n"
    "                        _nbu = Bullet(self, _b0.pos.copy(), _v2, self.damage * 0.4, radius=7, max_dist=self.range * 0.7)\n"
    "                        _nbu.cr_k = 'shotgun'\n                        _w.bullets.append(_nbu)\n"
    "                else:\n"
    "                    _b0.cr_k = _k\n                    _b0.cr_t0 = _w.time\n"
    "                    if _k == 'duck':\n                        _b0.vel = _d0 * 480; _b0.radius = 20; _b0.damage *= 1.3\n"
    "                    elif _k == 'beam':\n                        _b0.vel = _d0 * 2100; _b0.radius = 6; _b0.damage *= 1.5; _b0.max_dist = self.range * 1.3\n"
    "                    elif _k == 'bomb':\n                        _b0.vel = _d0 * 650; _b0.radius = 14; _b0.damage *= 0.8\n"
    "                    elif _k == 'boomer':\n                        _b0.vel = _d0 * 900; _b0.radius = 12; _b0.damage *= 0.9\n"
    "                    elif _k == 'banana':\n                        _b0.vel = _d0 * 700; _b0.radius = 12\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'bad_idol':\n")
rep("    elif a == 'bad_idol' and getattr(b, 'bd_note', 0) and p.archetype != 'heist_safe':\n",
    "    elif a == 'chaos_rand' and getattr(b, 'cr_k', '') and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        _k = b.cr_k\n"
    "        _cr_panic(o, p, 1)\n"
    "        if _k == 'bomb':\n"
    "            for _e2 in w.players:\n"
    "                if _e2.alive and _e2.team != o.team and _e2.archetype != 'heist_safe' and (_e2.pos - p.pos).length() < 120:\n"
    "                    if _e2 is not p:\n                        _e2.take_damage(o.damage * 0.8, o)\n"
    "            _nfx(w, 'boom', p.pos.copy(), 0.4, st=1)\n"
    "        elif _k == 'banana':\n"
    "            _aa = random.uniform(0, 6.283)\n"
    "            p.knockback_dir = vec2(math.cos(_aa), math.sin(_aa)); p.knockback_speed = 700.0; p.knockback_until = now + 0.25\n"
    "            p.frozen_until = max(getattr(p, 'frozen_until', 0.0), now + 0.4)\n"
    "            _nfx(w, 'shout', p.pos.copy(), 0.7, txt='미끌!', c=(255, 230, 60))\n"
    "        elif _k == 'duck':\n"
    "            _nfx(w, 'shout', p.pos.copy(), 0.6, txt='꽥!', c=(255, 220, 60))\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.3, r0=10, r1=70, c=(255, 220, 60))\n"
    "        elif _k == 'beam':\n"
    "            _nfx(w, 'spark', p.pos.copy(), 0.3)\n"
    "        else:\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.25, r0=8, r1=50, c=(255, 120, 255))\n"
    "    elif a == 'bad_idol' and getattr(b, 'bd_note', 0) and p.archetype != 'heist_safe':\n")
rep("Bullet.draw = _bd_bdraw\n", r'''Bullet.draw = _bd_bdraw
_cr_bdraw_prev = Bullet.draw
def _cr_bdraw(self, surf):
    k = getattr(self, 'cr_k', '')
    if k:
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            t = self.owner.world.time if self.owner is not None else 0
            if k == 'duck':
                pygame.draw.ellipse(surf, (255, 220, 40), (x - 20, y - 12, 40, 26))
                pygame.draw.circle(surf, (255, 220, 40), (x + int(v.x * 14), y - 12), 11)
                pygame.draw.polygon(surf, (255, 130, 20), [(x + int(v.x * 14) + (8 if v.x >= 0 else -8), y - 14), (x + int(v.x * 14) + (20 if v.x >= 0 else -20), y - 10), (x + int(v.x * 14) + (8 if v.x >= 0 else -8), y - 7)])
                pygame.draw.circle(surf, (0, 0, 0), (x + int(v.x * 14) + (3 if v.x >= 0 else -3), y - 15), 2)
            elif k == 'shotgun':
                c = ((255, 80, 80), (80, 255, 120), (80, 160, 255), (255, 230, 60))[int(t * 20 + id(self)) % 4]
                pygame.draw.rect(surf, c, (x - 5, y - 5, 10, 10))
            elif k == 'beam':
                pygame.draw.line(surf, (120, 255, 255), (x - int(v.x * 60), y - int(v.y * 60)), (x, y), 7)
                pygame.draw.line(surf, (255, 255, 255), (x - int(v.x * 60), y - int(v.y * 60)), (x, y), 2)
            elif k == 'bomb':
                pygame.draw.circle(surf, (30, 30, 35), (x, y), 14)
                pygame.draw.line(surf, (160, 120, 60), (x + 6, y - 10), (x + 12, y - 20), 3)
                pygame.draw.circle(surf, (255, 200, 40) if int(t * 12) % 2 else (255, 80, 20), (x + 12, y - 21), 4)
            elif k == 'boomer':
                aa = t * 25
                for s in (0, 1.57):
                    pygame.draw.line(surf, (200, 120, 60), (x - int(math.cos(aa + s) * 16), y - int(math.sin(aa + s) * 16)), (x + int(math.cos(aa + s) * 16), y + int(math.sin(aa + s) * 16)), 6)
            elif k == 'banana':
                aa = t * 10
                pygame.draw.arc(surf, (255, 230, 60), (x - 16, y - 16, 32, 32), aa, aa + 2.6, 8)
                pygame.draw.circle(surf, (110, 80, 20), (x + int(math.cos(aa) * 14), y - int(math.sin(aa) * 14)), 3)
            return
        except Exception:
            pass
    _cr_bdraw_prev(self, surf)
Bullet.draw = _cr_bdraw
''')
rep("            elif k == 'perfect':\n", r'''            elif k == 'roulette':
                R = 90
                spin = (1 - u) ** 2 * 30
                cols = ((255, 80, 80), (80, 220, 120), (80, 160, 255), (255, 120, 255), (255, 215, 60), (255, 140, 40))
                for j in range(6):
                    a0 = spin + j * 1.047
                    pts = [(x, y - 150)] + [(x + int(math.cos(a0 + q * 0.2) * R), y - 150 + int(math.sin(a0 + q * 0.2) * R)) for q in range(6)]
                    pygame.draw.polygon(sc, cols[j], pts)
                pygame.draw.circle(sc, (30, 30, 30), (x, y - 150), R, 5)
                pygame.draw.circle(sc, (255, 255, 255), (x, y - 150), 12)
                pygame.draw.polygon(sc, (255, 255, 255), [(x - 12, y - 150 - R - 18), (x + 12, y - 150 - R - 18), (x, y - 150 - R + 6)])
                if u > 0.75:
                    nm = {'meteor': '운석', 'heal': '회복', 'swap': '자리바꿈', 'reverse': '반전', 'jackpot': '잭팟'}.get(f.get('res'), '?')
                    t4 = _ui_font_big(44).render(nm, True, (255, 255, 255))
                    sc.blit(t4, (x - t4.get_width() // 2, y - 150 - 22))
            elif k == 'confetti':
                cols = ((255, 80, 80), (80, 220, 120), (80, 160, 255), (255, 120, 255), (255, 215, 60))
                for j in range(26):
                    aa = j * 0.2417 + (j % 3)
                    rr = int(20 + 160 * u * (0.6 + (j % 5) * 0.1))
                    px2 = x + int(math.cos(aa) * rr); py2 = y + int(math.sin(aa) * rr) + int(60 * u * u)
                    pygame.draw.rect(sc, cols[j % 5], (px2 - 5, py2 - 3, 10, 6))
                pygame.draw.circle(sc, (255, 255, 255), (x, y), int(40 * (1 - u)) + 2, 3)
            elif k == 'perfect':
''')
rep("    for x in getattr(w, 'bd_spots', []):\n",
    "    for e in w.players:\n"
    "        if not e.alive:\n            continue\n"
    "        _pn = getattr(e, 'cr_pn', 0)\n"
    "        ex8, ey8, er8 = int(e.pos.x), int(e.pos.y), int(e.radius)\n"
    "        if _pn:\n"
    "            for j in range(4):\n"
    "                t8 = _ui_font_big(20).render('?', True, (255, 120, 255) if j < _pn else (80, 60, 80))\n"
    "                sc.blit(t8, (ex8 - 28 + j * 14, ey8 + er8 + 50))\n"
    "        if now < getattr(e, 'cr_rev_until', 0.0):\n"
    "            for j in range(3):\n"
    "                aa = now * 4 + j * 2.09\n"
    "                t8 = _ui_font_big(34).render('?', True, (255, 120, 255))\n"
    "                sc.blit(t8, (ex8 + int(math.cos(aa) * (er8 + 18)) - 8, ey8 + int(math.sin(aa) * (er8 + 18)) - 18))\n"
    "            t8 = _ui_font_big(18).render('조작 반전', True, (255, 160, 255))\n"
    "            sc.blit(t8, (ex8 - t8.get_width() // 2, ey8 - er8 - 92))\n"
    "    for x in getattr(w, 'bd_spots', []):\n")
rep('        if self.alive and self.archetype == "bad_idol":\n', r'''        if self.alive and self.archetype == "chaos_rand":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            _now = self.world.time
            _cols = ((255, 80, 80), (80, 220, 120), (80, 160, 255), (255, 120, 255), (255, 215, 60))
            for _k in range(5):
                pygame.draw.arc(surf, _cols[(_k + int(_now * 6)) % 5], (x - r - 5, y - r - 5, 2 * r + 10, 2 * r + 10), _k * 1.256, _k * 1.256 + 1.256, 6)
            pygame.draw.circle(surf, (250, 240, 230), (x, y), r - 1)
            _ex = int(math.sin(_now * 7) * 3)
            pygame.draw.circle(surf, (255, 255, 255), (x - 7, y - 3), 7)
            pygame.draw.circle(surf, (255, 255, 255), (x + 8, y - 4), 5)
            pygame.draw.circle(surf, (0, 0, 0), (x - 7 + _ex, y - 3), 3)
            pygame.draw.circle(surf, (0, 0, 0), (x + 8 - _ex, y - 4), 2)
            pygame.draw.arc(surf, (200, 40, 60), (x - 9, y + 2, 18, 12), 3.3, 6.1, 3)
            pygame.draw.polygon(surf, (255, 80, 200), [(x - 10, y - r + 2), (x + 10, y - r + 2), (x + 4, y - r - 22)])
            pygame.draw.circle(surf, (255, 215, 60), (x + 4, y - r - 24), 5)
            _t9 = _ui_font_big(22).render("?!#@%&*"[int(_now * 4) % 7], True, _cols[int(_now * 3) % 5])
            surf.blit(_t9, (x + r, y - r - 18))
        if self.alive and self.archetype == "bad_idol":
''')

# ================= 95. 혼돈 광대 유리대포 (체력↓ 피해↑) =================
rep('        elif self.archetype == "chaos_rand":\n            self.max_hp = 2300\n            self.speed = 235\n            self.damage = 125\n',
    '        elif self.archetype == "chaos_rand":\n            self.max_hp = 1450\n            self.speed = 245\n            self.damage = 175\n')
rep('    "chaos_rand": (2300, 125, 0.42, 420, 235),', '    "chaos_rand": (1450, 175, 0.42, 420, 245),')

# ================= 96. 혼돈 광대: 평타 11종 · 랜덤 기분 · 라인전 강화(사거리↑·원거리 당황) =================
rep('        elif self.archetype == "chaos_rand":\n            self.max_hp = 1450\n            self.speed = 245\n            self.damage = 175\n            self.fire_rate = 0.42\n            self.range = 420\n',
    '        elif self.archetype == "chaos_rand":\n            self.max_hp = 1450\n            self.speed = 245\n            self.damage = 175\n            self.fire_rate = 0.42\n            self.range = 580\n')
rep("                    _k = random.choice(('duck', 'shotgun', 'beam', 'bomb', 'boomer', 'banana'))\n",
    "                    _k = random.choice(('duck', 'shotgun', 'beam', 'bomb', 'boomer', 'banana', 'cluster', 'homing', 'snipe', 'zigzag', 'giant'))\n"
    "                    if getattr(self, 'cr_mood', '') == 'prank' and random.random() < 0.5:\n                        _k = 'shotgun'\n")
rep("                    elif _k == 'banana':\n                        _b0.vel = _d0 * 700; _b0.radius = 12\n",
    "                    elif _k == 'banana':\n                        _b0.vel = _d0 * 700; _b0.radius = 12\n"
    "                    elif _k == 'cluster':\n                        _b0.vel = _d0 * 750; _b0.radius = 13\n"
    "                    elif _k == 'homing':\n                        _b0.vel = _d0 * 620; _b0.radius = 11; _b0.max_dist = self.range * 1.4\n"
    "                    elif _k == 'snipe':\n                        _b0.vel = _d0 * 1800; _b0.radius = 8; _b0.damage *= 2.2; _b0.max_dist = self.range * 1.6\n"
    "                    elif _k == 'zigzag':\n                        _b0.vel = _d0 * 850; _b0.radius = 11; _b0.damage *= 1.1\n"
    "                    elif _k == 'giant':\n                        _b0.vel = _d0 * 360; _b0.radius = 32; _b0.damage *= 2.0\n"
    "                if getattr(self, 'cr_mood', '') == 'angry':\n"
    "                    for _bb in _w.bullets[_nb0:]:\n                        _bb.damage *= 1.3\n")
rep("    def _cr_tick(self, dt):\n        w = self.world\n        now = w.time\n", r'''    def _cr_tick(self, dt):
        w = self.world
        now = w.time
        if now >= getattr(self, 'cr_mood_end', 0.0):
            self.cr_mood = random.choice(('hyper', 'angry', 'prank', 'sleepy', 'giddy'))
            self.cr_mood_end = now + 8.0
            nm = {'hyper': '신남! 공속↑', 'angry': '빡침! 피해↑', 'prank': '장난! 산탄↑', 'sleepy': '졸림... 느려짐', 'giddy': '들뜸! 이속↑'}[self.cr_mood]
            _nfx(w, 'bubble', self.pos.copy(), 1.3, txt=nm, follow=self)
        md = self.cr_mood
        self.fire_rate = 0.26 if md == 'hyper' else (0.55 if md == 'sleepy' else 0.42)
        self.speed = 300 if md == 'giddy' else (200 if md == 'sleepy' else 245)
        for _b in w.bullets:
            if not _b.alive or _b.owner is not self:
                continue
            kk = getattr(_b, 'cr_k', '')
            if kk == 'homing':
                tg = None; bd = 500.0
                for e in w.players:
                    if e.alive and e.team != self.team:
                        dd = (e.pos - _b.pos).length()
                        if dd < bd:
                            bd, tg = dd, e
                if tg is not None:
                    sp = _b.vel.length()
                    _b.vel = (_b.vel.normalize() * 0.9 + (tg.pos - _b.pos).normalize() * 0.18).normalize() * sp
            elif kk == 'zigzag':
                ph = int((now - getattr(_b, 'cr_t0', now)) / 0.12)
                if ph != getattr(_b, 'cr_ph', -1):
                    _b.cr_ph = ph
                    rr = 0.9 if ph % 2 else -0.9
                    c, s = math.cos(rr), math.sin(rr)
                    _b.vel = vec2(_b.vel.x * c - _b.vel.y * s, _b.vel.x * s + _b.vel.y * c)
            elif kk == 'cluster' and not getattr(_b, 'cr_split', False) and now - getattr(_b, 'cr_t0', now) > 0.3:
                _b.cr_split = True
                _b.alive = False
                for sg in (-0.5, 0.0, 0.5):
                    c, s = math.cos(sg), math.sin(sg)
                    v2 = vec2(_b.vel.x * c - _b.vel.y * s, _b.vel.x * s + _b.vel.y * c)
                    nb = Bullet(self, _b.pos.copy(), v2, _b.damage * 0.6, radius=9, max_dist=320)
                    nb.cr_k = 'shotgun'
                    w.bullets.append(nb)
                _nfx(w, 'confetti', _b.pos.copy(), 0.35)
''')
# 원거리 적중: 당황 +1 추가
rep("        _k = b.cr_k\n        _cr_panic(o, p, 1)\n",
    "        _k = b.cr_k\n        _cr_panic(o, p, 2 if (p.pos - o.pos).length() > 380 else 1)\n"
    "        if _k == 'snipe':\n            _nfx(w, 'ring', p.pos.copy(), 0.3, r0=10, r1=60, c=(255, 255, 255))\n            _nfx(w, 'shout', p.pos.copy(), 0.6, txt='헤드샷?!', c=(255, 255, 255))\n"
    "        if _k == 'giant':\n            _nfx(w, 'boom', p.pos.copy(), 0.45, st=2)\n            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(8, 0.15)\n")
rep("            elif k == 'banana':\n                aa = t * 10\n",
    "            elif k == 'cluster':\n"
    "                pygame.draw.circle(surf, (255, 120, 255), (x, y), 13)\n"
    "                for j in range(3):\n                    pygame.draw.circle(surf, (255, 255, 255), (x + int(math.cos(t * 9 + j * 2.09) * 7), y + int(math.sin(t * 9 + j * 2.09) * 7)), 3)\n"
    "            elif k == 'homing':\n"
    "                pygame.draw.polygon(surf, (255, 80, 80), [(x + int(v.x * 16), y + int(v.y * 16)), (x - int(v.y * 8), y + int(v.x * 8)), (x + int(v.y * 8), y - int(v.x * 8))])\n"
    "                pygame.draw.circle(surf, (255, 200, 60), (x - int(v.x * 10), y - int(v.y * 10)), 5)\n"
    "            elif k == 'snipe':\n"
    "                pygame.draw.line(surf, (255, 255, 255), (x - int(v.x * 90), y - int(v.y * 90)), (x, y), 3)\n"
    "                pygame.draw.circle(surf, (255, 60, 60), (x, y), 6)\n"
    "            elif k == 'zigzag':\n"
    "                pygame.draw.polygon(surf, (120, 255, 120), [(x, y - 12), (x + 6, y - 2), (x - 2, y), (x + 4, y + 12), (x - 6, y + 2), (x + 2, y)])\n"
    "            elif k == 'giant':\n"
    "                pygame.draw.circle(surf, (80, 40, 120), (x, y), 32)\n"
    "                pygame.draw.circle(surf, (255, 120, 255), (x, y), 32, 4)\n"
    "                pygame.draw.circle(surf, (255, 255, 255), (x - 10, y - 6), 8); pygame.draw.circle(surf, (255, 255, 255), (x + 10, y - 6), 8)\n"
    "                pygame.draw.circle(surf, (0, 0, 0), (x - 10 + int(v.x * 3), y - 6), 4); pygame.draw.circle(surf, (0, 0, 0), (x + 10 + int(v.x * 3), y - 6), 4)\n"
    "                pygame.draw.arc(surf, (255, 255, 255), (x - 12, y + 2, 24, 16), 3.3, 6.1, 3)\n"
    "            elif k == 'banana':\n                aa = t * 10\n")

# ================= 97. 하이퍼차지 16종 (저티어) =================
rep("Player.take_damage = _bd_take\n", r'''Player.take_damage = _bd_take
_V78_HY = {'ember': '대화재', 'higuruma': '사형 판결', 'despair': '완전한 절망', 'hitman': '처형 의뢰', 'ranger': '관통 저격',
           'tank': '철옹성', 'mocobomb': '연쇄 폭탄', 'rewinder': '대폭렬', 'avantgarde': '전위 예술', 'claude': '컨텍스트 확장',
           'eclipse': '개기일식', 'ragdoller': '래그돌 폭풍', 'rainbowking': '무지개 광선', 'marcus': '혁명의 날', 'void_worm': '공허의 군주'}


def _v78_hy(p):
    try:
        return bool(getattr(p, 'hyper_charge_active', False)) and p.world.time < getattr(p, 'hyper_charge_until', 0.0)
    except Exception:
        return False


def _v78_near(p, R):
    return [e for e in p.world.players if e.alive and e.team != p.team and e.archetype != 'heist_safe' and (e.pos - p.pos).length() < R]


def _v78_boom_at(o, pt, R, mult, st=3):
    w = o.world
    for e in w.players:
        if e.alive and e.team != o.team and e.archetype != 'heist_safe' and (e.pos - pt).length() < R:
            e.take_damage(o.damage * mult, o)
    _nfx(w, 'boom', pt.copy(), 0.55, st=st)
    _nfx(w, 'ring', pt.copy(), 0.45, r0=20, r1=R, c=(255, 140, 40))
    if hasattr(w, 'trigger_shake'):
        w.trigger_shake(9, 0.2)


def _v78_start(p):
    w = p.world
    now = w.time
    a = p.archetype
    nm = _V78_HY.get(a)
    if not nm:
        return
    _nfx(w, 'shout', p.pos.copy(), 1.3, txt='하이퍼: ' + nm, c=(255, 80, 255), follow=p)
    _nfx(w, 'ring', p.pos.copy(), 0.6, r0=30, r1=260, c=(255, 80, 255))
    ev = p._v78_ev = []
    if a == 'hitman':
        tg = min(_v78_near(p, 1200) or [None], key=lambda e: (e.pos - p.pos).length() if e else 0)
        if tg is not None:
            p._v78_aim = tg
            ev.append([now + 3.0, 'hitman'])
    elif a == 'mocobomb':
        for i in range(8):
            ev.append([now + 0.25 * i, 'moco'])
    elif a == 'rewinder':
        for i in range(3):
            ev.append([now + 0.2 + 0.45 * i, 'rew'])
    elif a == 'claude':
        p._v78_inf_until = now + 3.0
    elif a == 'marcus':
        for i in range(3):
            ev.append([now + 0.1 + 0.7 * i, 'guil'])
    elif a == 'eclipse':
        p._v78_dark_until = now + 4.0
    elif a == 'void_worm':
        p._v78_len0 = getattr(p, 'vw_len', 9)
        p.vw_len = min(28, p._v78_len0 * 2)
    elif a == 'despair':
        p._v78_desp = True


def _v78_tick(p, dt):
    w = p.world
    now = w.time
    a = p.archetype
    for e in list(getattr(p, '_v78_ev', [])):
        if now < e[0]:
            continue
        p._v78_ev.remove(e)
        k = e[1]
        if k == 'hitman':
            tg = getattr(p, '_v78_aim', None)
            if tg is not None and tg.alive:
                tg.take_damage(p.damage * 4.0, p)
                _nfx(w, 'boom', tg.pos.copy(), 0.5, st=3)
                _nfx(w, 'shout', tg.pos.copy(), 1.2, txt='처형 완료', c=(255, 50, 50))
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(12, 0.25)
            p._v78_aim = None
        elif k == 'moco':
            aa = random.uniform(0, 6.283); rr = random.uniform(60, 300)
            _v78_boom_at(p, p.pos + vec2(math.cos(aa), math.sin(aa)) * rr, 110, 0.9, 2)
        elif k == 'rew':
            tg = min(_v78_near(p, 900) or [None], key=lambda e: (e.pos - p.pos).length() if e else 0)
            pt = tg.pos.copy() if tg is not None else p.pos + (getattr(p, '_aim_d', None) or vec2(1, 0)) * 250
            _v78_boom_at(p, pt, 210, 2.0, 5)
        elif k == 'guil':
            p.mc_rev = 100.0
    if a == 'hitman' and getattr(p, '_v78_aim', None) is not None:
        tg = p._v78_aim
        if tg.alive:
            _nfx(w, 'ring', tg.pos.copy(), 0.05, r0=60, r1=30, c=(255, 40, 40))
    if not _v78_hy(p):
        return
    if a == 'claude' and now < getattr(p, '_v78_inf_until', 0.0):
        for s in (getattr(p, 'skill_q', None), getattr(p, 'skill_e', None), getattr(p, 'skill', None)):
            if s is not None and s.ready_at > now + 0.15:
                s.ready_at = now + 0.15
    elif a == 'despair':
        if now >= getattr(p, '_v78_dt', 0.0):
            p._v78_dt = now + 0.5
            for e in _v78_near(p, 900):
                e.take_damage(e.max_hp * 0.012, p)
                e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.6); e.slow_amount = 0.3
                e._v78_noheal_until = now + 0.7
    elif a == 'eclipse':
        for e in _v78_near(p, 1400):
            e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.2); e.slow_amount = 0.3
    elif a == 'void_worm':
        for s in p._vw_segs() if hasattr(p, '_vw_segs') else []:
            for e in w.players:
                if e.alive and e.team != p.team and e.archetype != 'heist_safe' and (e.pos - s).length() < e.radius + 20 and now >= getattr(e, '_v78_vst', 0.0):
                    e._v78_vst = now + 2.0
                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.6)
                    _nfx(w, 'ring', s.copy(), 0.3, r0=10, r1=60, c=(170, 80, 255))
    elif a == 'ragdoller':
        for e in w.players:
            if e.alive and now < getattr(e, '_v78_fly', 0.0):
                for o in w.players:
                    if o is not e and o.alive and o.team == e.team and (o.pos - e.pos).length() < e.radius + o.radius + 6 and now >= getattr(o, '_v78_bump', 0.0):
                        o._v78_bump = now + 0.6
                        o.take_damage(p.damage * 1.2, p); e.take_damage(p.damage * 0.6, p)
                        _nfx(w, 'boom', o.pos.copy(), 0.35, st=1)


def _v78_end(p):
    if p.archetype == 'void_worm' and hasattr(p, '_v78_len0'):
        p.vw_len = p._v78_len0


_v78_bs_prev = Player._bs_tick
def _v78_bs(self, dt):
    r = _v78_bs_prev(self, dt)
    try:
        if self.archetype in _V78_HY:
            hy = _v78_hy(self)
            if hy and not getattr(self, '_v78_on', False):
                _v78_start(self)
            elif not hy and getattr(self, '_v78_on', False):
                _v78_end(self)
            self._v78_on = hy
            _v78_tick(self, dt)
    except Exception:
        pass
    return r
Player._bs_tick = _v78_bs

_v78_prev_take = Player.take_damage
def _v78_take(self, dmg, attacker):
    try:
        w = self.world
        now = w.time
        if self.archetype == 'tank' and _v78_hy(self):
            dmg *= 0.3
            if now >= getattr(self, '_v78_tsw', 0.0):
                self._v78_tsw = now + 0.4
                for e in _v78_near(self, 170):
                    e.take_damage(self.damage * 0.6, self)
                    kd = e.pos - self.pos
                    if kd.length_squared() > 0:
                        e.knockback_dir = kd.normalize(); e.knockback_speed = 600.0; e.knockback_until = now + 0.15
                _nfx(w, 'ring', self.pos.copy(), 0.35, r0=30, r1=170, c=(200, 200, 220))
        aa = getattr(attacker, 'archetype', '') if attacker is not None else ''
        if aa and attacker is not self and _v78_hy(attacker):
            if aa == 'ranger':
                dmg *= min(2.0, 1.0 + (self.pos - attacker.pos).length() / 600.0)
            elif aa == 'higuruma' and now < getattr(self, 'v77_seal_until', 0.0) and self.hp < self.max_hp * 0.4 and not getattr(self, 'is_boss', False):
                dmg = self.hp + self.max_hp
                _nfx(w, 'shout', self.pos.copy(), 1.3, txt='사형 집행', c=(255, 230, 120))
                _nfx(w, 'ring', self.pos.copy(), 0.6, r0=20, r1=200, c=(255, 230, 120))
            elif aa == 'ember' and now >= getattr(self, '_v78_eb', 0.0):
                self._v78_eb = now + 0.5
                for e in w.players:
                    if e.alive and e.team != attacker.team and (e.pos - self.pos).length() < 170:
                        e.burn_dps_stack = max(getattr(e, 'burn_dps_stack', 0.0), attacker.damage * 0.4)
                        e.burn_until = max(getattr(e, 'burn_until', 0.0), now + 5.0)
                        e._v74_burn_by = attacker
                _nfx(w, 'fpillar', self.pos.copy(), 0.6)
            elif aa == 'avantgarde' and now >= getattr(self, '_v78_art', 0.0) and not getattr(self, 'is_boss', False):
                self._v78_art = now + 4.0
                self.frozen_until = max(getattr(self, 'frozen_until', 0.0), now + 2.0)
                self._v78_frame_until = now + 2.0
                _nfx(w, 'shout', self.pos.copy(), 1.0, txt='작품 완성', c=(255, 220, 160))
            elif aa == 'ragdoller' and not getattr(self, 'is_boss', False):
                ang = random.uniform(0, 6.283)
                self.knockback_dir = vec2(math.cos(ang), math.sin(ang)); self.knockback_speed = 1000.0; self.knockback_until = now + 0.3
                self._v78_fly = now + 0.4
            elif aa == 'rainbowking':
                k = random.randrange(5)
                col = ((255, 80, 60), (120, 200, 255), (160, 240, 255), (255, 230, 60), (200, 100, 255))[k]
                if k == 0:
                    self.ob_burn_until = now + 2.0
                elif k == 1:
                    self.slow_until = max(getattr(self, 'slow_until', 0.0), now + 1.0); self.slow_amount = 0.45
                elif k == 2:
                    self.frozen_until = max(getattr(self, 'frozen_until', 0.0), now + 0.5)
                elif k == 3:
                    self.ld_weak_until = now + 2.0
                else:
                    self.ld_brand_until = now + 2.0
                _nfx(w, 'ring', self.pos.copy(), 0.3, r0=10, r1=80, c=col)
    except Exception:
        pass
    return _v78_prev_take(self, dmg, attacker)
Player.take_damage = _v78_take
''')
# 큰 이펙트: 불기둥 + 하이퍼 상태 표시 (일식 암전 · 절망 · 액자 · 히트맨 조준선)
rep("            elif k == 'roulette':\n", r'''            elif k == 'fpillar':
                hh = int(220 * min(1.0, u / 0.2) * (1 - max(0.0, u - 0.6) / 0.4))
                for j in range(5):
                    ox = (j - 2) * 14
                    pygame.draw.polygon(sc, (255, 90 + j * 25, 20), [(x + ox - 14, y + 10), (x + ox + 14, y + 10), (x + ox + int(math.sin(now * 20 + j) * 6), y - hh + abs(ox) * 2)])
                pygame.draw.ellipse(sc, (255, 200, 60), (x - 50, y - 6, 100, 24))
            elif k == 'roulette':
''')
rep("    for e in w.players:\n        _bm = getattr(e, 'bd_mark', 0)\n", r'''    for e in w.players:
        if not e.alive:
            continue
        ex9, ey9, er9 = int(e.pos.x), int(e.pos.y), int(e.radius)
        if e.archetype == 'eclipse' and now < getattr(e, '_v78_dark_until', 0.0):
            W3, H3 = sc.get_size()
            dk = pygame.Surface((W3, H3), pygame.SRCALPHA)
            dk.fill((0, 0, 10, 200))
            pygame.draw.circle(dk, (0, 0, 0, 0), (ex9, ey9), 220)
            sc.blit(dk, (0, 0))
            pygame.draw.circle(sc, (255, 200, 80), (ex9, ey9 - 240), 60)
            pygame.draw.circle(sc, (0, 0, 10), (ex9 + 14, ey9 - 240), 58)
            for o in _v78_near(e, 1400):
                pygame.draw.circle(sc, (255, 80, 80), (int(o.pos.x), int(o.pos.y)), int(o.radius) + 10, 3)
        if e.archetype == 'despair' and _v78_hy(e):
            srf = pygame.Surface((1820, 1820), pygame.SRCALPHA)
            pygame.draw.circle(srf, (30, 0, 50, 80), (910, 910), 900)
            pygame.draw.circle(srf, (150, 60, 220, 200), (910, 910), 900, 5)
            sc.blit(srf, (ex9 - 910, ey9 - 910))
        if now < getattr(e, '_v78_frame_until', 0.0):
            pygame.draw.rect(sc, (180, 130, 60), (ex9 - er9 - 18, ey9 - er9 - 18, 2 * er9 + 36, 2 * er9 + 36), 8)
            pygame.draw.rect(sc, (255, 220, 140), (ex9 - er9 - 18, ey9 - er9 - 18, 2 * er9 + 36, 2 * er9 + 36), 2)
        if e.archetype == 'hitman' and getattr(e, '_v78_aim', None) is not None and e._v78_aim.alive:
            t = e._v78_aim
            pygame.draw.line(sc, (255, 30, 30), (ex9, ey9), (int(t.pos.x), int(t.pos.y)), 2)
            tr = int(t.radius)
            pygame.draw.circle(sc, (255, 30, 30), (int(t.pos.x), int(t.pos.y)), tr + 22, 3)
            pygame.draw.line(sc, (255, 30, 30), (int(t.pos.x) - tr - 30, int(t.pos.y)), (int(t.pos.x) + tr + 30, int(t.pos.y)), 2)
            pygame.draw.line(sc, (255, 30, 30), (int(t.pos.x), int(t.pos.y) - tr - 30), (int(t.pos.x), int(t.pos.y) + tr + 30), 2)
    for e in w.players:
        _bm = getattr(e, 'bd_mark', 0)
''')

# ================= 98. 신캐 데스데일건 (6연발 리볼버 · 데스 샷 · 패닝 · 죽음의 거래) =================
rep('    "chaos_rand",\n]\nBRAWLER_SKILL_NAMES', '    "chaos_rand",\n    "death_deal",\n]\nBRAWLER_SKILL_NAMES')
rep('    "chaos_rand": {"Q": "혼돈의 룰렛", "E": "아무데나 순간이동", "DASH": "갈지자 걸음"},',
    '    "chaos_rand": {"Q": "혼돈의 룰렛", "E": "아무데나 순간이동", "DASH": "갈지자 걸음"},\n    "death_deal": {"Q": "패닝", "E": "죽음의 거래", "DASH": "결투 스텝"},')
rep('    "chaos_rand": "나는무작위적공격으로너를당황케하니까",\n', '    "chaos_rand": "나는무작위적공격으로너를당황케하니까",\n    "death_deal": "데스데일건",\n')
rep('    "chaos_rand": "controller",\n', '    "chaos_rand": "controller",\n    "death_deal": "marksman",\n', 2)
rep('    "chaos_rand": (1450, 175, 0.42, 420, 245),', '    "chaos_rand": (1450, 175, 0.42, 420, 245),\n    "death_deal": (2200, 150, 0.28, 500, 230),')
rep('        elif self.archetype == "chaos_rand":\n            self.max_hp = 1450\n',
    '        elif self.archetype == "death_deal":\n            self.max_hp = 2200\n            self.speed = 230\n            self.damage = 150\n            self.fire_rate = 0.28\n            self.range = 500\n            self.bullet_speed = 1300\n'
    '        elif self.archetype == "chaos_rand":\n            self.max_hp = 1450\n')
rep('        if self.archetype == "chaos_rand":\n            self.skill_q = Skill(8.0)',
    '        if self.archetype == "death_deal":\n            self.skill_q = Skill(6.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(12.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "chaos_rand":\n            self.skill_q = Skill(8.0)')
rep("        if a == 'chaos_rand':\n            if not self.can_use(t):\n", r'''        if a == 'death_deal':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
            user._aim_d = d
            if mode == 'q':
                n = max(1, getattr(user, 'dd_ammo', 6))
                user.dd_fan = [w.time + 0.07 * i for i in range(n)]
                user.dd_fan_dir = d
                user.dd_ammo = 0
                _nfx(w, 'shout', user.pos.copy(), 0.8, txt='패닝!!', c=(255, 210, 80), follow=user)
            else:
                tg = None; bd = 700.0
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe':
                        dd = (e.pos - user.pos).length()
                        if dd < bd:
                            bd, tg = dd, e
                if tg is None:
                    self.ready_at = t
                    return
                user.dd_deal = [tg, w.time + 5.0]
                tg.dd_doom_until = w.time + 5.0
                _nfx(w, 'skull', tg.pos.copy(), 0.9, follow=tg)
                _nfx(w, 'bubble', user.pos.copy(), 1.2, txt='거래하지. 네 목숨으로.', follow=user)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(5, 0.2)
            return
        if a == 'chaos_rand':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'chaos_rand':\n            self._cr_tick(dt)\n",
    "        elif self.archetype == 'death_deal':\n            self._dd_tick(dt)\n"
    "        elif self.archetype == 'chaos_rand':\n            self._cr_tick(dt)\n")
rep("    def _cr_tick(self, dt):\n", r'''    def _dd_shot(self, d, mult, death=False):
        w = self.world
        b = Bullet(self, self.pos + d * (self.radius + 8), d * (1900 if death else 1400), self.damage * mult, radius=13 if death else 8, max_dist=self.range * (1.4 if death else 1.0))
        b.dd_k = 2 if death else 1
        w.bullets.append(b)
        _nfx(w, 'muzzle', self.pos + d * (self.radius + 14), 0.12, ang=math.atan2(d.y, d.x), big=death)
        return b

    def _dd_tick(self, dt):
        w = self.world
        now = w.time
        if not hasattr(self, 'dd_ammo'):
            self.dd_ammo = 6
        fan = getattr(self, 'dd_fan', None)
        if fan:
            while fan and now >= fan[0]:
                fan.pop(0)
                sg = random.uniform(-0.22, 0.22)
                c, s = math.cos(sg), math.sin(sg)
                d0 = self.dd_fan_dir
                self._dd_shot(vec2(d0.x * c - d0.y * s, d0.x * s + d0.y * c), 0.85)
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(3, 0.05)
            if not fan:
                self.dd_fan = None
                self.dd_ammo = 6
                self.dd_reload_until = 0.0
                _nfx(w, 'cylinder', self.pos.copy(), 0.4, follow=self)
        if getattr(self, 'dd_reload_until', 0.0) and now >= self.dd_reload_until:
            self.dd_reload_until = 0.0
            self.dd_ammo = 6
            _nfx(w, 'shout', self.pos.copy(), 0.5, txt='*철컥*', c=(220, 220, 220), follow=self)
        dl = getattr(self, 'dd_deal', None)
        if dl is not None:
            tg, until = dl
            if not tg.alive:
                self.dd_deal = None
                self.hp = self.max_hp
                for sk in (self.skill_q, self.skill_e):
                    if sk is not None:
                        sk.ready_at = now
                _nfx(w, 'skull', tg.pos.copy(), 0.8)
                _nfx(w, 'shout', self.pos.copy(), 1.3, txt='거래 성립. 영혼은 내 것.', c=(120, 255, 140), follow=self)
                _nfx(w, 'ring', self.pos.copy(), 0.6, r0=20, r1=220, c=(120, 255, 140))
            elif now >= until:
                self.dd_deal = None
                tg.dd_doom_until = 0.0
                self.take_damage(self.max_hp * 0.15, None)
                _nfx(w, 'shout', self.pos.copy(), 1.2, txt='거래 실패... 대가를 치른다', c=(255, 60, 60), follow=self)
                _nfx(w, 'ring', self.pos.copy(), 0.5, r0=120, r1=20, c=(255, 40, 40))

    def _cr_tick(self, dt):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'chaos_rand':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'death_deal':\n"
    "            _w = self.world\n"
    "            _bl0 = list(_w.bullets[_nb0:])\n"
    "            for _b in _bl0:\n                _b.alive = False\n"
    "            if getattr(self, 'dd_reload_until', 0.0) or getattr(self, 'dd_fan', None):\n"
    "                pass\n"
    "            elif _bl0:\n"
    "                _d0 = _bl0[0].vel.normalize() if _bl0[0].vel.length_squared() > 0 else vec2(1, 0)\n"
    "                self._aim_d = _d0\n"
    "                if not hasattr(self, 'dd_ammo'):\n                    self.dd_ammo = 6\n"
    "                self.dd_ammo -= 1\n"
    "                if self.dd_ammo <= 0:\n"
    "                    self._dd_shot(_d0, 3.0, True)\n"
    "                    _nfx(_w, 'shout', self.pos.copy(), 0.8, txt='DEATH SHOT', c=(255, 40, 40), follow=self)\n"
    "                    if hasattr(_w, 'trigger_shake'):\n                        _w.trigger_shake(9, 0.15)\n"
    "                    self.dd_reload_until = _w.time + 1.3\n"
    "                    self.next_fire = _w.time + 1.3\n"
    "                    _nfx(_w, 'cylinder', self.pos.copy(), 1.3, follow=self)\n"
    "                else:\n"
    "                    self._dd_shot(_d0, 1.0)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'chaos_rand':\n")
rep("    elif a == 'chaos_rand' and getattr(b, 'cr_k', '') and p.archetype != 'heist_safe':\n",
    "    elif a == 'death_deal' and getattr(b, 'dd_k', 0) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        dl = getattr(o, 'dd_deal', None)\n"
    "        if dl is not None and dl[0] is p:\n            dmg *= 1.4\n"
    "        if b.dd_k == 2:\n"
    "            _nfx(w, 'skull', p.pos.copy(), 0.6)\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.35, r0=10, r1=110, c=(255, 40, 40))\n"
    "            if hasattr(w, 'trigger_shake'):\n                w.trigger_shake(8, 0.15)\n"
    "        else:\n"
    "            _nfx(w, 'spark', p.pos.copy(), 0.2)\n"
    "    elif a == 'chaos_rand' and getattr(b, 'cr_k', '') and p.archetype != 'heist_safe':\n")
rep("Bullet.draw = _cr_bdraw\n", r'''Bullet.draw = _cr_bdraw
_dd_bdraw_prev = Bullet.draw
def _dd_bdraw(self, surf):
    k = getattr(self, 'dd_k', 0)
    if k:
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            if k == 2:
                pygame.draw.line(surf, (120, 0, 0), (x - int(v.x * 120), y - int(v.y * 120)), (x, y), 12)
                pygame.draw.line(surf, (255, 40, 40), (x - int(v.x * 110), y - int(v.y * 110)), (x, y), 6)
                pygame.draw.circle(surf, (255, 230, 230), (x, y), 9)
                pygame.draw.circle(surf, (20, 0, 0), (x - 3, y - 2), 2); pygame.draw.circle(surf, (20, 0, 0), (x + 3, y - 2), 2)
            else:
                pygame.draw.line(surf, (255, 200, 80), (x - int(v.x * 40), y - int(v.y * 40)), (x, y), 3)
                pygame.draw.circle(surf, (230, 190, 90), (x, y), 5)
            return
        except Exception:
            pass
    _dd_bdraw_prev(self, surf)
Bullet.draw = _dd_bdraw
''')
rep("            elif k == 'roulette':\n", r'''            elif k == 'muzzle':
                ang = f.get('ang', 0); big = f.get('big')
                L6 = 70 if big else 40
                for j in (-0.5, 0, 0.5):
                    pygame.draw.line(sc, (255, 230, 120), (x, y), (x + int(math.cos(ang + j) * L6), y + int(math.sin(ang + j) * L6)), 6 if big else 4)
                pygame.draw.circle(sc, (255, 255, 220), (x, y), 14 if big else 9)
            elif k == 'skull':
                s = 1.0 + 0.5 * (1 - u)
                cx2, cy2 = x, y - int(110 * s)
                R2 = int(42 * s)
                pygame.draw.circle(sc, (235, 235, 225), (cx2, cy2), R2)
                pygame.draw.rect(sc, (235, 235, 225), (cx2 - int(R2 * 0.6), cy2 + int(R2 * 0.5), int(R2 * 1.2), int(R2 * 0.6)))
                pygame.draw.circle(sc, (20, 0, 0), (cx2 - int(R2 * 0.38), cy2), int(R2 * 0.28))
                pygame.draw.circle(sc, (20, 0, 0), (cx2 + int(R2 * 0.38), cy2), int(R2 * 0.28))
                pygame.draw.circle(sc, (255, 40, 40), (cx2 - int(R2 * 0.38), cy2), int(R2 * 0.1))
                pygame.draw.circle(sc, (255, 40, 40), (cx2 + int(R2 * 0.38), cy2), int(R2 * 0.1))
                pygame.draw.polygon(sc, (20, 0, 0), [(cx2, cy2 + int(R2 * 0.2)), (cx2 - 6, cy2 + int(R2 * 0.45)), (cx2 + 6, cy2 + int(R2 * 0.45))])
                for j in range(4):
                    pygame.draw.line(sc, (20, 0, 0), (cx2 - int(R2 * 0.45) + j * int(R2 * 0.3), cy2 + int(R2 * 0.6)), (cx2 - int(R2 * 0.45) + j * int(R2 * 0.3), cy2 + int(R2 * 1.05)), 2)
            elif k == 'cylinder':
                cx2, cy2 = x, y - 90
                spin = now * 14
                pygame.draw.circle(sc, (90, 90, 100), (cx2, cy2), 30)
                pygame.draw.circle(sc, (40, 40, 45), (cx2, cy2), 30, 3)
                for j in range(6):
                    aa = spin + j * 1.047
                    pygame.draw.circle(sc, (20, 20, 25), (cx2 + int(math.cos(aa) * 18), cy2 + int(math.sin(aa) * 18)), 7)
                    pygame.draw.circle(sc, (230, 190, 90), (cx2 + int(math.cos(aa) * 18), cy2 + int(math.sin(aa) * 18)), 5 if j < int(u * 6) + 1 else 0)
                t5 = _ui_font_big(22).render('RELOAD', True, (230, 230, 230))
                sc.blit(t5, (cx2 - t5.get_width() // 2, cy2 + 34))
            elif k == 'roulette':
''')
rep("    for x in getattr(w, 'bd_spots', []):\n",
    "    for e in w.players:\n"
    "        if e.alive and e.archetype == 'death_deal':\n"
    "            dl = getattr(e, 'dd_deal', None)\n"
    "            if dl is not None and dl[0].alive:\n"
    "                t0 = dl[0]\n"
    "                for j in range(10):\n"
    "                    q = j / 10.0\n"
    "                    px3 = int(e.pos.x + (t0.pos.x - e.pos.x) * q); py3 = int(e.pos.y + (t0.pos.y - e.pos.y) * q + math.sin(now * 6 + j) * 6)\n"
    "                    pygame.draw.ellipse(sc, (140, 140, 150), (px3 - 8, py3 - 5, 16, 10), 3)\n"
    "                rem = dl[1] - now\n"
    "                t6 = _ui_font_big(30).render('%.1f' % max(0.0, rem), True, (255, 60, 60))\n"
    "                sc.blit(t6, (int(t0.pos.x) - t6.get_width() // 2, int(t0.pos.y) - int(t0.radius) - 110))\n"
    "                pygame.draw.circle(sc, (255, 40, 40), (int(t0.pos.x), int(t0.pos.y)), int(t0.radius) + 16, 3)\n"
    "                pygame.draw.circle(sc, (235, 235, 225), (int(t0.pos.x), int(t0.pos.y) - int(t0.radius) - 52), 16)\n"
    "                pygame.draw.circle(sc, (20, 0, 0), (int(t0.pos.x) - 6, int(t0.pos.y) - int(t0.radius) - 53), 4)\n"
    "                pygame.draw.circle(sc, (20, 0, 0), (int(t0.pos.x) + 6, int(t0.pos.y) - int(t0.radius) - 53), 4)\n"
    "            am = getattr(e, 'dd_ammo', 6)\n"
    "            for j in range(6):\n"
    "                pygame.draw.rect(sc, (230, 190, 90) if j < am else (60, 50, 40), (int(e.pos.x) - 27 + j * 9, int(e.pos.y) + int(e.radius) + 14, 6, 12), border_radius=2)\n"
    "            if am == 1:\n"
    "                pygame.draw.rect(sc, (255, 40, 40), (int(e.pos.x) - 27, int(e.pos.y) + int(e.radius) + 14, 6, 12), border_radius=2)\n"
    "    for x in getattr(w, 'bd_spots', []):\n")
rep('        if self.alive and self.archetype == "chaos_rand":\n', r'''        if self.alive and self.archetype == "death_deal":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            pygame.draw.circle(surf, (40, 25, 15), (x, y), r + 4)
            pygame.draw.circle(surf, (230, 228, 215), (x, y), r)
            pygame.draw.circle(surf, (20, 10, 10), (x - int(r * 0.38), y - 2), 5)
            pygame.draw.circle(surf, (20, 10, 10), (x + int(r * 0.38), y - 2), 5)
            pygame.draw.circle(surf, (255, 40, 40), (x - int(r * 0.38), y - 2), 2)
            pygame.draw.circle(surf, (255, 40, 40), (x + int(r * 0.38), y - 2), 2)
            pygame.draw.polygon(surf, (170, 20, 30), [(x - r + 2, y + 6), (x + r - 2, y + 6), (x, y + r + 4)])
            pygame.draw.ellipse(surf, (25, 18, 12), (x - r - 14, y - r + 2, 2 * r + 28, 12))
            pygame.draw.rect(surf, (25, 18, 12), (x - int(r * 0.65), y - r - 14, int(r * 1.3), 18), border_radius=5)
            pygame.draw.rect(surf, (170, 20, 30), (x - int(r * 0.65), y - r - 1, int(r * 1.3), 4))
            _ad = getattr(self, "_aim_d", None) or vec2(1, 0)
            _g0 = (x + int(_ad.x * r), y + int(_ad.y * r))
            _g1 = (x + int(_ad.x * (r + 26)), y + int(_ad.y * (r + 26)))
            pygame.draw.line(surf, (70, 70, 80), _g0, _g1, 7)
            pygame.draw.circle(surf, (110, 110, 120), (x + int(_ad.x * (r + 6)), y + int(_ad.y * (r + 6))), 7)
        if self.alive and self.archetype == "chaos_rand":
''')

# ================= 99. 데스데일건 1대1 라인전 (예측 조준 · 유도 · 결투 스택 · 빠른 장전 · 사거리↑) =================
rep('        elif self.archetype == "death_deal":\n            self.max_hp = 2200\n            self.speed = 230\n            self.damage = 150\n            self.fire_rate = 0.28\n            self.range = 500\n',
    '        elif self.archetype == "death_deal":\n            self.max_hp = 2200\n            self.speed = 230\n            self.damage = 150\n            self.fire_rate = 0.28\n            self.range = 580\n')
rep("    def _dd_shot(self, d, mult, death=False):\n        w = self.world\n",
    "    def _dd_shot(self, d, mult, death=False):\n        w = self.world\n"
    "        tg = None; bd = self.range * 1.25\n"
    "        for e in w.players:\n"
    "            if e.alive and e.team != self.team and e.archetype != 'heist_safe':\n"
    "                rel = e.pos - self.pos\n"
    "                dd = rel.length()\n"
    "                if dd < bd and dd > 1 and rel.normalize().dot(d) > 0.55:\n"
    "                    bd, tg = dd, e\n"
    "        if tg is not None:\n"
    "            ev = getattr(tg, '_dd_v', vec2(0, 0))\n"
    "            sp = 1900.0 if death else 1400.0\n"
    "            lead = tg.pos + ev * (bd / sp)\n"
    "            ld = lead - self.pos\n"
    "            if ld.length_squared() > 0:\n                d = ld.normalize()\n"
    "            self._aim_d = d\n")
rep("        b.dd_k = 2 if death else 1\n        w.bullets.append(b)\n",
    "        b.dd_k = 2 if death else 1\n        b.dd_tg = tg\n        w.bullets.append(b)\n")
rep("    def _dd_tick(self, dt):\n        w = self.world\n        now = w.time\n",
    "    def _dd_tick(self, dt):\n        w = self.world\n        now = w.time\n"
    "        for e in w.players:\n"
    "            if e.alive and e.team != self.team:\n"
    "                lp = getattr(e, '_dd_lp', None)\n"
    "                if lp is not None and dt > 0:\n"
    "                    e._dd_v = e._dd_v * 0.7 + ((e.pos - lp) / dt) * 0.3 if hasattr(e, '_dd_v') else (e.pos - lp) / dt\n"
    "                e._dd_lp = e.pos.copy()\n"
    "        for b in w.bullets:\n"
    "            if b.alive and b.owner is self and getattr(b, 'dd_k', 0):\n"
    "                tg = getattr(b, 'dd_tg', None)\n"
    "                if tg is not None and tg.alive:\n"
    "                    sp = b.vel.length()\n"
    "                    k = 0.35 if b.dd_k == 2 else 0.12\n"
    "                    td = tg.pos - b.pos\n"
    "                    if td.length_squared() > 0 and sp > 0:\n"
    "                        b.vel = (b.vel.normalize() * (1 - k) + td.normalize() * k).normalize() * sp\n"
    "        if now - getattr(self, 'dd_last_hit', -9) > 2.5:\n            self.dd_duel = 0\n")
rep("        dl = getattr(o, 'dd_deal', None)\n        if dl is not None and dl[0] is p:\n            dmg *= 1.4\n",
    "        dl = getattr(o, 'dd_deal', None)\n        if dl is not None and dl[0] is p:\n            dmg *= 1.4\n"
    "        o.dd_duel = min(5, getattr(o, 'dd_duel', 0) + 1) if getattr(o, 'dd_duel_tg', None) is p else 1\n"
    "        o.dd_duel_tg = p\n"
    "        o.dd_last_hit = now\n"
    "        dmg *= 1.0 + 0.08 * o.dd_duel\n"
    "        if getattr(o, 'dd_reload_until', 0.0) > now:\n            o.dd_reload_until -= 0.15\n            o.next_fire = min(o.next_fire, o.dd_reload_until)\n"
    "        if o.dd_duel == 5 and now >= getattr(o, 'dd_duel_fx', 0.0):\n"
    "            o.dd_duel_fx = now + 2.0\n"
    "            _nfx(w, 'shout', o.pos.copy(), 0.8, txt='결투 장악!', c=(255, 210, 80), follow=o)\n")
rep("            am = getattr(e, 'dd_ammo', 6)\n",
    "            du = getattr(e, 'dd_duel', 0) if now - getattr(e, 'dd_last_hit', -9) < 2.5 else 0\n"
    "            tgd = getattr(e, 'dd_duel_tg', None)\n"
    "            if du and tgd is not None and tgd.alive:\n"
    "                for j in range(du):\n"
    "                    aa = now * 3 + j * 1.256\n"
    "                    pygame.draw.circle(sc, (255, 210, 80), (int(tgd.pos.x + math.cos(aa) * (tgd.radius + 24)), int(tgd.pos.y + math.sin(aa) * (tgd.radius + 24))), 5)\n"
    "                if du >= 3:\n"
    "                    pygame.draw.circle(sc, (255, 210, 80), (int(tgd.pos.x), int(tgd.pos.y)), int(tgd.radius) + 30, 2)\n"
    "            am = getattr(e, 'dd_ammo', 6)\n")
# 적중률 보장 강화: 유도↑ · 조준 허용각↑
rep("                    k = 0.35 if b.dd_k == 2 else 0.12\n", "                    k = 0.4 if b.dd_k == 2 else 0.24\n")
rep("                if dd < bd and dd > 1 and rel.normalize().dot(d) > 0.55:\n", "                if dd < bd and dd > 1 and rel.normalize().dot(d) > 0.2:\n")
# 빗나갈 탄은 아예 안 쏨 (사거리 밖이면 탄 소모 없음) + 유도 더 강하게
rep("            elif _bl0:\n                _d0 = _bl0[0].vel.normalize() if _bl0[0].vel.length_squared() > 0 else vec2(1, 0)\n                self._aim_d = _d0\n",
    "            elif _bl0 and not any(_e.alive and _e.team != self.team and _e.archetype != 'heist_safe' and (_e.pos - self.pos).length() < self.range * 1.1 for _e in _w.players):\n"
    "                pass\n"
    "            elif _bl0:\n                _d0 = _bl0[0].vel.normalize() if _bl0[0].vel.length_squared() > 0 else vec2(1, 0)\n                self._aim_d = _d0\n")
rep("                    k = 0.4 if b.dd_k == 2 else 0.24\n", "                    k = 0.45 if b.dd_k == 2 else 0.36\n")

# ================= 100. 신캐 드라고노프 (호흡 조절 · 거치 사격 · 연막탄) =================
rep('    "death_deal",\n]\nBRAWLER_SKILL_NAMES', '    "death_deal",\n    "dragunov",\n]\nBRAWLER_SKILL_NAMES')
rep('    "death_deal": {"Q": "패닝", "E": "죽음의 거래", "DASH": "결투 스텝"},',
    '    "death_deal": {"Q": "패닝", "E": "죽음의 거래", "DASH": "결투 스텝"},\n    "dragunov": {"Q": "거치 사격", "E": "연막탄", "DASH": "포복 이동"},')
rep('    "death_deal": "데스데일건",\n', '    "death_deal": "데스데일건",\n    "dragunov": "드라고노프",\n')
rep('    "death_deal": "marksman",\n', '    "death_deal": "marksman",\n    "dragunov": "marksman",\n', 2)
rep('    "death_deal": (2200, 150, 0.28, 500, 230),', '    "death_deal": (2200, 150, 0.28, 500, 230),\n    "dragunov": (1900, 190, 0.75, 640, 220),')
rep('        elif self.archetype == "death_deal":\n            self.max_hp = 2200\n',
    '        elif self.archetype == "dragunov":\n            self.max_hp = 1900\n            self.speed = 220\n            self.damage = 190\n            self.fire_rate = 0.75\n            self.range = 640\n            self.bullet_speed = 1700\n'
    '        elif self.archetype == "death_deal":\n            self.max_hp = 2200\n')
rep('        if self.archetype == "death_deal":\n            self.skill_q = Skill(6.0)',
    '        if self.archetype == "dragunov":\n            self.skill_q = Skill(8.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(10.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "death_deal":\n            self.skill_q = Skill(6.0)')
rep("        if a == 'death_deal':\n            if not self.can_use(t):\n", r'''        if a == 'dragunov':
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))
            user._aim_d = d
            if mode == 'q':
                user.dg_bipod_until = w.time + 5.0
                user.dg_bipod_pos = user.pos.copy()
                _nfx(w, 'ring', user.pos.copy(), 0.4, r0=20, r1=110, c=(180, 200, 140))
                _nfx(w, 'shout', user.pos.copy(), 0.9, txt='거치 완료', c=(200, 230, 150), follow=user)
            else:
                L = min(420.0, max(120.0, aim_dir.length())) if aim_dir.length_squared() > 0 else 300.0
                pp = user.pos + d * L
                w.dg_smoke = [x for x in getattr(w, 'dg_smoke', []) if x[1] > w.time and x[2] is not user] + [[pp, w.time + 5.5, user, w.time]]
                _nfx(w, 'ring', pp.copy(), 0.5, r0=20, r1=210, c=(200, 200, 200))
                _nfx(w, 'shout', pp.copy(), 0.8, txt='연막!', c=(220, 220, 220))
            return
        if a == 'death_deal':
            if not self.can_use(t):
''')
rep("        elif self.archetype == 'death_deal':\n            self._dd_tick(dt)\n",
    "        elif self.archetype == 'dragunov':\n            self._dg_tick(dt)\n"
    "        elif self.archetype == 'death_deal':\n            self._dd_tick(dt)\n")
rep("    def _dd_shot(self, d, mult, death=False):\n", r'''    def _dg_tick(self, dt):
        w = self.world
        now = w.time
        lp = getattr(self, 'dg_lp', None)
        bp = now < getattr(self, 'dg_bipod_until', 0.0)
        if bp:
            self.pos = self.dg_bipod_pos.copy()
        if lp is not None and (self.pos - lp).length() < 1.0:
            self.dg_still = min(1.5, getattr(self, 'dg_still', 0.0) + dt)
        else:
            self.dg_still = 0.0
        self.dg_lp = self.pos.copy()
        self.range = 1000 if bp else 640
        self.fire_rate = 0.55 if bp else 0.75
        for sm in getattr(w, 'dg_smoke', []):
            if sm[2] is not self or now >= sm[1]:
                continue
            for e in w.players:
                if e.alive and e.team != self.team and (e.pos - sm[0]).length() < 210:
                    e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.2)
                    e.slow_amount = 0.4
                    e.dg_smoked_until = now + 0.2
            for b in w.bullets:
                if b.alive and b.owner is not None and getattr(b.owner, 'team', None) != self.team and (b.pos - sm[0]).length() < 210:
                    b.alive = False

    def _dd_shot(self, d, mult, death=False):
''')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'death_deal':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'dragunov':\n"
    "            _w = self.world\n"
    "            _st = getattr(self, 'dg_still', 0.0)\n"
    "            _bp = _w.time < getattr(self, 'dg_bipod_until', 0.0)\n"
    "            _m = 1.0 + 1.2 * (_st / 1.5)\n"
    "            if _bp:\n                _m *= 1.6\n"
    "            for _b in _w.bullets[_nb0:]:\n"
    "                _b.damage *= _m\n"
    "                _b.dg_k = 2 if (_bp or _st >= 1.5) else 1\n"
    "                _b.radius = 9\n"
    "                if _bp:\n                    _b.max_dist = 1000\n"
    "                _d0 = _b.vel.normalize() if _b.vel.length_squared() > 0 else vec2(1, 0)\n"
    "                self._aim_d = _d0\n"
    "                _nfx(_w, 'muzzle', self.pos + _d0 * (self.radius + 34), 0.14, ang=math.atan2(_d0.y, _d0.x), big=_b.dg_k == 2)\n"
    "            if _st >= 1.5 or _bp:\n"
    "                if hasattr(_w, 'trigger_shake'):\n                    _w.trigger_shake(6, 0.1)\n"
    "            self.dg_still = 0.0\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'death_deal':\n")
rep("    elif a == 'death_deal' and getattr(b, 'dd_k', 0) and p.archetype != 'heist_safe':\n",
    "    elif a == 'dragunov' and getattr(b, 'dg_k', 0) and p.archetype != 'heist_safe':\n"
    "        w = o.world\n"
    "        if b.dg_k == 2:\n"
    "            _nfx(w, 'ring', p.pos.copy(), 0.35, r0=10, r1=100, c=(255, 255, 255))\n"
    "            _nfx(w, 'shout', p.pos.copy(), 0.8, txt='저격!', c=(255, 255, 255))\n"
    "            p.slow_until = max(getattr(p, 'slow_until', 0.0), now + 0.8); p.slow_amount = 0.35\n"
    "        else:\n"
    "            _nfx(w, 'spark', p.pos.copy(), 0.2)\n"
    "    elif a == 'death_deal' and getattr(b, 'dd_k', 0) and p.archetype != 'heist_safe':\n")
rep("Bullet.draw = _dd_bdraw\n", r'''Bullet.draw = _dd_bdraw
_dg_bdraw_prev = Bullet.draw
def _dg_bdraw(self, surf):
    k = getattr(self, 'dg_k', 0)
    if k:
        try:
            x, y = int(self.pos.x), int(self.pos.y)
            v = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)
            L = 160 if k == 2 else 70
            pygame.draw.line(surf, (255, 255, 255) if k == 2 else (220, 220, 200), (x - int(v.x * L), y - int(v.y * L)), (x, y), 4 if k == 2 else 2)
            if k == 2:
                pygame.draw.line(surf, (255, 240, 180), (x - int(v.x * L * 0.5), y - int(v.y * L * 0.5)), (x, y), 8)
            pygame.draw.circle(surf, (255, 230, 150), (x, y), 5)
            return
        except Exception:
            pass
    _dg_bdraw_prev(self, surf)
Bullet.draw = _dg_bdraw
''')
rep("    for x in getattr(w, 'bd_spots', []):\n", r'''    for sm in getattr(w, 'dg_smoke', []):
        if now < sm[1]:
            sx5, sy5 = int(sm[0].x), int(sm[0].y)
            gr = min(1.0, (now - sm[3]) / 0.4)
            fd = min(1.0, (sm[1] - now) / 0.8)
            srf = pygame.Surface((520, 520), pygame.SRCALPHA)
            for j in range(14):
                aa = j * 0.449 + now * 0.4
                rr = (60 + (j % 4) * 35) * gr
                pygame.draw.circle(srf, (190, 195, 200, int(150 * fd)), (260 + int(math.cos(aa) * rr), 260 + int(math.sin(aa) * rr * 0.8)), int((70 + (j % 3) * 18) * gr))
            sc.blit(srf, (sx5 - 260, sy5 - 260))
    for e in w.players:
        if e.alive and e.archetype == 'dragunov':
            ex7, ey7 = int(e.pos.x), int(e.pos.y)
            ad = getattr(e, '_aim_d', None) or vec2(1, 0)
            bp = now < getattr(e, 'dg_bipod_until', 0.0)
            st = getattr(e, 'dg_still', 0.0)
            if bp or st > 0.3:
                L7 = 1000 if bp else int(640 * min(1.0, st / 1.5))
                pygame.draw.line(sc, (255, 30, 30), (ex7 + int(ad.x * 40), ey7 + int(ad.y * 40)), (ex7 + int(ad.x * L7), ey7 + int(ad.y * L7)), 2 if not bp else 3)
                pygame.draw.circle(sc, (255, 30, 30), (ex7 + int(ad.x * L7), ey7 + int(ad.y * L7)), 6)
            pygame.draw.arc(sc, (255, 255, 255) if st >= 1.5 else (150, 160, 120), (ex7 - 34, ey7 - 34, 68, 68), 1.57, 1.57 + 6.283 * min(1.0, st / 1.5), 4)
            if bp:
                for sx6 in (-1, 1):
                    pygame.draw.line(sc, (70, 60, 40), (ex7 + int(ad.x * 30), ey7 + int(ad.y * 30)), (ex7 + int(ad.x * 30) + sx6 * int(ad.y * 18) - int(ad.x * 6), ey7 + int(ad.y * 30) - sx6 * int(ad.x * 18) + 16), 4)
                t7 = _ui_font_big(20).render('거치 %.1f' % max(0.0, e.dg_bipod_until - now), True, (200, 230, 150))
                sc.blit(t7, (ex7 - t7.get_width() // 2, ey7 + int(e.radius) + 16))
    for x in getattr(w, 'bd_spots', []):
''')
rep('        if self.alive and self.archetype == "death_deal":\n', r'''        if self.alive and self.archetype == "dragunov":
            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)
            pygame.draw.circle(surf, (60, 70, 45), (x, y), r + 4)
            pygame.draw.circle(surf, (225, 200, 175), (x, y), r)
            pygame.draw.ellipse(surf, (90, 70, 50), (x - r - 6, y - r - 8, 2 * r + 12, r + 6))
            pygame.draw.rect(surf, (90, 70, 50), (x - r - 6, y - r * 0.3, 8, r))
            pygame.draw.rect(surf, (90, 70, 50), (x + r - 2, y - r * 0.3, 8, r))
            pygame.draw.circle(surf, (200, 30, 30), (x, y - r + 2), 5)
            pygame.draw.circle(surf, (20, 20, 20), (x - 6, y + 2), 3)
            pygame.draw.circle(surf, (20, 20, 20), (x + 6, y + 2), 3)
            _ad = getattr(self, "_aim_d", None) or vec2(1, 0)
            _pv = vec2(-_ad.y, _ad.x)
            _g0 = (x + int(_ad.x * (r - 4)), y + int(_ad.y * (r - 4)))
            _g1 = (x + int(_ad.x * (r + 46)), y + int(_ad.y * (r + 46)))
            pygame.draw.line(surf, (110, 80, 50), _g0, (x + int(_ad.x * (r + 14)), y + int(_ad.y * (r + 14))), 8)
            pygame.draw.line(surf, (40, 40, 45), (x + int(_ad.x * (r + 10)), y + int(_ad.y * (r + 10))), _g1, 4)
            pygame.draw.line(surf, (30, 30, 35), (x + int(_ad.x * (r + 6) + _pv.x * 7), y + int(_ad.y * (r + 6) + _pv.y * 7)), (x + int(_ad.x * (r + 24) + _pv.x * 7), y + int(_ad.y * (r + 24) + _pv.y * 7)), 5)
        if self.alive and self.archetype == "death_deal":
''')

# ================= 101. 밸패 V79 (19명) =================
rep("            _perf = _ph < 0.2 or _ph > 0.8\n", "            _perf = _ph < 0.14 or _ph > 0.86\n")
rep("            on = ph < 0.2 or ph > 0.8\n", "            on = ph < 0.14 or ph > 0.86\n")
rep("Player.__init__ = _v77_init\n", r'''Player.__init__ = _v77_init
_V79 = {
    # 이름: (체력배수, 피해배수, 이속배수, Q쿨배수, E쿨배수)
    'zeropang': (0.9, 1.0, 1.0, 1.0, 1.3),
    'higuruma': (1.2, 1.4, 1.0, 1.0, 1.0),
    'rewinder': (1.0, 1.3, 1.0, 1.0, 1.0),
    'sans': (0.9, 0.88, 1.0, 1.0, 1.0),
    'reaper': (1.0, 0.88, 1.0, 1.0, 1.25),
    'aizen': (1.0, 1.25, 1.0, 1.0, 1.0),
    'death_creator': (1.15, 1.2, 1.0, 1.0, 1.0),
    'ember': (1.0, 1.25, 1.0, 1.0, 1.0),
    'gundevil': (1.15, 1.2, 1.0, 1.0, 1.0),
    'saitama': (1.0, 0.88, 1.0, 1.0, 1.0),
    'despair': (1.0, 1.25, 1.1, 1.0, 1.0),
    'toji': (1.0, 1.2, 1.0, 0.7, 1.0),
    'nebulloid': (1.0, 1.0, 1.0, 1.0, 1.3),
    'okinawa': (1.15, 1.25, 1.0, 1.0, 1.0),
    'hitman': (1.2, 1.0, 1.0, 1.0, 1.0),
    'subaru': (1.0, 1.25, 1.0, 1.0, 1.0),
    'yoin': (1.15, 1.2, 1.0, 1.0, 1.0),
    'corrupted_toxic': (1.0, 1.25, 1.0, 1.0, 1.0),
}
_v79_init_prev = Player.__init__
def _v79_init(self, *a, **k):
    _v79_init_prev(self, *a, **k)
    try:
        m = _V79.get(self.archetype)
        if self.archetype == 'bad_idol':
            self.max_hp = 2200; self.hp = self.max_hp
        if m:
            hp, dm, sp, qc, ec = m
            self.max_hp = int(self.max_hp * hp); self.hp = self.max_hp
            self.damage *= dm
            self.speed *= sp
            for s, c in ((getattr(self, 'skill_q', None), qc), (getattr(self, 'skill_e', None), ec)):
                if s is not None and c != 1.0 and getattr(s, 'cooldown', 0) and not getattr(s, '_v79cd', False):
                    s.cooldown *= c; s._v79cd = True
    except Exception:
        pass
Player.__init__ = _v79_init
''')
# 아이젠 Q: 가까운 적 혼란 1.5초 / 폭렬술사 Q: 체력 20% 회복
rep("Skill._use_internal = _v77_use\n", r'''Skill._use_internal = _v77_use
_v79_use_prev = Skill._use_internal
def _v79_use(self, user, *a, **k):
    rd0 = self.ready_at
    r = _v79_use_prev(self, user, *a, **k)
    try:
        ar = getattr(user, 'archetype', '')
        if self.ready_at != rd0 and getattr(self, 'mode', 'q') == 'q' and ar in ('aizen', 'rewinder'):
            w = user.world
            if ar == 'rewinder':
                user.hp = min(user.max_hp, user.hp + user.max_hp * 0.2)
                _nfx(w, 'ring', user.pos.copy(), 0.4, r0=20, r1=120, c=(120, 255, 200))
            else:
                tg = None; bd = 420.0
                for e in w.players:
                    if e.alive and e.team != user.team and e.archetype != 'heist_safe':
                        dd = (e.pos - user.pos).length()
                        if dd < bd:
                            bd, tg = dd, e
                if tg is not None:
                    tg.mp_glitch_until = max(getattr(tg, 'mp_glitch_until', 0.0), w.time + 1.5)
                    tg.cr_rev_until = w.time + 1.5
                    _nfx(w, 'bubble', tg.pos.copy(), 1.2, txt='환각...?', follow=tg)
    except Exception:
        pass
    return r
Skill._use_internal = _v79_use
''')

# ================= 102. 경쟁전 밴픽 크래시 수정 (밴픽 역할표에 없는 역할 → 가까운 역할로) =================
rep("_DR_ROLE_NOTE = {", "for _k, _v in list(_DR_ROLE_OVERRIDE.items()):\n    if _v not in _DR_ROLE_KO:\n        _DR_ROLE_OVERRIDE[_k] = {'controller': 'zone', 'mage': 'zone', 'demolition': 'zone', 'special': 'fighter'}.get(_v, 'fighter')\n_DR_ROLE_NOTE = {")

# ================= 103. 오브 영구 강화 (이속·공속·공격력·사거리 = 그 판 내내 누적) =================
def _orb_line(kind, attr, mult, label, col):
    return ("                        p.%s = getattr(p, '%s', 1.0) * %s\n"
            "                        p._orb_n = dict(getattr(p, '_orb_n', {}))\n"
            "                        p._orb_n['%s'] = p._orb_n.get('%s', 0) + 1\n"
            "                        self.damage_texts.append([p.pos.copy(), '%s 영구 ↑ x%%d' %% p._orb_n['%s'], %s, 1.8])\n"
            "                        _nfx(self, 'ring', p.pos.copy(), 0.45, r0=20, r1=110, c=%s)\n") % (attr, attr, mult, kind, kind, label, kind, col, col)
rep('                        p.speed_boost_until = max(getattr(p, "speed_boost_until", 0.0), self.time + 5.0)\n                        self.damage_texts.append([p.pos.copy(), "이동속도 대폭↑", (90,220,255), 1.5])\n',
    _orb_line('speed', '_orb_sp', '1.06', '이동속도', '(90, 220, 255)'))
rep('                        p.attack_boost_until = max(getattr(p, "attack_boost_until", 0.0), self.time + 5.0)\n                        self.damage_texts.append([p.pos.copy(), "공격속도 대폭↑", (255,240,120), 1.5])\n',
    _orb_line('firespeed', '_orb_fr', '1.08', '공격속도', '(255, 240, 120)'))
rep('                        p.damage_boost_until = max(getattr(p, "damage_boost_until", 0.0), self.time + 5.0)\n                        self.damage_texts.append([p.pos.copy(), "공격력 대폭↑", (255,150,120), 1.5])\n',
    _orb_line('damage', '_orb_dm', '1.08', '공격력', '(255, 150, 120)'))
rep('                        if getattr(p, "_original_range", None) is None:\n                            p._original_range = p.range\n                        p.range = int(p._original_range * 1.5)\n                        p.range_until = max(getattr(p, "range_until", 0.0), self.time + 12.0)\n                        self.damage_texts.append([p.pos.copy(), "사거리 대폭↑", (120,180,255), 1.5])\n',
    _orb_line('range', '_orb_rg', '1.07', '사거리', '(120, 180, 255)'))
# 이속 적용
rep('            if self.world.time < getattr(self, "mp_root_until", 0.0):\n                speed *= 0.0\n',
    '            if self.world.time < getattr(self, "mp_root_until", 0.0):\n                speed *= 0.0\n            speed *= getattr(self, "_orb_sp", 1.0)\n')
# 공격력 적용
rep("Player.take_damage = _v78_take\n", r'''Player.take_damage = _v78_take
_orb_prev_take = Player.take_damage
def _orb_take(self, dmg, attacker):
    try:
        if attacker is not None and attacker is not self:
            dmg *= getattr(attacker, '_orb_dm', 1.0)
    except Exception:
        pass
    return _orb_prev_take(self, dmg, attacker)
Player.take_damage = _orb_take
''')
# 공속·사거리 적용 (모든 브롤러 공통, 발사 직후)
rep("        if _ok and self.next_fire != _nf and self.archetype == 'dragunov':\n",
    "        if _ok and self.next_fire != _nf:\n"
    "            _ofr = getattr(self, '_orb_fr', 1.0)\n"
    "            if _ofr != 1.0:\n"
    "                _tn = self.world.time\n"
    "                if self.next_fire > _tn:\n                    self.next_fire = _tn + (self.next_fire - _tn) / _ofr\n"
    "            _org = getattr(self, '_orb_rg', 1.0)\n"
    "            if _org != 1.0:\n"
    "                for _ob in self.world.bullets[_nb0:]:\n"
    "                    if getattr(_ob, 'max_dist', None):\n                        _ob.max_dist *= _org\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'dragunov':\n")

# ================= 104. AI3 (이동 계획 · 적응형 조준 · 거리 조절 · 모드 판단 · 스킬) — 손잡이로 켜고 끔 =================
rep('if __name__ == "__main__":\n    main()', open("ai3_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')

# ================= 105. V81 기능: 새 오브 3종 · 처치 시 오브 드랍 · 설정(흔들림·이펙트 품질·FPS·조이스틱·왼손) =================
rep('["speed", "firespeed", "heal", "damage", "hyper", "shield", "cd_reset", "lifesteal", "crit", "range", "regen"]',
    '["speed", "firespeed", "heal", "damage", "hyper", "shield", "cd_reset", "lifesteal", "crit", "range", "regen", "maxhp", "cooldown", "pierce"]')
rep('''                        self.damage_texts.append([p.pos.copy(), "재생 활성화!", (160,255,120), 1.5])
''', '''                        self.damage_texts.append([p.pos.copy(), "재생 활성화!", (160,255,120), 1.5])
                    elif kind in ("maxhp", "cooldown", "pierce"):
                        _orb_gain(self, p, kind, 1)
''')
# 효과가 하나도 없을 때도 상태 표시(벽·스택·선물 등)가 그려지게
rep("def _nfx_draw(w):\n    L = getattr(w, 'nfx', None)\n    if not L:\n        return\n", "def _nfx_draw(w):\n    L = getattr(w, 'nfx', None) or []\n")
# 저사양: 반투명 큰 서피스를 1x1 로 (그리기 생략), 링은 단순 원
_i1 = src.index("def _nfx_draw(w):")
_i2 = src.index("\ndef main():", _i1)
_seg = src[_i1:_i2].replace("pygame.Surface(", "_bs_fxsurf(")
_seg = _seg.replace("        a = int(255 * (1 - u) ** 0.6)\n        try:\n",
                    "        a = int(255 * (1 - u) ** 0.6)\n"
                    "        if k == 'ring' and _bs_fx_low():\n"
                    "            try:\n"
                    "                pygame.draw.circle(sc, f.get('c', (255, 255, 255)), (x, y), int(f.get('r0', 20) + (f.get('r1', 160) - f.get('r0', 20)) * u), 3)\n"
                    "            except Exception:\n"
                    "                pass\n"
                    "            continue\n"
                    "        try:\n", 1)
src = src[:_i1] + "def _bs_fxsurf(size, flags=0):\n    if _bs_fx_low():\n        return pygame.Surface((1, 1), pygame.SRCALPHA)\n    return pygame.Surface(size, flags)\n\n\n" + _seg + src[_i2:]
rep('if __name__ == "__main__":\n    main()', open("feat_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')

# ================= 106. AI3b 후보 (교전 계산 · 보스 막타) — 손잡이 기본 꺼짐 =================
rep('if __name__ == "__main__":\n    main()', open("ai3b_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')


# ================= 107. AI3c 스킬 가치표 (evo/svl.py 학습 → game/ai_skill.json 을 빌드 때 문자열로 넣음) — 손잡이 기본 꺼짐 =================
import os as _os107
_p107 = "/home/claude/bsapk/game/ai_skill.json"
_j107 = open(_p107, encoding="utf-8").read() if _os107.path.exists(_p107) else "{}"
assert "'''" not in _j107
# (V82: A/B 결과 효과 없음 → 빌드에서 뺌. 실험용 코드 파일은 남겨둠)
# rep('if __name__ == "__main__":\n    main()', open("ai3c_code.py", encoding="utf-8").read().replace("__AI3_SKJ__", _j107) + '\n\nif __name__ == "__main__":\n    main()')


# ================= 108. 버그: 반사 피해 무한 되돌림 (보두앵 '왕의 고통' ↔ 아이조 '시공 쉴드', 같은 반사끼리) =================
# 반사된 피해가 다시 반사되며 끝없이 이어져 재귀 한도 초과(멈춤/튕김). 반사 피해는 다시 반사되지 않게 한 번만 튕김.
rep("                    attacker.take_damage(ref_dmg, self)\n",
    "                    if not _BS_REFLECTING[0]:\n"
    "                        _BS_REFLECTING[0] = True\n"
    "                        try:\n"
    "                            attacker.take_damage(ref_dmg, self)\n"
    "                        finally:\n"
    "                            _BS_REFLECTING[0] = False\n")
rep("                        attacker.take_damage(reflect_dmg, self)\n",
    "                        if not _BS_REFLECTING[0]:\n"
    "                            _BS_REFLECTING[0] = True\n"
    "                            try:\n"
    "                                attacker.take_damage(reflect_dmg, self)\n"
    "                            finally:\n"
    "                                _BS_REFLECTING[0] = False\n")
rep("def _normalize_unique_lineup(lineups, loadouts=None):\n",
    "_BS_REFLECTING = [False]\n\n\ndef _normalize_unique_lineup(lineups, loadouts=None):\n")
# 아이조 '애증의 앙코르' BGM 끄기: pygame 의 music.fadeout() 은 페이드가 끝날 때까지 게임을 멈춰 세움(라운드 끝마다 1초 정지,
# 오디오 장치가 멈춰 있으면 영영 멈춤) → 바로 정지로 바꿈
rep("""            if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
                pygame.mixer.music.fadeout(1000)
""", """            if not getattr(self, "_madness_bgm_on", False):
                return
            self._madness_bgm_on = False
            pygame.mixer.music.stop()
""")
# 실제로 틀었을 때만 표시 (배경음이 꺼진 빌드에선 끄기 함수가 믹서를 건드리지 않음 — 매 프레임 믹서 호출하다 오디오 스레드와 맞물려 멈추던 문제)
rep("""            pygame.mixer.music.play()
        except Exception:
            pass

    def _stop_madness_bgm(self):""", """            pygame.mixer.music.play()
            self._madness_bgm_on = True
        except Exception:
            pass

    def _stop_madness_bgm(self):""")
# 절망 '영혼 연결' 피해 공유도 같은 방식: 공유된 피해는 다시 공유/반사되지 않음 (절망끼리 서로 연결되면 무한 반복)
rep("                    link.take_damage(shared_dmg, attacker)\n",
    "                    if not _BS_REFLECTING[0]:\n"
    "                        _BS_REFLECTING[0] = True\n"
    "                        try:\n"
    "                            link.take_damage(shared_dmg, attacker)\n"
    "                        finally:\n"
    "                            _BS_REFLECTING[0] = False\n")


# ================= 109. AI3d — 손해 보는 공격 멈춤(_ai3_nf) · 맞을 때 스킬(_ai3_svi) · 사람 상대 밴픽 =================
import os as _os109, json as _json109
_p109 = "/home/claude/bsapk/game/ai_skill.json"
_d109 = _json109.load(open(_p109, encoding="utf-8")) if _os109.path.exists(_p109) else {}
_j109 = _json109.dumps({"hold": _d109.get("hold") or {}, "ctx": _d109.get("ctx") or {}, "inc_th": _d109.get("inc_th") or 0.04},
                       ensure_ascii=False, separators=(",", ":"))
assert "'''" not in _j109
rep('if __name__ == "__main__":\n    main()', open("ai3d_code.py", encoding="utf-8").read().replace("__AI3D_J__", _j109) + '\n\nif __name__ == "__main__":\n    main()')
rep("commit_selection((_v71_pick if _V71_USE[0] else _v70_pick)(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0])",
    "commit_selection((_v84_game_pick if _V71_USE[0] else _v70_pick)(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0])")


# ================= 110. V84 티어표 화면 새로 (버전 ◀▶, 칩 승률, 역할 필터, 모드별 카드) =================
rep('if __name__ == "__main__":\n    main()', open("tier_ui_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')


# ================= 111. V84 밴픽 — 끝까지 내다보는 픽/밴 + 출전 순서 최적화 (_v84_pick / _v84_order) =================
rep('if __name__ == "__main__":\n    main()', open("draft84_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')

rep("                competitive_lineups = (list(competitive_lineups[0]), _v69_order(competitive_lineups[1], comp_mode))",
    "                competitive_lineups = (list(competitive_lineups[0]), _v84_game_order(competitive_lineups[1], competitive_lineups[0], comp_mode))")


# ================= 112. AI3e — 상성 기반 전투 판단 (_ai3_jk 녹아웃 간격, _ai3_jo 목표모드 싸움/회피, _ai3_jf 마무리) =================
# [V85 제외: A/B 47~50%] rep('if __name__ == "__main__":\n    main()', open("ai3e_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')


# ================= 113. AI3f — 벽 뒤 탄 무시(_ai3_bw), 엄폐·사거리 우위 자리(_ai3_cv, _ai3_cvp) =================
# [V85 제외: A/B 48~51%] rep("        rel = p0 - b.pos\n        if rel.length_squared() > 640000.0:\n            continue\n",
# [V85 제외: A/B 48~51%]     "        rel = p0 - b.pos\n        if rel.length_squared() > 640000.0:\n            continue\n"
# [V85 제외: A/B 48~51%]     "        if _bw_on and not getattr(b, 'bypass_terrain', False):\n"
# [V85 제외: A/B 48~51%]     "            try:\n"
# [V85 제외: A/B 48~51%]     "                if not w.grid.los((b.pos.x, b.pos.y), (p0.x, p0.y)):\n"
# [V85 제외: A/B 48~51%]     "                    continue\n"
# [V85 제외: A/B 48~51%]     "            except Exception:\n"
# [V85 제외: A/B 48~51%]     "                pass\n")
# [V85 제외: A/B 48~51%] rep("    rr = float(getattr(self, \"radius\", 20) or 20)\n    bl = []\n    for b in w.bullets:\n        if not b.alive or b.owner is None or getattr(b.owner, \"team\", None) == self.team:\n            continue\n        v = b.vel\n",
# [V85 제외: A/B 48~51%]     "    rr = float(getattr(self, \"radius\", 20) or 20)\n    _bw_on = _ai3_k(self, '_ai3_bw')\n    bl = []\n    for b in w.bullets:\n        if not b.alive or b.owner is None or getattr(b.owner, \"team\", None) == self.team:\n            continue\n        v = b.vel\n")
# [V85 제외: A/B 48~51%] rep("    use_sp = _ai3_k(self, '_ai3_sp') and foe is not None and not objm\n",
# [V85 제외: A/B 48~51%]     "    use_sp = _ai3_k(self, '_ai3_sp') and foe is not None and not objm\n"
# [V85 제외: A/B 48~51%]     "    _cvw = float(_ai3_k(self, '_ai3_cv') or 0.0) if foe is not None else 0.0\n"
# [V85 제외: A/B 48~51%]     "    _cvP = 0.5\n"
# [V85 제외: A/B 48~51%]     "    if _cvw:\n"
# [V85 제외: A/B 48~51%]     "        if objm:\n"
# [V85 제외: A/B 48~51%]     "            _cvw *= 0.5\n"
# [V85 제외: A/B 48~51%]     "        if _ai3_k(self, '_ai3_cvp'):\n"
# [V85 제외: A/B 48~51%]     "            try:\n"
# [V85 제외: A/B 48~51%]     "                _cvP = _ai3_fight_p(self, foe)\n"
# [V85 제외: A/B 48~51%]     "            except Exception:\n"
# [V85 제외: A/B 48~51%]     "                _cvP = 0.5\n")
# [V85 제외: A/B 48~51%] rep("        if hz is not None:\n            dz = (pe - hz[0]).length()\n",
# [V85 제외: A/B 48~51%]     "        if _cvw:\n"
# [V85 제외: A/B 48~51%]     "            try:\n"
# [V85 제외: A/B 48~51%]     "                s += _cvw * _ai3_cover_val(self, pe, foe, _cvP)\n"
# [V85 제외: A/B 48~51%]     "            except Exception:\n"
# [V85 제외: A/B 48~51%]     "                pass\n"
# [V85 제외: A/B 48~51%]     "        if hz is not None:\n            dz = (pe - hz[0]).length()\n")
# [V85 제외: A/B 48~51%] rep('if __name__ == "__main__":\n    main()', open("ai3f_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')


# ================= 114. V85 밴픽 — 출전 순서 수 싸움(내쉬)·모드별 릴레이 이월·사람 픽 순서 카운터 =================
rep('if __name__ == "__main__":\n    main()', open("draft85_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')


# ================= 115. AI3g — 브롤러별 판단 스타일 표(_AI3_STY_T): 간격(_ai3_sd)·긴 쿨 스킬 아끼기(_ai3_skh) =================
# [V85 제외: 시험 중] rep('if __name__ == "__main__":\n    main()', open("ai3g_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')
# [V85 제외: 시험 중] rep("getattr(self, '_bs_obj_k', 1.0)", "_bs_kv(self, '_bs_obj_k', 1.0)")
# [V85 제외: 시험 중] rep("getattr(self, '_bs_skill_wait', 1.2)", "_bs_kv(self, '_bs_skill_wait', 1.2)")


# ================= 116. V86 — 보스 사냥을 핫존과 분리 (맵 미리보기·추천·출전 순서·기록) + 밴픽 추천도 모드별 실측표로 =================
rep('if __name__ == "__main__":\n    main()', open("draft86_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')
rep('            map_title = font.render(f"맵 미리보기: {comp_map_name} ({comp_mode})", True, (255, 255, 255))',
    '            map_title = font.render("맵 미리보기: %s (%s)" % (comp_map_name, _DR_MODE_KO.get(_draft_mode(comp_mode), comp_mode)), True, (255, 255, 255))')
rep("        dr_rec = _dr_recommend(comp_mode, phase, all_bans, all_picks, dr_my, dr_enemy)",
    "        dr_rec = _dr_recommend(_draft_mode(comp_mode), phase, all_bans, all_picks, dr_my, dr_enemy, first_picker == dr_team,\n"
    "                               \"먼저 고를 쪽을 정하는 중…\" if coin_phase else (\"AI가 고르는 중이에요\" if _CN() is None and dr_team == 1 else None))")
# AI 차례: 뒤에서 계산이 끝나면 고름 (최소 1.2초 뜸들이기는 그대로)
rep("            if _ai_wait[0] > 1.2:\n                _ai_wait[0] = 0.0\n",
    "            _v86_a = _v86_ai_turn(phase == 1, unavailable, archetypes, dr_my, dr_enemy, None, _draft_mode(comp_mode), first_picker == 1)\n"
    "            if _ai_wait[0] > 1.2 and _v86_a is not None:\n                _ai_wait[0] = 0.0\n")
rep("                    commit_selection((_v84_game_pick if _V71_USE[0] else _v70_pick)(phase == 1, unavailable, archetypes, dr_my, dr_enemy, _lst[0]), fx_t=0.9, _remote=True)",
    "                    commit_selection(_v86_a, fx_t=0.9, _remote=True)")
rep("_v84_game_order(competitive_lineups[1], competitive_lineups[0], comp_mode))",
    "_v84_game_order(competitive_lineups[1], competitive_lineups[0], _draft_mode(comp_mode)))")
rep('        sub = "%s · %s티어" % (_DR_ROLE_KO.get(role, "만능형"), _dr_tier_of(a))',
    '        sub = "%s · %s티어" % (_DR_ROLE_KO.get(role, "만능형"), _tl_mode_tier(a, rec.get("mode_key")))')
# 룰렛·1대1: 보스 사냥 표시를 매번 새로 정함 (밴픽을 취소하고 나가면 다음 핫존이 보스 사냥으로 바뀌던 버그)
rep('    if target == "boss":\n        globals()["_BOSS_NEXT"] = True\n        target = "hotzone"\n',
    '    globals()["_BOSS_NEXT"] = target == "boss"\n    if target == "boss":\n        target = "hotzone"\n')
rep('            if duel_mode == "boss":\n                duel_mode = "hotzone"\n                globals()["_BOSS_NEXT"] = True\n',
    '            globals()["_BOSS_NEXT"] = duel_mode == "boss"\n            if duel_mode == "boss":\n                duel_mode = "hotzone"\n')
# 전적 기록: 보스 사냥은 보스 사냥으로
rep('        map_id = comp_map_name or mode or "default"\n        duration = max(0.1, getattr(world, "time", 0.0))\n',
    '        map_id = comp_map_name or mode or "default"\n'
    '        if getattr(world, "boss_hunt", False) and mode == "hotzone":\n'
    '            mode, map_id = "boss", ("boss" if map_id == "hotzone" else map_id)\n'
    '        duration = max(0.1, getattr(world, "time", 0.0))\n')
