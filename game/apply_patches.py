# -*- coding: utf-8 -*-
"""brawl_orig.py -> brawl.py (안드로이드/온라인 패치). 각 패치는 정확히 1곳에만 매칭돼야 한다."""
import sys
src = open("brawl_orig.py", encoding="utf-8").read()

def rep(old, new, count=1):
    global src
    n = src.count(old)
    assert n == count, "패치 앵커 불일치(%d): %r" % (n, old[:70])
    src = src.replace(old, new)

# 1) 임포트: touchui / netplay (없으면 무시)
rep("import colorsys\nimport pygame\n",
    "import colorsys\nimport pygame\n"
    "try:\n    import touchui as TOUCHUI\nexcept Exception:\n    class TOUCHUI:\n        in_match = False\n        ANDROID = False\n"
    "        @staticmethod\n        def data_dir():\n            return os.path.dirname(os.path.abspath(__file__))\n"
    "try:\n    import netplay as NETPLAY\nexcept Exception:\n    NETPLAY = None\n"
    "def _CN():\n    return getattr(NETPLAY, 'COMP', None) if NETPLAY else None\n")

# 2) 저장 경로 + FPS
rep("BASE_DIR = os.path.dirname(os.path.abspath(__file__))\n",
    "BASE_DIR = TOUCHUI.data_dir()\n")
rep('FPS = float("inf")\n', 'FPS = 60 if TOUCHUI.ANDROID else float("inf")\n')

# 3) 로비: 터치로 행 탭 -> 숫자키, 'O' 온라인 듀얼
rep("                    pygame.quit(); return\n                if event.type == pygame.KEYDOWN:\n                    if event.key == pygame.K_ESCAPE:\n                        # 로비 ESC",
    "                    pygame.quit(); return\n"
    "                if event.type == pygame.MOUSEBUTTONDOWN and getattr(event, 'button', 1) == 1:\n"
    "                    _lk = _lobby_hit(event.pos)\n"
    "                    if _lk is not None:\n"
    "                        event = pygame.event.Event(pygame.KEYDOWN, key=_lk, mod=0, unicode='', scancode=0)\n"
    "                if event.type == pygame.KEYDOWN:\n                    if event.key == pygame.K_ESCAPE:\n                        # 로비 ESC")
rep("                    elif event.key == pygame.K_9:\n                        # 9번: 훈련장 모드\n",
    "                    elif event.key == pygame.K_o and NETPLAY is not None:\n"
    "                        mode = \"online_duel\"; selecting = False\n"
    "                    elif event.key == pygame.K_9:\n                        # 9번: 훈련장 모드\n")
rep('''                "[9] 훈련장 모드 (DPS 측정 + HP 1000만 샌드백)"
            ]
            screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 190))
            for i, opt_str in enumerate(opts):
                col = (255, 200, 80) if (i == 0) else ((255, 255, 100) if (i in (7, 8, 9)) else (200, 200, 200))
                txt = font.render(opt_str, True, col)
                screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 130 + i*30))''',
'''                "[9] 훈련장 모드 (DPS 측정 + HP 1000만 샌드백)",
                "[O] ★ 온라인 1대1 듀얼 (방코드 · 서버 없이)"
            ]
            _draw_main_menu(screen, two_players)''')
