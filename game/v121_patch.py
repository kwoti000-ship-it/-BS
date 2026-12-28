# -*- coding: utf-8 -*-
# V121: 보스 러시 (rush_code.py) · 유준볼 경기장 그리기 빠르게
rep('if __name__ == "__main__":', open("rush_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('        _YB_SPR["field"] = f\n', '        f.set_alpha(255, pygame.RLEACCEL)                                         # 대부분 투명한 그림: 투명 부분을 건너뛰어 빠름\n        _YB_SPR["field"] = f\n')
