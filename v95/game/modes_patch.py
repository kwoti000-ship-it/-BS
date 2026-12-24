# -*- coding: utf-8 -*-
# V95: 맵 정리 · 유준볼 · 미러전 · 혼자 할 때 모드 선택 (modes_code.py) 연결
import re as _re95

# ---- 모드 이름·추첨 ----
rep('    "brawlball": "브롤 볼",\n', '    "brawlball": "브롤 볼",\n    "yujunball": "유준볼",\n    "mirror": "미러전",\n')
rep('    "hotzone": "핫 존 맵",\n', '    "hotzone": "핫 존 맵",\n    "yujunball": "유준볼 경기장",\n')
rep('    modes = ["heist", "gemgrab", "knockout", "hotzone", "boss"]\n', '    modes = ["heist", "gemgrab", "knockout", "hotzone", "boss", "yujunball"]\n')
rep('"hotzone": "핫 존", "boss": "보스 사냥"}\n    descs = {', '"hotzone": "핫 존", "boss": "보스 사냥", "yujunball": "유준볼"}\n    descs = {"yujunball": "공을 차서 2골 먼저", ')
rep('"hotzone": (0, 196, 113), "boss": (200, 60, 60)}\n', '"hotzone": (0, 196, 113), "boss": (200, 60, 60), "yujunball": (50, 160, 230)}\n    _mname, _mdata = "평지", None\n')
rep('    cw, ch, gap = 300, 300, 20\n    x0 = WIDTH // 2 - (cw * 5 + gap * 4) // 2\n', '    cw, ch, gap = 286, 300, 18\n    x0 = WIDTH // 2 - (cw * 6 + gap * 5) // 2\n    _mname, _mdata = pick_map(target)\n')
rep('"경쟁전 · 평지 맵", (WIDTH // 2, 232)', '"경쟁전" if t < total else "경쟁전 · " + _mname, (WIDTH // 2, 232)')
rep('        target = "hotzone"\n    return target, "평지", generate_empty_map()\n', '        target = "hotzone"\n    return target, _mname, _mdata\n')

# ---- 옛 룰렛(안 쓰는 함수)도 새 맵으로 ----
rep('    target_map_name = "평지"\n    target_map_data = generate_empty_map()\n', '    target_map_name, target_map_data = pick_map(target_mode)\n')

# ---- 메인 메뉴 ----
rep('(pygame.K_4, "1대1 듀얼", "평지 일대일", (60, 150, 110))', '(pygame.K_4, "1대1 듀얼", "모드 고르기 · AI 대전", (60, 150, 110))')
rep('(pygame.K_1, "기본 3v3", "기본 지형", (60, 120, 190))', '(pygame.K_1, "기본 3v3", "모드 고르기 · AI 팀원", (60, 120, 190))')
rep('(pygame.K_5, "1대1 연습장", "캐릭터 선택", (110, 100, 190))', '(pygame.K_5, "1대1 연습장", "캐릭터 · 모드 고르기", (110, 100, 190))')
rep('        selected_map_data = None\n        \n        if _rm is not None:', '        selected_map_data = None\n        solo_mode = None\n        \n        if _rm is not None:')
rep('''                    if event.key == pygame.K_1:
                        mode = "default"; selecting = False
''', '''                    if event.key == pygame.K_1:
                        _pk = select_play_mode(screen, "기본 3v3", "팀원 둘과 같이 싸워요 · 랜덤 또는 원하는 모드 하나", ["random", "default", "gemgrab", "hotzone", "yujunball"])
                        if _pk is not None:
                            if _pk == "random":
                                _pk = random.choice(["default", "gemgrab", "hotzone", "yujunball"])
                            mode = _pk
                            selected_map_data = pick_map("knockout" if _pk == "default" else _pk)[1]
                            solo_mode = "3v3"
                            selecting = False
''')
rep('''                    elif event.key == pygame.K_4:
                        mode = "duel"; selecting = False
''', '''                    elif event.key == pygame.K_4:
                        _pk = select_play_mode(screen, "1대1 듀얼", "랜덤 브롤러 3명씩 · 랜덤 또는 원하는 모드 하나", ["random"] + _BS_ALL_MODES + ["mirror3"])
                        if _pk is not None:
                            solo_mode = _pk
                            mode = "duel"; selecting = False
''')
rep('three_p_mode = random.choice(["knockout", "gemgrab", "heist", "hotzone"])\n                        mode = three_p_mode\n', 'three_p_mode = random.choice(["knockout", "gemgrab", "heist", "hotzone"])\n                        mode = three_p_mode\n')
rep('                        selected_map_data = generate_empty_map()\n                        competitive_lineups = None\n                        competitive_loadouts = None\n                        duel_mode = None\n', '                        selected_map_data = pick_map(three_p_mode)[1]\n                        competitive_lineups = None\n                        competitive_loadouts = None\n                        duel_mode = None\n')
rep('''        three_p_selected_map = selected_map_data if is_3p else None
        selected_map_data = None
''', '''        three_p_selected_map = selected_map_data if is_3p else None
        _solo_map = selected_map_data if solo_mode == "3v3" else None
        selected_map_data = _solo_map
''')
rep('''            practice_pair = select_practice_pair(screen, font)
            if practice_pair is None:
                continue
''', '''            practice_pair = select_practice_pair(screen, font)
            if practice_pair is None:
                continue
            _pk = select_play_mode(screen, "1대1 연습장", "이 둘로 어떤 모드를 연습할까요? · 랜덤 또는 원하는 모드 하나", ["random", "free"] + _BS_ALL_MODES)
            if _pk is None:
                continue
            solo_mode = random.choice(_BS_ALL_MODES) if _pk == "random" else _pk
''')
rep('                mode = random.choice(["knockout", "gemgrab", "heist", "hotzone"])\n                selected_map_data = generate_empty_map()\n', '                mode = random.choice(["knockout", "gemgrab", "heist", "hotzone"])\n                selected_map_data = pick_map(mode)[1]\n')

