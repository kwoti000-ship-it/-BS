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

# ======================= V100: 별도 검증에서 나온 오류 수정 =======================
# 1) 온라인 어긋남: 사라진 탄의 메모리 번호를 새 탄이 물려받으면 남의 결과를 쓰던 것 (탄 자체를 같이 기억)
rep("    if e is not None and t < e[0]:\n        return e[1]\n    r = False\n    v = b.vel\n    vs = v.length_squared()\n",
    "    if e is not None and t < e[0] and e[2] is b:\n        return e[1]\n    r = False\n    v = b.vel\n    vs = v.length_squared()\n")
rep("    c[id(b)] = (t + 0.1, r)\n", "    c[id(b)] = (t + 0.1, r, b)\n")
# 3) 훈련장 R: 시계를 0 으로 되돌리면 평타·스킬이 훈련한 시간만큼 잠김 → 기록만 지움
rep("                                world.training_total_damage = 0.0\n                                world.time = 0.0\n                                world.time_in_round = 0.0\n",
    "                                world.training_total_damage = 0.0\n                                world.time_in_round = 0.0\n")
# 6) 동전 글자가 동전 밖으로 밀리던 것
rep("coin_surf.blit(clabel, (coin_size//2 - clabel.get_width()//2, coin_size//2 - clabel.get_height()//2))",
    "coin_surf.blit(clabel, (coin_w//2 - clabel.get_width()//2, coin_size//2 - clabel.get_height()//2))")
# 8) 수명 없는 장판이 섞이면 정렬이 실패해 엉뚱한 장판이 지워지던 것
rep("key=lambda i: self.hazards[i][4])", "key=lambda i: 1e9 if self.hazards[i][4] is None else self.hazards[i][4])")
# 7) 픽/밴 카드: 그림이 이름을 가리지 않게, 밴·픽된 카드도 누군지 보이게
_c0 = src.index("                nm = BRAWLER_KO_NAME.get(arch_name, arch_name)\n                if is_banned:\n                    draw_x_icon(")
_c1 = src.index('        _rf = pygame.font.SysFont("malgungothic", 14 if TOUCHUI.ANDROID else 11, bold=True)\n        for _oi, _cr in cell_rects:', _c0)
src = src[:_c0] + '''                if is_temp:
                    _CP_SEL[0] = arch_name
                _cp_face(screen, card_rect, arch_name, "ban" if is_banned else (("p1" if arch_name in p1_picks else "p2") if is_picked else ("temp" if is_temp else ("hover" if is_hover else ""))))

''' + src[_c1:]
rep('if __name__ == "__main__":', open("v100_code.py", encoding="utf-8").read() + "\n\n" + open("backup_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep("        LIST_BOTTOM = HEIGHT - 44\n", "        LIST_BOTTOM = HEIGHT - 78      # 맨 아래 설명 띠에 마지막 줄이 가려지지 않게\n")
# 3대3: 효과 글자가 화면을 덮던 것 → 내 캐릭터 근처 것만, 한 자리에 두 줄까지 (숫자 대미지는 그대로)
rep("            items = items[:5]                  # 한 자리에서 최대 5줄\n",
    "            if _far_on:\n                items = [m for m in items if m['opts'].get('border') or (m['pos'] - _fp).length_squared() < 78400]\n            items = items[:2]                  # 한 자리에서 최대 2줄\n")
rep("        # 1) 근처(반경 70) 같은 색의 숫자 대미지는 합산, 같은 대사는 ×N 으로 합침\n",
    "        _me = next((p for p in self.players if p.is_human and p.control == getattr(self, 'cam_control', None)), None) or getattr(self, 'human', None)\n        _fp = _me.pos if _me is not None else None\n        _far_on = _fp is not None and sum(1 for p in self.players if p.alive and p.archetype not in ('heist_safe', 'zeropang_summon', 'infinity_drone', 'bruiser_turret')) > 3\n        # 1) 근처(반경 70) 같은 색의 숫자 대미지는 합산, 같은 대사는 ×N 으로 합침\n")

_z0 = src.index("                pygame.draw.circle(surf, (200, 50, 30), (_zx, _zy), 190, 3)\n")
_z1 = src.index("(_zx, _zy), 40)\n", _z0) + len("(_zx, _zy), 40)\n")
src = src[:_z0] + "                _bm_zone_art(surf, _zx, _zy, _now)\n" + src[_z1:]

# ── V101 상향평준화: 1대1 실측 승률이 낮은 브롤러의 체력·대미지를 올림 (맨 위 몇 명은 조금 내림) ──

# 별도 검증 2차: 소환수가 암살자 배율을 받던 것 · 이클립스 속도 · 픽창 체력 표시
rep('                    base_dmg = minion.damage\n', '                    base_dmg = minion.damage / _BAL101.get("assassin", 1.0)\n                    minion.speed -= _SPD101.get("assassin", 0)\n')
rep("self.speed = 215 * (1.3 if w.time < getattr(self, 'ec_boost_until', 0.0) else 1.0)", "self.speed = 225 * (1.3 if w.time < getattr(self, 'ec_boost_until', 0.0) else 1.0)")
rep('            names = BRAWLER_SKILL_NAMES.get(arch, {})\n            kinds = dict(zip((', '            _v74_stats(p)\n            names = BRAWLER_SKILL_NAMES.get(arch, {})\n            kinds = dict(zip((')
