# -*- coding: utf-8 -*-
"""스킬 사용 가치 학습 (Skill Value Learning)
스킬이 준비됐을 때 '지금 쓴다' vs '2.5초 참는다'를 무작위로 골라, 2.5초 뒤 체력 차이 변화를 기록한다.
브롤러·스킬칸·거리 구간별로 (쓴 판 평균 - 참은 판 평균) = 지금 쓰는 게 얼마나 이득인지 → AI 스킬 사용 표.
캐릭터를 손으로 정하지 않고 시뮬레이션에서 찾는다.
  실행:  python3 evo/svl.py run [--shard i --nshards n] [--minutes 50] [--workers 4] [--rounds 400]
  학습:  python3 evo/svl.py fit  → game/ai_skill.json (+ cand/ai_skill.json 이 있으면 같이)
"""
import os, sys, json, random, time, argparse, math, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, REPO, read_jsonl

OUT = os.path.join(DATA, "svl")
WIN = 2.5
EDGES = [120, 240, 360, 500, 650, 850]          # 거리 구간 경계 (마지막 구간은 850 이상)
MODES = ["knockout", "gemgrab", "hotzone"]
_W = {}


def bucket(d):
    for i, u in enumerate(EDGES):
        if d < u:
            return i
    return len(EDGES)


def _install(B):
    P = B.Player
    if getattr(P, "_svl_inst", False):
        return
    oq, oe = P.cast_skill_q, P.cast_skill_e

    def wq(self, t, aim):
        if getattr(self, "_svl", False) and getattr(self, "_svl_allow", None) != "q":
            return False
        return oq(self, t, aim)

    def we(self, t, aim):
        if getattr(self, "_svl", False) and getattr(self, "_svl_allow", None) != "e":
            return False
        return oe(self, t, aim)
    P.cast_skill_q = wq
    P.cast_skill_e = we
    P._svl_inst = True


FEED = collections.defaultdict(lambda: [0, 0.0, 0.0])     # (피해자 브롤러, 상태플래그) -> [횟수, 명목피해 합, 실제 이득 합]


def _owner(x):
    o = getattr(x, "owner", None)
    return o if o is not None else x


def _install_feed(B):
    """피해 이벤트마다: 공격팀 실제 이득 = 상대 체력 감소 - 상대 최대체력 증가 - 공격자가 되받은 피해.
    피해자의 켜져 있는 *_until 상태별로 모음 → 이득이 마이너스인 상태 = 때리면 손해 (회복/반사)"""
    P = B.Player
    if getattr(P, "_feed_inst", False):
        return
    prev = P.take_damage

    def td(self, dmg, attacker=None, *a, **k):
        att = _owner(attacker) if attacker is not None else None
        ok = (att is not None and att is not self and getattr(att, "team", None) in (0, 1) and getattr(self, "team", None) in (0, 1)
              and att.team != self.team and getattr(self, "archetype", "") != "heist_safe" and not getattr(self, "is_boss", False)
              and getattr(self, "alive", False) and isinstance(dmg, (int, float)) and dmg > 0)
        if not ok:
            return prev(self, dmg, attacker, *a, **k)
        h0, m0, ah0 = self.hp, self.max_hp, att.hp
        r = prev(self, dmg, attacker, *a, **k)
        try:
            gain = (h0 - self.hp) - max(0.0, self.max_hp - m0) - max(0.0, ah0 - att.hp)
            now = self.world.time
            flags = sorted(kk for kk, v in vars(self).items() if kk.endswith("_until") and not kk.startswith("_")
                           and "stuck" not in kk and "dodge" not in kk and isinstance(v, (int, float)) and v > now)
            c = FEED[(self.archetype, ",".join(flags))]
            c[0] += 1
            c[1] += float(dmg)
            c[2] += float(gain)
        except Exception:
            pass
        return r
    P.take_damage = td
    P._feed_inst = True


def incoming(w, p, T=0.6):
    """앞으로 T초 안에 나에게 맞을 상대 탄환 피해 합 (내가 가만히 있다고 할 때)"""
    tot = 0.0
    for b in getattr(w, "bullets", []):
        o = _owner(b)
        if getattr(o, "team", p.team) == p.team:
            continue
        v = getattr(b, "vel", None)
        if v is None:
            continue
        rx, ry = b.pos.x - p.pos.x, b.pos.y - p.pos.y
        vv = v.x * v.x + v.y * v.y
        if vv < 1:
            continue
        tt = max(0.0, min(T, -(rx * v.x + ry * v.y) / vv))
        dx, dy = rx + v.x * tt, ry + v.y * tt
        rr = p.radius + float(getattr(b, "radius", 6) or 6) + 4
        if dx * dx + dy * dy < rr * rr:
            tot += float(getattr(b, "damage", 0) or 0)
    return tot


