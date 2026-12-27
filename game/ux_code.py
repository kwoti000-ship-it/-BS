# ======================= V108: 일시정지 · 긴 화면 채우기 · 최근 캐릭터 =======================
_UX_BG = tuple(getattr(pygame, n) for n in ("WINDOWFOCUSLOST", "WINDOWMINIMIZED", "APP_WILLENTERBACKGROUND", "APP_DIDENTERBACKGROUND") if hasattr(pygame, n))


def _ux_side_copy():
    """긴 폰의 양옆 여백에 지금 보이는 그림을 떠 둠"""
    r, ox = TOUCHUI._REAL[0], TOUCHUI._BAR_OX
    if r is None or not ox:
        return None
    h = r.get_height()
    out = []
    for x in (0, ox + TOUCHUI.W):
        s = r.subsurface((x, 0, min(ox, r.get_width() - x), h)).copy()
        s = pygame.transform.smoothscale(pygame.transform.smoothscale(s, (max(2, s.get_width() // 24), max(2, s.get_height() // 24))), s.get_size())
        s.fill((95, 95, 110), special_flags=pygame.BLEND_RGB_MULT)
        out.append((s, x))
    return out


def _ux_side_put(sd):
    if sd:
        for s, x in sd:
            TOUCHUI._REAL[0].blit(s, (x, 0))
        TOUCHUI.SIDE[1] = True


def _pause_menu(screen, font, world, ranked):
    """일시정지. 반환: 'go' 계속 / 'quit' 나가기"""
    old_side = _ux_side_copy()
    ui = _ui_for_screen()
    bg = GLASSUI.blurred(screen, None, 16, 0.42)
    TOUCHUI.in_match = False
    TOUCHUI.release_all()
    try:
        pygame.mixer.pause()
        pygame.mixer.music.set_volume(max(0.0, min(1.0, _BS_SET.get("bgm", 0.35) * 0.25)))
    except Exception:
        pass
    ui.enter()
    clk = pygame.time.Clock()
    cx = WIDTH // 2
    pan = pygame.Rect(cx - 380, 220, 760, 640)
    ask = False
    res = None
    tr = bool(getattr(world, "is_training", False))
    while res is None:
        clk.tick(60)
        bts = [("quit2", "네, 나갈게요", (214, 72, 84)), ("no", "아니요, 계속할게요", (49, 130, 246))] if ask else \
              [("go", "계속하기", (49, 130, 246)), ("set", "설정", (74, 78, 104)), ("quit", "나가기", (150, 66, 84))]
        y0 = pan.y + (330 if ask else 190)
        R = [(k, lab, col, pygame.Rect(pan.x + 80, y0 + i * 134, pan.w - 160, 110)) for i, (k, lab, col) in enumerate(bts)]
        for ev in pygame.event.get():
            k = None
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    k = "no" if ask else "go"
                elif ev.key in (pygame.K_RETURN, pygame.K_SPACE) and not ask:
                    k = "go"
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                k = next((a for a, _l, _c, r in R if r.collidepoint(ev.pos)), None)
            if k in ("go", "no"):
                res = "go"
            elif k == "quit2":
                res = "quit"
            elif k == "quit":
                if tr:
                    res = "quit"
                else:
                    ask = True
                    ui.enter()
                break
            elif k == "set":
                _bs_settings_screen(screen, font)
                ui.enter()
                break
        ui.update_mouse()
        screen.blit(bg, (0, 0))
        _ux_side_put(old_side)
        ui.panel(screen, pan)
        if ask:
            ui.text(screen, "경기를 그만할까요?", (cx, pan.y + 70), 56, (255, 255, 255), center=True)
            ui.text(screen, "랭킹전에서 나가면 패배로 기록되고 점수를 더 잃어요" if ranked else "지금 경기는 여기서 끝나요", (cx, pan.y + 176), 28,
                    (255, 170, 160) if ranked else (190, 200, 226), center=True, bold=False)
        else:
            ui.text(screen, "일시정지", (cx, pan.y + 70), 60, (255, 255, 255), center=True)
        for k, lab, col, r in R:
            ui.button(screen, r, lab, "pz_" + k, col, size=40)
        if not TOUCHUI.ANDROID and not ask:
            ui.text(screen, "WASD 이동  ·  마우스 조준, 왼쪽 클릭 공격  ·  스페이스 자동 공격  ·  Q E 스킬  ·  F 이동기", (cx, pan.bottom + 34), 28, (214, 222, 244), center=True, bold=False)
        pygame.display.flip()
    try:
        pygame.mixer.unpause()
        pygame.mixer.music.set_volume(max(0.0, min(1.0, _BS_SET.get("bgm", 0.35) * 0.8)))
    except Exception:
        pass
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    return res


# ---- 온라인: ESC 한 번에 바로 기권되지 않게 안내 ----
_ux_wdraw_prev = World.draw


def _ux_wdraw(self):
    r = _ux_wdraw_prev(self)
    t = getattr(self, "_esc_until", 0.0) - _bs_time.time()
    if t > 0:
        ui = _ui_for_screen()
        sc = getattr(self, "_real_screen", None) or self.screen      # PC 는 self.screen 이 임시 그림판일 수 있음
        p = pygame.Rect(WIDTH // 2 - 430, 250, 860, 96)
        ui.panel(sc, p)
        ui.text(sc, "한 번 더 누르면 기권해요 (패배 + 감점)", (p.centerx, p.y + 26), 36, (255, 190, 150), center=True)
    return r


World.draw = _ux_wdraw

# ---- 긴 폰: 양옆 검은 띠 대신 메뉴 배경을 이어 그리고, 경기 중에는 맵을 더 보여 줌 ----
_ux_apply_prev = World._cam_apply


def _ux_cam_apply(self, target):
    _ux_apply_prev(self, target)
    ox, real = TOUCHUI._BAR_OX, TOUCHUI._REAL[0]
    if not ox or real is None:
        return
    r, Z, buf = getattr(self, "_cam_rs", self._cam_rect), self.CAM_ZOOM, self._cam_buf
    sw = int(math.ceil(ox / Z))
    H = real.get_height()
    for wx, dx in ((r.x - sw, ox - int(sw * Z)), (r.right, ox + TOUCHUI.W)):
        cl = pygame.Rect(0 if dx < ox else dx, 0, ox, H)
        real.fill((9, 10, 18), cl)
        w = pygame.Rect(wx, r.y, sw, r.h).clip(buf.get_rect())
        if w.w <= 0 or w.h <= 0:
            continue
        if dx < 0:                                   # 나누어떨어지지 않으면 바깥쪽 한 칸을 덜 그림
            cut = max(0, int(math.ceil((-dx - (w.x - wx) * Z) / Z)))
            w = pygame.Rect(w.x + cut, w.y, w.w - cut, w.h)
        d = pygame.Rect(int(round(dx + (w.x - wx) * Z)), int(round((w.y - r.y) * Z)), int(round(w.w * Z)), int(round(w.h * Z))).clip(real.get_rect())
        if d.w > 0 and d.h > 0 and w.w > 0:
            try:
                _bs_zoom(buf, w, real, False, tuple(d))
            except Exception:
                pass
    TOUCHUI.SIDE[1] = True


World._cam_apply = _ux_cam_apply
_ux_view_prev = World._cam_view


def _ux_cam_view(self, target):
    _ux_view_prev(self, target)
    if TOUCHUI._BAR_OX:
        m = int(math.ceil(TOUCHUI._BAR_OX / self.CAM_ZOOM))
        self._cam_buf.set_clip(self._cam_rect.inflate(m * 2, 0).clip(self._cam_buf.get_rect()))


World._cam_view = _ux_cam_view


def _ux_menu_side(ui):
    ox = TOUCHUI._BAR_OX
    if not ox or TOUCHUI.SIDE[0] is not None:
        return
    b = ui.bg_s
    w, h = b.get_size()
    n = min(ox, w)
    L = pygame.transform.flip(b.subsurface((0, 0, n, h)), True, False)
    R = pygame.transform.flip(b.subsurface((w - n, 0, n, h)), True, False)
    sh = pygame.Surface((n, h), pygame.SRCALPHA)              # 바깥쪽으로 갈수록 살짝 어둡게
    for x in range(n):
        pygame.draw.line(sh, (6, 8, 24, int(120 * (1 - x / float(n)))), (x, 0), (x, h))
    L.blit(sh, (0, 0))
    R.blit(pygame.transform.flip(sh, True, False), (0, 0))
    TOUCHUI.SIDE[0] = (L.convert(), R.convert())


# ---- 최근에 쓴 캐릭터 (고르기 화면 첫 줄 '최근' 탭) ----
_UX_REC = os.path.join(BASE_DIR, "recent.json")


def _ux_recent(add=None):
    try:
        with open(_UX_REC, encoding="utf-8") as f:
            l = [a for a in _sj.load(f) if isinstance(a, str) and a in BRAWLER_KO_NAME]
    except Exception:
        l = []
    if add and add in BRAWLER_KO_NAME:
        l = ([add] + [a for a in l if a != add])[:18]
        try:
            with open(_UX_REC, "w", encoding="utf-8") as f:
                _sj.dump(l, f)
        except Exception:
            pass
    return l


def _ux_fav(toggle=None):
    """즐겨찾기 (밴픽 화면의 하트와 같은 목록 · 기록 백업에도 들어감). toggle 을 주면 넣거나 뺌"""
    d = _cp_load()
    f = d.get("favs")
    l = {a for a in f if isinstance(a, str) and a in BRAWLER_KO_NAME} if isinstance(f, list) else set()
    if toggle in BRAWLER_KO_NAME:
        l ^= {toggle}
        _cp_save(1 if d.get("sort") == 1 else 0, l)
    return [a for a in BRAWLER_TYPES if a in l]


def _ux_star(sc, cx, cy, on):
    pts = [(cx + math.cos(-math.pi / 2 + i * math.pi / 5) * (15 if i % 2 == 0 else 6.5), cy + math.sin(-math.pi / 2 + i * math.pi / 5) * (15 if i % 2 == 0 else 6.5)) for i in range(10)]
    if on:
        pygame.draw.polygon(sc, (255, 208, 84), pts)
    pygame.draw.lines(sc, (255, 232, 160) if on else (150, 144, 200), True, pts, 2)


_UX_TWO = {}


def _ux_two(font, s, w):
    """폭 w 에 맞춰 최대 두 줄로 나눔 (띄어쓰기에서 먼저 끊음)"""
    key = (id(font), s, w)
    r = _UX_TWO.get(key)
    if r is None:
        if not s or font.size(s)[0] <= w:
            r = (s, "")
        else:
            n = len(s)
            while n > 1 and font.size(s[:n].rstrip())[0] > w:
                n -= 1
            c = s.rfind(" ", 0, n + 1)
            if c > 0 and font.size(s[c + 1:])[0] <= w:
                n = c
            r = (s[:n].rstrip(), fit_text_to_width(font, s[n:].strip(), w))
        if len(_UX_TWO) > 900:
            _UX_TWO.clear()
        _UX_TWO[key] = r
    return r


try:
    import dynui as _ux_dy
    _ux_dy.DynUI.on_bg = staticmethod(_ux_menu_side)
except Exception:
    pass


# ---- PC 창: 모니터에 맞는 크기 · 크기 조절 · F11 전체 화면 ----
_UX_WIN = [None]


def _ux_fit_window():
    """창을 모니터에 맞춤 (작업 표시줄·창 테두리 자리는 남김)"""
    try:
        dw, dh = pygame.display.get_desktop_sizes()[0]
        k = min(1.0, dw * 0.94 / WIDTH, dh * 0.86 / HEIGHT)
        win = _UX_WIN[0]
        if win is None:                            # 창 객체는 하나만 만들어 계속 들고 있음
            if hasattr(pygame, "Window"):
                win = pygame.Window.from_display_module()
            else:
                from pygame._sdl2.video import Window as _Win
                win = _Win.from_display_module()
            _UX_WIN[0] = win
        try:                                       # SCALED 는 창이 1980x1080 보다 작아지지 못하게 묶어 둠 → 풀기
            win.minimum_size = (660, 360)
        except Exception:
            import ctypes as _ct
            L = _sdlz_lib()
            L.SDL_GetWindowFromID.restype = _ct.c_void_p
            L.SDL_GetWindowFromID.argtypes = [_ct.c_uint32]
            L.SDL_SetWindowMinimumSize.argtypes = [_ct.c_void_p, _ct.c_int, _ct.c_int]
            L.SDL_SetWindowMinimumSize(L.SDL_GetWindowFromID(win.id), 660, 360)
        win.size = (int(WIDTH * k), int(HEIGHT * k))
        win.position = ((dw - int(WIDTH * k)) // 2, max(30, (dh - int(HEIGHT * k)) // 2 - 10))
    except Exception:
        pass


def _ux_pc_window():
    if TOUCHUI.ANDROID or os.environ.get("BS_ASPECT") or (os.environ.get("SDL_VIDEODRIVER") == "dummy" and os.environ.get("BS_PCWIN") != "1"):
        return pygame.display.set_mode((WIDTH, HEIGHT))
    os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "linear")
    os.environ.setdefault("SDL_HINT_RENDER_SCALE_QUALITY", "1")         # pygame: 정수배로만 키우는 제한 풀기
    try:
        s = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
        _ux_fit_window()
        if _BS_SET.get("pcfull", False):
            _ux_toggle_full(True)
        TOUCHUI.ON_F11[0] = _ux_toggle_full
        return s
    except Exception:
        return pygame.display.set_mode((WIDTH, HEIGHT))


def _ux_toggle_full(first=False):
    """전체 화면 전환. pygame.display.toggle_fullscreen 은 pygame 2.6 에서 튕기는 일이 있어 창 객체로 직접 바꿈"""
    try:
        on = True if first else not _BS_SET.get("pcfull", False)
        win = _UX_WIN[0]
        if win is None:
            return
        if on:
            win.set_fullscreen(True)
        else:
            win.set_windowed()
            _ux_fit_window()
        _BS_SET["pcfull"] = on
        if not first:
            _bs_set_save()
    except Exception:
        pass


# ---- PC 설정: 폰 전용 항목(진동·조이스틱) 대신 전체 화면 ----
if not TOUCHUI.ANDROID:
    _SET_ROWS = [r for r in _SET_ROWS if r[0] not in ("vib", "joy_size", "joy_alpha", "joy_pos", "left")] + [("pcfull", "전체 화면 (F11)", [(False, "꺼짐"), (True, "켜짐")])]
