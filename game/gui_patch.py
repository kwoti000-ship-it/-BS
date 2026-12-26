# 밤하늘 GUI: 옛 색으로 남아 있던 종료 확인창 · 선픽 동전 화면
rep('            overlay_bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)\n            overlay_bg.fill((23, 23, 28, 245))\n            screen.blit(overlay_bg, (0, 0))\n',
    '            screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))\n')
_a = src.index('                            screen.fill((0, 0, 0))\n                            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)\n                            dim.fill((0, 0, 0, 200))')
_b = src.index('                            pygame.display.flip()\n', _a)
src = src[:_a] + '''                            _yr, _nr = _quit_dialog(screen)
                            if c_ev.type == pygame.MOUSEBUTTONDOWN:
                                if _yr.collidepoint(c_ev.pos):
                                    yn_running, yn_yes = False, True
                                elif _nr.collidepoint(c_ev.pos):
                                    yn_running = False
''' + src[_b:]
rep("_REMATCH = [None]\n", '''def _quit_dialog(screen):
    """흰 라벤더 유리 카드 + 알약 버튼 둘. (종료, 취소) 사각형을 돌려준다"""
    screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))
    p = pygame.Rect(0, 0, 640, 300)
    p.center = (WIDTH // 2, HEIGHT // 2)
    screen.blit(GLASSUI.shadow(p.w, p.h, 40), (p.x - 22, p.y - 8))
    m = GLASSUI.rounded_mask(p.w, p.h, 40)
    card = GLASSUI._vgrad(p.w, p.h, (250, 247, 255, 250), (218, 208, 250, 250))
    card.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    screen.blit(card, p.topleft)
    f1 = _ui_font_big(40)
    t = f1.render("게임을 종료할까요?", True, (52, 40, 110))
    screen.blit(t, (p.centerx - t.get_width() // 2, p.y + 62))
    yr = pygame.Rect(p.x + 46, p.bottom - 116, 264, 76)
    nr = pygame.Rect(p.right - 310, p.bottom - 116, 264, 76)
    f2 = _ui_font_big(30)
    for r, col, lab in ((yr, (236, 90, 150), "종료  (Enter)"), (nr, (70, 140, 250), "취소  (ESC)")):
        GLASSUI.button(screen, r, col, lip=5)
        t = f2.render(lab, True, (255, 255, 255))
        screen.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
    return yr, nr


_REMATCH = [None]
''')

