# -*- coding: utf-8 -*-
# V118: 온라인 협동 3대3 (coop_code.py)
rep('if __name__ == "__main__":', open("coop_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep("                if self.two_players:\n                    if team == 0 and lane_i == 1:\n", "                _cs = _co_slot(self, team, lane_i)\n                if _cs is not None:\n                    is_human, control = _cs\n                elif self.two_players:\n                    if team == 0 and lane_i == 1:\n")
rep("            if online_sess.comp == 7:\n                _safe_run(run_raid_online,", "            if online_sess.comp in (7, 8):\n                _safe_run(run_raid_online if online_sess.comp == 7 else run_coop_online,")
rep("        if self.__dict__.get('_rd') is not None:\n            hud_players = [_rd_me(self)]\n", "        if self.__dict__.get('_rd') is not None:\n            hud_players = [_rd_me(self)]\n        elif self.__dict__.get('_co'):\n            _cc = getattr(self, 'cam_control', None) or 'wasd'\n            hud_players = [p for p in self.humans if getattr(p, 'control', None) == _cc][:1] or hud_players[:1]\n")
rep('            lab = "P%d  %d%%" % (tm + 1, int(pr))\n', '            lab = ("%s  %d%%" % (("우리 팀", "AI 팀")[tm], int(pr))) if self.__dict__.get("_co") else "P%d  %d%%" % (tm + 1, int(pr))\n')
rep('render("P%d" % (tm + 1) + (" 나" if tm == mt else ""), True, TC[tm])', 'render(("우리 팀", "AI 팀")[tm] if self.__dict__.get("_co") and tm < 2 else "P%d" % (tm + 1) + (" 나" if tm == mt else ""), True, TC[tm])')
