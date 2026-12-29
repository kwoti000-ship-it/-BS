# -*- coding: utf-8 -*-
# V124: 서바이벌 (surv_code.py)
rep('if __name__ == "__main__":', open("surv_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_g, "도전의 탑",', '    (pygame.K_n, "서바이벌", "괴물 떼에서 혼자 버티기", (80, 180, 110)),\n    (pygame.K_g, "도전의 탑",')
rep('"도전의 탑": "tower", "변칙전": "m_random"}\n    ui.text(', '"도전의 탑": "tower", "변칙전": "m_random", "서바이벌": "m_knockout"}\n    ui.text(')
rep("                    elif event.key == pygame.K_g:\n                        _safe_run(run_tower, screen, font, key_config)\n", "                    elif event.key == pygame.K_g:\n                        _safe_run(run_tower, screen, font, key_config)\n                    elif event.key == pygame.K_n:\n                        _safe_run(run_survival, screen, font, key_config)\n")

# V124: 협동 서바이벌 (survnet_code.py)
rep('if __name__ == "__main__":', open("survnet_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
