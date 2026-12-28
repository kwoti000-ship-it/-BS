# -*- coding: utf-8 -*-
# V111: 변칙전 (rules_code.py) · 3대3 내 캐릭터 고르기
rep('if __name__ == "__main__":', open("rules_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_g, "도전의 탑",', '    (pygame.K_v, "변칙전", "매판 규칙이 바뀌는 3대3", (210, 90, 220)),\n    (pygame.K_g, "도전의 탑",')
rep('"도전의 탑": "tower"}\n    ui.text(', '"도전의 탑": "tower", "변칙전": "m_random"}\n    ui.text(')
rep("            archs = [pool.pop() for _ in range(3)]\n", "            archs = _rl_archs(self, team, pool)\n")
rep("            lane_vals = [-1, 0, 1]\n", "            lane_arch = _rl_lane(team, lane_arch)\n            lane_vals = [-1, 0, 1]\n")
rep("        _RANK[0] = False\n        if _rm is not None:\n", "        _RANK[0] = False\n        _RL[0] = _RL_ME[0] = None\n        if _rm is not None:\n")
# 기본 3대3: 모드를 고른 뒤 내 캐릭터도 고름
rep('''                            mode = _pk
                            selected_map_data = pick_map("knockout" if _pk == "default" else _pk)[1]
                            solo_mode = "3v3"
                            selecting = False
''', '''                            _me3 = _bs_pick(screen, "기본 3v3", "내가 쓸 브롤러를 골라요 · 팀원과 상대는 랜덤", random_token=True)
                            if _me3 is None:
                                continue
                            _RL_ME[0] = None if _me3 == "random" else _me3
                            mode = _pk
                            selected_map_data = pick_map("knockout" if _pk == "default" else _pk)[1]
                            solo_mode = "3v3"
                            selecting = False
                    elif event.key == pygame.K_v:
                        _pk = random.choice(["default", "gemgrab", "hotzone", "yujunball"])
                        _me3 = _bs_pick(screen, "변칙전", "내가 쓸 브롤러를 골라요 · 규칙은 고른 다음에 뽑아요", random_token=True)
                        _rl = _rl_screen(screen, _MODE_CARD[_pk][0]) if _me3 is not None else None
                        if _rl is not None:
                            _RL[0] = _rl
                            _RL_ME[0] = None if _me3 == "random" else _me3
                            mode = _pk
                            selected_map_data = pick_map("knockout" if _pk == "default" else _pk)[1]
                            solo_mode = "3v3"
                            selecting = False
''')
# 다시 플레이: 변칙전은 규칙과 모드를 새로 뽑음
rep('''                                elif solo_mode == "3v3":
''', '''                                elif solo_mode == "3v3":
                                    if _RL[0]:
                                        mode = target_mode = random.choice(["default", "gemgrab", "hotzone", "yujunball"])
                                        TOUCHUI.in_match = False
                                        _RL[0] = _rl_screen(screen, _MODE_CARD[target_mode][0]) or _rl_draw2(_RL[0])
                                        TOUCHUI.in_match = True
''')
