# ======================= 효과음 (코드로 합성 · 파일 없음) =======================
import json as _sj
_BS_SET_PATH = os.path.join(BASE_DIR, "sound_settings.json")
_BS_SET = {"sfx": 0.7, "bgm": 0.35, "dmgtxt": True, "vib": True}
try:
    with open(_BS_SET_PATH, "r", encoding="utf-8") as _f:
        _d = _sj.load(_f)
    for _k in _BS_SET:
        if _k in _d:
            _BS_SET[_k] = _d[_k]
except Exception:
    pass


def _bs_set_save():
    try:
        with open(_BS_SET_PATH, "w", encoding="utf-8") as _f:
            _sj.dump(_BS_SET, _f)
    except Exception:
        pass


_SFX_SR = 22050
_SFX_CACHE = {}
_SFX_LAST = {}
_SFX_OK = [None]
_SFX_ERR = [""]
_SFX_N = [0]


def _sfx_synth(parts, fs=1.0):
    """parts: [(시작초, 길이초, f0, f1, 볼륨, 노이즈비율, 파형)] → 샘플 리스트. 배음+디튠+저역필터 노이즈+소프트클립+에코. 난수 미사용."""
    total = max(s + d for s, d, *_ in parts)
    n = int((total + 0.12) * _SFX_SR) + 1
    buf = [0.0] * n
    seed = 12345
    for (st, du, f0, f1, vol, nz, wv) in parts:
        i0 = int(st * _SFX_SR)
        m = max(1, int(du * _SFX_SR))
        ph = 0.0
        ph2 = 0.0
        nf = 0.0
        for i in range(m):
            k = i / m
            f = (f0 + (f1 - f0) * k) * fs
            w0 = 2.0 * math.pi * f / _SFX_SR
            ph += w0
            ph2 += w0 * 1.007
            if wv == 1:      # 말랑한 벨/마림바 톤: 기음 + 부드러운 3배음
                tone = math.sin(ph) * 0.72 + math.sin(ph2) * 0.2 + math.sin(3.0 * ph) * 0.1
            elif wv == 2:    # 통통한 팝 톤: 기음 + 2배음(삼각파 느낌)
                tone = math.sin(ph) * 0.62 + math.sin(2.0 * ph) * 0.22 + math.sin(ph2) * 0.2
            else:
                tone = math.sin(ph) * 0.78 + math.sin(ph2) * 0.2 + math.sin(2.0 * ph) * 0.08
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            ns = (seed / 1073741824.0) - 1.0
            nf += (0.06 + 0.35 * (1.0 - k)) * (ns - nf)           # 노이즈: 부드럽게 눌러서 '쉬익' 거슬림 제거
            env = (1.0 - k) ** 2.2
            a = 0.009 * _SFX_SR
            if i < a:
                env *= i / a
            j = i0 + i
            if j < n:
                buf[j] += vol * env * (tone * (1.0 - nz * 0.7) + nf * 1.1 * nz * 0.7)
    d1 = int(0.075 * _SFX_SR)
    if total > 0.2:
        for j in range(d1, n):                                        # 짧은 에코(공간감)
            buf[j] += buf[j - d1] * 0.22
    out = [0.0] * n
    y1 = y2 = 0.0
    for j in range(n):
        x = buf[j] * 1.15
        x = x / (1.0 + abs(x) * 0.7)                                  # 부드러운 포화
        y1 += 0.42 * (x - y1)                                         # 2단 저역필터: 거친 고음 제거
        y2 += 0.55 * (y1 - y2)
        out[j] = y2 * 1.25
    return out


_SFX_DEF = {
    "shot0": [(0, .11, 820, 360, .55, .03, 2), (0, .04, 1500, 900, .18, .1, 0)],
    "shot1": [(0, .15, 260, 110, .65, .22, 2), (0, .05, 700, 300, .2, .2, 0)],
    "shot2": [(0, .08, 1250, 700, .45, .0, 1), (.03, .06, 1700, 1100, .2, 0, 1)],
    "shot3": [(0, .12, 560, 900, .45, .0, 1), (.04, .1, 840, 1260, .22, 0, 1)],
    "shot4": [(0, .1, 380, 170, .4, .35, 2)],
    "shot5": [(0, .2, 170, 70, .7, .25, 2), (0, .06, 520, 220, .2, .2, 0)],
    "hit": [(0, .07, 420, 190, .55, .3, 2)],
    "hit_h": [(0, .13, 280, 95, .7, .3, 2), (0, .05, 700, 300, .2, .15, 0)],
    "crit": [(0, .08, 780, 560, .45, .05, 1), (.06, .14, 1180, 760, .45, .03, 1)],
    "ko": [(0, .45, 640, 90, .6, .1, 2), (.02, .3, 150, 55, .55, .25, 2)],
    "skq": [(0, .26, 330, 1050, .5, .04, 2), (.06, .22, 660, 1500, .28, 0, 1)],
    "ske": [(0, .3, 230, 680, .5, .08, 2), (.1, .26, 760, 420, .3, .04, 1)],
    "dash": [(0, .22, 420, 1100, .35, .35, 0)],
    "hyper": [(0, .12, 523, 523, .45, 0, 1), (.1, .12, 659, 659, .45, 0, 1), (.2, .12, 784, 784, .45, 0, 1), (.3, .32, 1046, 1568, .5, .02, 1)],
    "heal": [(0, .12, 660, 700, .4, 0, 1), (.1, .2, 990, 1040, .4, 0, 1)],
    "boom": [(0, .4, 130, 42, .8, .3, 2), (0, .3, 420, 80, .3, .4, 0)],
    "click": [(0, .05, 1000, 760, .42, 0, 1)],
    "go": [(0, .12, 784, 784, .45, 0, 1), (.1, .26, 1175, 1175, .5, 0, 1)],
    "win": [(0, .14, 523, 523, .5, 0, 1), (.13, .14, 659, 659, .5, 0, 1), (.26, .14, 784, 784, .5, 0, 1), (.39, .38, 1046, 1046, .55, 0, 1), (.39, .38, 1318, 1318, .25, 0, 1)],
    "lose": [(0, .18, 392, 370, .5, 0, 1), (.17, .18, 330, 310, .5, 0, 1), (.34, .4, 247, 200, .55, 0, 1)],
    "round": [(0, .14, 659, 659, .45, 0, 1), (.14, .26, 880, 880, .5, 0, 1)],
    "pick": [(0, .06, 1250, 1500, .4, 0, 1), (.06, .1, 1600, 1900, .3, 0, 1)],
    "spawn": [(0, .24, 360, 880, .42, .03, 2)],
}