def _init():
    import common
    common.limit_memory()
    time.sleep(random.random() * 2)
    B = common.load_game()
    _install(B)
    _install_feed(B)
    _W["B"] = B


def _fighters(w):
    return [p for p in w.players if p.archetype not in ("heist_safe", "sandbag", "bruiser_turret") and not getattr(p, "is_boss", False)]


def _slots(p):
    out = []
    q = getattr(p, "skill_q", None) or getattr(p, "skill", None)
    e = getattr(p, "skill_e", None) or getattr(p, "skill", None)
    if q is not None:
        out.append(("q", q))
    if e is not None and e is not q:
        out.append(("e", e))
    return out


def _hpf(p):
    return max(0.0, p.hp) / max(1.0, p.max_hp) if p.alive else 0.0


def play_round(B, mode, a, b, seed):
    import common
    random.seed(seed)
    R = random.Random(seed * 31 + 7)
    w = common.new_world(B, mode, [a], [b])
    recs = []
    act = {}            # (id(p), slot) -> sample
    rdy = {}            # (id(p), slot) -> (since, delay)
    dead = collections.Counter()
    alive_prev = {}
    dt = 1 / 60
    for f in range(60 * common.ROUND_CAP[mode]):
        common._prep(w, None)
        F = _fighters(w)
        for p in F:
            p._svl = True
        t = w.time
        # 사망 기록
        for p in F:
            k = id(p)
            if alive_prev.get(k, True) and not p.alive:
                dead[k] += 1
            alive_prev[k] = p.alive
        over = w.state in ("round_over", "match_over")
        # 끝난 표본 정리
        for key in list(act.keys()):
            s = act[key]
            if t >= s["t_end"] or over:
                me, tg = s["me"], s["tg"]
                dm = dead[id(me)] - s["dm0"]
                dg = dead[id(tg)] - s["dg0"]
                lt = (s["g0"] + 0.5) if dg > 0 else (s["g0"] - _hpf(tg))
                lm = (s["h0"] + 0.5) if dm > 0 else (s["h0"] - _hpf(me))
                if over and getattr(w, "round_winner", None) in (0, 1):
                    if w.round_winner == me.team and dg == 0:
                        lt = s["g0"] + 0.5
                    if w.round_winner != me.team and dm == 0:
                        lm = s["h0"] + 0.5
                r = dict(s["rec"], y=round(lt - lm, 4), lt=round(lt, 4), lm=round(lm, 4), cut=bool(over and t < s["t_end"]))
                recs.append(r)
                del act[key]
        if over:
            break
        # 새 표본 시작
        for p in F:
            if not p.alive or t < getattr(p, "frozen_until", 0.0):
                continue
            foes = [e for e in F if e.team != p.team and e.alive]
            if not foes:
                continue
            tg = min(foes, key=lambda e: (e.pos - p.pos).length_squared())
            d = (tg.pos - p.pos).length()
            for slot, s in _slots(p):
                key = (id(p), slot)
                if key in act:
                    continue
                try:
                    ok = s.can_use(t)
                except Exception:
                    ok = False
                if not ok:
                    rdy.pop(key, None)
                    continue
                if key not in rdy:
                    rdy[key] = (t, R.uniform(0.0, 1.2))
                since, delay = rdy[key]
                if t - since < delay or d > 1150:
                    continue
                arm = R.random() < 0.5
                try:
                    los = bool(w.grid.los((p.pos.x, p.pos.y), (tg.pos.x, tg.pos.y)))
                except Exception:
                    los = True
                rec = {"a": p.archetype, "o": tg.archetype, "slot": slot, "cd": round(float(getattr(s, "cooldown", 0) or 0), 2),
                       "mode": mode, "d": round(d), "b": bucket(d), "los": los, "h": round(_hpf(p), 3), "g": round(_hpf(tg), 3),
                       "tf": t < getattr(tg, "frozen_until", 0.0) or t < getattr(tg, "slow_until", 0.0), "arm": int(arm), "t": round(t, 1),
                       "inc": round(incoming(w, p) / max(1.0, p.max_hp), 3)}
                if arm:
                    ra0 = getattr(s, "ready_at", None)
                    p._svl_allow = slot
                    try:
                        (p.cast_skill_q if slot == "q" else p.cast_skill_e)(t, tg.pos - p.pos)
                    except Exception:
                        pass
                    p._svl_allow = None
                    if getattr(s, "ready_at", None) == ra0:
                        rdy[key] = (t, R.uniform(0.3, 1.0))      # 실제로 안 써짐 (조건 미달) → 표본 버림
                        continue
                act[key] = {"me": p, "tg": tg, "t_end": t + WIN, "h0": _hpf(p), "g0": _hpf(tg),
                            "dm0": dead[id(p)], "dg0": dead[id(tg)], "rec": rec}
                rdy.pop(key, None)
        w.update(dt)
    return recs


