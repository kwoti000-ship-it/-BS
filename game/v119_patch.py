# -*- coding: utf-8 -*-
# V119: 업적 · 칭호 (ach_code.py)
rep('if __name__ == "__main__":', open("ach_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep("            ui.text(screen, name, (r.x + 164, r.y + 34), 40, (255, 255, 255))\n            ui.text(screen, line, (r.x + 164, r.y + 90), 25, (206, 200, 246), bold=False)\n",
    "            ui.text(screen, name, (r.x + 164, r.y + (14 if _ac_title() else 34)), 40, (255, 255, 255))\n            ui.text(screen, line, (r.x + 164, r.y + (62 if _ac_title() else 90)), 25, (206, 200, 246), bold=False)\n            _ac_tag(screen, _ac_title(), (r.x + 160, r.y + 123), 22, center=False)\n")