# 로비 헬퍼 함수 (main 바로 위)
rep("def main():\n    pygame.init()\n",
'''LOBBY_Y0 = 190
LOBBY_ROW = 70
_LOBBY_KEYS = [pygame.K_0, pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5,
               pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_o]
_LOBBY_FONTS = {}


def _lobby_font(size):
    f = _LOBBY_FONTS.get(size)
    if f is None:
        f = pygame.font.SysFont("malgungothic", size, bold=True)
        _LOBBY_FONTS[size] = f
    return f


_MENU_CARDS = [
    (pygame.K_o, "온라인 1대1", "방 만들기 · 방 목록 · 코드 참가", (70, 90, 235)),
    (pygame.K_7, "경쟁전", "룰렛 · 3:3 픽/밴", (200, 80, 90)),
    (pygame.K_4, "1대1 듀얼", "평지 일대일", (60, 150, 110)),
    (pygame.K_1, "기본 3v3", "기본 지형", (60, 120, 190)),
    (pygame.K_2, "연습 모드", "벽/부쉬 없음 3v3", (80, 130, 150)),
    (pygame.K_5, "1대1 연습장", "캐릭터 선택", (110, 100, 190)),
    (pygame.K_8, "3인용", "녹아웃·젬그랩·하이스트", (170, 110, 60)),
    (pygame.K_9, "훈련장", "DPS 측정 샌드백", (120, 120, 130)),
    (pygame.K_0, "리더보드", "통계 · 최근 30경기", (190, 150, 50)),
    (pygame.K_3, "2P 토글", "", (90, 100, 150)),
    (pygame.K_6, "설정", "점멸 키 배치", (90, 90, 110)),
]
_MENU_UI = [None]


def _menu_rects():
    cw, ch, gap = 440, 210, 24
    x0 = (WIDTH - (cw * 4 + gap * 3)) // 2
    out = []
    for i in range(len(_MENU_CARDS)):
        r, c = divmod(i, 4)
        out.append(pygame.Rect(x0 + c * (cw + gap), 215 + r * (ch + gap), cw, ch))
    return out


def _lobby_hit(pos):
    for (k, _l, _s, _c), r in zip(_MENU_CARDS, _menu_rects()):
        if r.collidepoint(pos):
            ui = _MENU_UI[0]
            if ui is not None:
                ui.press(str(k))
            return k
    return None


def _draw_main_menu(screen, two_players):
    import dynui as _dy
    ui = _MENU_UI[0]
    if ui is None or ui.W != WIDTH:
        ui = _MENU_UI[0] = _dy.DynUI(WIDTH, HEIGHT)
    ui.update_mouse()
    ui.background(screen)
    ui.title(screen, "BS 유준스타즈", (WIDTH // 2, 56), 84)
    ui.text(screen, "모드를 선택하세요", (WIDTH // 2, 150), 34, (170, 190, 235), center=True, bold=False)
    for (k, lab, sub, col), r in zip(_MENU_CARDS, _menu_rects()):
        if k == pygame.K_3:
            sub = "현재: " + ("ON" if two_players else "OFF")
            col = (60, 150, 90) if two_players else col
        ui.button(screen, r, lab, str(k), col, size=44, sub=sub)
    ui.draw_toasts(screen)


def main():
    pygame.init()
''')

# 4) 바깥 루프 시작: 매치 플래그 해제
rep('    while True:\n        mode = "default"\n        two_players = False\n',
    '    while True:\n        TOUCHUI.in_match = False\n        _rm = _REMATCH[0]\n        _REMATCH[0] = None\n        mode = "default"\n        two_players = False\n')
rep("        while selecting:\n            dt = clock.tick(FPS) / 1000.0\n            for event in pygame.event.get():\n                if event.type == pygame.QUIT:\n",
    "        if _rm is not None:\n            mode = \"online_duel\"; selecting = False\n"
    "        while selecting:\n            dt = clock.tick(FPS) / 1000.0\n            for event in pygame.event.get():\n                if event.type == pygame.QUIT:\n")
rep("def main():\n    pygame.init()\n", "_REMATCH = [None]\n\n\ndef main():\n    pygame.init()\n")

# 5) 온라인 로비 진입
rep("        # 3P 모드이면 selected_map_data를 평지맵으로 유지, 아니면 초기화\n",
'''        online_sess = None
        if mode == "online_duel":
            online_sess = NETPLAY.lobby(screen, font, sess_in=_rm)
            if online_sess is None:
                continue
            mode = ("competitive" if online_sess.comp else "duel") if online_sess.n == 2 else "online3p"
        # 3P 모드이면 selected_map_data를 평지맵으로 유지, 아니면 초기화
''')
# 6) 듀얼 랜덤 추첨 직전에 공유 시드
rep('        if mode == "duel":\n            # 4번 모드: 랜덤 브롤러 3명',
    '        if online_sess is not None:\n            random.seed(online_sess.seed)\n'
    '            if mode == "online3p":\n'
    '                is_3p = True\n'
    '                mode = random.choice(["knockout", "gemgrab", "heist", "hotzone"])\n'
    '                selected_map_data = generate_empty_map()\n'
    '                competitive_lineups = None\n                competitive_loadouts = None\n'
    '                duel_mode = None\n                duel_map_data = None\n                practice_pair = None\n'
    '        if mode == "duel":\n            # 4번 모드: 랜덤 브롤러 3명')

