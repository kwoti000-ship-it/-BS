# -*- coding: utf-8 -*-
# V116: 온라인 협동 레이드
rep("            mode = \"online3p\" if online_sess.comp == 3 else", "            if online_sess.comp == 7:\n                _safe_run(run_raid_online, screen, font, key_config, online_sess)\n                _bs_music(\"menu\")\n                continue\n            mode = \"online3p\" if online_sess.comp == 3 else")
rep("                        run_tower(screen, font, key_config)\n", "                        _safe_run(run_tower, screen, font, key_config)\n")
rep("                        run_raid(screen, font, key_config)\n", "                        _safe_run(run_raid, screen, font, key_config)\n")
rep("                        _mi_screen(screen, font)\n", "                        _safe_run(_mi_screen, screen, font)\n")
rep("                        run_tutorial(screen, font, key_config)\n", "                        _safe_run(run_tutorial, screen, font, key_config)\n")
rep("        _ui95_player_huds(self, hud_players)\n\n", "        if self.__dict__.get('_rd') is not None:\n            hud_players = [_rd_me(self)]\n        _ui95_player_huds(self, hud_players)\n\n")
