# -*- coding: utf-8 -*-
"""전 브롤러 × 전 브롤러 1대1 상성표 (모드 5개) — 한 쌍도 빠짐없이, 자리 바꿔서.
- 실행:  python3 evo/matrix.py run --shard i --nshards n --minutes 40 --all 4 --top 45 --dense 12
    모든 쌍을 모드마다 --all 판까지, 실력 상위 --top 명끼리는 --dense 판까지 채움 (이미 있는 기록은 빼고)
- 결과는 판마다가 아니라 쌍별 합계로 저장: evo/data/matrix/<태그>-<실행>-<샤드>.json  {모드: {"a|b": [a승, b승, 무, 판]}}  (a = 왼쪽 자리)
- 모으기: load_counts(태그) → {모드: {(a, b): [a승, 판]}}  (자리 합침)"""
import os, sys, json, glob, time, random, argparse, collections, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, cfg
OUT = os.path.join(DATA, "matrix")
_W = {}


def _init():
    import common
    common.limit_memory()
    time.sleep(random.random() * 2)
    _W["B"] = common.load_game()


def _job(t):
    import common
    m, a, b, sd = t
    common.watch_task()
    try:
        w, how, tt = common.run_round(_W["B"], m, a, b, sd, None)
        return m, a, b, w
    except BaseException as e:
        return m, a, b, None
    finally:
        common.unwatch_task()


def load_raw(tag):
    out = {m: collections.defaultdict(lambda: [0, 0, 0, 0]) for m in MODES}
    for f in glob.glob(os.path.join(OUT, "%s-*.json" % tag)):
        for m, d in json.load(open(f, encoding="utf-8"))["m"].items():
            for k, v in d.items():
                o = out[m][k]
                for i in range(4):
                    o[i] += v[i]
    return out


def load_counts(tag, duels=True):
    """자리·출처(매트릭스+무작위 대진) 합친 쌍별 기록 {모드: {(a,b): [a승(무승부 0.5), 판]}}  a<b"""
    out = {m: collections.defaultdict(lambda: [0.0, 0]) for m in MODES}
    for m, d in load_raw(tag).items():
        for k, (wa, wb, dr, n) in d.items():
            a, b = k.split("|")
            o = out[m][(a, b) if a < b else (b, a)]
            o[0] += (wa if a < b else wb) + 0.5 * dr
            o[1] += n
    if duels:
        import sweep
        for r in sweep.load_valid():
            a, b, w = r["a"], r["b"], r["w"]
            s = 0.5 if w == -1 else (1.0 if w == 0 else 0.0)
            o = out[r["m"]][(a, b) if a < b else (b, a)]
            o[0] += s if a < b else 1.0 - s
            o[1] += 1
    return out


def cmd_run(a):
    import common
    from multiprocessing import Pool
    B0 = common.load_game()
    ids = sorted(common.brawlers(B0))
    tag = a.tag or cfg()["ai_tag"]
    T = json.load(open(a.table, encoding="utf-8")) if a.table and os.path.exists(a.table) else None
    raw = load_raw(tag)
    tasks = []
    for m in MODES:
        g = (T or {}).get("modes", {}).get(m, {}).get("g", {})
        top = set(sorted((x for x in ids), key=lambda x: -g.get(x, 1.0))[:a.top])
        for i, x in enumerate(ids):
            for y in ids[i + 1:]:
                tg = a.dense if x in top and y in top else a.all
                for p, q in ((x, y), (y, x)):
                    have = raw[m].get("%s|%s" % (p, q), [0, 0, 0, 0])[3]
                    for s in range(have, tg // 2):
                        tasks.append((s, m, p, q, (zlib.crc32(("%s|%s|%s|%s" % (tag, m, p, q)).encode()) + s * 7919) & 0x3FFFFFFF))
    R = random.Random(a.seed)
    R.shuffle(tasks)
    tasks.sort(key=lambda t: t[0])            # 모든 쌍을 한 바퀴씩 먼저
    tasks = [t[1:] for t in tasks][a.shard::a.nshards]
    print("tag", tag, "이 샤드", len(tasks), "판", flush=True)
    res = {m: collections.defaultdict(lambda: [0, 0, 0, 0]) for m in MODES}
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "%s-%s.json" % (tag, os.environ.get("EVO_TAG") or "local%d-%d" % (int(time.time()), a.shard)))

    def save():
        json.dump({"tag": tag, "m": {m: dict(d) for m, d in res.items()}}, open(path, "w", encoding="utf-8"), separators=(",", ":"))
    t0 = time.time()
    n = err = 0
    with Pool(a.workers, initializer=_init) as pool:
        for m, x, y, w in pool.imap_unordered(_job, tasks, chunksize=2):
            if w is None:
                err += 1
                continue
            o = res[m]["%s|%s" % (x, y)]
            o[0 if w == 0 else 1 if w == 1 else 2] += 1
            o[3] += 1
            n += 1
            if n % 500 == 0:
                save()
                print(n, "%.1f판/초" % (n / (time.time() - t0)), "오류", err, flush=True)
            if time.time() - t0 > a.minutes * 60:
                save()
                print("시간 끝", n, "/", len(tasks), "오류", err, flush=True)
                os._exit(0)
    save()
    print("완료", n, "오류", err, "%.0f초" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--nshards", type=int, default=1)
    r.add_argument("--minutes", type=float, default=40)
    r.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    r.add_argument("--all", type=int, default=4)
    r.add_argument("--top", type=int, default=45)
    r.add_argument("--dense", type=int, default=12)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--tag", default="")
    r.add_argument("--table", default="")
    s = sub.add_parser("status")
    a = ap.parse_args()
    if a.cmd == "run":
        cmd_run(a)
    else:
        for m, d in load_counts(cfg()["ai_tag"]).items():
            ns = sorted(v[1] for v in d.values())
            print(m, "쌍", len(ns), "판", sum(ns), "최소", ns[0] if ns else 0, "중앙", ns[len(ns) // 2] if ns else 0)
