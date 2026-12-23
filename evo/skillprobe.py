# -*- coding: utf-8 -*-
"""스킬 실측: 브롤러마다 Q/E 를 실제로 써 보고 사거리·모양·효과·아이콘을 재서 game/skill_spec.json 저장.
사용: BS_GAME=... python3 evo/skillprobe.py [브롤러...]"""
import os, sys, json, math, random
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
B = None
DIST = [70, 140, 220, 300, 380, 460, 560, 680, 800, 950, 1100]

def init():
    global B
    B = common.load_game()

def trial(arch, slot, dist, side=False, cast=True):
    random.seed(7)
    w = common.new_world(B, "knockout", [arch], ["ranger"])
    u = next(p for p in w.players if p.team == 0 and p.archetype == arch)
    d = next(p for p in w.players if p.team == 1 and p.archetype != "heist_safe")
    V = B.vec2
    for p in (u, d):
        p.fire = lambda *a, **k: False
    for _ in range(3):
        w.update(1 / 60)
    if w.state != "playing":
        for _ in range(600):
            w.update(1 / 60)
            if w.state == "playing":
                break
    u.pos = V(620, 560)
    d.pos = V(620, 560 + dist) if side else V(620 + dist, 560)
    w.bullets.clear()
    d.max_hp = d.hp = 50000
    for n in ("skill_q", "skill_e"):
        s = getattr(d, n, None)
        if s is not None:
            s.ready_at = 1e9
    u.hp = u.max_hp * 0.5
    s = getattr(u, "skill_q" if slot == "q" else "skill_e", None)
    if s is None:
        return None
    s.ready_at = 0.0
    t = w.time
    r0 = s.ready_at
    u0, d0 = V(u.pos), V(d.pos)
    n0 = len(w.players)
    base = dict(sh=getattr(u, "shield_until", 0.0), sp=getattr(u, "speed_boost_until", 0.0), mh=u.max_hp)
    if cast:
        aim = V(dist, 0)
        (u.cast_skill_q if slot == "q" else u.cast_skill_e)(t, aim)
    out = dict(used=s.ready_at != r0, dmg=0.0, hits=0, stun=False, slow=False, pull=False, push=False,
               umove=0.0, blink=False, heal=0.0, shield=False, speed=False, summon=0, bul=0, bmax=0.0, haz=0, hazr=0.0, fxr=0.0)
    seen_b = set()
    lastu = V(u.pos)
    hp_prev = d.hp
    uhp = u.hp
    for i in range(170):
        w.update(1 / 60)
        if w.state != "playing":
            break
        now = w.time
        for b in w.bullets:
            if b.owner is u and id(b) not in seen_b:
                seen_b.add(id(b))
                out["bmax"] = max(out["bmax"], float(getattr(b, "max_dist", 0) or 0))
        if d.hp < hp_prev - 0.5:
            out["dmg"] += hp_prev - d.hp
            out["hits"] += 1
        d.hp = d.max_hp
        d.alive = True
        hp_prev = d.hp
        if getattr(d, "frozen_until", 0.0) > now:
            out["stun"] = True
        if getattr(d, "slow_until", 0.0) > now or getattr(d, "mp_root_until", 0.0) > now or getattr(d, "mp_glitch_until", 0.0) > now:
            out["slow"] = True
        mv = (d.pos - d0).length()
        if mv > 30:
            if (d.pos - u.pos).length() < (d0 - u.pos).length() - 25:
                out["pull"] = True
            else:
                out["push"] = True
        step = (u.pos - lastu).length()
        if step > 90:
            out["blink"] = True
        lastu = V(u.pos)
        out["umove"] = max(out["umove"], (u.pos - u0).length())
        if u.hp > uhp + 1:
            out["heal"] += u.hp - uhp
        uhp = u.hp
        if getattr(u, "shield_until", 0.0) > max(now, base["sh"]):
            out["shield"] = True
        if getattr(u, "speed_boost_until", 0.0) > max(now, base["sp"]):
            out["speed"] = True
        out["summon"] = max(out["summon"], len(w.players) - n0)
        for h in getattr(w, "hazards", []) or []:
            if isinstance(h, dict) and h.get("owner") is u:
                out["haz"] += 1
                out["hazr"] = max(out["hazr"], float(h.get("radius", h.get("r", 0)) or 0))
    out["bul"] = len(seen_b)
    return out