# 7) 매치 루프: 플래그 + 온라인 프레임
rep("            running = True\n            back_to_menu = False\n            while running:\n                dt = clock.tick(FPS) / 1000.0\n",
'''            running = True
            back_to_menu = False
            TOUCHUI.in_match = True
            while running:
                if online_sess is not None:
                    if NETPLAY.run_frame(online_sess, world, screen, font, clock) != "run":
                        back_to_menu = True
                        running = False
                    continue
                dt = clock.tick(FPS) / 1000.0
''')
rep("            # 메뉴로 돌아가기 직전, 매치가 정상 종료된 경우 실제 플레이 데이터 기록\n            if back_to_menu:\n",
    "            TOUCHUI.in_match = False\n            if back_to_menu and online_sess is not None:\n                if getattr(online_sess, 'rematch_ok', False):\n                    online_sess.rematch_ok = False\n                    _REMATCH[0] = online_sess\n                continue\n"
    "            # 메뉴로 돌아가기 직전, 매치가 정상 종료된 경우 실제 플레이 데이터 기록\n            if back_to_menu:\n")


# 5b) 경쟁전 온라인: 픽/밴 실시간 동기화
rep("    def commit_selection(arch, cpos=None, fx_t=1.0):\n        nonlocal temp_select_idx, phase, current_picker, choosing\n        if arch in unavailable:\n            return\n        if temp_select_idx == idx:\n            temp_select_idx = None\n",
    "    def commit_selection(arch, cpos=None, fx_t=1.0, _remote=False):\n        nonlocal temp_select_idx, phase, current_picker, choosing\n        if arch in unavailable:\n            return\n"
    "        _cn = _CN()\n"
    "        if _cn is not None and not _remote and not _cn.my_turn(phase, current_picker):\n            temp_select_idx = None\n            return\n"
    "        if temp_select_idx == idx:\n            temp_select_idx = None\n"
    "            if _cn is not None and not _remote:\n                _cn.send_pick(arch)\n")
rep("    first_picker = random.randint(0, 1)\n    coin_result_show = 0.0\n",
    "    first_picker = _CN().first_picker if _CN() is not None else random.randint(0, 1)\n    coin_result_show = 0.0\n")
rep("        # 드래프터 추천 (프레임마다 계산, DB는 캐시됨)\n",
    "        _cn = _CN()\n"
    "        if _cn is not None:\n"
    "            if _cn.dead():\n                return None\n"
    "            _cn.keepalive()\n"
    "            for _ra in _cn.pop_picks():\n"
    "                _sv = idx\n                idx = -5\n                temp_select_idx = -5\n"
    "                commit_selection(_ra, fx_t=(0.8 if phase < 3 else 0.9), _remote=True)\n                idx = _sv\n                temp_select_idx = None\n"
    "                all_bans = p1_bans + p2_bans\n                all_picks = p1_picks + p2_picks\n                unavailable = all_bans + all_picks\n"
    "        # 드래프터 추천 (프레임마다 계산, DB는 캐시됨)\n")
rep("    for team in (0, 1):\n        for slot_idx, arch in enumerate(competitive_lineups[team]):\n            plan.append((team, slot_idx, arch))\n            loadouts[team].append(default_loadout_for_brawler(arch))\n",
    "    for team in (0, 1):\n        for slot_idx, arch in enumerate(competitive_lineups[team]):\n"
    "            if _CN() is None or team == _CN().my_team:\n                plan.append((team, slot_idx, arch))\n            loadouts[team].append(default_loadout_for_brawler(arch))\n")
rep("                roster_rects.append((cursor, entry_rect))\n                cursor += 1\n",
    "                if _CN() is None or team_id == _CN().my_team:\n                    roster_rects.append((cursor, entry_rect))\n                    cursor += 1\n")
rep("                roster_rects.append((cursor, entry_rect))\n                fill = (54, 64, 90)\n",
    "                _mine = (_CN() is None) or team_id == _CN().my_team\n"
    "                if _mine:\n                    roster_rects.append((cursor, entry_rect))\n"
    "                _cur_save = cursor\n                if not _mine:\n                    cursor = 9999\n"
    "                fill = (54, 64, 90)\n")
rep("                cursor += 1\n\n        pygame.draw.rect(screen, (22, 26, 36), main_panel, border_radius=14)\n",
    "                cursor = (cursor + 1) if _mine else _cur_save\n\n        pygame.draw.rect(screen, (22, 26, 36), main_panel, border_radius=14)\n")