# ── 로비 배치 새로 짜기: 왼쪽 메뉴 · 가운데 캐릭터 · 오른쪽 대전 버튼 · 아래 모드 ──
rep("\ndef main():\n", '''
_MH = {"i": None, "t": 0.0}


def _menu_hero(screen, cx, fy, now):
    """메뉴 무대의 캐릭터: 9초마다 교체, 숨쉬기 → 가끔 공격 동작"""
    import random as _r
    H = _MH
    L = list(_HERO_FX)
    if H["i"] is None or now - H["t"] > 9.0:
        H["i"], H["t"] = _r.Random(int(now * 10)).randrange(len(L)), now
    a = L[H["i"] % len(L)]
    k = now - H["t"]
    if 4.2 < k < 5.0:
        pose = "_a0" if k < 4.45 else "_a1" if k < 4.7 else "_a2"
    else:
        pose = ("", "_i1", "_i2", "_i3")[int(k * 3.2) % 4]
    im = _anim(a, 300, False, pose)
    if im is None:
        return
    foot = _anim_load(a, 300)[1]
    rise = max(0.0, 1.0 - k / 0.35)                    # 등장: 아래에서 톡 올라옴
    x = cx - im.get_width() // 2
    if pose[:2] == "_a":
        x -= int(_ATK_LEAN[a][int(pose[2])] * 300 / 3.4)
    if k < 0.35:
        im = im.copy()
        im.set_alpha(int(255 * k / 0.35))
    screen.blit(im, (x, int(fy + 4 - foot + 40 * rise * rise)))
    f = _ui_font_big(28)
    t = f.render(_tl_name(a), True, (255, 255, 255))
    if t.get_width() > 420:
        t = pygame.transform.smoothscale(t, (420, t.get_height() * 420 // t.get_width()))
    r = pygame.Rect(0, 0, t.get_width() + 44, 42)
    r.center = (cx, fy + 34)
    pygame.draw.rect(screen, (34, 28, 84), r, border_radius=23)
    pygame.draw.rect(screen, _HERO_FX[a], r, 2, border_radius=23)
    screen.blit(t, (r.x + 22, r.centery - t.get_height() // 2))


_LB_SIDE = ["티어표", "리더보드", "패치노트", "설정"]
_LB_BIG = {"랭킹전": (0, 250), "온라인 1대1": (274, 190), "경쟁전": (488, 170)}


def _menu_rects():
    labs = [c[1] for c in _MENU_CARDS]
    bottom = [l for l in labs if l not in _LB_SIDE and l not in _LB_BIG and l != "내 전적"]
    bw = min(186, (WIDTH - 700) // max(1, len(bottom)))
    bx = 40 + (WIDTH - 600 - 40 - bw * len(bottom)) // 2
    out = []
    for l in labs:
        if l == "내 전적":
            out.append(pygame.Rect(36, 30, 470, 150))
        elif l in _LB_SIDE:
            st = min(158, (HEIGHT - 196 - 222) // max(1, len(_LB_SIDE)))
            out.append(pygame.Rect(36, 214 + _LB_SIDE.index(l) * st, 156, st - 6))
        elif l in _LB_BIG:
            y, h = _LB_BIG[l]
            out.append(pygame.Rect(WIDTH - 576, 338 + y, 530, h))
        else:
            out.append(pygame.Rect(bx + bottom.index(l) * bw, HEIGHT - 196, bw - 10, 172))
    return out


def _draw_main_menu(screen, two_players):
    import time as _t
    import math as _m
    import dynui as _dy
    import glassui as _g
    import rating as _rk
    ui = _MENU_UI[0]
    if ui is None or ui.W != WIDTH:
        ui = _MENU_UI[0] = _dy.DynUI(WIDTH, HEIGHT)
    ui.update_mouse()
    ui.background(screen)
    now = _t.time()
    icons = {"온라인 1대1": "online", "랭킹전": "trophy", "경쟁전": "swords", "1대1 듀얼": "swords", "기본 3v3": "team", "연습 모드": "target",
             "1대1 연습장": "dumbbell", "3인용": "three", "훈련장": "sandbag", "리더보드": "chart", "2P 토글": "pad", "설정": "gear",
             "패치노트": "doc", "티어표": "tier"}
    ui.text(screen, "유준스타즈", (WIDTH // 2, 36), 76, (255, 255, 255), center=True)
    # 가운데 캐릭터
    cx, fy = (192 + WIDTH - 576) // 2, HEIGHT - 260
    ring = ui._dot.get("stage")
    if ring is None:
        ring = ui._dot["stage"] = pygame.Surface((640, 150), pygame.SRCALPHA)
        for i in range(8):
            pygame.draw.ellipse(ring, (150, 130, 255, 16 + i * 7), (i * 30, i * 7, 640 - i * 60, 150 - i * 14))
        pygame.draw.ellipse(ring, (225, 214, 255, 200), (110, 34, 420, 84), 4)
    screen.blit(ring, (cx - 320, fy - 75))
    try:                                              # 내 티어 문장이 무대 위에 크게 떠 있다
        ti = _rk.tier_of(_rk.my_rating()) if _rk.placed() else -1
        _rk.draw_emblem(screen, cx, int(fy - 318 + _m.sin(now * 1.8) * 8), 150, ti, now)
    except Exception:
        pass
    try:                                              # 문장 앞에 3D 캐릭터가 번갈아 서서 살아 움직인다
        _menu_hero(screen, cx, fy, now)
    except Exception:
        pass
    for idx, ((k, lab, sub, col), r) in enumerate(zip(_MENU_CARDS, _menu_rects())):
        hv = ui._h(str(k), r)
        pt = now - ui.prs.get(str(k), -9)
        dn = int(8 * _m.sin(min(1.0, pt / 0.22) * _m.pi)) if pt < 0.22 else 0
        r = r.move(0, dn - int(3 * hv))
        if lab == "내 전적":
            screen.blit(_g.slab(r.w, r.h, (38, 36, 100), 190, 34, 0), r.topleft)
            try:
                rt = _rk.my_rating()
                placed = _rk.placed()
                _rk.draw_emblem(screen, r.x + 82, r.centery, 46, _rk.tier_of(rt) if placed else -1, now)
                name = _rk.tier_label(rt) if placed else "배치고사 %d/%d" % (_rk.load()["games"], _rk.PLACEMENT)
                line = "%d점" % rt if placed else "랭킹전 10판 후 티어 결정"
            except Exception:
                name, line = "내 전적", sub
            ui.text(screen, name, (r.x + 164, r.y + 34), 40, (255, 255, 255))
            ui.text(screen, line, (r.x + 164, r.y + 90), 25, (206, 200, 246), bold=False)
        elif lab in _LB_BIG:
            tint = {"랭킹전": (240, 92, 130), "온라인 1대1": (90, 110, 250), "경쟁전": (150, 92, 235)}[lab]
            screen.blit(_g.slab(r.w, r.h, tint, 236, 48, 6, glow=(255, 236, 255) if hv > 0.5 else None), r.topleft)
            d = min(108, r.h - 60)
            o = _g.orb(d, tint)
            screen.blit(o, o.get_rect(center=(r.x + 40 + d // 2, r.centery)))
            box = pygame.Rect(0, 0, int(d * 0.76), int(d * 0.76))
            box.center = (r.x + 40 + d // 2, r.centery)
            _dy._ic(screen, icons[lab], box, now)
            size = 66 if lab == "랭킹전" else 50
            ui.text(screen, lab, (r.x + 180, r.centery - size // 2 - 24), size, (255, 255, 255))
            ui.text(screen, sub, (r.x + 182, r.centery + size // 2 - 8), 24, (246, 236, 255), bold=False)
        else:
            d = 92 if lab in _LB_SIDE else 100
            c = (r.centerx, r.y + d // 2 + 6)
            if k == pygame.K_3:
                col = (60, 190, 120) if two_players else col
                lab = "2P " + ("ON" if two_players else "OFF")
            o = _g.orb(d, col[:3])
            screen.blit(o, o.get_rect(center=c))
            box = pygame.Rect(0, 0, int(d * 0.74), int(d * 0.74))
            box.center = c
            _dy._ic(screen, icons.get(lab, "pad"), box, now)
            ui.text(screen, lab, (r.centerx, r.y + d + 16), 28, (255, 255, 255), center=True)
    _draw_update_popup(screen, ui)
    ui.draw_toasts(screen)


def main():
''')

