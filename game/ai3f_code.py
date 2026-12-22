# ======================= AI3f: 엄폐·사거리 우위 자리 판단 + 벽에 막힐 탄 무시 =======================
#   _ai3_bw : 벽에 막혀 나한테 못 오는 탄은 피하지 않음 (헛무빙 줄이기)
#   _ai3_cv : 자리 판단 — 나는 맞히고 상대는 못 맞히는 자리(사거리 우위 / 벽 엄폐)를 고름, 그 반대 자리는 피함
#   _ai3_cvp: 서로 맞히는 거리에서는 상성표(지금 체력 반영)로 이길 싸움이면 붙고 질 싸움이면 피함
#   투척(벽 넘김) 공격은 실제로 쏜 탄을 보고 판단 — 캐릭터 이름 규칙 없음
for _k in ('_ai3_bw', '_ai3_cv', '_ai3_cvp'):
    _AI3_DEF.setdefault(_k, 0.0)


def _ai3_cover_val(self, pe, foe, P):
    d = (pe - foe.pos).length()
    mr = float(getattr(self, "range", 300) or 300)
    er = float(getattr(foe, "range", 300) or 300)
    if d > max(mr, er) * 1.15:
        return 0.0
    try:
        los = self.world.grid.los((pe.x, pe.y), (foe.pos.x, foe.pos.y))
    except Exception:
        los = True
    me = d <= mr * 0.95 and (los or getattr(self, "_ai3_lob", False))
    fe = d <= er * 0.95 and (los or getattr(foe, "_ai3_lob", False))
    if me and fe:
        return (2.0 * P - 1.0) * 0.8
    return (1.0 if me else 0.0) - (1.0 if fe else 0.0)


_ai3f_sb_prev = Player._spawn_bullets


def _ai3f_spawn_bullets(self, aim, dmg, bs):
    w = self.world
    n0 = len(w.bullets)
    r = _ai3f_sb_prev(self, aim, dmg, bs)
    try:
        if not getattr(self, "_ai3_lob", False):
            for b in w.bullets[n0:]:
                if getattr(b, "bypass_terrain", False):
                    self._ai3_lob = True
                    break
    except Exception:
        pass
    return r


Player._spawn_bullets = _ai3f_spawn_bullets
