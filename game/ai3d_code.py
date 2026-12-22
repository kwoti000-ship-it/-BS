# ======================= AI3d: 손해 보는 공격 안 하기 · 맞을 때 쓰는 스킬 · 사람 상대 밴픽 =======================
# 표는 evo/svl.py 가 시뮬레이션으로 찾음 (캐릭터 이름을 손으로 적지 않음)
#   _ai3_nf  : 상대가 '때리면 손해'인 상태(예: 맞으면 회복·최대체력 증가, 반사)일 때 평타·스킬을 멈춤
#   _ai3_svi : 곧 맞을 탄이 있을 때 쓰면 이득이 큰 스킬(방어·반격형)을 그 순간 바로 씀
#   사람 상대 밴픽(로컬 경쟁전): 이 기기에서 P1(사람)이 잘 이기는 브롤러를 먼저 밴
import json as _ai3d_json
import sqlite3 as _ai3d_sql

_AI3D_J = _ai3d_json.loads(r'''__AI3D_J__''')
_AI3_HOLD = _AI3D_J.get("hold") or {}
_AI3_CTX = _AI3D_J.get("ctx") or {}
_AI3_INC_TH = float(_AI3D_J.get("inc_th") or 0.04)
_AI3_DEF['_ai3_nf'] = 1.0      # V83 채택: 세크리파이스 상대 59.5% (800판), 일반 50.4% (손해 없음)
_AI3_DEF.setdefault('_ai3_svi', 0.0)


def _ai3_feeding(tg, now, lead=0.0):
    """상대가 '때리면 손해'인 상태가 지금(탄이 도착할 때까지 lead 초) 이어지면 True"""
    fl = _AI3_HOLD.get(getattr(tg, "archetype", ""))
    if not fl:
        return False
    for f in fl:
        try:
            if float(getattr(tg, f, 0.0) or 0.0) > now + lead:
                return True
        except Exception:
            pass
    return False


def _ai3_nf_target(self):
    tg = getattr(self, "target", None)
    if tg is None or not getattr(tg, "alive", False) or getattr(tg, "team", self.team) == self.team:
        tg = _ai3_foe(self)
    return tg


_ai3d_fire_prev = Player.fire


def _ai3d_fire(self, t, aim_dir):
    try:
        if _ai3_is_ai(self) and _ai3_k(self, '_ai3_nf'):
            tg = _ai3_nf_target(self)
            if tg is not None:
                dist = (tg.pos - self.pos).length()
                if dist < float(getattr(self, "range", 300) or 300) * 1.4:
                    lead = dist / max(150.0, float(getattr(self, "bullet_speed", 600) or 600))
                    if _ai3_feeding(tg, self.world.time, lead):
                        return None
    except Exception:
        pass
    return _ai3d_fire_prev(self, t, aim_dir)


Player.fire = _ai3d_fire


def _ai3d_cast_wrap(prev):
    def f(self, t, aim_dir):
        try:
            if _ai3_is_ai(self) and _ai3_k(self, '_ai3_nf'):
                tg = _ai3_foe(self)
                if tg is not None and _ai3_feeding(tg, self.world.time) and (tg.pos - self.pos).length() < 700:
                    return False
        except Exception:
            pass
        return prev(self, t, aim_dir)
    return f


Player.cast_skill_q = _ai3d_cast_wrap(Player.cast_skill_q)
Player.cast_skill_e = _ai3d_cast_wrap(Player.cast_skill_e)


def _ai3_incoming(self, T=0.6):
    """가만히 있으면 앞으로 T초 안에 맞을 상대 탄 피해 합"""
    tot = 0.0
    px, py = self.pos.x, self.pos.y
    for b in getattr(self.world, "bullets", []):
        o = getattr(b, "owner", None)
        if o is None or getattr(o, "team", self.team) == self.team:
            continue
        v = getattr(b, "vel", None)
        if v is None:
            continue
        vv = v.x * v.x + v.y * v.y
        if vv < 1:
            continue
        rx, ry = b.pos.x - px, b.pos.y - py
        tt = -(rx * v.x + ry * v.y) / vv
        if tt < 0.0:
            tt = 0.0
        elif tt > T:
            tt = T
        dx, dy = rx + v.x * tt, ry + v.y * tt
        rr = self.radius + float(getattr(b, "radius", 6) or 6) + 4
        if dx * dx + dy * dy < rr * rr:
            tot += float(getattr(b, "damage", 0) or 0)
    return tot


