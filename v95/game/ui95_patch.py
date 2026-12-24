# -*- coding: utf-8 -*-
# V95: 모든 화면을 2.5D 글래스로. 화면 함수 안의 둥근 사각형 그리기를 GLASSUI.rect 로 바꿔 끼운다 (작은 조각·외곽선은 원래대로 그려짐)
import re as _reui


def _fn_span(name, nth=-1):
    """맨 바깥 함수 name 의 (시작, 끝). 같은 이름이 여러 번 정의되면 nth 번째"""
    idx = [m.start() for m in _reui.finditer(r"^def %s\(" % _reui.escape(name), src, _reui.M)]
    a = idx[nth]
    m = _reui.compile(r"^(?=[^\s#)\]}])", _reui.M).search(src, src.index("\n", a) + 1)
    return a, (m.start() if m else len(src))


def glassify(name, nth=-1, extra=()):
    global src
    a, b = _fn_span(name, nth)
    body = src[a:b]
    n = body.count("pygame.draw.rect(")
    body = body.replace("pygame.draw.rect(", "GLASSUI.rect(")
    for o, w in extra:
        assert body.count(o) >= 1, (name, o)
        body = body.replace(o, w)
    src = src[:a] + body + src[b:]
    return n


rep("import pygame\ntry:\n    import touchui as TOUCHUI\n", "import pygame\nimport glassui as GLASSUI\ntry:\n    import touchui as TOUCHUI\n")
_ngl = {}
for _f in ("_bs_pick", "play_roulette_animation", "_run_leaderboard", "_tier_screen", "_draw_drafter_fairy", "_patchnotes_screen", "_draw_update_popup",
           "select_competitive_lineups", "select_competitive_loadouts", "_bs_settings_screen", "_loading_screen"):
    _ngl[_f] = glassify(_f)
print("glass", _ngl)

# 밴픽·로드아웃 화면 배경도 메뉴와 같은 유리 배경으로
def _in_fn(name, old, new, cnt=1):
    global src
    a, b = _fn_span(name)
    body = src[a:b]
    assert body.count(old) == cnt, (name, old, body.count(old))
    src = src[:a] + body.replace(old, new) + src[b:]


_in_fn("select_competitive_lineups", "screen.fill((18, 18, 24))", "screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))")
_in_fn("select_competitive_loadouts", "screen.fill((12, 14, 20))", "screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))")
_D = "select_competitive_lineups"
_in_fn(_D, "        HEADER_H = 130\n        GLASSUI.rect(screen, (22, 22, 30), (0, 0, WIDTH, HEADER_H))\n        pygame.draw.line(screen, accent_col, (0, HEADER_H - 1), (WIDTH, HEADER_H - 1), 2)\n",
       "        HEADER_H = 152\n        screen.blit(GLASSUI.slab(WIDTH, HEADER_H - 7, (26, 34, 70), 178, 0, 7), (0, 0))\n        pygame.draw.line(screen, accent_col, (0, HEADER_H - 1), (WIDTH, HEADER_H - 1), 3)\n")