# 5c) 경쟁전 온라인 분기
rep("            comp_mode, comp_map_name, comp_map_data = play_roulette_animation(screen, font)\n            competitive_lineups = select_competitive_lineups(screen, font, comp_mode, comp_map_name, comp_map_data)\n            if competitive_lineups is None: continue\n            competitive_loadouts = select_competitive_loadouts(screen, font, competitive_lineups)\n            if competitive_loadouts is None: continue\n            two_players = True\n",
    "            if online_sess is not None:\n                random.seed(online_sess.seed)\n                NETPLAY.COMP = NETPLAY.CompNet(online_sess)\n"
    "            comp_mode, comp_map_name, comp_map_data = play_roulette_animation(screen, font)\n            competitive_lineups = select_competitive_lineups(screen, font, comp_mode, comp_map_name, comp_map_data)\n"
    "            if competitive_lineups is None:\n                if online_sess is not None:\n                    online_sess.close(); NETPLAY.COMP = None\n                continue\n"
    "            competitive_loadouts = select_competitive_loadouts(screen, font, competitive_lineups)\n"
    "            if competitive_loadouts is not None and online_sess is not None:\n                competitive_loadouts = NETPLAY.COMP.exchange_loadouts(screen, font, competitive_loadouts)\n"
    "            if competitive_loadouts is None:\n                if online_sess is not None:\n                    online_sess.close(); NETPLAY.COMP = None\n                continue\n"
    "            if online_sess is not None:\n                NETPLAY.COMP = None\n                random.seed(online_sess.seed ^ 0xA5A5)\n"
    "            two_players = True\n")

# 오프라인 1대1 종료: 체스 레이팅 감성 결과 화면 (미반영 연습전)
rep('                if world.is_duel_mode and world.state == "match_over":\n                    back_to_menu = True\n                    running = False\n',
    '                if world.is_duel_mode and world.state == "match_over":\n'
    '                    try:\n'
    '                        import rating as _rt\n'
    '                        _mw = getattr(world, "match_winner", None)\n'
    '                        _rs = 0.5 if _mw in (None, -1) else (1.0 if _mw == 0 else 0.0)\n'
    '                        screen.fill((0, 0, 0)); world.draw()\n'
    '                        _rt.show_blocking(screen, _rt.apply(_rs, None, False))\n'
    '                    except Exception:\n'
    '                        pass\n'
    '                    back_to_menu = True\n                    running = False\n')


# 로드아웃 선택 화면 제거: 스타파워/가젯/기어 전부 랜덤
rep("            competitive_loadouts = select_competitive_loadouts(screen, font, competitive_lineups)\n",
    "            competitive_loadouts = {_t: [random_loadout_for_brawler(_a) for _a in competitive_lineups[_t]] for _t in (0, 1)}\n")

rep("            radius = int((0.8 - t) * 200 + 30)\n", "            radius = max(3, int((0.8 - t) * 200 + 30))\n")
rep("            radius = int((0.9 - t) * 180 + 25)\n", "            radius = max(3, int((0.9 - t) * 180 + 25))\n")


