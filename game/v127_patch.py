# -*- coding: utf-8 -*-
# V127: 바닥 3D 그림 (floor_code.py)
rep('if __name__ == "__main__":', open("floor_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('    fa, fb, top, front, edge = _MAP_THEME.get(self.mode) or _MAP_THEME[None]\n    g, T = self.grid, TILE\n    old = s.get_clip()\n', '    fa, fb, top, front, edge = _FL_WALL.get(self.__dict__.get("floor")) or _MAP_THEME.get(self.mode) or _MAP_THEME[None]\n    g, T = self.grid, TILE\n    fl = _fl_of(self)\n    old = s.get_clip()\n')
rep('            r = (x * T, y * T, T, T)\n            pygame.draw.rect(s, (fa if (x // 2) % 2 else fb) if pitch', '            r = (x * T, y * T, T, T)\n            if fl is not None:\n                s.blit(fl, r[:2], r)\n                continue\n            pygame.draw.rect(s, (fa if (x // 2) % 2 else fb) if pitch')
