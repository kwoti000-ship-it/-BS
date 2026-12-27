
# ======================= V81 기능: 새 오브 · 오브 드랍 · 설정(흔들림/이펙트/FPS/조이스틱) =======================
_BS_SET.update({"shake": 1.0, "fx": "high", "fps": 0, "showfps": False, "joy_size": 1.0, "joy_alpha": 1.0, "joy_pos": 0, "left": False, "pcfull": False})
try:
    with open(_BS_SET_PATH, "r", encoding="utf-8") as _f2:
        _d2 = _sj.load(_f2)
    for _k2 in ("shake", "fx", "fps", "showfps", "joy_size", "joy_alpha", "joy_pos", "left", "pcfull"):
        if _k2 in _d2:
            _BS_SET[_k2] = _d2[_k2]
except Exception:
    pass


def _bs_fx_low():
    return _BS_SET.get("fx") == "low"


def _bs_apply_fps():
    global FPS
    try:
        v = int(_BS_SET.get("fps", 0) or 0)
        FPS = float("inf") if v <= 0 else float(v)
    except Exception:
        FPS = float("inf")


def _bs_apply_touch():
    try:
        if hasattr(TOUCHUI, "apply_layout"):
            TOUCHUI.apply_layout(_BS_SET.get("joy_size", 1.0), _BS_SET.get("joy_alpha", 1.0), _BS_SET.get("joy_pos", 0), _BS_SET.get("left", False))
    except Exception:
        pass


_bs_apply_fps()
_bs_apply_touch()

# ---- 화면 흔들림 세기 ----
_World_shake_v81 = World.trigger_shake


def _bs_trigger_shake_v81(self, magnitude=12, duration=0.25):
    k = float(_BS_SET.get("shake", 1.0) or 0.0)
    if k <= 0.01:
        return
    return _World_shake_v81(self, magnitude * k, duration)


World.trigger_shake = _bs_trigger_shake_v81

# ---- 저사양 이펙트 · FPS 표시 ----
_World_draw_v81 = World.draw
_FPS_EMA = [0.0, 0.0]


def _bs_world_draw_v81(self, *a, **k):
    if _bs_fx_low():
        try:
            if len(self.skill_fx) > 24:
                del self.skill_fx[:-24]
            nf = getattr(self, "nfx", None)
            if nf and len(nf) > 10:
                del nf[:-10]
        except Exception:
            pass
    r = _World_draw_v81(self, *a, **k)
    if _BS_SET.get("showfps"):
        try:
            import time as _tm
            now = _tm.time()
            if _FPS_EMA[1] > 0:
                dt = max(1e-4, now - _FPS_EMA[1])
                _FPS_EMA[0] = _FPS_EMA[0] * 0.9 + (1.0 / dt) * 0.1 if _FPS_EMA[0] else 1.0 / dt
            _FPS_EMA[1] = now
            f = _ui_font_big(26)
            t = f.render("FPS %d" % int(_FPS_EMA[0] + 0.5), True, (120, 255, 140))
            self.screen.blit(t, (14, HEIGHT - 40))
        except Exception:
            pass
    return r


World.draw = _bs_world_draw_v81

# ---- 새 오브 3종 (체력 · 쿨감 · 관통) ----
_ORB_NEW = {"maxhp": ((255, 110, 130), "체력"), "cooldown": ((130, 230, 255), "쿨감"), "pierce": ((255, 200, 60), "관통")}
_World_pustyle_v81 = World.get_powerup_style


def _bs_pustyle_v81(self, kind):
    if kind in _ORB_NEW:
        return _ORB_NEW[kind]
    return _World_pustyle_v81(self, kind)


World.get_powerup_style = _bs_pustyle_v81