# 11) 모바일: 내 캐릭터 따라가는 카메라 + 큰 하단 HUD
rep("    def draw(self):\n        # 내부 버퍼를 먼저 클리어 (흔들림 오프셋으로 인한 미노출 영역 잔상 방지)\n",
'''    CAM_ZOOM = 1.5
    HUD_ZOOM = 1.6

    def _cam_target(self):
        if self.is_3p:
            return None
        ctrl = getattr(self, "cam_control", None)
        if ctrl is None:
            if self.two_players or self.is_training and False:
                return None
            ctrl = "wasd"
        best = None
        for p in self.players:
            if getattr(p, "control", None) == ctrl and p.alive and p.archetype != "heist_safe":
                best = p
        if best is not None:
            self._cam_last = vec2(best.pos.x, best.pos.y)
            return self._cam_last
        return getattr(self, "_cam_last", None)

    def _cam_view(self, target):
        Z = self.CAM_ZOOM
        vw, vh = int(WIDTH / Z), int(HEIGHT / Z)
        c = getattr(self, "_cam_c", None)
        if c is None:
            c = vec2(target.x, target.y)
        else:
            c = c + (target - c) * 0.22
        self._cam_c = c
        x = int(max(0, min(WIDTH - vw, c.x - vw / 2)))
        y = int(max(0, min(HEIGHT - vh, c.y - vh / 2)))
        self._cam_rect = pygame.Rect(x, y, vw, vh)
        self._cam_buf.set_clip(self._cam_rect)

    def _cam_apply(self, target):
        # world 버퍼(self._cam_buf)의 보이는 부분만 확대해서 실제 화면에 그린다
        self._cam_buf.set_clip(None)
        src = self._cam_buf.subsurface(self._cam_rect)
        dst = self._real_screen
        if dst.get_size() == (WIDTH, HEIGHT):
            pygame.transform.scale(src, (WIDTH, HEIGHT), dst)
        else:
            dst.blit(pygame.transform.scale(src, (WIDTH, HEIGHT)), (0, 0))
        self.screen = self._real_screen

    def _hud_strip_rect(self):
        hw = 450 if self.is_3p else 300
        return pygame.Rect(WIDTH // 2 - hw, HEIGHT - 150, hw * 2, 150)

    def _hud_strip_zoom(self):
        r = self._hud_strip_rect()
        Z = self.HUD_ZOOM
        sw, sh = int(r.w * Z), int(r.h * Z)
        big = pygame.transform.scale(self.screen.subsurface(r).copy(), (sw, sh))
        self.screen.blit(big, (WIDTH // 2 - sw // 2, HEIGHT - sh))

    def draw(self):
        # 내부 버퍼를 먼저 클리어 (흔들림 오프셋으로 인한 미노출 영역 잔상 방지)
''')
rep("        self.grid.draw(self.screen)\n        self.draw_cheater_walls()\n",
'''        _camT = self._cam_target() if TOUCHUI.ANDROID else None
        self._cam_on = _camT is not None
        if _camT is not None:
            if getattr(self, "_cam_buf", None) is None:
                self._cam_buf = pygame.Surface((WIDTH, HEIGHT)).convert()
            self.screen = self._cam_buf
            self._cam_view(_camT)
        self.grid.draw(self.screen)
        self.draw_cheater_walls()
''')
rep("        self.draw_hud()\n        self.draw_cheat_menu()\n        self.draw_hitboxes()\n",
'''        if _camT is not None:
            self._cam_apply(_camT)
        _hudz = TOUCHUI.ANDROID and self.state == "playing" and self.screen is self._real_screen
        if _hudz:
            self.screen.fill((14, 18, 30), self._hud_strip_rect())
        self.draw_hud()
        if _hudz:
            self._hud_strip_zoom()
        self.draw_cheat_menu()
        self.draw_hitboxes()
''')


# 12) 모바일 HUD: 확대 대신 원래 위치에서 직접 크게(선명하게) + 화면 밖 대상 화살표
rep("        _hudz = TOUCHUI.ANDROID and self.state == \"playing\" and self.screen is self._real_screen\n",
    "        _hudz = False\n")
rep("        if _camT is not None:\n            self._cam_apply(_camT)\n",
    "        if _camT is not None:\n            self._cam_apply(_camT)\n            try:\n                self._draw_markers()\n            except Exception:\n                pass\n")