def probe(job):
    arch, slot = job
    try:
        far = trial(arch, slot, 1500)
        if far is None:
            return arch, slot, None
        need = not far["used"]
        hit = []
        use = []
        eff = []
        best = None
        for dist in DIST:
            o = trial(arch, slot, dist)
            z = trial(arch, slot, dist, cast=False)     # 안 썼을 때도 생기는 변화(자연 회복·패시브)는 뺌
            for k in ("stun", "slow", "pull", "push", "shield", "speed", "blink"):
                o[k] = o[k] and not z[k]
            o["heal"] = max(0.0, o["heal"] - z["heal"])
            o["dmg"] = max(0.0, o["dmg"] - z["dmg"])
            o["umove"] = max(0.0, o["umove"] - z["umove"])
            if o["used"]:
                use.append(dist)
            touched = o["dmg"] > 0 or o["stun"] or o["slow"] or o["pull"] or o["push"]
            if touched:
                hit.append(dist)
                if best is None or o["dmg"] > best["dmg"]:
                    best = o
            eff.append(o)
        if hit and hit[-1] < DIST[-1] and best is not None:
            lo, hi = hit[-1], DIST[DIST.index(hit[-1]) + 1]      # 사거리 끝을 더 정확히
            for _k in range(2):
                m = (lo + hi) // 2
                o = trial(arch, slot, m)
                z = trial(arch, slot, m, cast=False)
                if o["dmg"] > z["dmg"] + 0.5 or (o["stun"] and not z["stun"]):
                    lo = m
                else:
                    hi = m
            hit.append(lo)
        side = None
        if hit:
            sd = max(70, min(hit[-1], 220))
            side = trial(arch, slot, sd, side=True)
        sidehit = bool(side and (side["dmg"] > 0 or side["stun"] or side["slow"] or side["pull"] or side["push"]))
        any_ = lambda k: any(e[k] for e in eff)
        mx = lambda k: max(e[k] for e in eff + [far])
        rec = dict(need=(max(use) if use else 0) if need else 0, hit=max(hit) if hit else 0, round=sidehit,
                   move=round(far["umove"]), blink=any_("blink") or far["blink"], stun=any_("stun"), slow=any_("slow"), pull=any_("pull"), push=any_("push"),
                   heal=bool(mx("heal") > 20), shield=any_("shield"), speed=any_("speed"), summon=mx("summon"), bul=mx("bul"),
                   bmax=round(mx("bmax")), haz=bool(mx("haz")), hazr=round(mx("hazr")), dmg=round(best["dmg"]) if best else 0)
        return arch, slot, rec
    except Exception as e:
        import traceback
        return arch, slot, {"err": repr(e) + " " + traceback.format_exc()[-300:]}

def main():
    init()
    ids = sys.argv[1:] or common.brawlers(B)
    jobs = [(a, s) for a in ids for s in ("q", "e")]
    out = {}
    with Pool(2, init) as p:
        for a, s, r in p.imap_unordered(probe, jobs):
            out.setdefault(a, {})[s] = r
    path = "/tmp/sp/spec_raw.json"
    json.dump(out, open(path, "w"), ensure_ascii=False)
    err = [(a, s, r["err"]) for a in out for s, r in out[a].items() if r and "err" in r]
    print("done", len(out), "errors", len(err))
    for e in err[:5]:
        print(e)

if __name__ == "__main__":
    main()
