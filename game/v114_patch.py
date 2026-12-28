# -*- coding: utf-8 -*-
# V114: 레이드 (raid_code.py)
rep('if __name__ == "__main__":', open("raid_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    (pygame.K_g, "도전의 탑",', '    (pygame.K_h, "레이드", "거대 보스 · AI 팀원 둘", (225, 70, 90)),\n    (pygame.K_g, "도전의 탑",')
rep('_LB_BIG = {"도전의 탑": (-206, 184),', '_LB_BIG = {"도전의 탑": (-206, 184), "레이드": (-206, 184),')
rep('            out.append(pygame.Rect(WIDTH - 576, 338 + y, 530, h))\n', '            out.append(pygame.Rect(WIDTH - 576, 338 + y, 530, h) if l not in ("도전의 탑", "레이드") else pygame.Rect(WIDTH - 576 + (272 if l == "레이드" else 0), 338 + y, 258, h))\n')
rep('        if lab == "오늘의 미션":\n            _mi_card(ui, screen, r, k, now)\n', '        if lab == "오늘의 미션":\n            _mi_card(ui, screen, r, k, now)\n        elif lab in ("도전의 탑", "레이드"):\n            _rd_menu_card(ui, screen, r, lab, k, now)\n')
rep("                    elif event.key == pygame.K_g:\n                        run_tower(screen, font, key_config)\n",
    "                    elif event.key == pygame.K_g:\n                        run_tower(screen, font, key_config)\n                    elif event.key == pygame.K_h:\n                        run_raid(screen, font, key_config)\n")
rep('an = _bs_lbl(BRAWLER_KO_NAME.get(att.archetype, att.archetype), 9)', 'an = _bs_lbl(getattr(att, "_rd_nm", None) or BRAWLER_KO_NAME.get(att.archetype, att.archetype), 9)')
rep("'kname': BRAWLER_KO_NAME.get(getattr(killer, 'archetype', ''), '')}", "'kname': getattr(killer, '_rd_nm', None) or BRAWLER_KO_NAME.get(getattr(killer, 'archetype', ''), '')}")
rep('                wins = self.rounds_won.get(team, 0)\n                \n                if self.is_3p:\n', '                wins = self.rounds_won.get(team, 0)\n                if self.__dict__.get("_rd") is not None:\n                    continue\n                if self.is_3p:\n')
rep('or getattr(self, "_tut", False):\n            return r\n        t = self.time\n', 'or getattr(self, "_tut", False) or (self.__dict__.get("_rd") is not None and attacker.team == 1):\n            return r\n        t = self.time\n')
