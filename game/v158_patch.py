# -*- coding: utf-8 -*-
# V153: 이유를 말하는 해설 (league18_code.py)
rep('if __name__ == "__main__":', open("league18_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('            accent_l = (255, 215, 215)\n        \n        # 체력바 바깥쪽 굵은 검은 테두리\n', '            accent_l = (255, 215, 215)\n        if "_lg_tc" in self.world.__dict__ and self.team in (0, 1):\n            bar_top_c, bar_bot_c, accent_l = self.world._lg_tc[self.team]\n        \n        # 체력바 바깥쪽 굵은 검은 테두리\n')