rep("    def _hud_strip_rect(self):\n",
'''    def _draw_markers(self):
        # 카메라 밖에 있는 적/금고/젬/오브/핫존 위치를 화면 가장자리 화살표로 표시
        r = self._cam_rect
        Z = self.CAM_ZOOM
        me = None
        ctrl = getattr(self, "cam_control", None) or "wasd"
        for p in self.players:
            if getattr(p, "control", None) == ctrl and p.alive:
                me = p
        if me is None:
            return
        cx, cy = WIDTH / 2, HEIGHT / 2
        l, t, rr, bb = 70, 80, WIDTH - 70, HEIGHT - 190
        items = []
        mp = me.pos
        for p in self.players:
            if not p.alive or p is me:
                continue
            if p.archetype == "heist_safe":
                col = (90, 170, 255) if p.team == me.team else (255, 110, 110)
                items.append((p.pos, col, "금고", 0))
            elif p.team != me.team:
                gx, gy = self.grid.world_to_grid(p.pos)
                hgx, hgy = self.grid.world_to_grid(mp)
                if (gx, gy) in self.grid.bushes and (hgx, hgy) not in self.grid.bushes and \\
                   (p.pos - mp).length() > 140 and p.reveal_until <= self.time:
                    continue
                items.append((p.pos, (255, 70, 70), "", 0))
        if self.mode == "gemgrab":
            gl = sorted(self.gems, key=lambda g: (g - mp).length_squared())[:5]
            for g in gl:
                items.append((g, (255, 90, 255), "젬", 1))
        pl = sorted(self.powerups, key=lambda a: (a[0] - mp).length_squared())[:5]
        for pos, kind in pl:
            col, label = self.get_powerup_style(kind)
            items.append((pos, col, label, 1))
        if self.mode == "hotzone":
            items.append((self.hotzone_center, (230, 230, 230), "존", 0))
        f = self.get_font(15, True)
        for pos, col, label, small in items:
            sx = (pos.x - r.x) * Z
            sy = (pos.y - r.y) * Z
            if -10 <= sx <= WIDTH + 10 and -10 <= sy <= HEIGHT + 10:
                continue
            dx, dy = sx - cx, sy - cy
            if abs(dx) < 1e-3 and abs(dy) < 1e-3:
                continue
            k = min(((rr - cx) if dx > 0 else (cx - l)) / max(1e-3, abs(dx)),
                    ((bb - cy) if dy > 0 else (cy - t)) / max(1e-3, abs(dy)))
            ex, ey = cx + dx * k, cy + dy * k
            ang = math.atan2(dy, dx)
            sz = 15 if small else 22
            ca, sa = math.cos(ang), math.sin(ang)
            tip = (ex + ca * sz, ey + sa * sz)
            b1 = (ex - ca * sz * 0.6 - sa * sz * 0.8, ey - sa * sz * 0.6 + ca * sz * 0.8)
            b2 = (ex - ca * sz * 0.6 + sa * sz * 0.8, ey - sa * sz * 0.6 - ca * sz * 0.8)
            pygame.draw.polygon(self.screen, (0, 0, 0), [tip, b1, b2], 0)
            inner = [(ex + (x - ex) * 0.78, ey + (y - ey) * 0.78) for (x, y) in (tip, b1, b2)]
            pygame.draw.polygon(self.screen, col, inner, 0)
            if label:
                ts = f.render(label, True, (255, 255, 255))
                lx = ex - ca * (sz + 16) - ts.get_width() / 2
                ly = ey - sa * (sz + 16) - ts.get_height() / 2
                bgr = pygame.Rect(int(lx) - 3, int(ly) - 1, ts.get_width() + 6, ts.get_height() + 2)
                pygame.draw.rect(self.screen, (0, 0, 0), bgr, border_radius=4)
                self.screen.blit(ts, (lx, ly))

    def _hud_strip_rect(self):
''')
# HUD 크기 (선명하게 직접 크게)
rep("            box_size = 40\n            gap = 15 # 스킬 박스 사이 간격\n",
    "            _HK = 1.25 if TOUCHUI.ANDROID else 1.0\n            box_size = int(40 * _HK)\n            gap = int(15 * _HK) # 스킬 박스 사이 간격\n")
rep("                start_bx = WIDTH//2 - 420 if self.is_3p else WIDTH//2 - 250\n",
    "                start_bx = WIDTH//2 - 420 if self.is_3p else WIDTH//2 - int(250 * _HK)\n")
rep("                start_bx = WIDTH//2 + (420 - total_w) if self.is_3p else WIDTH//2 + 250 - total_w\n",
    "                start_bx = WIDTH//2 + (420 - total_w) if self.is_3p else WIDTH//2 + int(250 * _HK) - total_w\n")
rep("            by = HEIGHT - 35 - box_size\n", "            by = HEIGHT - int(35 * _HK) - box_size\n")
rep("            name_font = self.get_font(16, True)\n            hp_font = self.get_font(13, False)\n            info_y = by - 54\n",
    "            name_font = self.get_font(int(16 * _HK), True)\n            hp_font = self.get_font(int(13 * _HK), False)\n            info_y = by - int(54 * _HK)\n")
rep("            bar_h = 12\n            bar_x = center_x - bar_w / 2\n            bar_y = by - 28\n",
    "            bar_h = int(12 * _HK)\n            bar_x = center_x - bar_w / 2\n            bar_y = by - int(28 * _HK)\n")
