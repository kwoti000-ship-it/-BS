# -*- coding: utf-8 -*-
# V95: AI 벽 감지 (ai5_code.py)
rep("""            if not b.alive or not b.owner or b.owner.team == self.team:
                continue
            rel = self.pos - b.pos
""", """            if not b.alive or not b.owner or b.owner.team == self.team:
                continue
            if _w5_blocked(self, b):
                continue
            rel = self.pos - b.pos
""")
rep("""            to_me = self.pos - b.pos
            d = to_me.length()
            if d > 260 or d == 0:
                continue
            v = b.vel
""", """            to_me = self.pos - b.pos
            d = to_me.length()
            if d > 260 or d == 0:
                continue
            if _w5_blocked(self, b):
                continue
            v = b.vel
""")
rep("        if getattr(self, '_bs_objpath', _BS_OBJPATH_DEFAULT[0]):\n", "        if getattr(self, '_bs_objpath', _BS_OBJPATH_DEFAULT[0]) or (getattr(w.grid, 'walls', False) and _ai3_k(self, '_ai5_nav')):\n")
rep('if __name__ == "__main__":', open("ai5_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