_ai3d_sp_prev = _ai3_skill_policy


def _ai3_skill_policy(self):
    try:
        if _ai3_k(self, '_ai3_svi'):
            ctx = _AI3_CTX.get(self.archetype)
            if ctx:
                w = self.world
                t = w.time
                if t >= getattr(self, "frozen_until", 0.0):
                    inc = None
                    q = getattr(self, "skill_q", None)
                    for nm, sl in (("skill_q", "q"), ("skill_e", "e")):
                        s = getattr(self, nm, None)
                        if s is None or (nm == "skill_e" and s is q):
                            continue
                        c = ctx.get(sl) or {}
                        c1, c0 = c.get("1"), c.get("0")
                        if not c1 or min(c1[2], c1[3]) < 12 or c1[0] - c1[1] <= 0.08:
                            continue
                        if c0 and min(c0[2], c0[3]) >= 12 and c1[0] < c0[0] + 0.05:
                            continue
                        try:
                            if not s.can_use(t):
                                continue
                        except Exception:
                            continue
                        if inc is None:
                            inc = _ai3_incoming(self) / max(1.0, self.max_hp)
                        if inc < _AI3_INC_TH:
                            break
                        tg = _ai3_nf_target(self)
                        aim = (tg.pos - self.pos) if tg is not None else vec2(1, 0)
                        try:
                            (self.cast_skill_q if nm == "skill_q" else self.cast_skill_e)(t, aim)
                        except Exception:
                            pass
                        setattr(self, "_ai3_rdy_" + nm, None)
                        return
    except Exception:
        pass
    return _ai3d_sp_prev(self)


# ---- 사람 상대 밴픽 (로컬 경쟁전 화면에서만 부름 — 시뮬·온라인에는 영향 없음) ----
_AI3_HT = {"t": -1e9, "v": {}}


def _ai3_human_threats():
    import time as _t
    now = _t.time()
    if now - _AI3_HT["t"] < 20.0:
        return _AI3_HT["v"]
    out = {}
    try:
        conn = _ai3d_sql.connect(STATS_DB_PATH, timeout=2.0)
        try:
            rows = conn.execute(
                "SELECT p.brawler_id, SUM(CASE WHEN p.result='WIN' THEN 1 ELSE 0 END), COUNT(*) "
                "FROM player_match_stats p JOIN (SELECT match_id FROM matches WHERE is_3p=0 AND is_practice=0 "
                "ORDER BY timestamp DESC LIMIT 200) m ON p.match_id=m.match_id "
                "WHERE p.is_human=1 AND p.team_id=0 GROUP BY p.brawler_id").fetchall()
        finally:
            conn.close()
        for b, wns, n in rows:
            n = int(n or 0)
            if n >= 2 and b in BRAWLER_TYPES:
                wr = (float(wns or 0) + 1.0) / (n + 2.0)          # 표본 적을 때 50% 쪽으로 당김
                out[b] = (wr - 0.5) * min(1.0, n / 4.0)
    except Exception:
        out = {}
    _AI3_HT["t"], _AI3_HT["v"] = now, out
    return out


def _ai3_human_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        if ban and _CN() is None:
            th = _ai3_human_threats()
            av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
            cand = [(th[a], a) for a in av if th.get(a, 0.0) >= 0.10]
            if cand:
                return max(cand)[1]
    except Exception:
        pass
    try:
        return _v84_game_pick(ban, unavailable, archetypes, my, enemy, default)
    except NameError:
        return _v71_pick(ban, unavailable, archetypes, my, enemy, default)


# ---- 조준: 상대의 '지금 누르고 있는 이동 방향'까지 써서 예측 (_ai3_ain, 로컬 전용 숨은 정보) ----
_AI3_DEF.setdefault('_ai3_ain', 0.0)
_ai3d_mv_inner = _ai3_move_prev