rep("            small_font = self.get_font(10, False)\n            default_font = self.font\n",
    "            small_font = self.get_font(int(10 * _HK), False)\n            default_font = self.font\n")
rep("            hc_radius = 22\n            hc_gap = 20\n", "            hc_radius = int(22 * _HK)\n            hc_gap = int(20 * _HK)\n")
# 8) 안드로이드: 프레임이 느리면 서브스텝으로 쪼개서 물리 안정 + 실시간 속도 유지
rep("                world.update(dt)\n                # 4번 모드에서 게임이 끝나면 바로 메뉴로\n",
    "                _n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1\n"
    "                for _ in range(_n):\n                    world.update(dt / _n)\n"
    "                # 4번 모드에서 게임이 끝나면 바로 메뉴로\n")

# 9) 성능: 외곽선 텍스트를 한 장으로 구워 캐시(12번 blit -> 1번), 흔들림 없으면 전체 클리어 생략
_OLD9 = '        """텍스트에 검은색 두꺼운 아웃라인을 입혀 화면에 출력합니다. 가독성 대폭 향상."""\n        if font is None:\n            font = self.font\n'
_NEW9 = _OLD9 + '''        if alpha >= 255 and TOUCHUI.ANDROID:
            _c = self.__dict__.setdefault("_otx_cache", {})
            _k = (text, color, font, outline_black, thickness)
            _S = _c.get(_k)
            _t = thickness
            if _S is None:
                if len(_c) > 400:
                    _c.clear()
                _b = self.get_cached_text(text, color, font)
                _o = self.get_cached_text(text, (0, 0, 0) if outline_black else (255, 255, 255), font).copy()
                _o.set_alpha(242 if outline_black else 127)
                _S = pygame.Surface((_b.get_width() + 2 * _t, _b.get_height() + 2 * _t), pygame.SRCALPHA)
                for _ox in range(-_t, _t + 1):
                    for _oy in range(-_t, _t + 1):
                        if (_ox or _oy) and abs(_ox) + abs(_oy) <= _t + 1:
                            _S.blit(_o, (_t + _ox, _t + _oy))
                _S.blit(_b, (_t, _t))
                _c[_k] = _S
            _x, _y = pos
            if center:
                _x -= (_S.get_width() - 2 * _t) // 2
            self.screen.blit(_S, (int(_x) - _t, int(_y) - _t))
            return
'''
rep(_OLD9, _NEW9)
rep("        self._draw_buf.fill((0, 0, 0))\n        # FPS 계산\n",
    "        if (not TOUCHUI.ANDROID) or self.time < self.screen_shake_until:\n            self._draw_buf.fill((0, 0, 0))\n        # FPS 계산\n")

# 10) 성능(안드로이드): 흔들림 없으면 실제 화면에 직접 그림 (전체화면 복사 1회 + 클리어 생략)
rep("        if (not TOUCHUI.ANDROID) or self.time < self.screen_shake_until:\n            self._draw_buf.fill((0, 0, 0))\n        # FPS 계산\n",
    "        _direct = TOUCHUI.ANDROID and not (self.time < self.screen_shake_until)\n"
    "        self.screen = self._real_screen if _direct else self._draw_buf\n"
    "        if not _direct:\n            self._draw_buf.fill((0, 0, 0))\n        # FPS 계산\n")
rep("        self._real_screen.blit(self._draw_buf, (ox, oy))\n",
    "        if self.screen is not self._real_screen:\n            self._real_screen.blit(self._draw_buf, (ox, oy))\n")

