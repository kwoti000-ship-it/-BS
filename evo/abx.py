# -*- coding: utf-8 -*-
"""빠른 로컬 A/B: python3 evo/abx.py '<이름>=knob:값,knob:값' ... --modes a,b --n 60 --seed0 1 [--mirror] [--match]
같은 시드·같은 대진에서 진영만 바꿔 두 판씩. 결과는 이름별 승률과 95% 구간."""
import sys, os, json, random, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, ab
from multiprocessing import Pool


def kn(s):
    return {k: float(v) for k, v in (x.split(":") for x in s.split(",") if x)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cands", nargs="+")
    ap.add_argument("--base", default="")
    ap.add_argument("--modes", default="knockout,gemgrab,hotzone,heist,boss,yujunball")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seed0", type=int, default=1)
    ap.add_argument("--mirror", action="store_true")
    ap.add_argument("--match", action="store_true")
    ap.add_argument("--foes", default="")
    a = ap.parse_args()
    ids = common.brawlers(common.load_game())
    foes = [x for x in a.foes.split(",") if x]
    T = []
    for m in a.modes.split(","):
        for s in range(a.n):
            R = random.Random("%s|%d" % (m, a.seed0 * 100000 + s))
            pool = R.sample(ids, 6)
            if foes:
                pool[0] = R.choice(foes)
            for c in a.cands:
                nm, k = c.split("=", 1)
                for nt in (0, 1):
                    T.append(dict(kind="combat", mode=m, seed=a.seed0 * 100000 + s, new_team=nt, knobs=kn(k), base_knobs=kn(a.base), pool=pool,
                                  unit="match" if a.match else "round", mirror=a.mirror, exp=nm))
    t0 = time.time()
    res = {}
    err = 0
    with Pool(os.cpu_count(), initializer=ab._init) as P:
        for r in P.imap_unordered(ab._job, T, chunksize=2):
            if "err" in r:
                err += 1
                if err < 4:
                    print("ERR", r["err"], r.get("tb", "")[-600:], flush=True)
                continue
            for key in ("ALL", r["mode"]):
                q = res.setdefault(r["exp"], {}).setdefault(key, [0, 0, 0])
                q[2 if r["draw"] else (0 if r["new_won"] else 1)] += 1
    for e, d in res.items():
        print("%-10s" % e, "  ".join("%s %.1f%%%s" % (k, 100 * v[0] / max(1, v[0] + v[1]), " [%.1f-%.1f] n=%d" % (*(100 * x for x in (common.wilson(v[0], v[0] + v[1]) or (0, 0))), sum(v)) if k == "ALL" else "(%d)" % sum(v))
              for k, v in sorted(d.items(), key=lambda x: x[0] != "ALL")))
    print("err", err, "secs", int(time.time() - t0))