def _orb_gain(w, p, kind, n=1, quiet=False):
    """영구 오브 효과를 n개 적용 (n<0 이면 제거)"""
    if n == 0:
        return
    cnt = dict(getattr(p, "_orb_n", {}))
    cnt[kind] = max(0, cnt.get(kind, 0) + n)
    p._orb_n = cnt
    if kind == "maxhp":
        f = 1.06 ** n
        p.max_hp = max(1.0, p.max_hp * f)
        if n > 0:
            p.hp = min(p.max_hp, p.hp + p.max_hp * 0.06 * n)
        else:
            p.hp = min(p.hp, p.max_hp)
    elif kind == "cooldown":
        f = 0.94 ** n
        for s in (getattr(p, "skill_q", None), getattr(p, "skill_e", None)):
            if s is not None and getattr(s, "cooldown", 0):
                s.cooldown = max(0.5, s.cooldown * f)
        if getattr(p, "skill", None) is not None and p.skill is not getattr(p, "skill_q", None) and getattr(p.skill, "cooldown", 0):
            p.skill.cooldown = max(0.5, p.skill.cooldown * f)
    elif kind == "pierce":
        p._orb_pierce = min(3, max(0, getattr(p, "_orb_pierce", 0) + n))
    elif kind == "damage":
        p._orb_dm = getattr(p, "_orb_dm", 1.0) * (1.08 ** n)
    elif kind == "firespeed":
        p._orb_fr = getattr(p, "_orb_fr", 1.0) * (1.08 ** n)
    elif kind == "speed":
        p._orb_sp = getattr(p, "_orb_sp", 1.0) * (1.06 ** n)
    elif kind == "range":
        p._orb_rg = getattr(p, "_orb_rg", 1.0) * (1.07 ** n)
    if n > 0 and not quiet and kind in _ORB_NEW:
        col, lab = _ORB_NEW[kind]
        w.damage_texts.append([p.pos.copy(), "%s 영구 ↑ x%d" % (lab, cnt[kind]), col, 1.8])
        _nfx(w, 'ring', p.pos.copy(), 0.45, r0=20, r1=110, c=col)


# 관통 오브: 이번에 쏜 평타에 관통 횟수 붙이기
_Player_fire_v81 = Player.fire


def _bs_fire_v81(self, t, aim_dir):
    w = self.world
    n0 = len(w.bullets)
    r = _Player_fire_v81(self, t, aim_dir)
    pc = getattr(self, "_orb_pierce", 0)
    if pc:
        try:
            for b in w.bullets[n0:]:
                if b.owner is self and not getattr(b, "pierce", False):
                    b.pierce = True
                    b._opl = pc
        except Exception:
            pass
    return r


Player.fire = _bs_fire_v81
_v74_dmg_v81 = _v74_dmg


def _v74_dmg(b, p, dmg):
    opl = getattr(b, "_opl", None)
    if opl is not None:
        b._opl = opl - 1
        if b._opl < 0:
            b.pierce = False
    return _v74_dmg_v81(b, p, dmg)


# 처치하면 죽은 쪽이 먹은 오브 절반(올림)을 그 자리에 떨굼
_ORB_DROPPABLE = ("damage", "firespeed", "speed", "range", "maxhp", "cooldown", "pierce")
_orb_prev_take_v81 = Player.take_damage


