# -*- coding: utf-8 -*-
# V150: 이긴 팀도 조합 교체 + 진 팀이 모드 선택 (league11_code.py)
rep('            m["mode"] = order[m["set"] % len(order)]\n', '            left = [k for k in order if k not in [q[0] for q in m["log"]]] or order\n            m["mode"] = _lgw_mode(m, cast, left) if m["log"] and m["ru"] != "king" else left[0]\n')
rep('if __name__ == "__main__":', open("league11_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
