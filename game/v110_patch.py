# -*- coding: utf-8 -*-
# V110: 도전의 탑 · 연속 처치 (tower_code.py, streak_code.py)
rep('if __name__ == "__main__":', open("tower_code.py", encoding="utf-8").read() + "\n\n" + open("streak_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_9, "훈련장",', '    (pygame.K_g, "도전의 탑", "이길 때마다 능력을 하나씩", (236, 150, 60)),\n    (pygame.K_9, "훈련장",')
rep('_LB_BIG = {"랭킹전": (0, 250), "온라인 1대1": (274, 190), "경쟁전": (488, 170)}', '_LB_BIG = {"도전의 탑": (-206, 184), "랭킹전": (0, 250), "온라인 1대1": (274, 190), "경쟁전": (488, 170)}')
rep('tint = {"랭킹전": (240, 92, 130),', 'tint = {"도전의 탑": (240, 150, 50), "랭킹전": (240, 92, 130),')
rep('"도감": "card", "튜토리얼": "pad"}\n    ui.text(', '"도감": "card", "튜토리얼": "pad", "도전의 탑": "tower"}\n    ui.text(')
rep("                    elif event.key == pygame.K_u:\n                        run_tutorial(screen, font, key_config)\n",
    "                    elif event.key == pygame.K_u:\n                        run_tutorial(screen, font, key_config)\n                    elif event.key == pygame.K_g:\n                        run_tower(screen, font, key_config)\n")
