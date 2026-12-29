# -*- coding: utf-8 -*-
# V128: 모험 (adv_code.py)
rep('if __name__ == "__main__":', open("adv_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_h, "레이드",', '    (pygame.K_x, "모험", "다섯 세계 15단계", (50, 165, 110)),\n    (pygame.K_h, "레이드",')
rep('_LB_BIG = {"도전의 탑": (-206, 184), "레이드": (-206, 184),', '_LB_BIG = {"도전의 탑": (-206, 184), "레이드": (-206, 184), "모험": (-206, 184),')
rep('if l not in ("도전의 탑", "레이드") else pygame.Rect(WIDTH - 576 + (272 if l == "레이드" else 0), 338 + y, 258, h))', 'if l not in ("도전의 탑", "레이드", "모험") else pygame.Rect(WIDTH - 576 + {"도전의 탑": 0, "레이드": 180, "모험": 360}[l], 338 + y, 170, h))')
rep('        elif lab in ("도전의 탑", "레이드"):\n', '        elif lab in ("도전의 탑", "레이드", "모험"):\n')
rep("                    elif event.key == pygame.K_n:\n                        _safe_run(run_survival,", "                    elif event.key == pygame.K_x:\n                        _safe_run(run_adventure, screen, font, key_config)\n                    elif event.key == pygame.K_n:\n                        _safe_run(run_survival,")
