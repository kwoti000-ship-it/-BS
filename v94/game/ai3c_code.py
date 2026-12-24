# ======================= AI3c: 스킬 가치표(시뮬레이션 학습) 기반 스킬 사용 =======================
# evo/svl.py 가 '지금 쓴다 vs 2.5초 참는다'를 무작위로 수만 번 시켜서 브롤러·스킬칸·거리별 이득을 잰 표.
# 캐릭터별로 손으로 정한 값 없음. 표에 없거나 표본이 적으면 기존 규칙 그대로.
#   _ai3_svl : 표에서 확실히 이득인 거리에서 쓰고, 확실히 손해인 거리에서는 참음 (스킬 정책 안)
#   _ai3_svb : 다른 AI 경로가 쓰려 해도 확실히 손해인 거리면 막음
#   _ai3_svm : 곧 쓸 스킬이 크게 이득인 거리 쪽으로 간격(교전 거리)을 맞춤
#   _ai3_svt : 상대 스킬이 준비돼 있고 지금 거리에서 상대에게 크게 이득이면, 그 스킬이 약한 거리까지 물러섬 (로컬 전용: 상대 쿨타임은 숨은 정보)
import json as _ai3c_json

_AI3_SKJ = r'''__AI3_SKJ__'''
_AI3_SK_T = [None]
_AI3_SK_MIN = 12
for _k in ('_ai3_svl', '_ai3_svb', '_ai3_svm', '_ai3_svt'):
    _AI3_DEF.setdefault(_k, 0.0)


def _ai3_skt():
    T = _AI3_SK_T[0]
    if T is None:
        try:
            T = _ai3c_json.loads(_AI3_SKJ)
        except Exception:
            T = {}
        _AI3_SK_T[0] = T
    return T


def _ai3_sk_bucket(d, edges):
    for i, u in enumerate(edges):
        if d < u:
            return i
    return len(edges)


def _ai3_sk_center(b, edges):
    lo = edges[b - 1] if b > 0 else 0.0
    hi = edges[b] if b < len(edges) else edges[-1] + 200.0
    return (lo + hi) * 0.5


def _ai3_svl_eval(arch, slot, d):
    """(이 거리 가치, 표준오차, 이 스킬의 가장 좋은 거리 보수적 가치) 또는 None"""
    T = _ai3_skt()
    sk = (T.get("skills") or {}).get(arch, {}).get(slot)
    if not sk:
        return None
    edges = T.get("edges") or [120, 240, 360, 500, 650, 850]
    c = sk.get(str(_ai3_sk_bucket(d, edges)))
    if not c or min(c[2], c[3]) < _AI3_SK_MIN:
        return None
    best = max([x[0] - x[1] for x in sk.values() if min(x[2], x[3]) >= _AI3_SK_MIN] or [0.0])
    return c[0], c[1], best


def _ai3_slot_of(self, nm):
    return "q" if nm == "skill_q" else "e"


def _ai3_skill_policy(self):
    w = self.world
    t = w.time
    if t < getattr(self, "frozen_until", 0.0):
        return
    tg = getattr(self, "target", None)
    if tg is None or not getattr(tg, "alive", False) or tg.team == self.team:
        tg = _ai3_foe(self)
    if tg is None:
        return
    d = tg.pos - self.pos
    L = d.length()
    if L < 1:
        return
    mr = float(getattr(self, "range", 300) or 300)
    try:
        los = w.grid.los((self.pos.x, self.pos.y), (tg.pos.x, tg.pos.y))
    except Exception:
        los = True
    if not los and L > 160:
        return
    svl = _ai3_k(self, '_ai3_svl')
    good = t < getattr(tg, "frozen_until", 0.0) or t < getattr(tg, "slow_until", 0.0) or tg.hp < tg.max_hp * 0.45 or self.hp < self.max_hp * 0.45
    for nm, cast in (("skill_q", self.cast_skill_q), ("skill_e", self.cast_skill_e)):
        s = getattr(self, nm, None)
        if s is None or (nm == "skill_e" and s is getattr(self, "skill_q", None)):
            continue
        try:
            if not s.can_use(t):
                setattr(self, "_ai3_rdy_" + nm, None)
                continue
        except Exception:
            continue
        cd = float(getattr(s, "cooldown", 6.0) or 6.0)
        since = getattr(self, "_ai3_rdy_" + nm, None)
        if since is None:
            setattr(self, "_ai3_rdy_" + nm, t)
            since = t
        sv = _ai3_svl_eval(self.archetype, _ai3_slot_of(self, nm), L) if svl else None
        if sv is not None:
            v, se, best = sv
            if v + se < -0.01:
                ok = False
            elif v - se > 0.0 and v >= 0.5 * best:
                ok = True
            else:
                ok = v > 0.0 and t - since > 3.0
        elif cd <= 4.5:
            ok = L < mr * 1.15
        else:
            ok = L < mr * 0.95 and (good or t - since > 1.0 or L < mr * 0.55)
        if ok:
            self._ai3_svl_ok = True
            try:
                cast(t, d)
            except Exception:
                pass
            self._ai3_svl_ok = False
            setattr(self, "_ai3_rdy_" + nm, None)
            return


