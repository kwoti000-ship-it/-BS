# 로컬 랭킹전: 메뉴 버튼 → 1대1(AI), 티어에 맞는 AI 배율, 레이팅·배치고사 반영
rep('    (pygame.K_4, "1대1 듀얼",', '    (pygame.K_r, "랭킹전", "AI 대전 · 티어 반영", (200, 80, 90)),\n    (pygame.K_4, "1대1 듀얼",')
rep("'온라인 1대1': 'online',", "'온라인 1대1': 'online', '랭킹전': 'trophy',")
rep('_REMATCH = [None]\n', '_REMATCH = [None]\n_RANK = [False]\n')
rep("        if _rm is not None:\n            mode = \"online_duel\"; selecting = False\n",
    "        _RANK[0] = False\n        if _rm is not None:\n            mode = \"online_duel\"; selecting = False\n")
rep("                    elif event.key == pygame.K_3:\n                        pass\n",
    "                    elif event.key == pygame.K_r:\n                        _RANK[0] = True\n                        solo_mode = None\n                        mode = \"duel\"; selecting = False\n"
    "                    elif event.key == pygame.K_3:\n                        pass\n")
rep("            TOUCHUI.in_match = True\n",
    '''            TOUCHUI.in_match = True
            _rank_opp = None
            if _RANK[0] and online_sess is None:
                import rating as _rk
                _rank_opp = _rk.my_rating()
                world.rank_mult = _rk.ai_mult(_rank_opp)
                _rk.begin_match(_rank_opp)
                if NETPLAY is not None:
                    try:
                        TOUCHUI.in_match = False          # 카드 위에 조작 버튼이 겹치지 않게
                        NETPLAY.ranked_intro(screen, world)
                    except Exception:
                        pass
                    TOUCHUI.in_match = True
                clock.tick()
''')
rep("                        _rt.show_blocking(screen, _rt.apply(_rs, None, False))\n",
    "                        if _rank_opp is not None:\n                            _res, _rank_opp = _rt.apply(_rs, _rank_opp, True, mode=\"랭킹전 AI\"), None\n"
    "                        else:\n                            _res = _rt.apply(_rs, None, False)\n"
    "                        TOUCHUI.in_match = False\n                        _rt.show_blocking(screen, _res)\n")
rep("            TOUCHUI.in_match = False\n            try:\n                import gc as _gc\n                _gc.unfreeze()\n",
    """            TOUCHUI.in_match = False
            if _rank_opp is not None and back_to_menu:          # 랭킹전 도중에 나가면 패배
                import rating as _rk
                _rk.show_blocking(screen, _rk.apply(0.0, _rank_opp, True, reason="중도 이탈", penalty=4, mode="랭킹전 AI"), 5.0)
                _rank_opp = None
            try:
                import gc as _gc
                _gc.unfreeze()
""")
rep("    def take_damage(self, dmg, attacker):\n",
    '''    def take_damage(self, dmg, attacker):
        _m = getattr(getattr(self, "world", None), "rank_mult", 1.0)
        if _m != 1.0 and attacker is not None:           # 랭킹전: AI 팀은 주는 피해 ×배율, 받는 피해 ÷배율
            _at = getattr(attacker, "team", None)
            if _at == 1 and self.team == 0:
                dmg *= _m
            elif _at == 0 and self.team == 1:
                dmg /= _m
''')
