# ================ V159: 자리에 묶이는 기술은 안전할 때만 (중계 경기에서만) ================
def _lgdg(prev):
    def f(self, t, aim_dir, *a, **k):
        if self.archetype == "dragunov" and "_lgb_tr" in self.__dict__:            # 총 거치: 5초 동안 자리를 못 뜸
            L = min(((e.pos - self.pos).length() for e in self.world.players if e.alive and e.team != self.team), default=9999.0)
            if L < 430 or self.hp < self.max_hp * 0.45 or self._lgb_st[0] in ("save", "go", "cover", "reset", "fall"):
                return False
        return prev(self, t, aim_dir, *a, **k)
    return f


Player.cast_skill_q = _lgdg(Player.cast_skill_q)

_lgpt_read_prev = _lg_read


def _lg_read(w, m):
    """첫 판 초반에는 관전 포인트부터, 결승·마지막 판에는 무엇이 걸렸는지부터"""
    out = _lgpt_read_prev(w, m)
    if w.time_in_round > 14:
        return out
    top = []
    if m["set"] == 0 and m["game"] == 0:
        for i, s in enumerate(m.get("pts") or ()):
            top.append(("pt%d" % i, R_VIS.choice(("오늘의 관전 포인트입니다. %s", "이것도 보셔야 해요. %s", "%s, 이 이야기를 알고 보면 더 재밌습니다")) % s))
    g, nd = m["g"], _LG_G2W[m["mode"]]
    if min(g) == nd - 1:
        last = min(m["s"]) == m["need"] - 1
        s = "이 한 판에 우승이 걸렸습니다" if last and "결승" in str(m.get("title", "")) else "이 한 판으로 경기가 끝납니다" if last else "이 판을 이기는 팀이 세트를 가져갑니다"
        top.insert(0, ("lastg%d" % m["set"], "%d 대 %d, 마지막 판! %s" % (g[0], g[1], s)))
    return top + out


def _lgrp_cap(m):
    """다시보기 설명: 마지막 킬을 누가, 왜 (명장면 되돌려보기에는 안 붙임)"""
    V = m.get("vlog")
    if m.get("rtitle") or not V:
        return None
    d, T = V[-1], m["t"]
    pn = lambda z: _LG_T[T[z[0]]][6][z[1]]
    a = pn(d["at"]) if d["at"] else _LG_T[T[1 - d["vi"][0]]][0]
    if m.get("mode") == "default":
        return _lg_josa("%s가 %s 잡고 끝  ·  %s" % (a, pn(d["vi"]), _lgv_why(m, d, True)))
    return _lg_josa("마지막 킬: %s가 %s  ·  %s" % (a, pn(d["vi"]), _lgv_why(m, d, True)))
