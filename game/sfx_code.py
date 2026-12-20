# ======================= 효과음 (코드로 합성 · 파일 없음) =======================
import json as _sj
_BS_SET_PATH = os.path.join(BASE_DIR, "sound_settings.json")
_BS_SET = {"sfx": 0.7, "bgm": 0.35, "dmgtxt": True}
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


_SFX_SR = 16000
_SFX_CACHE = {}
_SFX_LAST = {}
_SFX_OK = [None]
_SFX_ERR = [""]


def _sfx_synth(parts):
    """parts: [(시작초, 길이초, f0, f1, 볼륨, 노이즈비율, 파형)] → 샘플 리스트 (-1..1). 난수 미사용(자체 LCG)."""
    total = max(s + d for s, d, *_ in parts)
    n = int(total * _SFX_SR) + 1
    buf = [0.0] * n
    seed = 12345
    for (st, du, f0, f1, vol, nz, wv) in parts:
        i0 = int(st * _SFX_SR)
        m = max(1, int(du * _SFX_SR))
        ph = 0.0
        for i in range(m):
            k = i / m
            f = f0 + (f1 - f0) * k
            ph += 2.0 * math.pi * f / _SFX_SR
            if wv == 1:
                tone = 1.0 if math.sin(ph) >= 0 else -1.0
            elif wv == 2:
                tone = 2.0 * ((ph / (2.0 * math.pi)) % 1.0) - 1.0
            else:
                tone = math.sin(ph)
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            ns = (seed / 1073741824.0) - 1.0
            env = (1.0 - k) ** 1.6
            if k < 0.04:
                env *= k / 0.04
            j = i0 + i
            if j < n:
                buf[j] += vol * env * (tone * (1.0 - nz) + ns * nz)
    return buf


_SFX_DEF = {
    "shot0": [(0, .09, 1000, 420, .55, .05, 0)],
    "shot1": [(0, .14, 220, 90, .65, .45, 2)],
    "shot2": [(0, .07, 1700, 900, .45, .0, 1)],
    "shot3": [(0, .12, 520, 980, .5, .02, 0), (.03, .1, 780, 1200, .25, 0, 0)],
    "shot4": [(0, .09, 300, 120, .35, .85, 0)],
    "shot5": [(0, .2, 140, 55, .7, .5, 0)],
    "hit": [(0, .05, 320, 140, .55, .6, 0)],
    "hit_h": [(0, .12, 200, 70, .75, .55, 0)],
    "crit": [(0, .06, 900, 600, .5, .2, 1), (.05, .1, 1300, 800, .5, .1, 1)],
    "ko": [(0, .42, 650, 70, .65, .3, 2), (0, .3, 120, 40, .6, .6, 0)],
    "skq": [(0, .26, 300, 1250, .55, .1, 2), (.05, .2, 600, 1800, .3, 0, 0)],
    "ske": [(0, .32, 200, 750, .55, .2, 1), (.1, .25, 900, 450, .35, .1, 0)],
    "dash": [(0, .2, 400, 1600, .4, .75, 0)],
    "hyper": [(0, .12, 500, 600, .5, 0, 0), (.1, .12, 700, 800, .5, 0, 0), (.2, .12, 900, 1000, .5, 0, 0), (.3, .28, 1200, 1800, .55, .05, 2)],
    "heal": [(0, .1, 700, 760, .4, 0, 0), (.09, .16, 1000, 1050, .4, 0, 0)],
    "boom": [(0, .38, 110, 35, .8, .6, 0), (0, .3, 400, 60, .4, .8, 0)],
    "click": [(0, .035, 1300, 1000, .5, 0, 0)],
    "go": [(0, .22, 1100, 1250, .55, 0, 1)],
    "win": [(0, .13, 523, 523, .5, 0, 1), (.13, .13, 659, 659, .5, 0, 1), (.26, .13, 784, 784, .5, 0, 1), (.39, .3, 1046, 1046, .55, 0, 1)],
    "lose": [(0, .16, 440, 420, .5, 0, 2), (.16, .16, 349, 330, .5, 0, 2), (.32, .35, 262, 220, .55, 0, 2)],
    "round": [(0, .14, 784, 784, .45, 0, 1), (.14, .22, 988, 988, .5, 0, 1)],
    "pick": [(0, .05, 1600, 2200, .45, 0, 0), (.05, .08, 2100, 2600, .35, 0, 0)],
    "spawn": [(0, .22, 350, 950, .45, .05, 0)],
}


