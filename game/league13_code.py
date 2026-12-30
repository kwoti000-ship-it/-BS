# ================ V152: 기록은 실제로 깎을 수 있던 만큼만 (즉사기 피해 수십만이 기록표·MVP를 망치던 것) ================
_lgt_take_prev = Player.take_damage


def _lgt_take(self, dmg, attacker, *a, **k):
    if attacker is None or "_lgb" not in self.world.__dict__ or not hasattr(attacker, "damage_dealt"):
        return _lgt_take_prev(self, dmg, attacker, *a, **k)
    b, h = attacker.damage_dealt, max(0.0, self.hp)
    o = attacker if attacker.__dict__.get("_lg") else getattr(attacker, "owner", None) or getattr(attacker, "summoner", None)
    g = o.__dict__.get("_lg") if o is not None and hasattr(o, "__dict__") else None
    if g and g[0] != self.team:
        self.__dict__["_lg_hit"] = (self.world.time, g)
    r = _lgt_take_prev(self, dmg, attacker, *a, **k)
    if attacker.damage_dealt - b > h + 1:
        attacker.damage_dealt = b + h
    return r


Player.take_damage = _lgt_take