# ── 배경음 · 3D 캐릭터 · 도감(무브셋) · 미리 불러오기 ──
rep('def _quit_dialog(screen):', """_MUSIC = [None]


def _bs_music(name):
    \"\"\"배경음 바꾸기 (같은 곡이면 그대로)\"\"\"
    try:
        vol = max(0.0, min(1.0, _BS_SET.get("bgm", 0.35) * 0.8))
        if not pygame.mixer.get_init():
            pygame.mixer.init(48000, -16, 2, 512)
        if _MUSIC[0] != name:
            _MUSIC[0] = name
            here = os.path.dirname(os.path.abspath(__file__))
            pygame.mixer.music.load(os.path.join(here, "assets", "bgm", name + ".ogg"))
            pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(vol)
    except Exception as e:
        print("bgm fail", e)


_HERO_IMG = {}


def _hero(arch, h, flip=False):
    \"\"\"3D 로 렌더한 캐릭터 그림 (없으면 None)\"\"\"
    k = (arch, h, flip)
    if k not in _HERO_IMG:
        src = _HERO_IMG.get(arch)
        if src is None and arch not in _HERO_IMG:
            try:
                p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero", arch + ".png")
                src = pygame.image.load(p).convert_alpha()
                src = src.subsurface(src.get_bounding_rect(min_alpha=20)).copy()
            except Exception:
                src = None
            _HERO_IMG[arch] = src
        if src is None:
            return None
        im = pygame.transform.smoothscale(src, (max(1, src.get_width() * h // src.get_height()), h))
        _HERO_IMG[k] = pygame.transform.flip(im, True, False) if flip else im
    return _HERO_IMG[k]


_INFO = {}


def _move_info(arch):
    \"\"\"(이름, 역할, 체력, [(칸, 기술 이름, 종류, 쿨타임초)])\"\"\"
    if arch not in _INFO:
        st = random.getstate()
        try:
            w = _INFO.get("_w")
            if w is None:
                w = _INFO["_w"] = World(pygame.display.get_surface(), pygame.font.Font(None, 20), mode="knockout", two_players=True)
            p = w.create_player(arch, 0, vec2(300, 500), arch, is_human=True)
            names = BRAWLER_SKILL_NAMES.get(arch, {})
            kinds = dict(zip(("Q", "E"), _BS_MAN.get(arch, ())))
            ko = {"shot": "사격", "move": "이동", "shield": "방어", "attack": "공격", "invis": "은신", "buff": "강화", "heal": "회복",
                  "aoe": "범위", "trap": "설치", "cc": "군중 제어", "pull": "끌어오기", "summon": "소환", "stun": "기절", "blink": "순간이동", "ult": "필살"}
            rows = []
            for slot, attr in (("Q", "skill_q"), ("E", "skill_e"), ("DASH", "skill")):
                if slot not in names:
                    continue
                sk = getattr(p, attr, None) or (getattr(p, "blink", None) if slot == "DASH" else None)
                cd = getattr(sk, "cooldown", getattr(sk, "cd", None))
                rows.append((slot, names[slot], "이동" if slot == "DASH" else ko.get(kinds.get(slot), "기술"), cd))
            role = {"rng": "원거리", "mel": "근접", "sup": "탱/서폿"}[_PK_ROLE.get(ARCHETYPE_ROLE.get(arch, ""), "rng")]
            _INFO[arch] = (_tl_name(arch), role, int(getattr(p, "max_hp", 0)), rows)
        except Exception as e:
            print("info fail", arch, e)
            _INFO[arch] = (_tl_name(arch), "", 0, [(k, v, "", None) for k, v in BRAWLER_SKILL_NAMES.get(arch, {}).items()])
        finally:
            random.setstate(st)
    return _INFO[arch]


def _moveset_popup(screen, arch):
    \"\"\"무브셋 카드. 아무 데나 누르면 닫힘\"\"\"
    name, role, hp, rows = _move_info(arch)
    ui = _ui_for_screen()
    bg = screen.copy()
    shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    shade.fill((8, 6, 30, 190))
    bg.blit(shade, (0, 0))
    p = pygame.Rect(0, 0, 1180, 680)
    p.center = (WIDTH // 2, HEIGHT // 2)
    clk = pygame.time.Clock()
    pygame.event.clear()
    while True:
        clk.tick(30)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return
            if ev.type == pygame.MOUSEBUTTONDOWN or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN)):
                return
        screen.blit(bg, (0, 0))
        GLASSUI.panel(screen, p, (48, 44, 120), 236, 44, 0, glow=(196, 182, 255), sh=False)
        im = _hero(arch, 420)
        if im is not None:
            screen.blit(im, im.get_rect(center=(p.x + 230, p.centery + 20)))
        else:
            o = GLASSUI.orb(220, (130, 110, 255))
            screen.blit(o, o.get_rect(center=(p.x + 230, p.centery)))
            ui.text(screen, name[:1], (p.x + 230, p.centery - 70), 110, (255, 255, 255), center=True)
        x = p.x + 460
        ui.text(screen, name, (x, p.y + 46), 56, (255, 255, 255))
        ui.text(screen, "%s · 체력 %d" % (role, hp) if hp else role, (x + 2, p.y + 128), 28, (206, 200, 246), bold=False)
        for i, (slot, nm, kind, cd) in enumerate(rows):
            r = pygame.Rect(x, p.y + 196 + i * 138, p.right - x - 40, 118)
            screen.blit(GLASSUI.slab(r.w, r.h, (38, 36, 100), 200, 26, 0), r.topleft)
            col = {"Q": (90, 140, 255), "E": (190, 100, 250), "DASH": (240, 100, 150)}[slot]
            o = GLASSUI.orb(74, col)
            screen.blit(o, o.get_rect(center=(r.x + 62, r.centery)))
            ui.text(screen, "이동" if slot == "DASH" else slot, (r.x + 62, r.centery - 18), 28, (255, 255, 255), center=True)
            ui.text(screen, nm, (r.x + 126, r.y + 20), 34, (255, 255, 255))
            ui.text(screen, kind + ("" if not cd else " · 쿨타임 %g초" % round(cd, 1)), (r.x + 128, r.y + 70), 25, (206, 200, 246), bold=False)
        ui.text(screen, "아무 데나 누르면 닫혀요", (p.centerx, p.bottom - 44), 22, (170, 164, 214), center=True, bold=False)
        pygame.display.flip()


def _dex_screen(screen, font):
    while True:
        a = _bs_pick(screen, "도감", "브롤러를 누르면 무브셋을 볼 수 있어요")
        if a is None:
            return
        _moveset_popup(screen, a)


def _quit_dialog(screen):""")
# 메뉴: 도감 버튼 + 음악
rep('_LB_SIDE = ["티어표", "리더보드", "패치노트", "설정"]', '_LB_SIDE = ["티어표", "도감", "리더보드", "패치노트", "설정"]')
rep('    ui.update_mouse()\n    ui.background(screen)\n    now = _t.time()\n', '    _bs_music("menu")\n    ui.update_mouse()\n    ui.background(screen)\n    now = _t.time()\n')
rep('d = 92 if lab in _LB_SIDE else 100', 'd = 80 if lab in _LB_SIDE else 100')
rep('"패치노트": "doc", "티어표": "tier"}', '"패치노트": "doc", "티어표": "tier", "도감": "card"}')
rep('    (pygame.K_r, "랭킹전",', '    (pygame.K_b, "도감", "무브셋 보기", (90, 170, 230)),\n    (pygame.K_r, "랭킹전",')
rep("                    elif event.key == pygame.K_3:\n                        pass\n",
    "                    elif event.key == pygame.K_b:\n                        _dex_screen(screen, font)\n                    elif event.key == pygame.K_3:\n                        pass\n")
