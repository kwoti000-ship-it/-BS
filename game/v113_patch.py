# -*- coding: utf-8 -*-
# V113: 도감 스킬 시연 (demo_code.py)
rep('if __name__ == "__main__":', open("demo_code.py", encoding="utf-8").read() + '\n\nif __name__ == "__main__":')
rep('        for k, lab, col, r in R:\n            ui.button(screen, r, lab, "pz_" + k, col, size=40)\n', '        for k, lab, col, r in R:\n            ui.button(screen, r, lab, "pz_" + k, col, size=40)\n        _dm_pause(ui, screen, world, ask)\n')
# 버그: 철갑병 · 풀레이지는 E 가 아예 안 붙어 있어서 버튼을 눌러도 아무 일이 없었음
rep("        self.skill_e = None\n        self.skill = self.skill_q\n", """        self.skill_e = None
        if self.archetype in ("warden", "full_rage"):
            self.skill_q = Skill(9.0 if self.archetype == "warden" else 8.0)
            self.skill_q.mode = "q"
            self.skill_e = Skill(9.0 if self.archetype == "warden" else 22.0)
            self.skill_e.mode = "e"
        self.skill = self.skill_q
""")
rep("""        elif user.archetype == "warden":
            dur = 6.0
""", """        elif user.archetype == "warden" and getattr(self, "mode", "q") == "q":          # 철갑 충격: 땅을 내리쳐 주변 적을 밀어내고 느리게
            _ww = user.world
            _ww.skill_fx.append([user.pos.copy(), 0.0, 185.0, (190, 205, 240), 0.4])
            _nfx(_ww, 'ring', user.pos.copy(), 0.45, r0=30, r1=190, c=(200, 215, 250))
            for p in list(_ww.players):
                if p.alive and p.team != user.team and (p.pos - user.pos).length() <= 185 + p.radius:
                    p.take_damage(user.damage * 1.0, user)
                    _dv = p.pos - user.pos
                    p.knockback_dir = _dv.normalize() if _dv.length_squared() > 0 else vec2(1, 0)
                    p.knockback_speed = 420.0
                    p.knockback_until = max(getattr(p, "knockback_until", 0.0), _ww.time + 0.2)
                    p.slow_until = max(getattr(p, "slow_until", 0.0), _ww.time + 1.0)
                    p.slow_amount = max(getattr(p, "slow_amount", 0.0), 0.35)
        elif user.archetype == "warden":
            dur = 6.0
""")
rep('                    if hasattr(target, "skill_q"): target.skill_q.ready_at = world.time + 3.0\n                    if hasattr(target, "skill_e"): target.skill_e.ready_at = world.time + 3.0\n                    target.skill_silence_until = world.time + 3.0 # 3초 침묵 추가\n',
    '                    for _s in (getattr(target, "skill_q", None), getattr(target, "skill_e", None)):\n                        if _s is not None:\n                            _s.ready_at = max(_s.ready_at, world.time + 0.8)\n                    target.skill_silence_until = max(getattr(target, "skill_silence_until", 0.0), world.time + 0.8)\n')
rep('                    target.frozen_until = max(getattr(target, "frozen_until", 0.0), world.time + 0.8) # 짧은 스턴\n', '                    target.frozen_until = max(getattr(target, "frozen_until", 0.0), world.time + 0.25)\n')
