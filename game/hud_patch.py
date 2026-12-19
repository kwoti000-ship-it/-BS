# -*- coding: utf-8 -*-
rep("FPS = 60 if TOUCHUI.ANDROID else float(\"inf\")", "FPS = 60 if TOUCHUI.ANDROID else float(\"inf\")\n_msin = __import__(\"math\").sin")
# apply_patches.py 에서 exec 됨 (rep 사용). 모바일 HUD 가독성 + 라인업 카드.
rep("            _HK = 1.25 if TOUCHUI.ANDROID else 1.0\n            box_size = int(40 * _HK)",
    "            _HK = 1.75 if TOUCHUI.ANDROID else 1.0\n            box_size = int(40 * _HK)")
rep("            small_font = self.get_font(int(10 * _HK), False)\n            default_font = self.font\n",
    "            small_font = self.get_font(int(10 * _HK), False) if not TOUCHUI.ANDROID else self.get_font(17, True)\n"
    "            default_font = self.get_font(int(18 * _HK), True) if TOUCHUI.ANDROID else self.font\n")
rep("                    s = self.get_cached_surface(box_size, box_size)\n                    s.fill((0, 0, 0, 180))\n                    self.screen.blit(s, (bx, by))\n",
    "                    s = self.get_cached_surface(box_size, box_size)\n                    s.fill((0, 0, 0, 190))\n                    self.screen.blit(s, (bx, by))\n"
    "                    _tot = max(1.0, getattr(skill_obj, 'cooldown', 0) or getattr(skill_obj, 'cd', 0) or 10.0)\n"
    "                    _fr = max(0.0, min(1.0, 1.0 - cd / _tot))\n"
    "                    pygame.draw.rect(self.screen, (255, 190, 80), (bx, by + box_size - 5, int(box_size * _fr), 5))\n")
rep("                    cd_txt = f\"{cd:.1f}\"\n                    cd_surf = self.get_cached_text(cd_txt, (255, 100, 100), default_font)",
    "                    cd_txt = f\"{cd:.1f}\" if cd < 10 else f\"{int(cd)}\"\n                    cd_surf = self.get_cached_text(cd_txt, (255, 235, 150), default_font)")
rep("                    pygame.draw.rect(self.screen, (100, 255, 100), (bx, by, box_size, box_size), 2)\n",
    "                    _gp = 0.5 + 0.5 * _msin(self.time * 6.0)\n"
    "                    pygame.draw.rect(self.screen, (int(90 + 60 * _gp), 255, int(90 + 60 * _gp)), (bx, by, box_size, box_size), 3 if TOUCHUI.ANDROID else 2)\n")
rep("            hp_font = self.get_font(int(13 * _HK), False)\n", "            hp_font = self.get_font(int(13 * _HK), True)\n")
rep("            bar_h = int(12 * _HK)\n", "            bar_h = int(12 * _HK) + (6 if TOUCHUI.ANDROID else 0)\n")

rep('''                team_label = f"P{team+1}"
                header = self.get_cached_text(f"{team_label} 라인업 (승: {wins})", (255, 255, 255))
                self.screen.blit(header, (x, y))
''', '''                team_label = f"P{team+1}"
                _S = 1.45 if TOUCHUI.ANDROID else 1.0
                _tc = (90, 170, 255) if team == 0 else ((255, 110, 110) if team == 1 else (120, 230, 120))
                if TOUCHUI.ANDROID and not self.is_3p:
                    x = 16 if team == 0 else WIDTH - int(250 * _S) - 16
                    y = 66 if team == 0 else 250
                _pw, _rh = int(250 * _S), int(34 * _S)
                _ph = int(40 * _S) + len(lineup) * _rh + 10
                _pk = (_pw, _ph, _tc)
                _pc = self.__dict__.setdefault("_lineup_panel_cache", {})
                _pn = _pc.get(_pk)
                if _pn is None:
                    _pn = pygame.Surface((_pw, _ph), pygame.SRCALPHA)
                    pygame.draw.rect(_pn, (12, 16, 36, 205), (0, 0, _pw, _ph), border_radius=16)
                    pygame.draw.rect(_pn, (*_tc, 255), (0, 0, _pw, _ph), 3, border_radius=16)
                    pygame.draw.rect(_pn, (*_tc, 70), (3, 3, _pw - 6, int(34 * _S)), border_top_left_radius=13, border_top_right_radius=13)
                    _pc[_pk] = _pn
                self.screen.blit(_pn, (x, y))
                _hf = self.get_font(int(19 * _S), True)
                header = self.get_cached_text(f"{team_label} 라인업", (255, 255, 255), _hf)
                self.screen.blit(header, (x + 12, y + 5))
                _wf = self.get_cached_text(f"승 {wins}", _tc, _hf)
                self.screen.blit(_wf, (x + _pw - _wf.get_width() - 12, y + 5))
''')
rep('''                    txt = self.get_cached_text(name, color)
                    self.screen.blit(txt, (x, y + 25 + i*22))
''', '''                    _rf = self.get_font(int(18 * _S), True)
                    _ry = y + int(40 * _S) + i * _rh
                    _pulse = 0.5 + 0.5 * _msin(self.time * 5.0)
                    _nm = BRAWLER_KO_NAME.get(arch, arch)
                    _tf = self.get_font(int(15 * _S), True)
                    if i == current_idx:
                        _pa = int(70 + 70 * _pulse) // 10 * 10
                        _hk = (_pw, _rh, _pa)
                        _hl = _pc.get(_hk)
                        if _hl is None:
                            _hl = pygame.Surface((_pw - 12, _rh - 4), pygame.SRCALPHA)
                            pygame.draw.rect(_hl, (110, 255, 130, _pa), (0, 0, _pw - 12, _rh - 4), border_radius=10)
                            pygame.draw.rect(_hl, (140, 255, 160, 230), (0, 0, _pw - 12, _rh - 4), 2, border_radius=10)
                            _pc[_hk] = _hl
                        self.screen.blit(_hl, (x + 6, _ry))
                        _ox = int(3 * _msin(self.time * 6.0))
                        _tag = self.get_cached_text("진행중", (130, 255, 150), _tf)
                        _col = (235, 255, 235)
                    elif i < current_idx:
                        _ox = 0
                        _tag = self.get_cached_text("완료", (140, 140, 150), _tf)
                        _col = (130, 130, 140)
                    else:
                        _ox = 0
                        _tag = self.get_cached_text("대기", (150, 165, 205), _tf)
                        _col = (205, 215, 240)
                    _cx0, _cy0 = x + 22 + _ox, _ry + (_rh - 4) // 2
                    pygame.draw.circle(self.screen, _col if i != current_idx else (110, 255, 130), (_cx0, _cy0), int(11 * _S))
                    _nb = self.get_cached_text(str(i + 1), (10, 14, 30), _tf)
                    self.screen.blit(_nb, (_cx0 - _nb.get_width() // 2, _cy0 - _nb.get_height() // 2))
                    txt = self.get_cached_text(_nm, _col, _rf)
                    self.screen.blit(txt, (x + 22 + int(17 * _S) + _ox, _cy0 - txt.get_height() // 2))
                    if i < current_idx:
                        pygame.draw.line(self.screen, (140, 140, 150), (x + 22 + int(17 * _S), _cy0), (x + 22 + int(17 * _S) + txt.get_width(), _cy0), 2)
                    self.screen.blit(_tag, (x + _pw - _tag.get_width() - 12, _cy0 - _tag.get_height() // 2))
''')