# 전투 음악
rep("                _gc.freeze()\n", "                _gc.freeze()\n                _bs_music(\"battle\")\n")
# 설정에 소리 크기
rep("_SET_ROWS", "_SET_ROWS", src.count("_SET_ROWS"))
rep("def _bs_settings_screen(screen, font):\n    ui = _ui_for_screen()", """_SOUND_OPTS = [(0.0, "끔"), (0.35, "작게"), (0.7, "보통"), (1.0, "크게")]
_SET_ROWS = [("sfx", "효과음", _SOUND_OPTS), ("bgm", "배경음", _SOUND_OPTS)] + list(_SET_ROWS)


def _bs_settings_screen(screen, font):
    ui = _ui_for_screen()""")
rep('        if key == "fps":\n            _bs_apply_fps()', '        if key == "bgm":\n            _bs_music(_MUSIC[0] or "menu")\n        elif key == "fps":\n            _bs_apply_fps()')
# 픽 화면: 카드 오른쪽 아래 ⓘ → 무브셋
rep("""                    for r, a in rects:
                        if r.collidepoint(scr.tap):
                            picked, pick_t = a, _t.time()""", """                    for r, a in rects:
                        if r.collidepoint(scr.tap):
                            if scr.tap[0] > r.right - 70 and scr.tap[1] > r.bottom - 60:
                                _moveset_popup(screen, a)
                            else:
                                picked, pick_t = a, _t.time()""")