def _ai3c_block(prev, slot):
    def f(self, t, aim_dir):
        try:
            if not getattr(self, "_ai3_svl_ok", False) and _ai3_is_ai(self) and _ai3_k(self, '_ai3_svb'):
                tg = _ai3_foe(self)
                if tg is not None:
                    sv = _ai3_svl_eval(self.archetype, slot, (tg.pos - self.pos).length())
                    if sv is not None and sv[0] + sv[1] < -0.01:
                        return False
        except Exception:
            pass
        return prev(self, t, aim_dir)
    return f


Player.cast_skill_q = _ai3c_block(Player.cast_skill_q, "q")
Player.cast_skill_e = _ai3c_block(Player.cast_skill_e, "e")

_ai3c_wd_prev = _ai3_want_dist


def _ai3_want_dist(self, foe):
    base = _ai3c_wd_prev(self, foe)
    try:
        if not _ai3_k(self, '_ai3_svm'):
            return base
        T = _ai3_skt()
        sa = (T.get("skills") or {}).get(self.archetype)
        if not sa:
            return base
        edges = T.get("edges") or [120, 240, 360, 500, 650, 850]
        t = self.world.time
        bd, bv = None, 0.12
        q = getattr(self, "skill_q", None)
        for nm in ("skill_q", "skill_e"):
            s = getattr(self, nm, None)
            if s is None or (nm == "skill_e" and s is q):
                continue
            if float(getattr(s, "ready_at", 0.0) or 0.0) - t > 1.0:
                continue
            sk = sa.get(_ai3_slot_of(self, nm))
            if not sk:
                continue
            for bk, c in sk.items():
                if min(c[2], c[3]) < _AI3_SK_MIN:
                    continue
                v = c[0] - c[1]
                if v > bv:
                    bv, bd = v, _ai3_sk_center(int(bk), edges)
        if bd is None:
            return base
        return max(60.0, bd)
    except Exception:
        return base


def _ai3_enemy_threat(foe, d, t):
    """상대의 (곧) 준비된 스킬이 거리 d 에서 상대에게 주는 이득 (보수적: 평균 - 표준오차), 없으면 0"""
    T = _ai3_skt()
    sa = (T.get("skills") or {}).get(getattr(foe, "archetype", ""))
    if not sa:
        return 0.0
    edges = T.get("edges") or [120, 240, 360, 500, 650, 850]
    b = str(_ai3_sk_bucket(d, edges))
    out = 0.0
    q = getattr(foe, "skill_q", None)
    for nm in ("skill_q", "skill_e"):
        s = getattr(foe, nm, None)
        if s is None or (nm == "skill_e" and s is q):
            continue
        if float(getattr(s, "ready_at", 0.0) or 0.0) - t > 0.6:
            continue
        if t < getattr(foe, "skill_silence_until", 0.0):
            continue
        c = (sa.get("q" if nm == "skill_q" else "e") or {}).get(b)
        if not c or min(c[2], c[3]) < _AI3_SK_MIN:
            continue
        out = max(out, c[0] - c[1])
    return out


_ai3c_wd_prev2 = _ai3_want_dist


def _ai3_want_dist(self, foe):
    base = _ai3c_wd_prev2(self, foe)
    try:
        if foe is None or not _ai3_k(self, '_ai3_svt'):
            return base
        t = self.world.time
        if _ai3_enemy_threat(foe, base, t) < 0.10:
            return base
        T = _ai3_skt()
        edges = T.get("edges") or [120, 240, 360, 500, 650, 850]
        mr = float(getattr(self, "range", 300) or 300)
        for b in range(len(edges) + 1):
            c = _ai3_sk_center(b, edges)
            if c <= base or c > mr + 120.0:
                continue
            if _ai3_enemy_threat(foe, c, t) < 0.05:
                return c
        return base
    except Exception:
        return base