def _ai3d_mv_rec(self, dt, grid, input_vec):
    try:
        self._ai3_inv = vec2(input_vec[0], input_vec[1]) if input_vec is not None else None
        self._ai3_inv_t = self.world.time
    except Exception:
        pass
    return _ai3d_mv_inner(self, dt, grid, input_vec)


_ai3_move_prev = _ai3d_mv_rec
_ai3d_tvel_prev = _bs_tvel


def _bs_tvel(self, target):
    v = _ai3d_tvel_prev(self, target)
    try:
        lam = float(_ai3_k(self, '_ai3_ain') or 0.0)
        if lam > 0 and target is not None:
            iv = getattr(target, "_ai3_inv", None)
            if iv is not None and self.world.time - getattr(target, "_ai3_inv_t", -9.0) < 0.1:
                L = iv.length()
                tr = getattr(self, "_ai3_tr", None)
                base = float(getattr(target, "speed", 250.0) or 250.0)
                sp = max(tr.v1.length() if tr is not None else 0.0, base * 0.6)
                vi = iv * (sp / L) if L > 0.05 else vec2(0, 0)
                lam = min(1.0, lam * 0.5)
                return v * (1.0 - lam) + vi * lam
    except Exception:
        pass
    return v


# ---- 미리 피하기 (_ai3_pre, 로컬 전용 숨은 정보): 곧 쏠 상대(재장전 0.12초 안)가 나를 노린 '가상 탄'을 미리 넣고 계획 ----
_AI3_DEF.setdefault('_ai3_pre', 0.0)


class _Ai3VB:
    __slots__ = ("alive", "owner", "vel", "pos", "origin", "max_dist", "radius", "damage")

    def __init__(self, owner, pos, vel, md, rad, dmg):
        self.alive = True
        self.owner = owner
        self.pos = pos
        self.origin = vec2(pos.x, pos.y)
        self.vel = vel
        self.max_dist = md
        self.radius = rad
        self.damage = dmg


_ai3d_plan_prev = _ai3_plan


def _ai3_plan(self, iv):
    w = self.world
    vbs = []
    try:
        if _ai3_k(self, '_ai3_pre'):
            try:       # 내 속도 (가상 탄 조준점 계산용) — 계획을 부를 때마다 갱신
                tn = w.time
                p0 = getattr(self, "_ai3_mylp", None)
                if p0 is not None and tn - p0[0] > 1e-4:
                    v = (self.pos - p0[1]) / (tn - p0[0])
                    mv = getattr(self, "_ai3_myv", vec2(0, 0))
                    self._ai3_myv = mv + (v - mv) * min(1.0, (tn - p0[0]) / 0.12)
                self._ai3_mylp = (tn, vec2(self.pos.x, self.pos.y))
            except Exception:
                pass
            cache = getattr(self, "_ai3_pc", None)
            t = w.time
            if cache is None or t >= cache[0]:
                myv = getattr(self, "_ai3_myv", vec2(0, 0))
                for e in w.players:
                    if e.team == self.team or not e.alive or e.archetype in ("heist_safe", "sandbag", "bruiser_turret") or getattr(e, "is_boss", False):
                        continue
                    if float(getattr(e, "next_fire", 0.0) or 0.0) - t > 0.12:
                        continue
                    d = self.pos - e.pos
                    dist = d.length()
                    rng = float(getattr(e, "range", 300) or 300)
                    if dist < 30 or dist > rng * 1.05:
                        continue
                    bs = float(getattr(e, "bullet_speed", 700) or 700)
                    aimp = self.pos + myv * min(0.8, dist / max(200.0, bs))
                    a = aimp - e.pos
                    if a.length_squared() < 1:
                        continue
                    vbs.append(_Ai3VB(e, vec2(e.pos.x, e.pos.y), a.normalize() * bs, rng, 9.0, float(getattr(e, "damage", 100) or 100)))
                if vbs:
                    w.bullets.extend(vbs)
    except Exception:
        vbs = vbs
    try:
        return _ai3d_plan_prev(self, iv)
    finally:
        if vbs:
            try:
                for vb in vbs:
                    w.bullets.remove(vb)
            except Exception:
                w.bullets[:] = [b for b in w.bullets if not isinstance(b, _Ai3VB)]