rep("""            screen.blit(f_rl.render(rl, True, (139, 149, 161)), (rr.x + 18, rr.y + 70))
""", """            screen.blit(f_rl.render(rl, True, (196, 188, 240)), (rr.x + 18, rr.y + 70))
            pygame.draw.circle(screen, (214, 204, 255), (rr.right - 28, rr.bottom - 26), 16, 2)
            _it = f_rl.render("i", True, (255, 255, 255))
            screen.blit(_it, _it.get_rect(center=(rr.right - 28, rr.bottom - 27)))
            _pim = _hero(a, 96)
            if _pim is not None:
                screen.blit(_pim, _pim.get_rect(midright=(rr.right - 46, rr.centery)))
""")
# 게임 속 캐릭터를 3D 로 (체력바 · 이름 · 상태 효과는 그대로, 몸만 덮어 그림)
rep("\ndef main():\n", """
_P_draw_flat = Player.draw


def _bs_draw_3d(self, surf):
    if getattr(self, "_portrait", False):
        big = _hero(self.archetype, 320)
        if big is not None:
            surf.blit(big, big.get_rect(center=(int(self.pos.x), int(self.pos.y))))
            return
    _P_draw_flat(self, surf)
    try:
        now = self.world.time
        if not self.alive or now < getattr(self, "bs_stealth_until", 0.0):
            return
        d = getattr(self, "_aim_d", None) or self.vel
        if d.x < -0.2:
            self._face_l = True
        elif d.x > 0.2:
            self._face_l = False
        im = _hero(self.archetype, max(24, int(self.radius * 3.6)), getattr(self, "_face_l", self.team == 1))
        if im is not None:
            surf.blit(im, im.get_rect(midbottom=(int(self.pos.x), int(self.pos.y + self.radius * 1.5))))
    except Exception:
        pass


Player.draw = _bs_draw_3d


def main():
""")
# 로딩 때 소리 · 그림을 미리 만들어 첫 사용 때 끊기지 않게
rep("    def _warm_ui():\n", """    def _warm_media():
        try:
            _sd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sfx")
            for _fn in sorted(os.listdir(_sd)):
                _n, _v = _fn[:-4].rsplit("_", 1)
                _sfx_get(_n, int(_v))
            import rating as _rw
            _tmp = pygame.Surface((300, 300), pygame.SRCALPHA)
            for _i in range(-1, 12):
                _rw.draw_emblem(_tmp, 150, 150, 46, _i, 0.0)
            for _a in BRAWLER_TYPES:
                _hero(_a, 96)
            GLASSUI.backdrop(WIDTH, HEIGHT)
        except Exception as _e:
            print("warm fail", _e)

    def _warm_ui():
        _warm_media()
""")
rep('                    if is_temp:\n                        tf = pygame.font.SysFont("malgungothic", 34, bold=True)',
    '                    if is_temp:\n                        _CP_SEL[0] = arch_name\n                        tf = pygame.font.SysFont("malgungothic", 34, bold=True)')