_in_fn(_D, 'stage_fnt = pygame.font.SysFont("malgungothic", 20, bold=True)', 'stage_fnt = pygame.font.SysFont("malgungothic", 27, bold=True)')
_in_fn(_D, "screen.blit(turn_lbl, (hx, 16))", "screen.blit(turn_lbl, (hx, 2))")
_in_fn(_D, "(hx + turn_lbl.get_width() + 10, 24, 2, 36)", "(hx + turn_lbl.get_width() + 10, 14, 3, 36)")
_in_fn(_D, "screen.blit(stage_lbl, (hx + turn_lbl.get_width() + 24, 30))", "screen.blit(stage_lbl, (hx + turn_lbl.get_width() + 24, 12))")
_in_fn(_D, 'sub_fnt = pygame.font.SysFont("malgungothic", 14)', 'sub_fnt = pygame.font.SysFont("malgungothic", 20)')
_in_fn(_D, "의 {stage_sub} — 좌클릭 1회: 임시선택 / 다시 누르면 확정", "의 {stage_sub} · 한 번 누르면 고르고, 한 번 더 누르면 확정")
_in_fn(_D, "screen.blit(sub_lbl, (WIDTH//2 - sub_lbl.get_width()//2, 78))", "screen.blit(sub_lbl, (WIDTH//2 - sub_lbl.get_width()//2, 58))")
_in_fn(_D, "        bar_h = 28\n", "        bar_h = 46\n")
_in_fn(_D, "        bar_y = 102\n", "        bar_y = 94\n")
_in_fn(_D, "GLASSUI.rect(screen, (28, 28, 38), (bar_x, bar_y, bw, bar_h), border_radius=6)", "GLASSUI.rect(screen, (22, 28, 58), (bar_x, bar_y, bw, bar_h), border_radius=12, lip=3)")
_in_fn(_D, "GLASSUI.rect(screen, col_bg, sr, border_radius=4)", "GLASSUI.rect(screen, col_bg, sr, border_radius=9, lip=2)")
_in_fn(_D, "GLASSUI.rect(screen, col_bd, sr, 1, border_radius=4)", "GLASSUI.rect(screen, col_bd, sr, 2, border_radius=9)")
_in_fn(_D, "GLASSUI.rect(screen, (44, 44, 56), sr, 1, border_radius=4)", "GLASSUI.rect(screen, (74, 86, 132), sr, 1, border_radius=9)")
_in_fn(_D, 'tf = pygame.font.SysFont("malgungothic", 12)', 'tf = pygame.font.SysFont("malgungothic", 20, bold=True)')
_in_fn(_D, 'tf = pygame.font.SysFont("malgungothic", 14, bold=True)', 'tf = pygame.font.SysFont("malgungothic", 22, bold=True)')
_in_fn(_D, "GLASSUI.rect(screen, accent_col, (turn_hl_x, bar_y, turn_hl_w, bar_h), 2, border_radius=6)", "GLASSUI.rect(screen, accent_col, (turn_hl_x, bar_y, turn_hl_w, bar_h), 3, border_radius=12)")
_in_fn(_D, 'srch_f = pygame.font.SysFont("malgungothic", 15)', 'srch_f = pygame.font.SysFont("malgungothic", 24 if TOUCHUI.ANDROID else 20)')
_in_fn(_D, "        sbar = pygame.Surface((search_rect.w, search_rect.h), pygame.SRCALPHA)\n        sbar.fill((24, 30, 44, 235))\n        screen.blit(sbar, (search_rect.topleft))\n", "        GLASSUI.rect(screen, (30, 38, 74), search_rect.inflate(0, -6), border_radius=14, lip=4)\n")
_in_fn(_D, "GLASSUI.rect(screen, accent_col if search_active else (75, 85, 115), search_rect, 2, border_radius=8)", "GLASSUI.rect(screen, accent_col if search_active else (75, 85, 115), search_rect.inflate(0, -6), 2, border_radius=14)")
_in_fn(_D, "            _bg = pygame.Surface((_bt.w, _bt.h), pygame.SRCALPHA)\n            _bg.fill((_bc[0] // 3, _bc[1] // 3, _bc[2] // 3, 235) if _on else (30, 34, 50, 235))\n            screen.blit(_bg, _bt.topleft)\n            GLASSUI.rect(screen, _bc if _on else (90, 98, 130), _bt, 2, border_radius=8)\n",
       "            _bt = _bt.inflate(0, -6)\n            GLASSUI.rect(screen, (_bc[0] // 2, _bc[1] // 2, _bc[2] // 2) if _on else (34, 42, 80), _bt, border_radius=14, lip=5)\n")
_in_fn(_D, "            if _bt is fav_btn:\n", "            if _bt.x == fav_btn.x:\n")
_in_fn(_D, "                    if char == '#':\n                        GLASSUI.rect(screen, (100, 100, 100), rect)\n                        GLASSUI.rect(screen, (50, 50, 50), rect, 1)\n",
       "                    if char == '#':\n                        pygame.draw.rect(screen, (96, 116, 170), rect)\n                        pygame.draw.rect(screen, (44, 56, 96), rect, 1)\n                    elif char == 'b':\n                        pygame.draw.rect(screen, (34, 120, 66), rect)\n                        pygame.draw.rect(screen, (22, 84, 46), rect, 1)\n")
_in_fn(_D, "sx = slot_area_x + slot_area_w - (s + 1) * sw - (total_slot - 1 - s) * gap", "sx = slot_area_x + slot_area_w - (s + 1) * sw - s * gap")


# ---- 경기 화면 ----
def cut(a_mark, b_mark, new, cnt=1):
    """a_mark 부터 b_mark 앞까지를 new 로 바꿈"""
    global src
    assert src.count(a_mark) == cnt, (a_mark[:60], src.count(a_mark))
    a = src.index(a_mark)
    b = src.index(b_mark, a)
    src = src[:a] + new + src[b:]


