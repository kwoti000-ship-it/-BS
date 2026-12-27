# -*- coding: utf-8 -*-
"""여러 A/B 실험을 한 번에 돌림 (깃허브 서버에서 샤드로 나눠 병렬). 실험 목록 = evo/ab_queue.json
  실행:  python3 evo/ab_batch.py run [--shard i --nshards n] [--minutes 50] [--workers 4]
  판정:  python3 evo/ab_batch.py report      (탐색+재검증 둘 다 >50%, 합친 95% 하한 >50% 이면 '채택 가능')
큐 형식: {"batch": "이름", "experiments": [{"cand": "후보이름", "phase": "explore|validate", "knob": {"_bs_k_x": 0.3},
          "base_knob": {}, "modes": [...], "seeds": 120, "seed0": 61000, "unit": "round", "mirror": true}]}"""
import os, sys, json, random, time, argparse, collections, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, wilson, read_jsonl, REPO

QUEUE = os.path.join(REPO, "evo", "ab_queue.json")
OUT = os.path.join(DATA, "ab", "cloud")


def build(q, ids):
    tasks = []
    for ex in q["experiments"]:
        name = "%s:%s" % (ex["cand"], ex.get("phase", "explore"))
        kind = ex.get("kind", "combat")
        for m in ex.get("modes", MODES):
            for s in range(ex["seeds"]):
                R = random.Random(ex["seed0"] * 1000003 + s * 7 + (MODES.index(m) if m in MODES else 77))
                pool = R.sample(ids, min(len(ids), int(ex.get("pool_n", 60)))) if kind == "draft" else R.sample(ids, 6)      # 실제 게임처럼 전원 중에서 고르려면 pool_n=999
                fb = [x for x in ex.get("force_b", []) if x in ids]
                if fb and kind != "draft":          # 특정 브롤러 상대 시험: 두 번째 자리(상대)를 목록에서 뽑음
                    pick = R.choice(fb)
                    pool = [x for x in pool if x != pick][:1] + [pick] + [x for x in pool if x != pick][1:5]
                    if ex.get("force_b_clean"):     # 상대 자리는 스타일 대상이 아닌 브롤러로 (대조군 깨끗하게)
                        others = [x for x in ids if x not in fb]
                        pool = [R.choice(others), pick] + pool[2:]
                kn = dict(ex.get("knob", {}))
                if ex.get("sty") is not None and fb and kind != "draft":      # 스타일은 시험 대상 브롤러(두 번째 자리)에만
                    kn["_ai3_sty"] = {pool[1]: dict(ex["sty"])}
                for nt in ex.get("teams", (0, 1)):
                    for first in ((0, 1) if kind == "draft" else (0,)):
                        tasks.append({"kind": kind, "mode": m, "seed": ex["seed0"] * 1000 + s, "new_team": nt, "first": first,
                                      "new_first": nt == first, "new": ex.get("new", "v71"), "base": ex.get("base", "v71"),
                                      "knobs": kn, "base_knobs": ex.get("base_knob", {}), "pool": pool,
                                      "new_order": ex.get("new_order"), "base_order": ex.get("base_order"), "unit": ex.get("unit", "round"), "mirror": ex.get("mirror", True),
                                      "exp": name, "batch": q.get("batch", "")})
    return tasks


def cmd_run(a):
    import common, ab
    q = json.load(open(a.queue, encoding="utf-8"))
    B0 = common.load_game()
    ids = common.brawlers(B0)
    tasks = build(q, ids)
    random.Random(q.get("batch", "")).shuffle(tasks)
    tasks = tasks[a.shard::a.nshards]
    os.makedirs(OUT, exist_ok=True)
    tag = os.environ.get("EVO_TAG") or "local-%d" % int(time.time())
    out = open(os.path.join(OUT, "%s.jsonl" % tag), "a", encoding="utf-8")
    deadline = time.time() + a.minutes * 60
    from multiprocessing import Pool
    n = 0
    import multiprocessing
    errf = open(os.path.join(OUT, "%s.err" % tag), "a", encoding="utf-8")
    with Pool(a.workers, initializer=ab._init) as pool:
        it = pool.imap_unordered(ab._job, tasks)
        while True:
            try:
                r = it.next(timeout=max(5.0, deadline + 120 - time.time()))
            except StopIteration:
                break
            except multiprocessing.TimeoutError:
                out.close(); errf.close()
                print("deadline: 남은 작업 버리고 종료", n, "of", len(tasks), flush=True)
                os._exit(0)
            if "err" in r:
                print("ERR", r["err"], r.get("exp"), r.get("mode"), r.get("seed"), r.get("pool"), flush=True)
                print(r.get("tb", ""), flush=True)
                errf.write(json.dumps({k: r.get(k) for k in ("exp", "mode", "seed", "pool", "kind", "unit", "mirror", "err", "tb")}, ensure_ascii=False) + "\n")
                errf.flush()
                continue
            r.pop("pool", None)
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            n += 1
            if time.time() > deadline:
                out.close(); errf.close()
                print("deadline", n, "of", len(tasks), flush=True)
                os._exit(0)
    print("done", n, "of", len(tasks), flush=True)


def load(batch=None):
    R = []
    for f in sorted(glob.glob(os.path.join(OUT, "*.jsonl"))):
        R += [r for r in read_jsonl(f) if batch is None or r.get("batch") == batch]
    return R


def summ(R):
    w = sum(1 for r in R if r.get("new_won"))
    d = sum(1 for r in R if r.get("draw"))
    l = len(R) - w - d
    return {"n": len(R), "w": w, "d": d, "l": l, "wr": round(w / max(1, w + l), 4), "ci": wilson(w, w + l)}


def cmd_report(a):
    q = json.load(open(a.queue, encoding="utf-8"))
    R = load(a.batch or q.get("batch"))
    by = collections.defaultdict(list)
    for r in R:
        by[r["exp"]].append(r)
    cands = []
    for ex in q["experiments"]:
        if ex["cand"] not in cands:
            cands.append(ex["cand"])
    res = {}
    for c in cands:
        e, v = by.get(c + ":explore", []), by.get(c + ":validate", [])
        se, sv, sa = summ(e), summ(v), summ(e + v)
        ok = bool(e and v and se["wr"] > 0.5 and sv["wr"] > 0.5 and sa["ci"] and sa["ci"][0] > 0.5)
        modes = {m: summ([r for r in e + v if r["mode"] == m])["wr"] for m in sorted({r["mode"] for r in e + v})}
        res[c] = {"explore": se, "validate": sv, "all": sa, "pass": ok, "modes": modes}
        print("%-22s %s  탐색 %5.1f%%(%d)  재검증 %5.1f%%(%d)  합 %5.1f%% CI%s  %s" % (
            c, "채택가능" if ok else "  -   ", 100 * se["wr"], se["n"], 100 * sv["wr"], sv["n"], 100 * sa["wr"], sa["ci"],
            " ".join("%s %.0f" % (m[:2], 100 * modes[m]) for m in modes)))
    if a.json:
        json.dump(res, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--queue", default=QUEUE)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    ap.add_argument("--minutes", type=float, default=50)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--batch", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    (cmd_run if a.cmd == "run" else cmd_report)(a)


if __name__ == "__main__":
    main()