class _Slow(BaseException):     # 게임 코드의 except Exception 에 삼켜지지 않게
    pass


def _alarm(sig, frm):
    import common
    raise _Slow("round wall time over limit | %s" % common.world_summary())


def _job(t):
    import signal
    B = _W["B"]
    try:
        signal.signal(signal.SIGALRM, _alarm)
        signal.alarm(int(os.environ.get("EVO_JOB_WALL", "600")))
    except Exception:
        pass
    try:
        import common
        common.watch_task()
        FEED.clear()
        recs = play_round(B, t["mode"], t["a"], t["b"], t["seed"])
        feed = {"%s|%s" % (k[0], k[1]): v for k, v in FEED.items()}
        return {"recs": recs, "task": t, "feed": feed}
    except BaseException as e:
        import traceback
        return {"err": repr(e)[:1500], "tb": traceback.format_exc()[-1500:], "task": t}
    finally:
        try:
            signal.alarm(0)
            import common
            common.unwatch_task()
        except Exception:
            pass


def cmd_run(a):
    import common
    from multiprocessing import Pool
    import multiprocessing
    B0 = common.load_game()
    ids = common.brawlers(B0)
    R = random.Random(a.seed0)
    tasks = []
    for i in range(a.rounds):
        # 모든 브롤러가 고르게 나오게: 순서대로 돌리며 상대는 무작위
        x = ids[i % len(ids)]
        tasks.append({"a": x, "b": R.choice(ids), "mode": MODES[(i // len(ids)) % len(MODES)], "seed": a.seed0 * 100000 + i})
    tasks = tasks[a.shard::a.nshards]
    os.makedirs(OUT, exist_ok=True)
    tag = os.environ.get("EVO_TAG") or "local-%d" % int(time.time())
    import gzip
    out = gzip.open(os.path.join(OUT, "%s.jsonl.gz" % tag), "at", encoding="utf-8")
    deadline = time.time() + a.minutes * 60
    n = 0
    feed_tot = collections.defaultdict(lambda: [0, 0.0, 0.0])
    feed_path = os.path.join(OUT, "feed-%s.json" % tag)

    def save_feed():
        json.dump({k: [v[0], round(v[1], 1), round(v[2], 1)] for k, v in feed_tot.items()}, open(feed_path, "w"), separators=(",", ":"))
    with Pool(a.workers, initializer=_init) as pool:
        it = pool.imap_unordered(_job, tasks)
        while True:
            try:
                r = it.next(timeout=max(5.0, deadline + 120 - time.time()))
            except StopIteration:
                break
            except multiprocessing.TimeoutError:
                out.close()
                save_feed()
                print("deadline: 남은 판 버리고 종료", n, "of", len(tasks), flush=True)
                os._exit(0)
            if "err" in r:
                print("ERR", r["err"], r["task"], flush=True)
                print(r.get("tb", ""), flush=True)
                continue
            for x in r["recs"]:
                for k in ("lt", "lm", "t"):
                    x.pop(k, None)
                out.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")
            for k, v in (r.get("feed") or {}).items():
                c = feed_tot[k]
                c[0] += v[0]; c[1] += v[1]; c[2] += v[2]
            if n % 20 == 0:
                save_feed()
            n += 1
            if time.time() > deadline:
                out.close()
                save_feed()
                print("deadline", n, "of", len(tasks), flush=True)
                os._exit(0)
    out.close()
    save_feed()
    print("done", n, "of", len(tasks), flush=True)


def load_all():
    import gzip
    recs = []
    for f in sorted(glob.glob(os.path.join(OUT, "*.jsonl*"))):
        op = gzip.open if f.endswith(".gz") else open
        with op(f, "rt", encoding="utf-8") as fh:
            for l in fh:
                l = l.strip()
                if l:
                    try:
                        recs.append(json.loads(l))
                    except Exception:
                        pass
    return recs


def fit(recs, min_n=10):
    """(브롤러, 칸) 별 거리 구간 가치 = 쓴 판 평균 - 참은 판 평균 (+ 표준오차)"""
    cell = collections.defaultdict(lambda: [[], []])
    for r in recs:
        cell[(r["a"], r["slot"], r["b"])][r["arm"]].append(r["y"])
    out = {}
    for (a, sl, b), (h, c) in cell.items():
        if len(h) < min_n or len(c) < min_n:
            continue
        mc, mh = sum(c) / len(c), sum(h) / len(h)
        vc = sum((x - mc) ** 2 for x in c) / max(1, len(c) - 1)
        vh = sum((x - mh) ** 2 for x in h) / max(1, len(h) - 1)
        se = math.sqrt(vc / len(c) + vh / len(h))
        out.setdefault(a, {}).setdefault(sl, {})[str(b)] = [round(mc - mh, 4), round(se, 4), len(c), len(h)]
    return out


INC_TH = 0.04      # 앞으로 0.6초 안에 최대체력 4% 이상 맞을 예정이면 '공격받는 중'


def fit_ctx(recs, min_n=12):
    """(브롤러, 칸) 별: 공격받는 중(inc 높음) / 아닐 때 '지금 쓰기' 가치 → 방어·반격형 스킬 찾기"""
    cell = collections.defaultdict(lambda: [[], []])
    for r in recs:
        if "inc" not in r:
            continue
        cell[(r["a"], r["slot"], int(r["inc"] >= INC_TH))][r["arm"]].append(r["y"])
    out = {}
    for (a, sl, k), (h, c) in cell.items():
        if len(h) < min_n or len(c) < min_n:
            continue
        mc, mh = sum(c) / len(c), sum(h) / len(h)
        vc = sum((x - mc) ** 2 for x in c) / max(1, len(c) - 1)
        vh = sum((x - mh) ** 2 for x in h) / max(1, len(h) - 1)
        se = math.sqrt(vc / len(c) + vh / len(h))
        out.setdefault(a, {}).setdefault(sl, {})[str(k)] = [round(mc - mh, 4), round(se, 4), len(c), len(h)]
    return out


def fit_hold(min_n=25, th=-0.05):
    """피해자 상태(*_until) 중 '때리면 손해'(공격팀 실제 이득/명목피해 < th)인 것"""
    tot = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for f in glob.glob(os.path.join(OUT, "feed-*.json")):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        for k, v in d.items():
            c = tot[k]
            c[0] += v[0]; c[1] += v[1]; c[2] += v[2]
    # 브롤러별 (상태 조합 → 합계). 같이 켜지는 상태에 묻히지 않게: 가장 손해인 상태부터 하나씩 확정하고,
    # 확정된 상태가 켜진 피해는 빼고 나머지 상태를 다시 계산
    by = collections.defaultdict(list)
    for k, v in tot.items():
        arch, fl = k.split("|", 1)
        by[arch].append((frozenset(x for x in fl.split(",") if x), v))
    hold, info = {}, {}
    for arch, rows in by.items():
        nb = sum(v[1] for fs, v in rows if not fs)
        gb = sum(v[2] for fs, v in rows if not fs)
        rb = gb / nb if nb > 0 else 1.0
        chosen = []
        while True:
            cand = {}
            for fs, v in rows:
                if any(c in fs for c in chosen):
                    continue
                for f in fs:
                    c = cand.setdefault(f, [0, 0.0, 0.0])
                    c[0] += v[0]; c[1] += v[1]; c[2] += v[2]
            best = None
            for f, (n, nom, g) in cand.items():
                if n < min_n or nom <= 0:
                    continue
                r = g / nom
                info.setdefault(arch, {})[f] = [round(r, 3), n, round(rb, 3)]
                if r < th and (best is None or r < best[0]):
                    best = (r, f)
            if best is None:
                break
            chosen.append(best[1])
        if chosen:
            hold[arch] = chosen
    return hold, info


def cmd_fit(a):
    recs = load_all()
    tbl = fit(recs, a.min_n)
    ctx = fit_ctx(recs)
    hold, hinfo = fit_hold(th=a.hold_th)
    doc = {"v": 2, "edges": EDGES, "win": WIN, "n": len(recs), "t": time.strftime("%Y-%m-%d %H:%M"), "skills": tbl,
           "inc_th": INC_TH, "ctx": ctx, "hold": hold, "hold_info": hinfo}
    for d in ("game", "cand"):
        dd = os.path.join(REPO, d)
        if os.path.isdir(dd) and (d == "game" or os.path.exists(os.path.join(dd, "brawl.py"))):
            json.dump(doc, open(os.path.join(dd, "ai_skill.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    ncell = sum(len(v) for s in tbl.values() for v in s.values())
    print("samples", len(recs), "brawlers", len(tbl), "cells", ncell, "ctx", sum(len(v) for s in ctx.values() for v in s.values()), "hold", hold)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--nshards", type=int, default=1)
    r.add_argument("--minutes", type=float, default=50)
    r.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    r.add_argument("--rounds", type=int, default=400)
    r.add_argument("--seed0", type=int, default=7)
    f = sub.add_parser("fit")
    f.add_argument("--min-n", type=int, default=10)
    f.add_argument("--hold-th", type=float, default=-0.25)    # 이득/명목피해가 이보다 낮으면 '때리면 손해' (회복·강한 반사·무적 연출)
    a = ap.parse_args()
    if a.cmd == "run":
        cmd_run(a)
    elif a.cmd == "fit":
        cmd_fit(a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
