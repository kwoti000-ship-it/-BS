# -*- coding: utf-8 -*-
# V142: AI 리그 중계 (league_code.py)
rep('if __name__ == "__main__":', open("league_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep("                    elif event.key == pygame.K_F9:\n", "                    elif event.key == pygame.K_F10:\n                        _safe_run(run_league, screen, font, key_config)\n                    elif event.key == pygame.K_F9:\n")