# ---- 듀얼: 고른 모드 / 미러전 (온라인 미러전도 같은 길) ----
rep('''            duel_mode = random.choice(["gemgrab", "knockout", "hotzone", "heist", "boss"])
            globals()["_BOSS_NEXT"] = duel_mode == "boss"
            if duel_mode == "boss":
                duel_mode = "hotzone"
            duel_map_data = generate_empty_map()  # 무조건 평지 맵
''', '''            _need = {4: 2, 5: 3}.get(online_sess.comp) if online_sess is not None else (2 if solo_mode == "mirror3" else None)
            duel_mode = random.choice(["gemgrab", "knockout", "hotzone", "heist", "boss", "yujunball"])
            if online_sess is None and solo_mode in _BS_ALL_MODES:
                duel_mode = solo_mode
            if _need:
                duel_mode = "knockout"
            globals()["_BOSS_NEXT"] = duel_mode == "boss"
            _dname, duel_map_data = pick_map(duel_mode)
            comp_map_name = _dname
            if duel_mode == "boss":
                duel_mode = "hotzone"
''')
rep('''            two_players = False
            mode = "competitive"  # 경쟁전 모드로 실행
''', '''            two_players = False
            if _need:                       # 서든데스 미러전: 매 판 같은 랜덤 캐릭터
                competitive_lineups, competitive_loadouts = _mirror_lineups(_need)
                _MIRROR[0] = _need
            mode = "competitive"  # 경쟁전 모드로 실행
        elif mode == "practice" and solo_mode in _BS_ALL_MODES:      # 연습장: 고른 두 브롤러로 고른 모드
            def _prac_new():
                _pool = [x for x in BRAWLER_TYPES if x not in ("heist_safe", "sandbag", "random")]
                _a, _b = practice_pair
                _a = random.choice(_pool) if _a == "random" else _a
                _b = random.choice([x for x in _pool if x != _a]) if _b == "random" else _b
                return ([_a], [_b]), {0: [random_loadout_for_brawler(_a)], 1: [random_loadout_for_brawler(_b)]}
            competitive_lineups, competitive_loadouts = _prac_new()
            _MIRROR_RAW[0] = competitive_lineups[0] == competitive_lineups[1]
            comp_mode = "hotzone" if solo_mode == "boss" else solo_mode
            globals()["_BOSS_NEXT"] = solo_mode == "boss"
            comp_map_name, comp_map_data = pick_map(solo_mode)
            mode = "competitive"
''')
# 다시 플레이: 맵·랜덤 브롤러를 새로 뽑음
rep('''                                    map_data_to_use = generate_empty_map()
                                _BS_OFF[0] = online_sess is None
''', '''                                    map_data_to_use = pick_map(target_mode)[1]
                                elif solo_mode == "3v3":
                                    map_data_to_use = pick_map("knockout" if target_mode == "default" else target_mode)[1]
                                elif practice_pair is not None and solo_mode in _BS_ALL_MODES:
                                    competitive_lineups, competitive_loadouts = _prac_new()
                                    _MIRROR_RAW[0] = competitive_lineups[0] == competitive_lineups[1]
                                    globals()["_BOSS_NEXT"] = solo_mode == "boss"
                                    map_data_to_use = pick_map(solo_mode)[1]
                                _BS_OFF[0] = online_sess is None
''')
rep('NETPLAY.ONLINE_MOD[0] = 0 if online_sess.comp == 3 else online_sess.comp\n            NETPLAY.TEAM_N[0] = online_sess.n if (online_sess.n >= 3 and online_sess.comp != 3) else 0\n',
    'NETPLAY.ONLINE_MOD[0] = 0 if online_sess.comp in (3, 4, 5) else online_sess.comp\n            NETPLAY.TEAM_N[0] = online_sess.n if (online_sess.n >= 3 and online_sess.comp not in (3, 4, 5)) else 0\n')

