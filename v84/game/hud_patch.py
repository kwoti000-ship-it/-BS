# -*- coding: utf-8 -*-
rep("FPS = 60 if TOUCHUI.ANDROID else float(\"inf\")", "FPS = float(\"inf\")\n_msin = __import__(\"math\").sin")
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
                _S = 1.15 if TOUCHUI.ANDROID else 1.0
                _tc = (90, 170, 255) if team == 0 else ((255, 110, 110) if team == 1 else (120, 230, 120))
                _cw, _chh = int(24 * _S), int(32 * _S)
                _nw = int(112 * _S)
                _hw = int(46 * _S)
                _pw = _hw + len(lineup) * (_cw + 4) + _nw + 8
                _ph = _chh + 8
                if TOUCHUI.ANDROID and not self.is_3p:
                    x = 12 if team == 0 else WIDTH - _pw - 12
                    y = 66 if team == 0 else 250
                elif not self.is_3p:
                    x = 20 if team == 0 else WIDTH - _pw - 20
                    y = HEIGHT - 70
                elif team != 0:
                    x = WIDTH - _pw - 20
                _pk = (_pw, _ph, _tc)
                _pc = self.__dict__.setdefault("_lineup_panel_cache", {})
                _pn = _pc.get(_pk)
                if _pn is None:
                    _pn = pygame.Surface((_pw, _ph), pygame.SRCALPHA)
                    pygame.draw.rect(_pn, (12, 16, 36, 190), (0, 0, _pw, _ph), border_radius=_ph // 2)
                    pygame.draw.rect(_pn, (*_tc, 255), (0, 0, _pw, _ph), 2, border_radius=_ph // 2)
                    _pc[_pk] = _pn
                self.screen.blit(_pn, (x, y))
                _hf = self.get_font(int(16 * _S), True)
                _hd = self.get_cached_text(f"{team_label}", _tc, _hf)
                self.screen.blit(_hd, (x + 12, y + _ph // 2 - _hd.get_height() // 2 - (5 if wins else 0)))
                if wins:
                    _wf = self.get_cached_text(f"{wins}승", (255, 225, 120), self.get_font(int(11 * _S), True))
                    self.screen.blit(_wf, (x + 12, y + _ph // 2 + 2))
''')
rep('''                    txt = self.get_cached_text(name, color)
                    self.screen.blit(txt, (x, y + 25 + i*22))
''', '''                    _cx0 = x + _hw + i * (_cw + 4) + _cw // 2
                    _cy0 = y + _ph // 2
                    _tf = self.get_font(int(14 * _S), True)
                    if i == current_idx:
                        _pulse = 0.5 + 0.5 * _msin(self.time * 5.0)
                        _rr = int((_cw // 2 + 2) + 2 * _pulse)
                        pygame.draw.circle(self.screen, (60, 200, 90), (_cx0, _cy0), _rr + 2)
                        pygame.draw.circle(self.screen, (120, 255, 140), (_cx0, _cy0), _rr)
                        _nc = (10, 30, 14)
                        _nm = BRAWLER_KO_NAME.get(arch, arch)
                        _nt = self.get_cached_text(_nm, (235, 255, 235), self.get_font(int(15 * _S), True))
                        if _nt.get_width() > _nw:
                            _nt = pygame.transform.smoothscale(_nt, (_nw, max(1, int(_nt.get_height() * _nw / _nt.get_width()))))
                        self.screen.blit(_nt, (x + _hw + len(lineup) * (_cw + 4) + 6, _cy0 - _nt.get_height() // 2))
                    elif i < current_idx:
                        pygame.draw.circle(self.screen, (80, 84, 96), (_cx0, _cy0), _cw // 2)
                        _nc = (160, 165, 180)
                    else:
                        pygame.draw.circle(self.screen, (40, 52, 90), (_cx0, _cy0), _cw // 2)
                        pygame.draw.circle(self.screen, (120, 140, 210), (_cx0, _cy0), _cw // 2, 2)
                        _nc = (190, 205, 245)
                    _nb = self.get_cached_text(str(i + 1), _nc, _tf)
                    self.screen.blit(_nb, (_cx0 - _nb.get_width() // 2, _cy0 - _nb.get_height() // 2))
''')