def _sfx_get(name, var=0):
    key = (name, var)
    s = _SFX_CACHE.get(key)
    if s is not None:
        return s
    if key in _SFX_CACHE:
        return None
    try:
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init(48000, -16, 2, 512)
            except Exception as _e0:
                _SFX_ERR[0] = "믹서 초기화 실패: %s" % _e0
                return None
        if not _SFX_OK[0]:
            _SFX_OK[0] = True
            pygame.mixer.set_num_channels(28)
        _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sfx", "%s_%d.ogg" % (name, var))
        if os.path.exists(_f):
            _SFX_CACHE[key] = snd = pygame.mixer.Sound(_f)
            return snd
        samp = _sfx_synth(_SFX_DEF[name], (0.93, 1.0, 1.08)[var % 3])
        pk = max(0.001, max(abs(v) for v in samp))
        g = 0.92 / pk
        a = _arr.array("h", [int(max(-1.0, min(1.0, v * g)) * 32000) for v in samp])
        import io as _io
        import wave as _wv
        bio = _io.BytesIO()
        with _wv.open(bio, "wb") as _w:                 # 화음 형식 무관: SDL 이 장치 형식으로 변환
            _w.setnchannels(1)
            _w.setsampwidth(2)
            _w.setframerate(_SFX_SR)
            _w.writeframes(a.tobytes())
        bio.seek(0)
        try:
            snd = pygame.mixer.Sound(file=bio)
        except Exception:
            _p = os.path.join(BASE_DIR, "sfx_%s_%d.wav" % (name, var))
            with open(_p, "wb") as _fh:
                _fh.write(bio.getvalue())
            snd = pygame.mixer.Sound(_p)
        _SFX_CACHE[key] = snd
        return snd
    except Exception as _e:
        _SFX_ERR[0] = "%s: %s" % (name, _e)
        _SFX_CACHE[key] = None
        return None


def _sfx(name, vol=1.0, pos=None, world=None, gap=0.045):
    """효과음 재생. pos 가 있으면 내 캐릭터(또는 화면 중앙)와의 거리로 작아짐."""
    try:
        sv = _BS_SET["sfx"]
        if sv <= 0.001:
            return
        now = _bs_time.time()
        if now - _SFX_LAST.get(name, 0.0) < gap:
            return
        _SFX_N[0] += 1
        if name in ("win", "lose", "go") and pygame.mixer.get_init():
            pygame.mixer.music.set_volume(max(0.0, min(1.0, _BS_SET["bgm"] * (0.8 if name == "go" else 0.25))))
        snd = _sfx_get(name, (_SFX_N[0] % 3) if (name.startswith(('shot', 'hit', 'h_', 'step'))) else 1)
        if snd is None:
            return
        if pos is not None and world is not None:
            h = getattr(world, "human", None)
            ref = h.pos if (h is not None and getattr(h, "alive", False)) else vec2(WIDTH / 2, HEIGHT / 2)
            d = (pos - ref).length()
            vol *= max(0.12, 1.0 - d / 1700.0)
        _SFX_LAST[name] = now
        snd.set_volume(max(0.0, min(1.0, vol * sv)))
        snd.play()
    except Exception:
        pass


try:
    import array as _arr
    if pygame.mixer.get_init():
        pygame.mixer.set_num_channels(28)
except Exception:
    pass


_VIB = [None, 0.0]


_VIB_ERR = [""]
_VIB_HIT = [0.0]
_VIB_JNI = [None]


def _vib_jni(ms):
    """SDL 햅틱이 안 될 때: SDL 이 들고 있는 JNI 로 Vibrator.vibrate(long) 직접 호출."""
    import ctypes as C
    if _VIB_JNI[0] is None:
        L = C.CDLL("libSDL2.so")
        L.SDL_AndroidGetJNIEnv.restype = C.c_void_p
        L.SDL_AndroidGetActivity.restype = C.c_void_p
        env = L.SDL_AndroidGetJNIEnv()
        act = L.SDL_AndroidGetActivity()
        tbl = C.cast(C.cast(env, C.POINTER(C.c_void_p))[0], C.POINTER(C.c_void_p))
        P = C.c_void_p
        FindClass = C.CFUNCTYPE(P, P, C.c_char_p)(tbl[6])
        GetObjectClass = C.CFUNCTYPE(P, P, P)(tbl[31])
        GetMethodID = C.CFUNCTYPE(P, P, P, C.c_char_p, C.c_char_p)(tbl[33])
        NewStringUTF = C.CFUNCTYPE(P, P, C.c_char_p)(tbl[167])
        CallObj = C.CFUNCTYPE(P, P, P, P, P)(tbl[34])
        cls = GetObjectClass(env, act)
        gss = GetMethodID(env, cls, b"getSystemService", b"(Ljava/lang/String;)Ljava/lang/Object;")
        vib = CallObj(env, act, gss, NewStringUTF(env, b"vibrator"))
        if not vib:
            raise RuntimeError("vibrator 서비스 없음")
        vcls = GetObjectClass(env, vib)
        mid = GetMethodID(env, vcls, b"vibrate", b"(J)V")
        CallVoid = C.CFUNCTYPE(None, P, P, P, C.c_int64)(tbl[61])
        _VIB_JNI[0] = (env, vib, mid, CallVoid)
    env, vib, mid, CallVoid = _VIB_JNI[0]
    CallVoid(env, vib, mid, int(ms))


def _vib(ms, force=False):
    """폰 진동: SDL 햅틱(안드로이드 시스템 진동기)을 ctypes 로 호출. 실패하면 조용히 포기."""
    try:
        if not TOUCHUI.ANDROID or not _BS_SET.get("vib", True):
            return
        now = _bs_time.time()
        if now - _VIB[1] < 0.05 and not force:
            return
        if _VIB[0] is False:
            if _VIB_JNI[0] is not False:
                try:
                    _vib_jni(ms)
                    _VIB_ERR[0] = "JNI 진동 사용 중"
                except Exception as _ej:
                    _VIB_JNI[0] = False
                    _VIB_ERR[0] = "진동 실패(JNI): %s" % _ej
            return
        _VIB[1] = now
        import ctypes
        if _VIB[0] is None:
            L = ctypes.CDLL("libSDL2.so")
            L.SDL_InitSubSystem.argtypes = [ctypes.c_uint32]
            L.SDL_InitSubSystem(0x1000)                       # SDL_INIT_HAPTIC
            n = L.SDL_NumHaptics()
            if n <= 0:
                _VIB[0] = False
                _VIB_ERR[0] = "SDL 햅틱 장치 없음 → JNI 시도"
                _vib(ms, True)
                return
            L.SDL_HapticName.restype = ctypes.c_char_p
            L.SDL_HapticName.argtypes = [ctypes.c_int]
            L.SDL_HapticOpen.restype = ctypes.c_void_p
            L.SDL_HapticOpen.argtypes = [ctypes.c_int]
            L.SDL_HapticRumbleInit.argtypes = [ctypes.c_void_p]
            L.SDL_HapticRumblePlay.argtypes = [ctypes.c_void_p, ctypes.c_float, ctypes.c_uint32]
            idx = 0
            for k in range(n):
                nm = L.SDL_HapticName(k) or b""
                if b"ibrat" in nm:
                    idx = k
                    break
            h = L.SDL_HapticOpen(idx)
            if not h or L.SDL_HapticRumbleInit(h) != 0:
                _VIB[0] = False
                _VIB_ERR[0] = "SDL 햅틱 열기 실패 → JNI 시도"
                _vib(ms, True)
                return
            _VIB[0] = (L, h)
        L, h = _VIB[0]
        L.SDL_HapticRumblePlay(h, min(1.0, 0.22 + ms / 110.0), int(ms))
        _VIB_ERR[0] = "SDL 햅틱 사용 중"
    except Exception as _ev:
        _VIB[0] = False
        _VIB_ERR[0] = "SDL 햅틱 예외: %s" % _ev
        try:
            _vib(ms, True)
        except Exception:
            pass


