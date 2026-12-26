# -*- coding: utf-8 -*-
# V99: 쿨타임 동안 할 일 · 상황별 음악 · 튜토리얼 (juice_code.py)
rep('if __name__ == "__main__":', open("juice_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep("    code = req[0]\n    if code == 1:\n        aim = auto_aim\n", "    code = req[0]\n    h._fcode = code\n    if code == 1:\n        aim = auto_aim\n")
rep("        code, dist = v & 255, v >> 8\n        d = auto_dir\n", "        code, dist = v & 255, v >> 8\n        h._ccode = (i, v)\n        d = auto_dir\n")
rep('    (pygame.K_9, "훈련장",', '    (pygame.K_u, "튜토리얼", "조작 배우기 1~2분", (70, 190, 120)),\n    (pygame.K_9, "훈련장",')
rep('"패치노트": "doc", "티어표": "tier", "도감": "card"}\n    ui.text(', '"패치노트": "doc", "티어표": "tier", "도감": "card", "튜토리얼": "pad"}\n    ui.text(')
rep("                    elif event.key == pygame.K_b:\n                        _dex_screen(screen, font)\n",
    "                    elif event.key == pygame.K_b:\n                        _dex_screen(screen, font)\n                    elif event.key == pygame.K_u:\n                        run_tutorial(screen, font, key_config)\n")
rep("    while True:\n        TOUCHUI.in_match = False\n        _rm = _REMATCH[0]\n", "    _tut_offer(screen, font, key_config)\n    while True:\n        TOUCHUI.in_match = False\n        _rm = _REMATCH[0]\n")

# 리 신 둘은 몸이 겹쳐야만 평타가 닿던 버그 (다른 근접과 달리 사거리에 상대 크기가 안 들어감) → 토우지와 같은 거리로
rep('(95.0 if self.archetype == "yoin" else 30.0)', '(95.0 if self.archetype == "yoin" else 48.0)')

# 화면 다듬기: 모드 그림 · 도감 이름이 그림과 겹치지 않게
rep("            pygame.draw.circle(s, (255, 255, 255, 230 if on else 60), (56, 60), 22)\n",
    "            import dynui as _dyi\n            _ob = GLASSUI.orb(96, cols[m])\n            _ob.set_alpha(255 if on else 120)\n            s.blit(_ob, _ob.get_rect(center=(80, 84)))\n            _dyi._ic(s, 'm_' + m, pygame.Rect(43, 47, 74, 74), t)\n")
rep("            nm = _tl_name(a)\n            ts = f_nm.render(nm, True, (255, 255, 255))\n            if ts.get_width() > rr.w - 24:\n                ts = pygame.transform.smoothscale(ts, (rr.w - 24, int(ts.get_height() * (rr.w - 24) / ts.get_width())))\n",
    "            nm = _tl_name(a)\n            ts = f_nm.render(nm, True, (255, 255, 255))\n            _mw = rr.w - 36 - (128 if _hero(a, 96) is not None else 0)\n            if ts.get_width() > _mw:\n                _k = max(0.62, _mw / ts.get_width())\n                ts = pygame.transform.smoothscale(ts, (int(ts.get_width() * _k), int(ts.get_height() * _k)))\n                if ts.get_width() > _mw:\n                    ts = ts.subsurface((0, 0, _mw, ts.get_height()))\n")

# 오래된 오류 둘 (별도 검증에서 발견): 아이조 기술을 베낀 유타 · 저항 장비가 둔화에 안 먹던 것
src = src.replace("p.apply_iron_will(dummy_stun, 0, 0)", "p.apply_iron_will(0.1)").replace("if resist_stun < dummy_stun:\n", "if resist_stun < 0.1:\n").replace("(dummy_stun - resist_stun) / 0.1)", "(0.1 - resist_stun) / 0.1)")
src = src.replace("user.aizo_frozen_victims[fid] = {", "user.__dict__.setdefault('aizo_frozen_victims', {})[fid] = {")

# 3대3: 내 팀 AI 도 상대 AI 와 똑같이 제대로 싸움 (전에는 '상대편에 사람이 있을 때' 만 고급 판단을 써서 아군이 멍청했음)
rep("        if p.alive and p.team != self.team and p.is_human and not getattr(p, \"net_ai\", False):\n            return True\n    return False\n\n\n\ndef _bs_pro_move", "        if p.is_human and not getattr(p, \"net_ai\", False):\n            return True\n    return False\n\n\n\ndef _bs_pro_move")
