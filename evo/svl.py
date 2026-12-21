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


def _init():
    import common
    common.limit_memory()
    time.sleep(random.random() * 2)
    B = common.load_game()
    _install(B)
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
                       "tf": t < getattr(tg, "frozen_until", 0.0) or t < getattr(tg, "slow_until", 0.0), "arm": int(arm), "t": round(t, 1)}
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
        return {"recs": play_round(B, t["mode"], t["a"], t["b"], t["seed"]), "task": t}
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
    with Pool(a.workers, initializer=_init) as pool:
        it = pool.imap_unordered(_job, tasks)
        while True:
            try:
                r = it.next(timeout=max(5.0, deadline + 120 - time.time()))
            except StopIteration:
                break
            except multiprocessing.TimeoutError:
                out.close()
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
            n += 1
            if time.time() > deadline:
                out.close()
                print("deadline", n, "of", len(tasks), flush=True)
                os._exit(0)
    out.close()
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


def cmd_fit(a):
    recs = load_all()
    tbl = fit(recs, a.min_n)
    doc = {"v": 1, "edges": EDGES, "win": WIN, "n": len(recs), "t": time.strftime("%Y-%m-%d %H:%M"), "skills": tbl}
    for d in ("game", "cand"):
        dd = os.path.join(REPO, d)
        if os.path.isdir(dd) and (d == "game" or os.path.exists(os.path.join(dd, "brawl.py"))):
            json.dump(doc, open(os.path.join(dd, "ai_skill.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    ncell = sum(len(v) for s in tbl.values() for v in s.values())
    print("samples", len(recs), "brawlers", len(tbl), "cells", ncell)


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
    a = ap.parse_args()
    if a.cmd == "run":
        cmd_run(a)
    elif a.cmd == "fit":
        cmd_fit(a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