def _sfx_timbre(arch):
    return sum(ord(c) for c in arch) % 6


_Player_fire_sfx = Player.fire


def _bs_fire_sfx(self, t, aim_dir):
    nf = self.next_fire
    _Player_fire_sfx(self, t, aim_dir)
    try:
        if self.next_fire != nf and self.alive and self.archetype not in ("sandbag", "heist_safe", "bruiser_turret"):
            own = getattr(self.world, "human", None) is self
            _sfx("h_" + self.archetype if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sfx", "h_%s_0.ogg" % self.archetype)) else "shot%d" % _sfx_timbre(self.archetype), 0.7 if own else 0.4, self.pos, self.world, 0.05)
    except Exception:
        pass


Player.fire = _bs_fire_sfx
_Skill_use_sfx = Skill.use


def _bs_skill_use_sfx(self, user, t, bullets, aim_dir):
    ra = self.ready_at
    r = _Skill_use_sfx(self, user, t, bullets, aim_dir)
    try:
        if self.ready_at != ra:
            _sfx("ske" if getattr(self, "mode", None) == "e" else "skq", 1.0 if getattr(user.world, "human", None) is user else 0.65, user.pos, user.world, 0.08)
    except Exception:
        pass
    return r


Skill.use = _bs_skill_use_sfx
_Player_take_dmg_sfx = Player.take_damage


def _bs_take_dmg_sfx(self, dmg, attacker):
    hp0 = self.hp
    was = self.alive
    r = _Player_take_dmg_sfx(self, dmg, attacker)
    try:
        lost = hp0 - self.hp
        w = self.world
        mine = getattr(w, "human", None)
        if was and not self.alive:
            _sfx("ko", 1.0, self.pos, w, 0.1)
            if self is mine:
                _vib(130)
            elif attacker is mine:
                _vib(55)
        elif lost > 0.5:
            if self is mine:
                _vib(int(10 + 55 * min(1.0, (lost / max(1.0, self.max_hp)) * 4.0)))   # 맞았을 때: 피해 비율만큼 부드럽게 세졌다 길어짐
            elif attacker is mine:
                if _bs_time.time() - _VIB_HIT[0] > 0.14:       # 내가 맞혔을 때: 아주 짧고 약하게, 연타는 솎아냄
                    _VIB_HIT[0] = _bs_time.time()
                    _vib(8)
            big = lost > 0.2 * self.max_hp or lost > 260
            _sfx("hit_h" if big else "hit", (0.95 if (mine is self or attacker is mine) else 0.5), self.pos, w, 0.05)
        elif lost < -0.5 and self.alive:
            _sfx("heal", 0.5, self.pos, w, 0.25)
    except Exception:
        pass
    return r


Player.take_damage = _bs_take_dmg_sfx
_Player_blink_sfx = Player.blink


def _bs_blink_sfx(self, t):
    p0 = self.pos.copy() if self.alive else None
    _Player_blink_sfx(self, t)
    try:
        if p0 is not None and (self.pos - p0).length() > 40:
            _sfx("dash", 0.8, self.pos, self.world, 0.08)
    except Exception:
        pass


Player.blink = _bs_blink_sfx
_Player_bs_tick_sfx = Player._bs_tick


def _bs_tick_sfx(self, dt):
    _Player_bs_tick_sfx(self, dt)
    try:
        hy = bool(getattr(self, "hyper_charge_active", False))
        if hy and not getattr(self, "_sfx_hy", False):
            _sfx("hyper", 1.0, self.pos, self.world, 0.3)
        self._sfx_hy = hy
    except Exception:
        pass


Player._bs_tick = _bs_tick_sfx
_Bullet_update_sfx = Bullet.update


def _bs_bullet_update_sfx(self, dt, grid, players):
    al = self.alive
    _Bullet_update_sfx(self, dt, grid, players)
    try:
        if al and not self.alive and self.explosive:
            w = getattr(self.owner, "world", None)
            if w is not None:
                _sfx("boom", 0.8, self.pos, w, 0.07)
    except Exception:
        pass


Bullet.update = _bs_bullet_update_sfx
_World_update_sfx = World.update


def _bs_world_update_sfx(self, dt):
    st0 = self.state
    r = _World_update_sfx(self, dt)
    try:
        st1 = self.state
        if st1 != st0:
            h = getattr(self, "human", None)
            if st1 == "match_over":
                mw = getattr(self, "match_winner", None)
                tm = getattr(h, "team", 0) if h is not None else 0
                _sfx("win" if mw == tm else "lose", 1.0, None, None, 0.5)
            elif st1 == "round_over":
                _sfx("round", 0.9, None, None, 0.3)
            elif st1 == "playing":
                _sfx("go", 0.7, None, None, 0.3)
    except Exception:
        pass
    return r


World.update = _bs_world_update_sfx
_pg_event_get = pygame.event.get


def _bs_event_get(*a, **k):
    evs = _pg_event_get(*a, **k)
    try:
        if not TOUCHUI.in_match:
            for e in evs:
                if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                    _sfx("click", 0.6, None, None, 0.06)
                    break
    except Exception:
        pass
    return evs


pygame.event.get = _bs_event_get
_World_dmgtxt_sfx = World.draw_damage_texts


def _bs_dmgtxt_set(self, *a, **k):
    if not _BS_SET.get("dmgtxt", True):
        return
    return _World_dmgtxt_sfx(self, *a, **k)


World.draw_damage_texts = _bs_dmgtxt_set


def _bs_apply_bgm():
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(max(0.0, min(1.0, _BS_SET["bgm"] * 0.3)))
    except Exception:
        pass


def _bs_settings_screen(screen, font):
    """설정: 효과음/배경음 크기, 데미지 숫자 표시. (점멸 키 배치 화면은 없앰)"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    cx = WIDTH // 2
    rows = []
    for i, (key, lab) in enumerate(()):
        y = 300 + i * 170
        rows.append((key, lab, pygame.Rect(cx - 520, y, 90, 90), pygame.Rect(cx + 430, y, 90, 90), pygame.Rect(cx - 400, y + 20, 800, 50)))
    tg = pygame.Rect(cx - 520, 620, 1040, 90)
    vg = pygame.Rect(cx - 520, 730, 1040, 90)
    tst = pygame.Rect(cx - 260, 850, 520, 90)
    f_s = _ui_font_big(30)
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                _bs_set_save()
                return
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                _bs_set_save()
                _bs_apply_bgm()
                return
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                p = ev.pos
                if back.collidepoint(p):
                    _bs_set_save()
                    _bs_apply_bgm()
                    return
                for key, lab, m, pl, bar in rows:
                    if m.collidepoint(p):
                        _BS_SET[key] = round(max(0.0, _BS_SET[key] - 0.1), 2)
                    elif pl.collidepoint(p):
                        _BS_SET[key] = round(min(1.0, _BS_SET[key] + 0.1), 2)
                    elif bar.inflate(0, 40).collidepoint(p):
                        _BS_SET[key] = round(max(0.0, min(1.0, (p[0] - bar.x) / float(bar.w))), 2)
                    if key == "bgm":
                        _bs_apply_bgm()
                    if m.collidepoint(p) or pl.collidepoint(p) or bar.inflate(0, 40).collidepoint(p):
                        if key == "sfx":
                            _SFX_LAST.clear()
                            _sfx("hit", 1.0, None, None, 0.0)
                if tg.collidepoint(p):
                    _BS_SET["dmgtxt"] = not _BS_SET["dmgtxt"]
                if vg.collidepoint(p):
                    _BS_SET["vib"] = not _BS_SET["vib"]
                    if _BS_SET["vib"]:
                        _vib(60)
                if tst.collidepoint(p):
                    _vib(300, True)
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "설정", (cx, 48), 52, (255, 255, 255), center=True, shadow=False)
        ui.text(screen, "표시와 진동을 조절해요", (cx, 112), 26, (139, 149, 161), center=True, bold=False, shadow=False)
        ui.button(screen, back, "← 뒤로", "st_back", (52, 54, 66), size=30)
        for key, lab, m, pl, bar in rows:
            ui.text(screen, "%s  %d%%" % (lab, int(_BS_SET[key] * 100 + 0.5)), (cx, bar.y - 36), 34, (255, 255, 255), center=True, shadow=False)
            ui.button(screen, m, "−", "st_m_" + key, (52, 54, 66), size=44)
            ui.button(screen, pl, "+", "st_p_" + key, (52, 54, 66), size=44)
            pygame.draw.rect(screen, (44, 46, 56), bar, border_radius=25)
            fw = int(bar.w * _BS_SET[key])
            if fw > 0:
                pygame.draw.rect(screen, (49, 130, 246), pygame.Rect(bar.x, bar.y, fw, bar.h), border_radius=25)
        on = _BS_SET["dmgtxt"]
        ui.button(screen, tg, "데미지 숫자 표시:  " + ("켜짐" if on else "꺼짐"), "st_dmg", (49, 130, 246) if on else (52, 54, 66), size=34)
        von = _BS_SET["vib"]
        ui.button(screen, vg, "진동 (맞히고 맞을 때):  " + ("켜짐" if von else "꺼짐") + ("" if TOUCHUI.ANDROID else "  · 폰 전용"), "st_vib", (49, 130, 246) if von else (52, 54, 66), size=34)
        ui.button(screen, tst, "진동 테스트", "st_test", (0, 150, 100), size=32)
        try:
            _stt = ("진동: " + (_VIB_ERR[0] or "테스트 버튼을 눌러보세요")) if TOUCHUI.ANDROID else "진동은 폰에서만 돼요"
        except Exception as _e:
            _stt = "믹서 확인 실패: %s" % _e
        ui.text(screen, _stt, (cx, 975), 22, (139, 149, 161), center=True, bold=False, shadow=False)
        ui.draw_toasts(screen)
        pygame.display.flip()


def configure_settings(screen, font, key_config):
    _bs_settings_screen(screen, font)
    return key_config


_World_snr_tr = World.start_new_round


def _bs_snr_tr(self):
    try:
        if self.is_training and self.training_brawler == "random":
            if getattr(self, "_tr_started", False):                 # 훈련장 랜덤: 라운드마다 새 브롤러
                self.players.clear()
                self.humans.clear()
                self.human = None
                self.bullets.clear()
                self.setup_teams()
            self._tr_started = True
    except Exception:
        pass
    return _World_snr_tr(self)


World.start_new_round = _bs_snr_tr


# ---- 온라인 제외 모든 모드: 나(팀 0) 말고는 전부 AI ----
_BS_OFF = [False]
_World_create_player_off = World.create_player


def _bs_create_player_off(self, name, team, pos, archetype, is_human=False, loadout=None):
    p = _World_create_player_off(self, name, team, pos, archetype, is_human=is_human, loadout=loadout)
    if _BS_OFF[0] and is_human and team != 0:
        p.net_ai = True                  # 사람 슬롯이지만 AI 가 조종 (경쟁전 릴레이 부활 로직은 그대로 동작)
        p._bs_off_ai = True
    return p


World.create_player = _bs_create_player_off
_World_update_off = World.update


def _bs_world_update_off(self, dt):
    if _BS_OFF[0] and len(self.humans) > 1:
        try:
            self.humans[:] = [p for p in self.humans if not getattr(p, "_bs_off_ai", False)] or self.humans[:1]
        except Exception:
            pass
    return _World_update_off(self, dt)


World.update = _bs_world_update_off


# ======================= 스킬 종류 아이콘 =======================
_BS_KW = (
    ("heal", ("회복", "치유", "치료", "힐", "재생", "흡혈", "생명", "부활", "수혈", "섭취", "흡수", "heal", "regen", "revive")),
    ("invis", ("은신", "투명", "그림자 속", "잠복", "위장", "invis", "stealth")),
    ("blink", ("순간이동", "점멸", "워프", "텔레포", "순보", "블링크", "시간 도약", "역행", "귀환", "tele", "warp", "blink", "전이")),
    ("shield", ("방패", "방어", "방벽", "철벽", "보호", "가호", "무적", "수호", "쉴드", "장벽", "갑옷", "결계", "버블", "반사", "패링", "카운터", "무한", "shield", "bubble", "guard", "barrier")),
    ("stun", ("기절", "스턴", "마비", "감전", "충격파", "침묵", "봉인", "공포", "수면", "정지", "stun", "shock")),
    ("pull", ("끌어", "당기", "끌기", "흡인", "견인", "pull", "get over", "갈고리", "훅")),
    ("cc", ("도발", "속박", "빙결", "동결", "둔화", "감속", "포박", "묶", "얼음", "눈보라", "넉백", "밀치", "추방", "주박", "빙", "freeze", "slow", "taunt")),
    ("move", ("돌진", "질주", "이동", "도약", "걸음", "대시", "스텝", "슬라이", "활강", "땅굴", "구르기", "점프", "회피", "후퇴", "미끄러", "스윙", "전광", "행진", "롤", "dash", "roll", "jump", "rush", "step", "move", "run", "sprint")),
    ("trap", ("함정", "지뢰", "설치", "매설", "독가스", "덫", "장판", "제단", "트랩", "대지", "늪", "균열", "포자", "mine", "trap")),
    ("summon", ("소환", "분신", "군단", "병사", "드론", "포탑", "터렛", "소대", "부하", "미니언", "환영", "인형", "사역", "목장", "도깨비", "summon", "minion")),
    ("buff", ("강화", "각성", "폭주", "가속", "광전", "광폭", "분노", "변신", "모드", "해방", "전개", "하이퍼", "오라", "증폭", "집중", "과부하", "고양", "충전", "영역", "시야", "포효", "함성", "외침", "buff", "rage", "boost", "overload", "aura", "awaken", "transform")),
    ("aoe", ("폭발", "폭격", "폭풍", "낙하", "운석", "포격", "포화", "강타", "회전", "펄스", "웨이브", "파동", "붕괴", "폭탄", "수류탄", "미사일", "블라스트", "wave", "burst", "blast", "bomb", "nova", "explosion", "meteor", "storm", "quake", "slam")),
    ("shot", ("사격", "저격", "난사", "발사", "광선", "화살", "총", "탄", "레이저", "빔", "샷", "포", "shot", "snipe", "beam", "arrow", "laser", "bullet")),
)
_BS_MAN = {
 "ranger": ("shot", "move"), "tank": ("move", "shield"), "assassin": ("attack", "invis"), "toji": ("buff", "move"),
 "medic": ("heal", "heal"), "grenadier": ("aoe", "trap"), "guardian": ("shield", "aoe"), "artillery": ("aoe", "aoe"),
 "vanguard": ("move", "aoe"), "trapper": ("trap", "cc"), "storm": ("shot", "aoe"), "scout": ("buff", "attack"),
 "bruiser": ("aoe", "buff"), "toxic": ("shot", "trap"), "frost": ("cc", "cc"), "warden": ("attack", "shield"),
 "ember": ("shot", "aoe"), "zeropang": ("aoe", "trap"), "voltrix": ("aoe", "buff"), "spiderman": ("pull", "move"),
 "mocobomb": ("aoe", "aoe"), "crashno": ("attack", "aoe"), "nebulloid": ("shot", "pull"), "gojo": ("shot", "move"),
 "gojo_shibuya": ("shot", "heal"), "sukuna": ("attack", "aoe"), "reaper": ("heal", "attack"), "leesin": ("shot", "shield"),
 "psyker": ("cc", "aoe"), "higuruma": ("aoe", "attack"), "hakari": ("aoe", "heal"), "grabber": ("pull", "aoe"),
 "rewinder": ("blink", "buff"), "bunnyhop": ("aoe", "aoe"), "sacrifice": ("buff", "shot"), "shockworld": ("stun", "aoe"),
 "reze": ("aoe", "aoe"), "nytrom": ("move", "aoe"), "magma": ("shot", "aoe"), "despair": ("shot", "aoe"),
 "chunram": ("attack", "ult"), "mahoraga": ("buff", "attack"), "jogo": ("shot", "aoe"), "makima": ("cc", "shot"),
 "naoya": ("buff", "move"), "yuta": ("buff", "summon"), "erceus": ("aoe", "ult"), "denji": ("buff", "shot"),
 "reinhard": ("shield", "aoe"), "shadow": ("attack", "aoe"), "aizen": ("blink", "aoe"), "gundevil": ("shot", "aoe"),
 "yokai": ("summon", "blink"), "reguard": ("shield", "trap"), "okinawa": ("aoe", "attack"), "perfect_face": ("buff", "blink"),
 "subaru": ("buff", "aoe"), "infinity_detector": ("aoe", "summon"), "mogger": ("attack", "move"), "oblivion": ("aoe", "blink"),
 "red_dragon_apocalypse": ("aoe", "ult"), "trickster": ("blink", "buff"), "cheater": ("buff", "shield"), "aizo": ("stun", "blink"),
 "nebula": ("aoe", "blink"), "soul_master": ("summon", "aoe"), "warigari": ("blink", "summon"), "alea": ("buff", "ult"),
 "aoni": ("move", "attack"), "akani": ("buff", "shield"), "midorini": ("trap", "cc"), "shironi": ("shield", "cc"),
 "marionettist": ("summon", "cc"), "sheep_eat_human": ("pull", "summon"), "baldwin_iv": ("move", "shield"),
 "corrupted_toxic": ("trap", "trap"), "leesin_corrupted": ("shot", "shield"), "saitama": ("attack", "move"),
 "coco": ("aoe", "shield"), "inferno": ("aoe", "ult"), "charger": ("move", "shield"), "yoin": ("invis", "move"),
 "sans": ("shot", "cc"), "full_rage": ("aoe", "blink"), "tokyo_madness": ("aoe", "cc"), "yoru": ("buff", "shot"),
 "yoon_suk_yeol": ("heal", "summon"), "villain": ("aoe", "blink"), "hitman": ("shot", "invis"), "avantgarde": ("trap", "aoe"),
 "indominus": ("buff", "move"), "saber": ("shield", "move"), "claude": ("heal", "shot"), "eclipse": ("aoe", "blink"), "slasher": ("pull", "invis"), "ragdoller": ("blink", "pull"), "nonbreath": ("aoe", "pull"), "bibimmyeon": ("aoe", "pull"), "rainbowking": ("aoe", "move"),
 "death_creator": ("summon", "aoe"), "alphamale": ("buff", "aoe"), "shield_counter": ("attack", "cc"),
}
_BS_MAN["memory_patcher"] = ("cc", "heal")
_BS_MAN["saptipus"] = ("trap", "move")
_BS_ICON_CACHE = {}


def _bs_skill_kind(name):
    n = (name or "").lower()
    for kind, kws in _BS_KW:
        for k in kws:
            if k in n:
                return kind
    return "attack"


def _bs_icons_for(arch):
    r = _BS_ICON_CACHE.get(arch)
    if r is None:
        nm = BRAWLER_SKILL_NAMES.get(arch, {})
        m = _BS_MAN.get(arch)
        r = {"q": m[0] if m else _bs_skill_kind(nm.get("Q", "")), "e": m[1] if m else _bs_skill_kind(nm.get("E", "")), "f": "blink" if arch in ("rewinder", "aizen") else "move", "s": "move"}
        _BS_ICON_CACHE[arch] = r
    return r


_World_touch_sync_ic = World._touch_sync


def _bs_touch_sync_ic(self):
    _World_touch_sync_ic(self)
    try:
        me = self._find_me()
        if me is not None and TOUCHUI.CD is not None:
            TOUCHUI.ICON = _bs_icons_for(me.archetype)
    except Exception:
        pass


World._touch_sync = _bs_touch_sync_ic


def _bs_hud_icon(self, p, label, bx, by, bs):
    """PC 하단 스킬 상자: 오른쪽 위에 종류 아이콘."""
    try:
        ic = _bs_icons_for(p.archetype)
        kind = ic.get("q" if label == "Q" else ("e" if label == "E" else "f"), "move" if label not in ("Q", "E") else "attack")
        _cd = max(0.0, (p.skill_q if label == "Q" else p.skill_e).ready_at - self.time) if label in ("Q", "E") else 1
        if _cd <= 0:
            pygame.draw.rect(self.screen, (40, 40, 60), (bx + 2, by + 2, bs - 4, bs - 4))
            _lt = self.get_cached_text(label, (255, 240, 150), self.get_font(max(10, int(bs * 0.2)), True))
            self.screen.blit(_lt, (bx + 4, by + 2))
        else:
            return
        TOUCHUI.draw_icon(self.screen, kind, int(bx + bs * 0.5), int(by + bs * 0.34), max(8, int(bs * 0.2)))
        _kt = self.get_cached_text(TOUCHUI.KIND_KR.get(kind, ""), (255, 255, 255), self.get_font(max(10, int(bs * 0.2)), True))
        self.screen.blit(_kt, (bx + bs * 0.5 - _kt.get_width() / 2, by + bs * 0.62))
    except Exception:
        pass


# ======================= 황금 뱃지 (패자 보정 / 상태 표시) =======================
_BS_PILL = {}


def _bs_pill(text, c1, c2, tc, star=False):
    key = (text, c1, c2, tc, star)
    s = _BS_PILL.get(key)
    if s is not None:
        return s
    f = pygame.font.SysFont("malgungothic", 18, True) if False else None
    try:
        from_font = _ui_font_big(22)
    except Exception:
        from_font = pygame.font.Font(None, 24)
    tx = from_font.render(text, True, tc)
    sx = from_font.render(text, True, (255, 255, 255))
    pad = 10
    iw = 18 if star else 0
    w = tx.get_width() + pad * 2 + iw
    h = tx.get_height() + 8
    s = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 150), (0, 2, w + 4, h + 2), border_radius=h // 2 + 2)
    for yy in range(h):                                              # 세로 그라데이션
        k = yy / max(1, h - 1)
        col = (int(c1[0] + (c2[0] - c1[0]) * k), int(c1[1] + (c2[1] - c1[1]) * k), int(c1[2] + (c2[2] - c1[2]) * k))
        pygame.draw.line(s, col, (h // 2, yy + 1), (w - h // 2 + 2, yy + 1))
    pygame.draw.circle(s, c1, (h // 2 + 1, h // 2 + 1), h // 2)
    pygame.draw.circle(s, c2, (w - h // 2 + 2, h // 2 + 1), h // 2)
    pygame.draw.rect(s, (255, 255, 255), (1, 1, w + 2, h), 2, border_radius=h // 2)
    if star:
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = 8 if i % 2 == 0 else 3.6
            pts.append((pad + 6 + math.cos(ang) * rr, h // 2 + 1 + math.sin(ang) * rr))
        pygame.draw.polygon(s, (120, 70, 0), pts)
    s.blit(tx, (pad + iw + 1, 5))
    _BS_PILL[key] = s
    return s


def _bs_gold_badge(self, surf, by):
    txt = "x1.3"
    s = _bs_pill(txt, (255, 232, 130), (255, 176, 40), (90, 50, 0), True)
    bob = int(2 * math.sin(self.world.time * 4.0))
    surf.blit(s, (int(self.pos.x - s.get_width() / 2), int(by - 20 - s.get_height() + bob)))


def _bs_mahoraga_badge(self, surf, by, stacks):
    s = _bs_pill("적응 %d" % int(stacks), (150, 120, 255), (90, 60, 200), (255, 255, 255), False)
    surf.blit(s, (int(self.pos.x - s.get_width() / 2), int(by - 20 - s.get_height())))


# ======================= 평타 자동샷: 더 똑똑한 표적 선정 =======================
_BS_LOB = ("artillery", "grenadier", "rewinder", "mocobomb", "storm", "ember", "trapper", "toxic", "magma")


def _bs_pick_target(world, h, enemies):
    """(표적, 쏠지 여부). 사거리 안 + 시야 있는 적 중 '가깝고 약한' 적 우선, 한번 잡으면 쉽게 안 바꿈."""
    t = world.time
    reach = max(320.0, float(getattr(h, "range", 400) or 0)) * 1.12 + 30.0
    gr = world.grid
    cand = []
    for e in enemies:
        d = (e.pos - h.pos).length()
        if d > reach + e.radius:
            continue
        los = True
        try:
            los = gr.los((h.pos.x, h.pos.y), (e.pos.x, e.pos.y))
        except Exception:
            pass
        if not los and h.archetype not in _BS_LOB:
            continue
        cand.append((e, d))
    if not cand:
        near = min(enemies, key=lambda e: (e.pos - h.pos).length_squared())
        dn = (near.pos - h.pos).length()
        fire = dn <= reach * 1.5 + near.radius          # 사거리 값이 부정확한 브롤러 대비: 넉넉히 쏨
        if fire:
            try:
                fire = gr.los((h.pos.x, h.pos.y), (near.pos.x, near.pos.y)) or h.archetype in _BS_LOB
            except Exception:
                pass
        return near, fire

    def score(e, d):
        s = d / reach + (e.hp / max(1.0, e.max_hp)) * 0.55
        if e.hp <= h.damage * 2.2:
            s -= 0.45                                       # 마무리 가능한 적 우선
        if getattr(e, "archetype", "") == "heist_safe":
            s += 0.12                                       # 같은 거리면 사람 먼저, 금고도 때림
        return s
    best = min(cand, key=lambda c: score(c[0], c[1]))
    cur = getattr(h, "_bs_tg", None)
    for c in cand:
        if c[0] is cur and score(c[0], c[1]) < score(best[0], best[1]) + 0.22:
            best = c                                       # 기존 표적 유지(잦은 전환 방지)
            break
    h._bs_tg = best[0]
    return best[0], True


def _bs_aim(h, tg, speed):
    """평타 에임: 반복 보정으로 이동 예측, 벽 뒤로 예측되면 현재 위치로 대체, 가까우면 직사."""
    try:
        sp = max(60.0, float(speed))
        p0 = vec2(h.pos.x, h.pos.y)
        tp = vec2(tg.pos.x, tg.pos.y)
        v = vec2(getattr(tg, "vel", vec2(0, 0)))
        if v.length() > 650:
            v.scale_to_length(650)
        if v.length_squared() < 100 or (tp - p0).length() < 60:
            return tp - p0
        t = (tp - p0).length() / sp
        for _ in range(5):
            pp = tp + v * t
            t = max(0.0, (pp - p0).length() - h.radius) / sp
        t = min(t, 0.9)
        pp = tp + v * t
        pp.x = max(20, min(WIDTH - 20, pp.x))
        pp.y = max(20, min(HEIGHT - 20, pp.y))
        gr = getattr(h, "world", None)
        gr = getattr(gr, "grid", None)
        if gr is not None:
            try:
                if not gr.los((tp.x, tp.y), (pp.x, pp.y)):
                    pp = tp + (pp - tp) * 0.4          # 벽에 막힐 경로면 절반 이하만 예측
                if not gr.los((p0.x, p0.y), (pp.x, pp.y)):
                    pp = tp
            except Exception:
                pass
        return pp - p0
    except Exception:
        return tg.pos - h.pos




# ======================= 킬로그 + 모드별 상단 HUD =======================
_BS_KF_CAUSE = {                       # 사유 → (아이콘, 한글, 색)
    "basic": ("attack", "평타", (255, 255, 255)),
    "skill": ("aoe", "스킬", (255, 200, 90)),
    "hyper": ("ult", "하이퍼", (210, 130, 255)),
    "gas": ("gas", "자기장", (200, 110, 255)),
    "self": ("skull", "자멸", (220, 220, 230)),
    "env": ("skull", "사망", (220, 220, 230)),
}
_BS_NOKF = ("heist_safe", "sandbag", "bruiser_turret", "zeropang_summon")

_Player_take_dmg_kf = Player.take_damage


def _bs_take_dmg_kf(self, dmg, attacker):
    try:
        self._bs_ld = (dmg, attacker, self.world.time)
    except Exception:
        pass
    return _Player_take_dmg_kf(self, dmg, attacker)


Player.take_damage = _bs_take_dmg_kf
_World_ktk = World.trigger_kill_effect


def _bs_trigger_kill_effect(self, attacker, victim):
    try:
        if victim.archetype not in _BS_NOKF:
            ld = getattr(victim, "_bs_ld", None)
            att = attacker if attacker is not None else (ld[1] if ld and self.time - ld[2] < 1.0 else None)
            if att is victim:
                cause = "self"
            elif att is None or getattr(att, "archetype", "") in _BS_NOKF:
                cause = "gas" if self.time >= self.gas_start else "env"
                if att is not None:
                    att = None
            else:
                big = ld is not None and ld[0] > max(1.0, getattr(att, "damage", 1.0)) * 1.5
                cause = "hyper" if (getattr(att, "hyper_charge_active", False) and big) else ("skill" if big else "basic")
            kf = self.__dict__.setdefault("_bs_kf", [])
            kf.append([self.time, att, victim, cause])
            del kf[:-8]
    except Exception:
        pass
    return _World_ktk(self, attacker, victim)


World.trigger_kill_effect = _bs_trigger_kill_effect
_BS_BGC = {}


def _bs_panel(w, h, col=(14, 18, 32), alpha=205, border=None, r=None):
    key = (w, h, col, alpha, border)
    s = _BS_BGC.get(key)
    if s is None:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        rr = h // 2 if r is None else r
        pygame.draw.rect(s, col + (alpha,), (0, 0, w, h), border_radius=rr)
        if border:
            pygame.draw.rect(s, border + (255,), (0, 0, w, h), 2, border_radius=rr)
        _BS_BGC[key] = s
    return s


def _bs_bar(self, x, y, w, h, ratio, col, label, rtl=False):
    sc = self.screen
    sc.blit(_bs_panel(w, h, (14, 18, 32), 215, (255, 255, 255)), (x, y))
    fw = int((w - 8) * max(0.0, min(1.0, ratio)))
    if fw > 0:
        fx = x + 4 if not rtl else x + w - 4 - fw
        pygame.draw.rect(sc, col, (fx, y + 4, fw, h - 8), border_radius=max(2, (h - 8) // 2))
        pygame.draw.rect(sc, tuple(min(255, c + 70) for c in col), (fx + 2, y + 5, max(1, fw - 4), 3), border_radius=2)   # 하이라이트
    f = self.get_font(int(h * 0.62), True)
    self.blit_text_with_outline(label, (x + w // 2, y + h // 2 - int(h * 0.40)), (255, 255, 255), font=f, center=True)


def _bs_top_hud(self, teams, team_color):
    sc = self.screen
    k = 1.45 if TOUCHUI.ANDROID else 1.0
    cx = WIDTH // 2
    # --- 시간 알약 ---
    rem = max(0, int(self.remaining))
    tcol = (255, 255, 255) if rem > 10 else (255, 110, 110)
    pw, ph = int(150 * k), int(46 * k)
    sc.blit(_bs_panel(pw, ph, (14, 18, 32), 215, (255, 110, 110) if rem <= 10 else (150, 160, 190)), (cx - pw // 2, 8))
    self.blit_text_with_outline("%d:%02d" % (rem // 60, rem % 60), (cx, 8 + int(ph * 0.5) - int(15 * k)), tcol, font=self.get_font(int(30 * k), True), center=True)
    # --- 라운드 스코어 ---
    y2 = 8 + ph + 4
    if self.mode != "heist":
        order = (0, 2, 1) if self.is_3p else (0, 1)
        sw, sh = int((92 if not self.is_3p else 130) * k), int(28 * k)
        sc.blit(_bs_panel(sw, sh, (14, 18, 32), 190), (cx - sw // 2, y2))
        n = len(order)
        for i, tm in enumerate(order):
            xx = cx - sw // 2 + int(sw * (i + 0.5) / n)
            self.blit_text_with_outline(str(self.rounds_won.get(tm, 0)), (xx, y2 + sh // 2 - int(11 * k)), team_color[tm], font=self.get_font(int(22 * k), True), center=True)
        y2 += sh + 4
    # --- 모드별 ---
    bw, bh = int(320 * k), int(30 * k)
    gap = pw // 2 + 14
    if self.mode == "hotzone":
        for tm in teams:
            pr = self.hotzone_progress.get(tm, 0.0)
            lab = "P%d  %d%%" % (tm + 1, int(pr))
            if tm == 0:
                _bs_bar(self, cx - gap - bw, 12, bw, bh, pr / 100.0, team_color[0], lab, False)
            elif tm == 1:
                _bs_bar(self, cx + gap, 12, bw, bh, pr / 100.0, team_color[1], lab, True)
            else:
                _bs_bar(self, cx - bw // 2, y2, bw, bh, pr / 100.0, team_color[2], lab, False)
                y2 += bh + 4
    elif self.mode == "heist":
        for tm in teams:
            sf = next((p for p in self.players if p.team == tm and p.archetype == "heist_safe"), None)
            if sf is None:
                continue
            ratio = getattr(sf, "display_hp", sf.hp) / max(1.0, sf.max_hp)
            lab = "금고 %d" % int(sf.hp)
            if tm == 0:
                _bs_bar(self, cx - gap - bw, 12, bw, bh, ratio, team_color[0], lab, False)
            elif tm == 1:
                _bs_bar(self, cx + gap, 12, bw, bh, ratio, team_color[1], lab, True)
            else:
                _bs_bar(self, cx - bw // 2, y2, bw, bh, ratio, team_color[2], lab, False)
                y2 += bh + 4
    elif self.mode == "gemgrab":
        gw, gh = int(120 * k), int(34 * k)
        for tm in teams:
            cnt = sum(getattr(p, "gems_count", 0) for p in self.players if p.team == tm and p.alive)
            if tm == 0:
                gx = cx - gap - gw
            elif tm == 1:
                gx = cx + gap
            else:
                gx = cx - gw // 2
                gy = y2
            gy2 = 12 if tm != 2 else y2
            sc.blit(_bs_panel(gw, gh, (14, 18, 32), 215, team_color[tm]), (gx, gy2))
            ds = int(11 * k)
            gcx, gcy = gx + int(24 * k), gy2 + gh // 2
            pts = [(gcx, gcy - ds), (gcx + ds, gcy), (gcx, gcy + ds), (gcx - ds, gcy)]
            pygame.draw.polygon(sc, (0, 0, 0), [(gcx + (x - gcx) * 1.25, gcy + (y - gcy) * 1.25) for x, y in pts])
            pygame.draw.polygon(sc, (225, 90, 255), pts)
            pygame.draw.polygon(sc, (255, 200, 255), [(gcx, gcy - ds), (gcx + ds, gcy), (gcx, gcy)])
            self.blit_text_with_outline("%d / 10" % min(cnt, 99), (gx + int(gw * 0.64), gy2 + gh // 2 - int(11 * k)), (255, 255, 255), font=self.get_font(int(22 * k), True), center=True)
            if tm == 2:
                y2 += gh + 4
        if self.gem_countdown_active:
            ccol = team_color.get(self.gem_countdown_team, (255, 255, 255))
            cw, ch = int(300 * k), int(54 * k)
            sc.blit(_bs_panel(cw, ch, (14, 18, 32), 225, ccol), (cx - cw // 2, y2))
            self.blit_text_with_outline("젬 %d초 후 승리" % int(self.gem_countdown_timer + 0.99), (cx, y2 + 6), ccol, font=self.get_font(int(26 * k), True), center=True)
            fr = max(0.0, min(1.0, self.gem_countdown_timer / 15.0))
            pygame.draw.rect(sc, (50, 55, 75), (cx - cw // 2 + 14, y2 + ch - int(14 * k), cw - 28, int(7 * k)), border_radius=4)
            pygame.draw.rect(sc, ccol, (cx - cw // 2 + 14, y2 + ch - int(14 * k), int((cw - 28) * fr), int(7 * k)), border_radius=4)
    # --- 킬로그 (왼쪽 위) ---
    kf = self.__dict__.get("_bs_kf")
    if kf:
        now = self.time
        kf[:] = [e for e in kf if now - e[0] < 6.5]
        fnt = self.get_font(int(17 * k), True)
        rh = int(30 * k)
        y = 12
        for ent in kf[-5:]:
            tt, att, vic, cause = ent
            ic, kr, ccol = _BS_KF_CAUSE.get(cause, _BS_KF_CAUSE["env"])
            an = BRAWLER_KO_NAME.get(att.archetype, att.archetype) if att is not None else ""
            vn = BRAWLER_KO_NAME.get(vic.archetype, vic.archetype)
            acol = team_color.get(att.team, (255, 255, 255)) if att is not None else (170, 170, 185)
            vcol = team_color.get(vic.team, (255, 255, 255))
            sa = self.get_cached_text(an, acol, fnt) if an else None
            sv = self.get_cached_text(vn, vcol, fnt)
            sk = self.get_cached_text(kr, ccol, self.get_font(int(13 * k), True))
            isz = int(rh * 0.7)
            w = 14 + (sa.get_width() + 10 if sa else 0) + isz + 6 + sk.get_width() + 10 + sv.get_width() + 14
            age = now - tt
            alpha = 255 if age < 5.2 else int(255 * max(0.0, (6.5 - age) / 1.3))
            slide = int(min(1.0, age / 0.18) * 0 + (1.0 - min(1.0, age / 0.18)) * -40)
            panel = _bs_panel(w, rh, (14, 18, 32), 215, (acol if att is not None else vcol), 10)
            if alpha < 255:
                panel = panel.copy()
                panel.set_alpha(alpha)
            x = 14 + slide
            sc.blit(panel, (x, y))
            xx = x + 14
            if sa:
                sc.blit(sa, (xx, y + (rh - sa.get_height()) // 2))
                xx += sa.get_width() + 10
            try:
                TOUCHUI.draw_icon(sc, ic, xx + isz // 2, y + rh // 2, isz * 0.48)
            except Exception:
                pass
            xx += isz + 6
            sc.blit(sk, (xx, y + (rh - sk.get_height()) // 2))
            xx += sk.get_width() + 10
            sc.blit(sv, (xx, y + (rh - sv.get_height()) // 2))
            y += rh + 5