# ---- 유준볼: 5초 부활, 짧은 무적 ----
rep('p_current.kof_respawn_at = self.time + RESPAWN_TIME', 'p_current.kof_respawn_at = self.time + (5.0 if self.mode == "yujunball" else RESPAWN_TIME)')
rep('p_new.shield_until = self.time + 4.0', 'p_new.shield_until = self.time + (2.0 if self.mode == "yujunball" else 4.0)')
rep('            if self.mode in ("gemgrab", "heist", "hotzone"):\n                start_idx = 0\n                data["next_index"] = {0: 1, 1: 1}', '            if self.mode in ("gemgrab", "heist", "hotzone", "yujunball"):\n                start_idx = 0\n                data["next_index"] = {0: 1, 1: 1}')
rep('    objm = mode in ("gemgrab", "hotzone", "heist") or getattr(w, "boss_hunt", False)', '    objm = mode in ("gemgrab", "hotzone", "heist", "yujunball") or getattr(w, "boss_hunt", False)')

rep('            speed *= getattr(self, "_orb_sp", 1.0)\n', '            speed *= getattr(self, "_orb_sp", 1.0) * getattr(self, "_yb_sp", 1.0)      # 유준볼: 공을 들면 조금 느려짐\n')
# ---- 기록·티어표·밴픽에 새 모드 녹이기 ----
rep("""            mode, map_id = "boss", ("boss" if map_id == "hotzone" else map_id)
""", """            mode, map_id = "boss", ("boss" if map_id == "hotzone" else map_id)
        if getattr(world, "mirror", None):
            mode, map_id = "mirror", "mirror"
""")
rep('("heist", "하이스트"), ("boss", "보스사냥")]\n\n\ndef _tl_role(a):', '("heist", "하이스트"), ("boss", "보스사냥"), ("yujunball", "유준볼")]\n\n\ndef _tl_role(a):')
rep("            bw = (info.right - 24 - bx0 - 4 * 10) // 5\n", "            bw = (info.right - 24 - bx0 - (len(_TL_MODE_TABS) - 2) * 10) // (len(_TL_MODE_TABS) - 1)\n")
rep('MAP_NAMES["boss"] = "보스 사냥 맵"\n', 'MAP_NAMES["boss"] = "보스 사냥 맵"\nMAP_NAMES["mirror"] = "미러전"\n_DR_MODE_KO["yujunball"] = "유준볼"\n_DR_MODE_BAN_TIP["yujunball"] = "공 들고 뚫는 돌진형·밀쳐내기가 제일 무서워! 빠른 애부터 막자!"\n')
rep('           "boss": ("rot", 8, 0.5, 1.0), "heist": ("relay", 0, 0.2, 1.0)}\n', '           "boss": ("rot", 8, 0.5, 1.0), "heist": ("relay", 0, 0.2, 1.0), "yujunball": ("chain", 6, 0.5, 1.0)}\n')
rep('"boss": (1.8, 0.5, 0.4, 0.2, 0.2, 0.2)}      # 무게', '"boss": (1.8, 0.5, 0.4, 0.2, 0.2, 0.2), "yujunball": (1.8, 0.6, 0.4, 0.9, 0.4, 0.2)}      # 무게')

rep('if __name__ == "__main__":', open("modes_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
