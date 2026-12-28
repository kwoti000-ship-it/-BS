# -*- coding: utf-8 -*-
# V112: 미션 · 숙련도 · 처치 효과 · 3대3 결과표 (mission_code.py)
rep('if __name__ == "__main__":', open("mission_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_g, "도전의 탑",', '    (pygame.K_m, "오늘의 미션", "미션 · 꾸미기", (90, 200, 140)),\n    (pygame.K_g, "도전의 탑",')
rep('l not in _LB_BIG and l != "내 전적"]', 'l not in _LB_BIG and l not in ("내 전적", "오늘의 미션")]')
rep('            out.append(pygame.Rect(36, 30, 470, 150))\n', '            out.append(pygame.Rect(36, 30, 470, 150))\n        elif l == "오늘의 미션":\n            out.append(pygame.Rect(518, 30, 268, 150))\n')
rep('        if lab == "내 전적":\n            screen.blit(_g.slab(', '        if lab == "오늘의 미션":\n            _mi_card(ui, screen, r, k, now)\n        elif lab == "내 전적":\n            screen.blit(_g.slab(')
rep("                    elif event.key == pygame.K_g:\n                        run_tower(screen, font, key_config)\n",
    "                    elif event.key == pygame.K_g:\n                        run_tower(screen, font, key_config)\n                    elif event.key == pygame.K_m:\n                        _mi_screen(screen, font)\n")
rep("            _draw_main_menu(screen, two_players)\n            pygame.display.flip()\n", "            _draw_main_menu(screen, two_players)\n            _mi_strip(screen)\n            pygame.display.flip()\n")
rep("            _ux_star(screen, rr.right - 28, rr.y + 27, a in fav)\n", "            _ux_star(screen, rr.right - 28, rr.y + 27, a in fav)\n            _ml_badge(screen, a, rr.x + 160, rr.y + 84, 0.82)\n")
