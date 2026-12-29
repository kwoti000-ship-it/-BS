# -*- coding: utf-8 -*-
# V143: 중계 최적화 — 중계 화면(_lg)에서는 화면 전체를 덮는 연출·중간 버퍼·일반 경기용 글자를 건너뜀 (일반 경기는 그대로)
rep('''        _direct = TOUCHUI.ANDROID and (_camT0 is not None or not (self.time < self.screen_shake_until))
''', '''        _direct = "_lg" in self.__dict__ or TOUCHUI.ANDROID and (_camT0 is not None or not (self.time < self.screen_shake_until))
''')
rep('''        if self.time < self.screen_flash_until:
            ft = (self.screen_flash_until - self.time)
''', '''        if self.time < self.screen_flash_until and "_lg" not in self.__dict__:
            ft = (self.screen_flash_until - self.time)
''')
rep('''        self.draw_dc_top()
        if _camT is not None:
            self._cam_apply(_camT)
''', '''        self.draw_dc_top()
        if "_lg" in self.__dict__:
            return
        if _camT is not None:
            self._cam_apply(_camT)
''')
rep('''        if encore_left > 0:
            h_bar = int(min(150, 70 + encore_left * 4))
''', '''        if encore_left > 0 and "_lg" not in self.__dict__:
            h_bar = int(min(150, 70 + encore_left * 4))
''')
rep('if __name__ == "__main__":', open("league2_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('if __name__ == "__main__":', open("league3_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
