# -*- coding: utf-8 -*-
# V134: 컵 대회 (cup_code.py)
rep('if __name__ == "__main__":', open("cup_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_n, "서바이벌",', '    (pygame.K_j, "컵 대회", "8강 토너먼트", (230, 170, 60)),\n    (pygame.K_n, "서바이벌",')
rep('"서바이벌": "m_knockout"}', '"서바이벌": "m_knockout", "컵 대회": "trophy"}')
rep("                    elif event.key == pygame.K_n:\n                        _safe_run(run_survival,", "                    elif event.key == pygame.K_j:\n                        _safe_run(run_cup, screen, font, key_config)\n                    elif event.key == pygame.K_n:\n                        _safe_run(run_survival,")
rep('ui.text(screen, lab, (r.centerx, r.y + d + 16), 28, (255, 255, 255), center=True)', 'ui.text(screen, lab, (r.centerx, r.y + d + 16), 28 if r.w > 130 or len(lab) < 5 else 23, (255, 255, 255), center=True)')