exec(open("hud_patch.py", encoding="utf-8").read())
exec(open("dc_patch.py", encoding="utf-8").read())
exec(open("fix_patch.py", encoding="utf-8").read())
exec(open("extra_patch.py", encoding="utf-8").read())
exec(open("touch_patch.py", encoding="utf-8").read())
exec(open("perf_patch.py", encoding="utf-8").read())
exec(open("kimoi_patch.py", encoding="utf-8").read())
exec(open("hunter_patch.py", encoding="utf-8").read())
exec(open("worms_patch.py", encoding="utf-8").read())
exec(open("cheat_patch.py", encoding="utf-8").read())
exec(open("rework_patch.py", encoding="utf-8").read())
exec(open("owl_patch.py", encoding="utf-8").read())
exec(open("bal_patch.py", encoding="utf-8").read())
exec(open("bal2_patch.py", encoding="utf-8").read())
exec(open("ai4_patch.py", encoding="utf-8").read())
exec(open("modes_patch.py", encoding="utf-8").read())
exec(open("skillui_patch.py", encoding="utf-8").read())
exec(open("ai5_patch.py", encoding="utf-8").read())
exec(open("ai6_patch.py", encoding="utf-8").read())
exec(open("ui95_patch.py", encoding="utf-8").read())
exec(open("portrait_patch.py", encoding="utf-8").read())
exec(open("ranked_patch.py", encoding="utf-8").read())
exec(open("gui_patch.py", encoding="utf-8").read())
exec(open("v99_patch.py", encoding="utf-8").read())
exec(open("body2d_patch.py", encoding="utf-8").read())
exec(open("v110_patch.py", encoding="utf-8").read())
exec(open("v111_patch.py", encoding="utf-8").read())
exec(open("v112_patch.py", encoding="utf-8").read())
exec(open("v113_patch.py", encoding="utf-8").read())
exec(open("v114_patch.py", encoding="utf-8").read())
exec(open("v115_patch.py", encoding="utf-8").read())
exec(open("v116_patch.py", encoding="utf-8").read())
exec(open("v117_patch.py", encoding="utf-8").read())
exec(open("v118_patch.py", encoding="utf-8").read())
exec(open("v119_patch.py", encoding="utf-8").read())
exec(open("v120_patch.py", encoding="utf-8").read())
exec(open("v121_patch.py", encoding="utf-8").read())
exec(open("v122_patch.py", encoding="utf-8").read())
exec(open("v123_patch.py", encoding="utf-8").read())
exec(open("v124_patch.py", encoding="utf-8").read())
exec(open("v125_patch.py", encoding="utf-8").read())
exec(open("v126_patch.py", encoding="utf-8").read())
exec(open("v127_patch.py", encoding="utf-8").read())
exec(open("v128_patch.py", encoding="utf-8").read())
exec(open("v129_patch.py", encoding="utf-8").read())
exec(open("v130_patch.py", encoding="utf-8").read())
exec(open("v131_patch.py", encoding="utf-8").read())
exec(open("v132_patch.py", encoding="utf-8").read())
exec(open("v133_patch.py", encoding="utf-8").read())
exec(open("v134_patch.py", encoding="utf-8").read())
exec(open("v135_patch.py", encoding="utf-8").read())
exec(open("v136_patch.py", encoding="utf-8").read())
exec(open("v137_patch.py", encoding="utf-8").read())
exec(open("v138_patch.py", encoding="utf-8").read())
exec(open("v142_patch.py", encoding="utf-8").read())
exec(open("v143_patch.py", encoding="utf-8").read())
exec(open("v144_patch.py", encoding="utf-8").read())
exec(open("v145_patch.py", encoding="utf-8").read())
exec(open("v146_patch.py", encoding="utf-8").read())
exec(open("v147_patch.py", encoding="utf-8").read())
exec(open("v148_patch.py", encoding="utf-8").read())
exec(open("v149_patch.py", encoding="utf-8").read())
exec(open("v150_patch.py", encoding="utf-8").read())
exec(open("v151_patch.py", encoding="utf-8").read())
exec(open("v152_patch.py", encoding="utf-8").read())
exec(open("v153_patch.py", encoding="utf-8").read())
exec(open("v154_patch.py", encoding="utf-8").read())
exec(open("v155_patch.py", encoding="utf-8").read())
exec(open("v156_patch.py", encoding="utf-8").read())
exec(open("v157_patch.py", encoding="utf-8").read())
exec(open("v158_patch.py", encoding="utf-8").read())
exec(open("v159_patch.py", encoding="utf-8").read())
exec(open("v160_patch.py", encoding="utf-8").read())
exec(open("v161_patch.py", encoding="utf-8").read())
exec(open("v162_patch.py", encoding="utf-8").read())
exec(open("v163_patch.py", encoding="utf-8").read())
exec(open("v164_patch.py", encoding="utf-8").read())
exec(open("v165_patch.py", encoding="utf-8").read())
exec(open("v166_patch.py", encoding="utf-8").read())
exec(open("v167_patch.py", encoding="utf-8").read())
exec(open("v168_patch.py", encoding="utf-8").read())
open("brawl.py", "w", encoding="utf-8").write(src)
print("OK patched, lines:", src.count("\n"))
