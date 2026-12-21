# -*- coding: utf-8 -*-
# dc_patch 이후 exec (take_damage 가 _take_damage_orig 로 바뀐 뒤)

# ---- 무적쉴드 카운터: 하이퍼차지 안 차는 버그 (관통 피해 분기가 return 하면서 공격자 충전을 건너뜀) ----
rep("    def _take_damage_orig(self, dmg, attacker):\n",
"""    def sc_hyper_start(self):
        # [하이퍼차지] 무적의 종말 (공격자로서 충전이 찰 때 발동)
        w = self.world
        self.hyper_charge_duration = 8.0
        self.hyper_charge_until = w.time + 8.0
        self.hyper_charge_speed_boost = 1.35
        self.speed_boost_until = max(getattr(self, "speed_boost_until", 0.0), self.hyper_charge_until)
        self.attack_boost_until = max(getattr(self, "attack_boost_until", 0.0), self.hyper_charge_until)
        for e in w.players:
            if not getattr(e, "alive", False) or getattr(e, "team", None) == getattr(self, "team", None):
                continue
            self.sc_dispel(e)
        if hasattr(w, "damage_texts"):
            w.damage_texts.append([self.pos.copy() + vec2(0, -44), "무적의 종말", (255, 80, 80), 1.6])
            w.damage_texts.append([self.pos.copy() + vec2(0, -72), "「무적은 사라졌다」", (255, 180, 170), 2.0])
        if hasattr(w, "flash"):
            w.flash.append(("sc_hyper", (255, 60, 60), 0.5))
        if hasattr(w, "shake"):
            w.shake.append(("sc_hyper", 24, 0.7))
        if hasattr(w, "skill_fx"):
            for _lay in range(6):
                w.skill_fx.append([self.pos.copy(), 0.0, 50 + _lay * 32, (255, 90, 90) if _lay % 2 == 0 else (140, 30, 30), 0.7])

    def _take_damage_orig(self, dmg, attacker):
""")
rep("            if self.hp <= 0:\n                # 관통 피해에는 무적/리바이브 기믹이 통하지 않는다 — 즉시 사망 처리\n",
"""            if attacker is not None and attacker is not self and getattr(attacker, "archetype", "") == "shield_counter" \
                    and not attacker.hyper_charge_active:
                attacker.hyper_charge = min(attacker.hyper_charge + dmg, attacker.hyper_charge_max)
                if attacker.hyper_charge >= attacker.hyper_charge_max:
                    attacker.hyper_charge_active = True
                    attacker.sc_hyper_start()
            if self.hp <= 0:
                # 관통 피해에는 무적/리바이브 기믹이 통하지 않는다 — 즉시 사망 처리
""")