cut("        for p in hud_players:\n            is_p1 = (p.team == 0)\n", "        # 4. 경쟁 모드 정보 (HUD 위로 이동, 겹치지 않게)\n", "        _ui95_player_huds(self, hud_players)\n\n")
rep("        self.screen.blit(self._hud_bg_overlay, (0, HEIGHT - hud_h))\n", "")
rep('            self.blit_text_with_outline(g_str, (WIDTH//2, HEIGHT - 25), (255, 100, 255), center=True)\n',
    '            _gk = 1.4 if TOUCHUI.ANDROID else 1.0\n            _gf = self.get_font(int(18 * _gk), True)\n            _gw = _gf.size(g_str)[0] + int(34 * _gk)\n            _gy = int(94 * _gk)\n            self.screen.blit(_bs_panel(_gw, int(30 * _gk), (70, 30, 96), 205), (WIDTH // 2 - _gw // 2, _gy))\n            self.blit_text_with_outline(g_str, (WIDTH // 2, _gy + int(15 * _gk) - _gf.get_height() // 2), (255, 170, 255), font=_gf, center=True)\n')
cut('            msg = "ROUND OVER"\n', '        elif self.state == "match_over":\n            # 1. 배경 어둡게 처리', '            _ui95_round_over(self)\n\n')
cut('            # 1. 배경 어둡게 처리\n', '    def draw_cheat_menu(self):\n', '            _ui95_match_over(self)\n\n')
rep("                    _pn = pygame.Surface((_pw, _ph), pygame.SRCALPHA)\n                    pygame.draw.rect(_pn, (12, 16, 36, 190), (0, 0, _pw, _ph), border_radius=_ph // 2)\n                    pygame.draw.rect(_pn, (*_tc, 255), (0, 0, _pw, _ph), 2, border_radius=_ph // 2)\n",
    "                    _pn = GLASSUI.slab(_pw, _ph, (24, 32, 66), 200, _ph // 2, 4, (255, 255, 255), _tc)\n")
_w3 = "pygame.draw.rect(%s.grid._cache, (110, 125, 160), tile_rect)\n%s pygame.draw.rect(%s.grid._cache, (75, 90, 130), tile_rect, 3)\n%s pygame.draw.rect(%s.grid._cache, (140, 155, 190), tile_rect.inflate(-8, -8), 2)\n"
for _o in ("world", "self"):
    _i = " " * 23
    rep(_w3 % (_o, _i, _o, _i, _o), "%s.grid.repaint(gx, gy)\n" % _o)
rep("                        pygame.draw.rect(self.grid._cache, base, tile_rect)\n                        pygame.draw.rect(self.grid._cache, (40, 48, 64), tile_rect, 1)\n", "                        self.grid.repaint(gx, gy)\n")

rep('                lineup = data["lineups"][team]\n                wins = self.rounds_won.get(team, 0)\n', '                lineup = data["lineups"][team]\n                if getattr(self, "mirror", None):          # 미러전: 다음 캐릭터는 미리 안 보여줌\n                    lineup = [lineup[max(0, self.round - 1) % len(lineup)]]\n                wins = self.rounds_won.get(team, 0)\n')
# 3v3·연습장 끝 화면: 결과 카드 위에 덧씌우던 흐림 대신 버튼만 아래에
cut("                    _sm = pygame.transform.smoothscale(screen, (WIDTH // 10, HEIGHT // 10))\n", "                    _ui = _ui_for_screen()\n                    _ui.update_mouse()\n", "                    _by = 668 if world.state == 'match_over' else int(HEIGHT * 0.36) + 236\n                    _rb = pygame.Rect(WIDTH // 2 - 330, _by, 310, 100)\n                    _mb = pygame.Rect(WIDTH // 2 + 20, _by, 310, 100)\n")
rep('if __name__ == "__main__":', open("ui95_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
# HUD 숫자 세로 가운데 맞춤 (폰트마다 높이가 달라 고정값이면 아래로 처짐)
_TH = "_bs_top_hud"
_ta, _tb = _fn_span(_TH, 0)
_tbody = src[_ta:_tb]
for _o, _n in (("(cx, 8 + int(ph * 0.5) - int(15 * k))", "(cx, 8 + ph // 2 - self.get_font(int(30 * k), True).get_height() // 2)"),
               ("(xx, y2 + sh // 2 - int(11 * k))", "(xx, y2 + sh // 2 - self.get_font(int(22 * k), True).get_height() // 2)"),
               ("(gx + int(gw * 0.64), gy2 + gh // 2 - int(11 * k))", "(gx + int(gw * 0.64), gy2 + gh // 2 - self.get_font(int(22 * k), True).get_height() // 2)")):
    assert _tbody.count(_o) == 1, _o
    _tbody = _tbody.replace(_o, _n)
assert _tbody.count('    if self.mode != "heist":\n        order = ') == 1
_tbody = _tbody.replace('    if self.mode != "heist":\n        order = ', '    if self.mode not in ("heist", "yujunball"):\n        order = ')
src = src[:_ta] + _tbody + src[_tb:]
