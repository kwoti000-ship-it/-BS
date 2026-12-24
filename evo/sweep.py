# -*- coding: utf-8 -*-
"""모드별 1대1 라운드 대량 시뮬 (병렬·증분·샤딩).
- 브롤러×모드마다 '유효한' 경기 수가 target 에 모자란 곳부터 채운다 → 신규·변경 브롤러가 자동으로 우선.
- 유효 = 기록의 AI 태그와 두 브롤러 지문이 지금 코드와 같음.
사용: python3 evo/sweep.py [--minutes 60] [--workers N] [--shard i --nshards n] [--target 40] [--extra]
      python3 evo/sweep.py --import a.jsonl b.jsonl   (옛 기록을 현재 지문으로 들여오기)"""
import os, sys, json, random, time, glob, argparse, socket, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, cfg, read_jsonl
import fingerprint

DUELS = os.path.join(DATA, "duels")


def load_valid(fp=None, ai=None):
    from common import ai_tag_for
    fp = fp or fingerprint.compute()
    c = cfg()
    out, seen = [], set()
    pa = os.path.join(os.path.dirname(DUELS), "fp_alias.json")      # 지문 방식이 바뀌기 전 기록 → 같은 동작이면 새 지문으로 인정
    alias = json.load(open(pa, encoding="utf-8")) if os.path.exists(pa) else {}

    def same(a, f):
        cur = fp.get(a)
        return cur is not None and (f == cur or alias.get(a, {}).get(f) == cur)
    for f in sorted(glob.glob(os.path.join(DUELS, "*.jsonl"))):
        for r in read_jsonl(f):
            if r.get("ai") != ai_tag_for(c, r.get("m")) or not same(r.get("a"), r.get("fa")) or not same(r.get("b"), r.get("fb")):
                continue
            if r.get("k") in seen:
                continue
            seen.add(r.get("k"))
            out.append(r)
    return out


def coverage(recs, ids):
    c = {m: collections.Counter() for m in MODES}
    for r in recs:
        c[r["m"]][r["a"]] += 1
        c[r["m"]][r["b"]] += 1
    return {m: {a: c[m][a] for a in ids} for m in MODES}


def plan(ids, cov, target, seed, extra=0):
    R = random.Random(seed)
    tasks = []
    for m in MODES:
        tg = target.get(m, 0) if isinstance(target, dict) else target
        need = {a: max(0, tg - cov[m].get(a, 0)) for a in ids}
        while True:
            pend = [a for a in ids if need[a] > 0]
            if not pend:
                break
            mx = max(need[a] for a in pend)
            x = R.choice([a for a in pend if need[a] == mx])
            others = [a for a in ids if a != x]
            wts = [1 + 3 * need[a] for a in others]
            y = R.choices(others, weights=wts)[0]
            a, b = (x, y) if R.random() < 0.5 else (y, x)
            tasks.append({"m": m, "a": a, "b": b, "seed": R.randrange(1 << 30)})
            need[x] -= 1
            need[y] = max(0, need[y] - 1)
        for _ in range(extra):
            a, b = R.sample(ids, 2)
            tasks.append({"m": m, "a": a, "b": b, "seed": R.randrange(1 << 30)})
    R.shuffle(tasks)
    return tasks


_W = {}


def _init(fp, ai):
    import common
    common.limit_memory()
    time.sleep(random.random() * 3)      # 일꾼들이 통계 DB를 동시에 열지 않게
    _W["B"] = common.load_game()
    _W["fp"], _W["ai"] = fp, ai
    _W["cfg"] = common.cfg()


def _run(t):
    import common
    try:
        info = {}
        rw, how, tt = common.run_round(_W["B"], t["m"], t["a"], t["b"], t["seed"], info=info)
        return {"k": "%s|%s|%s|%d" % (t["m"], t["a"], t["b"], t["seed"]), "m": t["m"], "a": t["a"], "b": t["b"], "w": rw,
                "how": how, "t": tt, "fa": _W["fp"][t["a"]], "fb": _W["fp"][t["b"]], "ai": common.ai_tag_for(_W["cfg"], t["m"]), "la": info.get("la"), "lb": info.get("lb")}
    except Exception as e:
        return {"err": repr(e)[:200], "task": t}


def do_import(paths):
    fp = fingerprint.compute()
    ai = cfg()["ai_tag"]
    os.makedirs(DUELS, exist_ok=True)
    out = open(os.path.join(DUELS, "legacy_%s.jsonl" % ai), "a", encoding="utf-8")
    n = 0
    for p in paths:
        for r in read_jsonl(p):
            if r.get("a") not in fp or r.get("b") not in fp:
                continue
            k = "%s|%s|%s|L%s" % (r["m"], r["a"], r["b"], r.get("k"))
            out.write(json.dumps({"k": k, "m": r["m"], "a": r["a"], "b": r["b"], "w": r["w"], "how": r.get("how"), "t": r.get("t"),
                                  "fa": fp[r["a"]], "fb": fp[r["b"]], "ai": ai}) + "\n")
            n += 1
    print("imported", n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=30)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    ap.add_argument("--target", type=int, default=None)
    ap.add_argument("--extra", type=int, default=0, help="목표를 채운 뒤 모드마다 추가로 돌릴 무작위 경기 수")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--import", dest="imp", nargs="*")
    a = ap.parse_args()
    if a.imp:
        return do_import(a.imp)
    c = cfg()
    fp = fingerprint.compute()
    ids = sorted(fp)
    recs = load_valid(fp, c["ai_tag"])
    cov = coverage(recs, ids)
    target = a.target or {m: c.get("target_by_mode", {}).get(m, c["target_per_mode"]) for m in MODES}   # 모드별 목표 (config target_by_mode)
    seed = a.seed if a.seed is not None else int(time.time()) // 3600
    tasks = plan(ids, cov, target, seed, a.extra)[a.shard::a.nshards]
    lack = sum(max(0, (target.get(m, 0) if isinstance(target, dict) else target) - cov[m][x]) for m in MODES for x in ids)
    print("valid", len(recs), "missing slots", lack, "tasks(this shard)", len(tasks), "workers", a.workers, flush=True)
    if not tasks:
        return
    os.makedirs(DUELS, exist_ok=True)
    tag = os.environ.get("EVO_TAG") or "%s-%d-%d" % (socket.gethostname()[:12], os.getpid(), int(time.time()))
    out = open(os.path.join(DUELS, "%s.jsonl" % tag), "a", encoding="utf-8")
    deadline = time.time() + a.minutes * 60
    done = err = 0
    from multiprocessing import Pool

    with Pool(a.workers, initializer=_init, initargs=(fp, c["ai_tag"])) as pool:      # 시간이 되면 남은 작업은 버리고 결과는 남김 (예전엔 작업이 한꺼번에 큐에 들어가 시간 제한이 안 먹었음)
        for r in pool.imap_unordered(_run, tasks, chunksize=1):
            if "err" in r:
                err += 1
            else:
                out.write(json.dumps(r) + "\n")
                out.flush()
                done += 1
                if done % 200 == 0:
                    print("done", done, "err", err, flush=True)
            if time.time() > deadline:
                print("deadline", done, "of", len(tasks), flush=True)
                out.close()
                pool.terminate()
                break
    print("finished", done, "err", err, flush=True)


if __name__ == "__main__":
    main()
