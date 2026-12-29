# -*- coding: utf-8 -*-
# V149: 추격의 힘 + 맞수 (league10_code.py)
rep('if __name__ == "__main__":', open("league10_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
for _w, _i in (("3", 8), ("2", 16)):
    _s = " " * _i
    rep("\n" + _s + 'pygame.draw.circle(scr, (80, 180, 255) if team == 0 else (255, 80, 120), (x, y), r, %s)\n' % _w,
        "\n" + _s + 'if "_lgb" in self.__dict__:\n' + _s + '    _lgk_ring(self, scr, team, x, y, r, 1)\n' + _s + 'else:\n' + _s + '    pygame.draw.circle(scr, (80, 180, 255) if team == 0 else (255, 80, 120), (x, y), r, %s)\n' % _w)