def _orb_take_v81(self, dmg, attacker):
    alive0 = self.alive
    r = _orb_prev_take_v81(self, dmg, attacker)
    try:
        if alive0 and not self.alive and self.archetype not in ("heist_safe", "sandbag") and not getattr(self, "is_boss", False):
            cnt = dict(getattr(self, "_orb_n", {}))
            w = self.world
            drops = []
            for k in _ORB_DROPPABLE:
                c = cnt.get(k, 0)
                if c > 0:
                    n = (c + 1) // 2
                    drops += [k] * n
                    _orb_gain(w, self, k, -n, True)
            if drops and hasattr(w, "powerups"):
                for i, k in enumerate(drops[:8]):
                    a = i * 2.0 * math.pi / max(1, min(8, len(drops)))
                    pp = self.pos + vec2(math.cos(a), math.sin(a)) * 70
                    try:
                        if w.grid.blocked(int(pp.x // TILE), int(pp.y // TILE)):
                            pp = self.pos.copy()
                    except Exception:
                        pass
                    w.powerups.append([pp, k])
                w.damage_texts.append([self.pos.copy() + vec2(0, -60), "오브 %d개 떨굼!" % len(drops[:8]), (255, 230, 120), 1.6])
                _nfx(w, 'ring', self.pos.copy(), 0.5, r0=20, r1=140, c=(255, 230, 120))
    except Exception:
        pass
    return r


Player.take_damage = _orb_take_v81


# ---- 새 설정 화면 ----
_SET_ROWS = [
    ("dmgtxt", "데미지 숫자", [(True, "켜짐"), (False, "꺼짐")]),
    ("vib", "진동", [(True, "켜짐"), (False, "꺼짐")]),
    ("shake", "화면 흔들림", [(1.0, "보통"), (0.5, "약하게"), (0.0, "끔")]),
    ("fx", "이펙트 품질", [("high", "높음"), ("low", "낮음 (저사양)")]),
    ("fps", "FPS 제한", [(0, "무제한"), (120, "120"), (60, "60")]),
    ("showfps", "FPS 표시", [(False, "꺼짐"), (True, "켜짐")]),
    ("joy_size", "조이스틱 크기", [(1.0, "100%"), (1.2, "120%"), (1.4, "140%"), (0.8, "80%")]),
    ("joy_alpha", "조이스틱 투명도", [(1.0, "선명"), (0.7, "70%"), (0.5, "50%"), (0.3, "30%")]),
    ("joy_pos", "조이스틱 위치", [(0, "기본"), (1, "안쪽"), (2, "위쪽")]),
    ("left", "왼손 모드", [(False, "꺼짐"), (True, "켜짐 (좌우 반전)")]),
]


def _bs_settings_screen(screen, font):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    cx = WIDTH // 2
    cols = 2
    bw, bh, gx, gy = 820, 92, 40, 22
    x0 = cx - (bw * cols + gx) // 2
    y0 = 170
    rects = []
    for i, row in enumerate(_SET_ROWS):
        c, rr = i % cols, i // cols
        rects.append((row, pygame.Rect(x0 + c * (bw + gx), y0 + rr * (bh + gy), bw, bh)))
    tst = pygame.Rect(cx - 460, y0 + ((len(_SET_ROWS) + 1) // 2) * (bh + gy) + 10, 440, 80)
    bkr = tst.move(480, 0)

    def _label(row):
        key, lab, opts = row
        v = _BS_SET.get(key)
        txt = next((t for ov, t in opts if ov == v), str(v))
        return "%s:  %s" % (lab, txt)

    def _next(row):
        key, lab, opts = row
        v = _BS_SET.get(key)
        vals = [ov for ov, _t in opts]
        i = vals.index(v) if v in vals else -1
        _BS_SET[key] = vals[(i + 1) % len(vals)]
        if key == "fps":
            _bs_apply_fps()
        elif key in ("joy_size", "joy_alpha", "joy_pos", "left", "pcfull"):
            _bs_apply_touch()
        elif key == "vib" and _BS_SET["vib"]:
            _vib(60)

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
                for row, rc in rects:
                    if rc.collidepoint(p):
                        _next(row)
                if tst.collidepoint(p):
                    _vib(300, True)
                if bkr.collidepoint(p):
                    _bs_set_save()
                    _bk_screen(screen, font)
                    ui.enter()
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "설정", (cx, 48), 52, (255, 255, 255), center=True, shadow=False)
        ui.text(screen, "누를 때마다 다음 값으로 바뀌어요", (cx, 112), 26, (139, 149, 161), center=True, bold=False, shadow=False)
        ui.button(screen, back, "← 뒤로", "st_back", (52, 54, 66), size=30)
        for row, rc in rects:
            key = row[0]
            v = _BS_SET.get(key)
            on = v not in (False, 0, 0.0, "low") if key not in ("shake", "joy_size", "joy_alpha", "joy_pos", "fps") else True
            col = (49, 130, 246) if on else (52, 54, 66)
            ui.button(screen, rc, _label(row), "st_" + key, col, size=32)
        ui.button(screen, tst, "진동 테스트", "st_test", (0, 150, 100), size=30)
        ui.button(screen, bkr, "기록 백업", "st_bk", (150, 96, 40), size=30)
        ui.draw_toasts(screen)
        pygame.display.flip()
