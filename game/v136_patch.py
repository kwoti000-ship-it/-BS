# -*- coding: utf-8 -*-
# V136: 새로 생긴 것 (news_code.py)
rep('if __name__ == "__main__":', open("news_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep("    _tut_offer(screen, font, key_config)\n", "    _tut_offer(screen, font, key_config)\n    if _pg_load().get(\"xp\") and _pg_load().get(\"news\") != _NW_VER and not _outdated():\n        _safe_run(run_news, screen, font, key_config)\n")
rep("                    elif event.key == pygame.K_j:\n", "                    elif event.key == pygame.K_F9:\n                        _safe_run(run_news, screen, font, key_config)\n                    elif event.key == pygame.K_j:\n")