def _sfx_get(name):
    s = _SFX_CACHE.get(name)
    if s is not None:
        return s
    try:
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init(48000, -16, 2, 512)
            except Exception as _e0:
                _SFX_ERR[0] = "믹서 초기화 실패: %s" % _e0
                return None
        fr, sz, ch = pygame.mixer.get_init()
        if not _SFX_OK[0]:
            _SFX_OK[0] = True
            pygame.mixer.set_num_channels(28)
        samp = _sfx_synth(_SFX_DEF[name])
        pk = 0.0
        for v in samp:
            if abs(v) > pk:
                pk = abs(v)
        g = 0.9 / pk if pk > 0.9 else 1.0
        n_out = int(len(samp) * fr / float(_SFX_SR))
        a = _arr.array("h")
        r = _SFX_SR / float(fr)
        L = len(samp)
        for i in range(n_out):
            j = int(i * r)
            v = int(max(-1.0, min(1.0, samp[j if j < L else L - 1] * g)) * 30000)
            for _c in range(ch):
                a.append(v)
        try:
            snd = pygame.mixer.Sound(buffer=a.tobytes())
        except Exception as _e1:
            import wave as _wv
            _p = os.path.join(BASE_DIR, "sfx_%s.wav" % name)
            with _wv.open(_p, "wb") as _w:
                _w.setnchannels(ch)
                _w.setsampwidth(2)
                _w.setframerate(fr)
                _w.writeframes(a.tobytes())
            snd = pygame.mixer.Sound(_p)
        _SFX_CACHE[name] = snd
        return snd
    except Exception as _e:
        _SFX_ERR[0] = "%s: %s" % (name, _e)
        _SFX_CACHE[name] = None
        return None


def _sfx(name, vol=1.0, pos=None, world=None, gap=0.045):
    """효과음 재생. pos 가 있으면 내 캐릭터(또는 화면 중앙)와의 거리로 작아짐."""
    try:
        sv = _BS_SET["sfx"]
        if sv <= 0.001:
            return
        now = time.time()
        if now - _SFX_LAST.get(name, 0.0) < gap:
            return
        snd = _sfx_get(name)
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


def _sfx_timbre(arch):
    return sum(ord(c) for c in arch) % 6


_Player_fire_sfx = Player.fire


def _bs_fire_sfx(self, t, aim_dir):
    nf = self.next_fire
    _Player_fire_sfx(self, t, aim_dir)
    try:
        if self.next_fire != nf and self.alive and self.archetype not in ("sandbag", "heist_safe", "bruiser_turret"):
            own = getattr(self.world, "human", None) is self
            _sfx("shot%d" % _sfx_timbre(self.archetype), 0.7 if own else 0.4, self.pos, self.world, 0.05)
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
        if was and not self.alive:
            _sfx("ko", 1.0, self.pos, w, 0.1)
        elif lost > 0.5:
            mine = getattr(w, "human", None)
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
    for i, (key, lab) in enumerate((("sfx", "효과음"), ("bgm", "배경음"))):
        y = 300 + i * 170
        rows.append((key, lab, pygame.Rect(cx - 520, y, 90, 90), pygame.Rect(cx + 430, y, 90, 90), pygame.Rect(cx - 400, y + 20, 800, 50)))
    tg = pygame.Rect(cx - 520, 640, 1040, 100)
    tst = pygame.Rect(cx - 260, 790, 520, 90)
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
                if tst.collidepoint(p):
                    _SFX_LAST.clear()
                    for nm in ("shot0", "skq", "boom", "win"):
                        _SFX_LAST.pop(nm, None)
                    _sfx("shot3", 1.0, None, None, 0.0)
                    _sfx("boom", 1.0, None, None, 0.0)
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "설정", (cx, 48), 52, (255, 255, 255), center=True, shadow=False)
        ui.text(screen, "소리와 화면 표시를 조절해요", (cx, 112), 26, (139, 149, 161), center=True, bold=False, shadow=False)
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
        ui.button(screen, tst, "소리 테스트", "st_test", (0, 150, 100), size=32)
        try:
            _mi = pygame.mixer.get_init()
            _stt = ("믹서 OK %s" % (_mi,)) if _mi else "믹서 꺼짐"
            if _SFX_ERR[0]:
                _stt += " · 오류: " + _SFX_ERR[0][:60]
        except Exception as _e:
            _stt = "믹서 확인 실패: %s" % _e
        ui.text(screen, _stt, (cx, 910), 22, (139, 149, 161), center=True, bold=False, shadow=False)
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
    if _BS_OFF[0] and is_human and team != 0:
        is_human = False
    return _World_create_player_off(self, name, team, pos, archetype, is_human=is_human, loadout=loadout)


World.create_player = _bs_create_player_off
_World_update_off = World.update


def _bs_world_update_off(self, dt):
    if _BS_OFF[0] and len(self.humans) > 1:
        try:
            self.humans[:] = [p for p in self.humans if p.team == 0 and getattr(p, "is_human", False)] or self.humans[:1]
        except Exception:
            pass
    return _World_update_off(self, dt)


World.update = _bs_world_update_off
