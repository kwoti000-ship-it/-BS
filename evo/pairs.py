# -*- coding: utf-8 -*-
"""상위 브롤러끼리 1대1 상성 정밀 측정 (밴픽 AI 용)
모드마다 실력표 상위 K명끼리 모든 쌍을 양쪽 자리 바꿔 N번씩 붙임 → 쌍별 승률 (BT 강함만으로는 안 보이는 상성)
  실행:  python3 evo/pairs.py run [--shard i --nshards n] [--top 24] [--seeds 15] [--minutes 45] [--workers 4]
  모으기: python3 evo/pairs.py fit  → evo/data/pairs.json  {mode: {"a|b": [a승, 판수]}}
"""
import os, sys, json, random, time, argparse, glob, collections, itertools, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, REPO

OUT = os.path.join(DATA, "pairs")
MODES = ["knockout", "gemgrab", "hotzone", "heist", "boss"]
_W = {}


def _init():
    import common
    common.limit_memory()
    time.sleep(random.random() * 2)
    _W["B"] = common.load_game()


def _job(t):
    import common
    B = _W["B"]
    common.watch_task()
    try:
        rw, how, tt = common.run_round(B, t["mode"], t["a"], t["b"], t["seed"], None)
        return dict(t, w=rw, how=how, tt=tt)
    except BaseException as e:
        return dict(t, err=repr(e)[:300])
    finally:
        common.unwatch_task()


def top_by_mode(table_path, k):
    T = json.load(open(table_path, encoding="utf-8"))
    out = {}
    for m in MODES:
        g = T["modes"][m]["g"]
        out[m] = sorted(g, key=lambda x: -g[x])[:k]
    return out


def cmd_run(a):
    import common
    from multiprocessing import Pool
    import multiprocessing
    B0 = common.load_game()
    ids = set(common.brawlers(B0))
    tops = top_by_mode(a.table, a.top)
    tasks = []
    for m in MODES:
        tl = [x for x in tops[m] if x in ids]
        for x, y in itertools.combinations(tl, 2):
            for s in range(a.seeds):
                sd = a.seed0 * 1000003 + zlib.crc32(("%s|%s|%s" % (m, x, y)).encode()) % 100000 * 31 + s
                tasks.append({"mode": m, "a": x, "b": y, "seed": sd})       # 자리 바꾸기: 다음 판
                tasks.append({"mode": m, "a": y, "b": x, "seed": sd})
    random.Random(a.seed0).shuffle(tasks)
    tasks = tasks[a.shard::a.nshards]
    os.makedirs(OUT, exist_ok=True)
    tag = os.environ.get("EVO_TAG") or "local-%d" % int(time.time())
    out = open(os.path.join(OUT, "%s.jsonl" % tag), "a", encoding="utf-8")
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
                print("deadline", n, "of", len(tasks), flush=True)
                os._exit(0)
            if "err" in r:
                print("ERR", r["err"], r["mode"], r["a"], r["b"], flush=True)
                continue
            out.write(json.dumps({"m": r["mode"], "a": r["a"], "b": r["b"], "w": r["w"]}, separators=(",", ":")) + "\n")
            out.flush()
            n += 1
            if time.time() > deadline:
                out.close()
                print("deadline", n, "of", len(tasks), flush=True)
                os._exit(0)
    out.close()
    print("done", n, "of", len(tasks), flush=True)


def cmd_fit(a):
    res = collections.defaultdict(dict)
    cnt = collections.defaultdict(lambda: [0, 0])
    for f in glob.glob(os.path.join(OUT, "*.jsonl")):
        for l in open(f, encoding="utf-8"):
            l = l.strip()
            if not l:
                continue
            try:
                r = json.loads(l)
            except Exception:
                continue
            if r.get("w") not in (0, 1):
                continue
            x, y = r["a"], r["b"]           # a = 팀0
            win_x = r["w"] == 0
            k = (r["m"],) + tuple(sorted((x, y)))
            c = cnt[k]
            c[1] += 1
            if (x == k[1]) == win_x:      # 정렬된 첫 번째 브롤러가 이겼나
                c[0] += 1
    for (m, x, y), (wx, n) in cnt.items():
        res[m]["%s|%s" % (x, y)] = [wx, n]
    json.dump(res, open(os.path.join(DATA, "pairs.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print("pairs", {m: len(v) for m, v in res.items()}, "games", sum(v[1] for v in cnt.values()))


def cmd_merge(a):
    """실력표(BT + 성긴 쌍 기록) 에 정밀 쌍 기록을 더해 새 밴픽표 만들기"""
    T = json.load(open(a.table, encoding="utf-8"))
    P = json.load(open(os.path.join(DATA, "pairs.json"), encoding="utf-8"))
    add = 0
    for m, d in P.items():
        if m not in T.get("modes", {}):
            continue
        pr = T["modes"][m].setdefault("pair", {})
        for k, (wx, n) in d.items():
            x, y = k.split("|")
            for kk, w in (("%s|%s" % (x, y), wx), ("%s|%s" % (y, x), n - wx)):
                o = pr.get(kk, [0, 0])
                pr[kk] = [o[0] + w, o[1] + n]
            add += n
    T["pairs_added"] = add
    T["ai"] = T.get("ai", "") + "+pairs"
    json.dump(T, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("merged games", add, "->", a.out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--nshards", type=int, default=1)
    r.add_argument("--minutes", type=float, default=45)
    r.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    r.add_argument("--top", type=int, default=24)
    r.add_argument("--seeds", type=int, default=15)
    r.add_argument("--seed0", type=int, default=3)
    r.add_argument("--table", default=os.path.join(DATA, "ai_tables_v81big.json"))
    sub.add_parser("fit")
    mg = sub.add_parser("merge")
    mg.add_argument("--table", default=os.path.join(DATA, "ai_tables_v81big.json"))
    mg.add_argument("--out", default=os.path.join(DATA, "ai_tables_v84.json"))
    a = ap.parse_args()
    if a.cmd == "run":
        cmd_run(a)
    elif a.cmd == "fit":
        cmd_fit(a)
    elif a.cmd == "merge":
        cmd_merge(a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