_a = src.index("def select_competitive_lineups(")
_b = src.index("\ndef select_competitive_loadouts(")
_f = src[_a:_b]
_i = _f.rindex("pygame.display.flip()")
_ind = _f[_f.rindex("\n", 0, _i) + 1:_i]
_f = _f[:_i] + "_cp_strip(screen)\n" + _ind + _f[_i:]
src = src[:_a] + _f + src[_b:]
rep("\ndef main():\n", '''
_CP_SEL = [None]


def _cp_strip(screen):
    if _CP_SEL[0] is None:
        return
    name, role, hp, rows = _move_info(_CP_SEL[0])
    r = pygame.Rect(60, HEIGHT - 66, WIDTH - 120, 60)
    screen.blit(GLASSUI.slab(r.w, r.h, (48, 44, 120), 232, 30, 0), r.topleft)
    s = "%s (%s%s)    " % (name, role, " · 체력 %d" % hp if hp else "") + "    ".join(
        "%s %s%s" % ("이동" if a == "DASH" else a, n, "" if not cd else " %g초" % round(cd, 1)) for a, n, k, cd in rows)
    t = _ui_font_big(26).render(s, True, (255, 255, 255))
    if t.get_width() > r.w - 40:
        t = pygame.transform.smoothscale(t, (r.w - 40, t.get_height() * (r.w - 40) // t.get_width()))
    screen.blit(t, t.get_rect(center=r.center))


def main():
''')

# 경쟁전 픽 카드에도 3D 캐릭터
rep('                else:\n                    name_col = (255, 255, 255) if (is_hover or is_temp) else (215, 215, 225)\n',
    '                else:\n                    name_col = (255, 255, 255) if (is_hover or is_temp) else (215, 215, 225)\n'
    '                    _ch = _hero(arch_name, min(120, int(cell_h * 0.42)))\n'
    '                    if _ch is not None:\n'
    '                        screen.blit(_ch, _ch.get_rect(midtop=(card_rect.centerx + cell_w // 6, card_rect.y + 6)))\n')

# 애니메이션 · 이펙트
rep("\ndef main():\n", "\n" + open("anim_code.py", encoding="utf-8").read() + "def main():\n")

# 3D 캐릭터는 옛 2D 몸체를 그리지 않음 (버프 고리 · 상태 효과는 그대로)
rep("        leg_rect = pygame.Rect(cx-self.radius+4, cy+torso_h//2-2",
    "        _keep_surf = char_surf\n        if self.archetype in _HERO_FX:\n            char_surf = _NOBODY\n        leg_rect = pygame.Rect(cx-self.radius+4, cy+torso_h//2-2")
rep("        arch_color = (200,200,200)\n        if self.archetype == \"tank\":",
    "        char_surf = _keep_surf\n        arch_color = (200,200,200)\n        if self.archetype == \"tank\":")
rep("        if not (getattr(self, '_portrait', False) and arch_color == (200, 200, 200)):\n",
    "        if self.archetype not in _HERO_FX and not (getattr(self, '_portrait', False) and arch_color == (200, 200, 200)):\n")
rep("\ndef main():\n", "\n_NOBODY = pygame.Surface((1, 1), pygame.SRCALPHA)\n\n\ndef main():\n")

