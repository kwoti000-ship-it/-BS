# ======================= AI3e: 상성 기반 전투 판단 (싸울지·뺄지·쫓을지) =======================
# 지금 붙으면 이길 확률 = 1대1 상성표(시뮬 실측 쌍 승률) + 지금 체력 비율.  캐릭터 이름 손으로 적은 규칙 없음.
#   _ai3_jk : 녹아웃 — 질 싸움이면 사거리 끝에서 견제, 이길 싸움이면 붙어서 압박
#   _ai3_jo : 목표 모드 — 젬그랩: 질 싸움에 보석 들고 있으면 피하고 / 이길 싸움이면 보석 든 상대 사냥
#                         핫존: 이길 싸움이면 존 안 상대를 밀어냄 / 하이스트: 이길 싸움이면 상대 처치, 질 싸움이면 금고 경주
#   _ai3_jf : 마무리 — 체력 25% 이하 상대가 가까우면 쫓아가 처치 (내가 더 건강할 때)
import math as _ai3e_m

for _k in ('_ai3_jk', '_ai3_jo', '_ai3_jf'):
    _AI3_DEF.setdefault(_k, 0.0)


def _ai3_mode_key(w):
    if getattr(w, "boss_hunt", False):
        return "boss"
    m = getattr(w, "mode", "knockout")
    return m if m in ("knockout", "gemgrab", "hotzone", "heist") else "knockout"


def _ai3_fight_p(self, foe):
    """지금 이 상대와 붙으면 이길 확률 (0~1)"""
    try:
        p = _v71_pwin(self.archetype, foe.archetype, _ai3_mode_key(self.world))
        p = min(0.97, max(0.03, float(p)))
        lg = _ai3e_m.log(p / (1.0 - p))
        hm = max(0.05, self.hp / max(1.0, self.max_hp))
        hf = max(0.05, foe.hp / max(1.0, foe.max_hp))
        lg += 1.6 * _ai3e_m.log(hm / hf)
        return 1.0 / (1.0 + _ai3e_m.exp(-lg))
    except Exception:
        return 0.5


_ai3e_wd_prev = _ai3_want_dist


def _ai3_want_dist(self, foe):
    base = _ai3e_wd_prev(self, foe)
    try:
        if foe is not None and _ai3_k(self, '_ai3_jk'):
            P = _ai3_fight_p(self, foe)
            mr = float(getattr(self, "range", 300) or 300)
            if P < 0.35:
                return max(base, mr * 0.95)
            if P > 0.65:
                return min(base, max(80.0, mr * 0.6))
            return base * (1.0 + 0.4 * (0.5 - P))
    except Exception:
        pass
    return base


def _ai3e_fighters(self):
    return [e for e in self.world.players if e.team != self.team and e.alive and e.archetype not in ("heist_safe", "sandbag", "bruiser_turret")
            and not getattr(e, "is_boss", False) and e.team in (0, 1)]


_ai3e_objt_prev = _bs_obj_target


def _bs_obj_target(self, target, enemies):
    r0 = _ai3e_objt_prev(self, target, enemies)
    try:
        w = self.world
        mode = getattr(w, "mode", "")
        if getattr(w, "boss_hunt", False) or getattr(w, "is_training", False):
            return r0
        jo, jf = _ai3_k(self, '_ai3_jo'), _ai3_k(self, '_ai3_jf')
        if not (jo or jf):
            return r0
        fs = _ai3e_fighters(self)
        if not fs:
            return r0
        foe = min(fs, key=lambda e: (e.pos - self.pos).length_squared())
        d = (foe.pos - self.pos).length()
        reach = max(float(getattr(self, "range", 300) or 300), 220.0)
        P = _ai3_fight_p(self, foe)
        if jf and foe.hp < foe.max_hp * 0.25 and d < reach * 1.2 and self.hp / max(1.0, self.max_hp) > foe.hp / max(1.0, foe.max_hp):
            return foe
        if jo:
            if mode == "heist":
                safes = [e for e in enemies if e.archetype == "heist_safe"]
                if d < reach * 1.3:
                    if P >= 0.6:
                        return foe
                    if P < 0.42 and safes:
                        return min(safes, key=lambda e: (e.pos - self.pos).length_squared())
            elif mode == "gemgrab":
                car = [e for e in fs if getattr(e, "gems_count", 0) >= 2 and (e.pos - self.pos).length() < reach * 1.6]
                if car and P >= 0.55:
                    return max(car, key=lambda e: getattr(e, "gems_count", 0))
    except Exception:
        pass
    return r0


_ai3e_objm_prev = _bs_obj_move


def _bs_obj_move(self, mv, target, dist, enemies):
    out = _ai3e_objm_prev(self, mv, target, dist, enemies)
    try:
        w = self.world
        mode = getattr(w, "mode", "")
        if getattr(w, "boss_hunt", False) or getattr(w, "is_training", False):
            return out
        jo, jf = _ai3_k(self, '_ai3_jo'), _ai3_k(self, '_ai3_jf')
        if not (jo or jf):
            return out
        fs = _ai3e_fighters(self)
        if not fs:
            return out
        foe = min(fs, key=lambda e: (e.pos - self.pos).length_squared())
        dv = foe.pos - self.pos
        d = dv.length()
        if d < 1:
            return out
        reach = max(float(getattr(self, "range", 300) or 300), 220.0)
        P = _ai3_fight_p(self, foe)
        toward = dv / d
        if jf and foe.hp < foe.max_hp * 0.25 and d < reach * 1.2 and self.hp / max(1.0, self.max_hp) > foe.hp / max(1.0, foe.max_hp):
            return toward if out is None or out.length_squared() < 1e-6 else (out.normalize() * 0.35 + toward * 0.65)
        if not jo:
            return out
        frange = float(getattr(foe, "range", 300) or 300)
        if mode == "gemgrab":
            mine = getattr(self, "gems_count", 0)
            if mine >= 3 and P < 0.45 and d < frange + 160:
                away = -toward
                return away if out is None or out.length_squared() < 1e-6 else (out.normalize() * 0.25 + away * 0.75)
            if P >= 0.6 and getattr(foe, "gems_count", 0) >= 3 and d < reach * 2.0:
                return toward if out is None or out.length_squared() < 1e-6 else (out.normalize() * 0.3 + toward * 0.7)
        elif mode == "hotzone":
            try:
                c, R = w.hotzone_center, float(w.hotzone_radius)
                if P >= 0.62 and (foe.pos - c).length() < R * 1.15 and (self.pos - c).length() < R * 1.1 and d < reach * 1.4:
                    return toward if out is None or out.length_squared() < 1e-6 else (out.normalize() * 0.45 + toward * 0.55)
            except Exception:
                pass
        elif mode == "heist":
            if P < 0.42 and d < frange + 120 and getattr(target, "archetype", "") == "heist_safe":
                tv = target.pos - self.pos
                if tv.length_squared() > 1:
                    side = vec2(-toward.y, toward.x)
                    if side.dot(tv) < 0:
                        side = -side
                    return (tv.normalize() * 0.6 + side * 0.4)
    except Exception:
        pass
    return out
