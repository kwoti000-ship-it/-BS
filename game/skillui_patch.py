# -*- coding: utf-8 -*-
# 플레이 편의: 실제 효과에 맞는 스킬 아이콘 · 내 스킬 범위 표시 · 사용 불가 이유 표시 (화면에만 그림, 경기 계산에는 영향 없음)
_su_spec = open("skill_spec.json", encoding="utf-8").read()
rep('if __name__ == "__main__":\n    main()', '_SU = __import__("json").loads(r\'\'\'' + _su_spec + '\'\'\')\n' + open("skill_range.py", encoding="utf-8").read() + open("attack_path.py", encoding="utf-8").read() + open("skillui_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":\n    main()')