# 3D 캐릭터는 몸 중심이 실제 위치: 체력바는 머리 위, 이름은 발 아래
rep("        by = self.pos.y - self.radius - 20\n",
    "        by = self.pos.y - self.radius - 20\n        if self.archetype in _HERO_FX:\n            by = self.pos.y - self.radius * 1.75 - 10\n")
rep("        ly = self.pos.y + self.radius + 2\n",
    "        ly = self.pos.y + self.radius + 2\n        if self.archetype in _HERO_FX:\n            ly = self.pos.y + self.radius * 1.6 + 2\n")


# ===== 수동 평타 =====
rep("            if aim.length_squared() > 0 and not (h.archetype == 'slasher' and self.time < getattr(h, 'bs_stealth_until', 0.0)):\n                h.fire(self.time, aim)\n",
    "            _manual_fire(self, h, aim)\n")
rep("\ndef main():\n", """
def _fire_code(world, h):
    fi = getattr(world, "_fire_in", None)
    if getattr(world, "_online", False) and fi is not None:
        return fi.get(getattr(h, "control", None), 0)
    c = getattr(h, "control", None)
    if c == "wasd" and TOUCHUI is not None:
        return TOUCHUI.fire_code((h.pos.x, h.pos.y))
    keys = pygame.key.get_pressed()
    if c == "arrows":
        return 1 if keys[pygame.K_RCTRL] else 0
    if c == "gvbn":
        return 1 if keys[pygame.K_h] else 0
    return 0


def _manual_fire(world, h, auto_aim):
    \"\"\"누를 때만 평타. 연사 간격·탄환·피해는 fire() 그대로. 쿨타임 중에 누른 탭은 잠깐 기억.\"\"\"
    t = world.time
    code = _fire_code(world, h)
    if getattr(world, "yb", None) is not None and world.yb["own"] is h and _yb_on(world):
        h._fire_req = None
        if code and getattr(h, "control", None) != "wasd" and not getattr(h, "_yb_kp", 1):      # 같은 자리 2P·3P 키보드: 새로 눌렀을 때만 슛
            _yb_human_shot(world, h, code)
        h._yb_kp = code
        return
    h._yb_kp = code
    if code:
        h._fire_req = (code, t + 0.22)
    req = getattr(h, "_fire_req", None)
    if req is None or t > req[1]:
        return
    if h.archetype == "slasher" and t < getattr(h, "bs_stealth_until", 0.0):
        return
    code = req[0]
    if code == 1:
        aim = auto_aim
        if aim.length_squared() == 0:                      # 적이 없으면 바라보는 쪽으로
            aim = vec2(getattr(h, "vel", (0, 0)))
            if aim.length_squared() < 1:
                aim = vec2(-1 if h.team == 1 else 1, 0)
    else:
        dx, dy = TOUCHUI.code_dir(code)
        aim = vec2(dx, dy)
        reach = float(getattr(h, "range", 400) or 0)
        if reach <= 230:                                   # 근접: 겨눈 쪽 25도 안의 가까운 적에게 살짝 붙음
            best = None
            for e in world.players:
                if e.alive and e.team != h.team:
                    d = e.pos - h.pos
                    n = d.length()
                    if 0 < n <= reach + e.radius and d.dot(aim) / n > 0.906 and (best is None or n < best[0]):
                        best = (n, d)
            if best is not None:
                aim = best[1]
        aim = aim * 100.0
    before = h.next_fire
    h.fire(t, aim)
    if h.next_fire != before:
        h._fire_req = None


def main():
""")

rep("            if use_q_key:\n                h.cast_skill_q(self.time, skill_dir)\n",
    "            if use_q_key and getattr(h, 'control', None) == 'wasd' and not getattr(self, '_online', False) and _real_key(q_key):\n                use_q_key = False          # 내 키보드는 뗄 때 발동 (_manual_cast)\n            if pressed_e and getattr(h, 'control', None) == 'wasd' and not getattr(self, '_online', False) and _real_key(e_key):\n                pressed_e = False\n            _manual_cast(self, h, skill_dir)\n            if use_q_key:\n                h.cast_skill_q(self.time, skill_dir)\n")

# 적과 완전히 겹친 상태에서 밀치기 방향 계산 시 죽던 문제
src = src.replace("p.knockback_dir = (p.pos - user.pos).normalize()\n",
                  "p.knockback_dir = (p.pos - user.pos).normalize() if (p.pos - user.pos).length_squared() > 0 else vec2(1, 0)\n")
