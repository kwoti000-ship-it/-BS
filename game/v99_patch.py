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
rep('if __name__ == "__main__":', open("v100_code.py", encoding="utf-8").read() + "\n\n" + open("backup_code.py", encoding="utf-8").read() + "\n\n" + open("ux_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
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

# ── V105: 도감·픽 카드 ──
rep("            _mw = rr.w - 36 - (128 if _hero(a, 96) is not None else 0)\n", "            _mw = rr.w - 36 - 116\n")
rep("""            screen.blit(ts, (rr.x + 18, rr.y + 22))
            rl = {"rng\"""", """            if _k2:                                     # 아주 긴 이름은 두 줄로
                _ws = nm.split()
                for _li, _lt in enumerate((" ".join(_ws[:-1]), _ws[-1])):
                    _ls = f_rl.render(_lt, True, (255, 255, 255))
                    if _ls.get_width() > _mw:
                        _ls = pygame.transform.smoothscale(_ls, (_mw, _ls.get_height() * _mw // _ls.get_width()))
                    screen.blit(_ls, (rr.x + 18, rr.y + 12 + _li * 28))
            else:
                screen.blit(ts, (rr.x + 18, rr.y + 22))
            rl = {"rng\"""")
rep("            if ts.get_width() > _mw:\n                _k = max(0.62, _mw / ts.get_width())\n", "            _k2 = ts.get_width() * 0.62 > _mw and ' ' in nm\n            if ts.get_width() > _mw:\n                _k = max(0.62, _mw / ts.get_width())\n")
rep("            _pim = _hero(a, 96)\n            if _pim is not None:\n                screen.blit(_pim, _pim.get_rect(midright=(rr.right - 46, rr.centery)))",
    "            _pim = _v100_face(a, 96, False)\n            screen.blit(_pim, _pim.get_rect(midright=(rr.right - 46, rr.centery)))")
# 모드 룰렛: 설명이 카드 테두리에 닿던 것
rep("            s.blit(fd, (34, r.h - 80))\n            import dynui as _dyi\n", "            if fd.get_width() > r.w - 60:\n                fd = pygame.transform.smoothscale(fd, (r.w - 60, fd.get_height() * (r.w - 60) // fd.get_width()))\n            s.blit(fd, (34, r.h - 80))\n            import dynui as _dyi\n")

# ── V105: 폰 카메라가 맵 밖으로 조금 더 따라감 → 맵 끝에서 캐릭터가 버튼·조이스틱 밑에 깔리지 않음 (화면 표시만 바뀜) ──
rep("""        x = int(max(0, min(WIDTH - vw, c.x - vw / 2)))
        y = int(max(0, min(HEIGHT - vh, c.y - vh / 2)))
        self._cam_rect = pygame.Rect(x, y, vw, vh)
        self._cam_buf.set_clip(self._cam_rect)
""", """        y = int(max(-60, min(HEIGHT - vh + 130, c.y - vh / 2)))
        _sy = (target.y - y) * Z                  # 캐릭터가 버튼·조이스틱과 같은 높이일 때만 맵 밖으로 더 밀어 줌 (평소엔 앞쪽 시야를 넓게)
        _wb = 300.0 * max(0.0, min(1.0, (_sy - 400.0) / 130.0))
        _wj = 230.0 * max(0.0, min(1.0, (_sy - 540.0) / 120.0))
        _g = (_wb, _wj) if TOUCHUI.LAYOUT.get("left") else (_wj, _wb)
        _m = getattr(self, "_cam_m", None) or _g
        self._cam_m = _m = (_m[0] + (_g[0] - _m[0]) * 0.12, _m[1] + (_g[1] - _m[1]) * 0.12)
        x = int(max(-_m[0], min(WIDTH - vw + _m[1], c.x - vw / 2)))
        self._cam_rect = pygame.Rect(x, y, vw, vh)
        self._cam_buf.set_clip(self._cam_rect.clip(self._cam_buf.get_rect()))
""")
rep(".clamp(self._cam_buf.get_rect())\n", "\n")
rep("        _sdl = _bs_zoom(self._cam_buf, r, self._real_screen, _hq)\n", """        _in = r.clip(self._cam_buf.get_rect())
        _dst = self._real_screen
        if _in.size != r.size:                    # 맵 밖: 어두운 바탕을 칠하고 맵 부분만 확대
            _dw, _dh = _dst.get_size()
            _zx, _zy = _dw / float(r.w), _dh / float(r.h)
            _x0, _y0 = int(round((_in.x - r.x) * _zx)), int(round((_in.y - r.y) * _zy))
            _x1, _y1 = int(round((_in.right - r.x) * _zx)), int(round((_in.bottom - r.y) * _zy))
            for _q in ((0, 0, _dw, _y0), (0, _y1, _dw, _dh - _y1), (0, _y0, _x0, _y1 - _y0), (_x1, _y0, _dw - _x1, _y1 - _y0)):
                if _q[2] > 0 and _q[3] > 0:
                    _dst.fill((9, 10, 18), _q)
            _sdl = _bs_zoom(self._cam_buf, _in, _dst, _hq, (_x0, _y0, _x1 - _x0, _y1 - _y0))
        else:
            _sdl = _bs_zoom(self._cam_buf, r, _dst, _hq)
""")
rep("def _bs_zoom(src, rect, dst, linear):", "def _bs_zoom(src, rect, dst, linear, to=None):")
rep("pd, br(R(0, 0, dst.get_width(), dst.get_height())))", "pd, br(R(*(to or (0, 0, dst.get_width(), dst.get_height())))))")
rep("""    sub = src.subsurface(rect)
    if dst.get_size() == sub.get_size():
        dst.blit(sub, (0, 0))
""", """    sub = src.subsurface(rect)
    if to is not None:
        dst = dst.subsurface(to)
    if dst.get_size() == sub.get_size():
        dst.blit(sub, (0, 0))
""")
# 보스 사냥 설명이 라운드 점수와 겹치던 것
rep("self.screen.blit(_bt, (WIDTH // 2 - _bt.get_width() // 2, 100))", "self.screen.blit(_bt, (WIDTH // 2 - _bt.get_width() // 2, 126))")
# 매 프레임 나오는 효과 글자의 ×71 같은 횟수는 뜻이 없어서 9번까지만 표시
rep('            label = txt if v["n"] <= 1 else "%s  ×%d" % (txt, v["n"])\n', '            label = txt if not 1 < v["n"] < 10 else "%s  ×%d" % (txt, v["n"])\n')
rep('text = m["txt"] if m["n"] == 1 else "%s ×%d" % (m["txt"], m["n"])', 'text = m["txt"] if not 1 < m["n"] < 10 else "%s ×%d" % (m["txt"], m["n"])')
# 긴 이름: 점처럼 작아지지 않게, 괄호 설명은 빼고 말줄임 (도감·픽창에는 원래 이름 그대로)
rep("def fit_text_to_width(font, text, max_width):\n", '''_LBL_MEMO = {}


def _bs_lbl(nm, n=10):
    r = _LBL_MEMO.get((nm, n))
    if r is None:
        s, tail = nm, ""
        if len(s) > 4 and s[-1] == ")" and s[-4:-1] in ("(P1", "(P2", "(P3"):
            s, tail = s[:-4].rstrip(), " " + s[-4:]
        for c in "([":
            if len(s) > n and c in s[2:]:
                s = s[:s.index(c, 2)].rstrip()
        if len(s) > n:
            s = s[:n - 1].rstrip() + "…"
        if len(_LBL_MEMO) > 1000:
            _LBL_MEMO.clear()
        r = _LBL_MEMO[(nm, n)] = s + tail
    return r


def fit_text_to_width(font, text, max_width):
''')
rep("self.world.get_cached_text(self.name,", "self.world.get_cached_text(_bs_lbl(self.name),", src.count("self.world.get_cached_text(self.name,"))
rep("                        _nm = BRAWLER_KO_NAME.get(arch, arch)\n                        _nt =", "                        _nm = _bs_lbl(BRAWLER_KO_NAME.get(arch, arch))\n                        _nt =")
# 글자 뒤가 검은 네모로 칠해지던 것 (외곽선을 MIN 합성으로 그려 배경까지 검어짐)
rep("surf.blit(o_scaled, (tx + odx, ty + ody), special_flags=pygame.BLEND_RGBA_MIN)", "surf.blit(o_scaled, (tx + odx, ty + ody))")
# 맵 끝에서 큰 효과 글자가 잘리던 것: 맵 안쪽으로 밀어 넣음
rep("            cr = pygame.Rect(0, 0, WIDTH, HEIGHT)\n        zoom = WIDTH / float(max(1, cr.w))\n", "            cr = pygame.Rect(0, 0, WIDTH, HEIGHT)\n        zoom = WIDTH / float(max(1, cr.w))\n        cr = cr.clip((0, 0, WIDTH, HEIGHT))\n")
# 줄어든 피해 숫자('-203 (감소)')가 캐릭터 위 숫자가 아니라 화면 위 자막으로 빠지던 것
rep('''                txt, col, life = e[1], e[2], e[3]
                opts = e[4] if len(e) >= 5 else {}
                num = self._is_damage_num(txt)
''', '''                txt, col, life = e[1], e[2], e[3]
                opts = e[4] if len(e) >= 5 else {}
                txt = _dt_n(txt)
                num = self._is_damage_num(txt)
''')
# 킬로그의 긴 이름이 젬 점수를 덮던 것
rep('            an = BRAWLER_KO_NAME.get(att.archetype, att.archetype) if att is not None else ""\n            vn = BRAWLER_KO_NAME.get(vic.archetype, vic.archetype)\n',
    '            an = _bs_lbl(BRAWLER_KO_NAME.get(att.archetype, att.archetype), 9) if att is not None else ""\n            vn = _bs_lbl(BRAWLER_KO_NAME.get(vic.archetype, vic.archetype), 9)\n')
rep("if p.is_human and p.control == getattr(self, 'cam_control', None)", "if p.is_human and getattr(p, 'control', None) == getattr(self, 'cam_control', None)")

# ── V106: '다시 플레이' 로 이어 하면 끝난 판이 메모리에 쌓이던 것 (판마다 약 45MB) ──
rep("                _gc.collect()\n                _gc.freeze()\n", "                _gc.unfreeze()\n                _gc.collect()\n                _gc.freeze()\n")
rep("                                old_cheat = world.cheat\n", "                                old_cheat = world.cheat\n                                world.screen = world._real_screen = world._cam_buf = None\n                                world = None\n")
rep("""                                world.cheat = old_cheat
                                world.is_duel_mode = duel_mode is not None
""", """                                world.cheat = old_cheat
                                world.is_duel_mode = duel_mode is not None
                                try:
                                    import gc as _gc
                                    _gc.unfreeze()
                                    _gc.collect()
                                    _gc.freeze()
                                    clock.tick()
                                except Exception:
                                    pass
""")

# ── V106: 화면에 나오는 스킬 이름이 실제 동작과 다르던 것 ──
for _a, _q, _e, _nq, _ne in (("medic", "치유 파동", "부활", "치유 파동", "치유 장판"), ("scout", "시야 확보", "빠른 타격", "전술 사격", "약점 조준"),
                             ("bruiser", "지면 강타", "광전사", "포탑 설치", "광전사"), ("frost", "얼음 화살", "눈보라", "빙결 강타", "눈보라"),
                             ("zeropang", "에너지 폭발", "시공간 균열", "에너지 함정", "부하 소환"), ("rewinder", "시간 역행", "시간 가속", "탄도 왜곡", "탄도 붕괴"),
                             ("sacrifice", "생명력 전환", "혈사포", "통치자", "혈사포"), ("jogo", "화력구", "개관철위산", "화산 폭발", "개관철위산"),
                             ("reze", "폭탄 투척", "자폭", "도약 폭발", "자폭"), ("gundevil", "탄환 소나기", "학살", "초고속 돌진", "학살"),
                             ("mahoraga", "적응의 수레바퀴", "퇴마의 검", "퇴마의 검", "적응의 법진")):
    rep('    "%s": {"Q": "%s", "E": "%s",' % (_a, _q, _e), '    "%s": {"Q": "%s", "E": "%s",' % (_a, _nq, _ne))
rep('"rewinder": {"Q": "탄도 왜곡", "E": "탄도 붕괴", "DASH": "시간 도약"}', '"rewinder": {"Q": "탄도 왜곡", "E": "탄도 붕괴", "DASH": "폭발 도약"}')
# 조건이 안 맞아 아무 일도 안 일어난 스킬은 쿨타임을 1초만 씀 (폭렬술사 E: 적 탄 없음, 덴지 E: 혈액 없음)
rep("                if not centers:\n                    return\n", "                if not centers:\n                    self._fail = True\n                    if hasattr(world, \"damage_texts\"):\n                        world.damage_texts.append([user.pos.copy(), \"적 탄이 없음\", (190, 190, 200), 0.8])\n                    return\n")
rep("                    # 혈액이 없으면 실패 메시지\n", "                    # 혈액이 없으면 실패 메시지\n                    self._fail = True\n")
rep("""        if fixed:
            try:
                g._bake()
            except Exception:
                pass
""", "")

# 별도 검증 3차: 줄어든 피해 숫자는 '숫자'로 보고 합계에 넣어야 화면에 나옴 (V105 에서 아예 안 보이던 것)
rep("        return text.lstrip('-').replace('.', '', 1).isdigit()\n", "        return _dt_n(text).lstrip('-').replace('.', '', 1).isdigit()\n")
rep("                v = abs(int(float(e[1])))\n", "                v = abs(int(float(_dt_n(e[1]))))\n")
rep("_LBL_MEMO = {}\n", "_LBL_MEMO = {}\n\n\ndef _dt_n(s):\n    s = str(s)\n    return s[:-5] if s.endswith(' (감소)') else s\n")
rep("        p.damage = 210; p.fire_rate = 0.3;", "        p.damage = 210 * _BAL101.get('lane_devil', 1.0); p.fire_rate = 0.3;")
rep("        p.damage = 95; p.fire_rate = 0.4;", "        p.damage = 95 * _BAL101.get('lane_devil', 1.0); p.fire_rate = 0.4;")
rep("            self.sans_dodge_chance = 0.90\n", "            self.sans_dodge_chance = 0.86\n")

rep("        if self.world.time < getattr(self, 'bs_inv_until', 0.0):\n            return 0.0\n        if dmg > 0 and attacker is not None and attacker is not self and getattr(attacker, 'team', None) != self.team:\n",
    "        if dmg > 0 and attacker is not None and attacker is not self:\n            dmg *= _OUT107.get(getattr(attacker, 'archetype', None), 1.0)\n        if self.world.time < getattr(self, 'bs_inv_until', 0.0):\n            return 0.0\n        if dmg > 0 and attacker is not None and attacker is not self and getattr(attacker, 'team', None) != self.team:\n")


# ── V108: 일시정지 메뉴 ──
rep("""                    if event.type == pygame.QUIT:
                        pygame.quit(); return
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False; back_to_menu = True
                        elif event.key == pygame.K_BACKSPACE:
                            running = False; back_to_menu = True
""", """                    if event.type == pygame.QUIT:
                        pygame.quit(); return
                    elif (event.type in _UX_BG and world.state == "playing") or (event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)):
                        if world.state == "match_over" or getattr(event, "unicode", "") == "leave" or _pause_menu(screen, font, world, _rank_opp is not None) == "quit":
                            running = False; back_to_menu = True
                        clock.tick()
                        break
                    elif event.type == pygame.KEYDOWN:
                        if event.key == -1:
                            pass
""")
rep("pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode='', scancode=0))\n                pygame.display.flip()\n", "pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode='leave', scancode=0))\n                pygame.display.flip()\n")
# 모드 카드: 마지막 줄 가운데 맞춤, 뒤로 버튼 통일
rep("    R = [pygame.Rect(x0 + (i % cols) * (cw + gap), y0 + (i // cols) * (ch + gap), cw, ch) for i in range(n)]\n    back = pygame.Rect(60, 60, 190, 84)\n",
    "    _last = n - (rows - 1) * cols\n    R = [pygame.Rect(x0 + (i % cols) * (cw + gap) + ((cols - _last) * (cw + gap) // 2 if i // cols == rows - 1 else 0), y0 + (i // cols) * (ch + gap), cw, ch) for i in range(n)]\n    back = pygame.Rect(60, 40, 170, 70)\n")
rep('ui.button(screen, back, "뒤로", "pm_back", (52, 58, 88), size=34)', 'ui.button(screen, back, "← 뒤로", "pm_back", (52, 54, 66), size=30)')
# 메뉴 왼쪽 위: 날개 달린 티어 문장이 글자를 덮던 것
rep("_rk.draw_emblem(screen, r.x + 82, r.centery, 46, _rk.tier_of(rt) if placed else -1, now)", "_rk.draw_emblem(screen, r.x + 80, r.centery, 38, _rk.tier_of(rt) if placed else -1, now)")
# 고르기 화면: 최근 탭, 이름과 그림 간격
rep('_PK_TABS = [("전체", None), ("원거리", "rng"), ("근접", "mel"), ("탱/서폿", "sup")]', '_PK_TABS = [("전체", None), ("최근", "rec"), ("원거리", "rng"), ("근접", "mel"), ("탱/서폿", "sup")]')
rep('        lst = [a for a in arch if want is None or _PK_ROLE.get(ARCHETYPE_ROLE.get(a, ""), "rng") == want]\n        _q = (sbox',
    '        lst = [a for a in rec if a in arch] if want == "rec" else [a for a in arch if want is None or _PK_ROLE.get(ARCHETYPE_ROLE.get(a, ""), "rng") == want]\n        _q = (sbox')
rep('    arch = [a for a in BRAWLER_TYPES if a not in exclude]\n    tab = 0\n    cols = 6\n', '    arch = [a for a in BRAWLER_TYPES if a not in exclude]\n    rec = _ux_recent()\n    tab = 0\n    cols = 6\n')
rep("trect = [pygame.Rect(WIDTH // 2 - 2 * 210 + i * 210 + 5, 160, 200, 62) for i in range(len(_PK_TABS))]", "trect = [pygame.Rect(WIDTH // 2 - 2 * 210 + i * 190 + 5, 160, 180, 62) for i in range(len(_PK_TABS))]")
rep('ui.text(screen, "검색 결과가 없어요", (area.centerx, area.y + 60), 34, (255, 140, 140), center=True, shadow=False)', 'ui.text(screen, "검색 결과가 없어요", (area.centerx, area.y + 60), 34, (255, 140, 140), center=True, shadow=False)\n        elif want == "rec" and not lst:\n            ui.text(screen, "아직 고른 캐릭터가 없어요", (area.centerx, area.y + 60), 34, (190, 200, 226), center=True, shadow=False)')
rep("        if picked is not None and _t.time() - pick_t > 0.22:\n            _sstop()\n", "        if picked is not None and _t.time() - pick_t > 0.22:\n            _sstop()\n            if random_token and picked != 'random':\n                _ux_recent(picked)\n")
rep("            _mw = rr.w - 36 - 116\n", "            _mw = rr.w - 36 - 132\n")

# PC 창
rep('        screen = pygame.display.set_mode((WIDTH, HEIGHT))\n', '        screen = _ux_pc_window()\n')
rep('pygame.display.set_caption("Offline Brawl-Style 3v3")', 'pygame.display.set_caption("유준스타즈" + ("" if TOUCHUI.ANDROID else "  ·  F11 전체 화면"))')
rep('        if key == "bgm":\n            _bs_music(_MUSIC[0] or "menu")\n', '        if key == "pcfull":\n            _BS_SET[key] = v\n            _ux_toggle_full()\n        elif key == "bgm":\n            _bs_music(_MUSIC[0] or "menu")\n')
rep("    bkr = tst.move(480, 0)\n", "    bkr = tst.move(480 if TOUCHUI.ANDROID else 240, 0)\n    if not TOUCHUI.ANDROID:\n        tst = pygame.Rect(-900, -900, 10, 10)\n")

# ======================= V109 =======================
# 화면이 흔들릴 때 긴 폰 양옆도 같이 흔들리게 (테두리가 어긋나 보이던 것)
rep("            r = r.move(random.randint(-_cur, _cur), random.randint(-_cur, _cur))\n        import time as _tm\n", "            r = r.move(random.randint(-_cur, _cur), random.randint(-_cur, _cur))\n        self._cam_rs = r\n        import time as _tm\n")
# 즐겨찾기 (카드 오른쪽 위 별) · 도감은 무브셋을 닫아도 보던 자리 그대로
rep('_PK_TABS = [("전체", None), ("최근", "rec"), ', '_PK_TABS = [("전체", None), ("즐겨찾기", "fav"), ("최근", "rec"), ')
rep('        lst = [a for a in rec if a in arch] if want == "rec" else ', '        lst = [a for a in (rec if want == "rec" else fav) if a in arch] if want in ("rec", "fav") else ')
rep('    rec = _ux_recent()\n', '    rec = _ux_recent()\n    fav = _ux_fav()\n')
rep('''                                _moveset_popup(screen, a)
                            else:
''', '''                                _moveset_popup(screen, a)
                            elif scr.tap[0] > r.right - 64 and scr.tap[1] < r.y + 54:
                                fav = _ux_fav(a)
                                break
                            elif title == "도감":
                                _moveset_popup(screen, a)
                                break
                            else:
''')
rep('        elif want == "rec" and not lst:\n', '        elif want == "fav" and not lst:\n            ui.text(screen, "카드 오른쪽 위 별을 누르면 여기에 모여요", (area.centerx, area.y + 60), 34, (190, 200, 226), center=True, shadow=False)\n        elif want == "rec" and not lst:\n')
rep("            pygame.draw.circle(screen, _rc if picked != a else (255, 255, 255), (rr.right - 26, rr.y + 26), 7)\n            nm = _tl_name(a)\n            ts = f_nm.render(nm, True, (255, 255, 255))\n            _mw", "            _ux_star(screen, rr.right - 28, rr.y + 27, a in fav)\n            pygame.draw.circle(screen, _rc if picked != a else (255, 255, 255), (rr.x + 25, rr.y + 84), 6)\n            nm = _tl_name(a)\n            ts = f_nm.render(nm, True, (255, 255, 255))\n            _mw")
rep("            screen.blit(f_rl.render(rl, True, (196, 188, 240)), (rr.x + 18, rr.y + 70))\n", "            screen.blit(f_rl.render(rl, True, (196, 188, 240)), (rr.x + 38, rr.y + 70))\n")
# 뒤로 버튼을 모든 화면에서 왼쪽 위로, 비게 된 아래는 목록을 넓힘
rep('"돌아가기", "tl_back", (60, 140, 170), size=38)', '"← 뒤로", "tl_back", (52, 54, 66), size=30)', 2)
rep('"돌아가기", "pn_back", (60, 140, 170), size=38)', '"← 뒤로", "pn_back", (52, 54, 66), size=30)')
rep("    back = pygame.Rect(WIDTH // 2 - 130, HEIGHT - 100, 260, 66)\n", "    back = pygame.Rect(60, 40, 170, 70)\n")
rep("    back = pygame.Rect(W // 2 - 140, H - 84, 280, 70)\n", "    back = pygame.Rect(60, 40, 170, 70)\n")
rep("    panel = pygame.Rect(60, 254, W - 120, H - 254 - 236)\n", "    panel = pygame.Rect(60, 254, W - 120, H - 254 - 172)\n")
rep("    back = pygame.Rect(WIDTH // 2 - 130, HEIGHT - 110, 260, 70)\n    panel = pygame.Rect(WIDTH // 2 - 560, 170, 1120, HEIGHT - 310)\n", "    back = pygame.Rect(60, 40, 170, 70)\n    panel = pygame.Rect(WIDTH // 2 - 560, 170, 1120, HEIGHT - 210)\n")
# 전투 화면 스킬 이름: 말줄임 대신 두 줄
rep("    ph = int(114 * k)\n    cx = WIDTH // 2\n    y0 = HEIGHT - ph - int(6 * k)\n", "    _f2 = self.get_font(int(9.5 * k), True)\n    ph = int((125 if any(_ux_two(_f2, _hud_ko(_v), bs + gp - 1)[1] for _p in plist for _v in (BRAWLER_SKILL_NAMES.get(_p.archetype) or {}).values()) else 114) * k)\n    cx = WIDTH // 2\n    y0 = HEIGHT - ph - int(6 * k)\n")
rep('''                ns = self.get_cached_text(fit_text_to_width(f2, nmx, bs + gp - 1), (190, 202, 236), f2)
                sc.blit(ns, (x + bs // 2 - ns.get_width() // 2, ty + bs + int(5 * k)))
''', '''                for _li, _lt in enumerate(_ux_two(f2, nmx, bs + gp - 1)):
                    if _lt:
                        ns = self.get_cached_text(_lt, (190, 202, 236), f2)
                        sc.blit(ns, (x + bs // 2 - ns.get_width() // 2, ty + bs + int((4 + 11 * _li) * k)))
''')
