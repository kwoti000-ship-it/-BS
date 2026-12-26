# -*- coding: utf-8 -*-
"""3대3 팀전 A/B: 여섯 명이 동시에 싸우는 '기본 3v3' 에서 새 판단과 옛 판단을 같은 조합·같은 시드로 비교.
python3 evo/team3.py 'foc=_ai6_foc:1' --modes default,gemgrab,hotzone,yujunball --n 20"""
import os, sys, json, random, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from multiprocessing import Pool
CAP = {"default": 90, "gemgrab": 150, "hotzone": 150, "yujunball": 215}


def play(B, mode, la, lb, seed, knobs):
    random.seed(seed)
    B._BOSS_NEXT = False
    w = B.World(B._EVO_SCREEN, B._EVO_FONT, mode=mode, two_players=False, practice_pair=None, competitive_lineups=None, competitive_loadouts=None,
                key_config=B.load_key_config(), is_3p=False, is_training=False, training_brawler=None)
    w.grid = B.GridMap(mode=mode, map_data=B.pick_map("knockout" if mode == "default" else mode)[1])
    B._bs_relocate(w)
    P = []
    olds = {0: [p for p in w.players if p.team == 0], 1: [p for p in w.players if p.team == 1]}
    for t, L in ((0, la), (1, lb)):
        for i, a in enumerate(L):
            o = olds[t][i] if i < len(olds[t]) else None
            pos = B.vec2(o.pos) if o is not None else w.spawn_for_team(t)
            p = w.create_player(a, t, pos, a, is_human=False)
            P.append(p)
    w.players[:] = P
    w.humans = []
    w.human = None
    dead = {0: 0, 1: 0}
    for i in range(60 * CAP[mode]):
        for p in w.players:
            p._bs_force_pro = True
            p._bs_v69 = True
            for k, v in knobs.get(p.team, {}).items():
                setattr(p, k, v)
        w.update(1 / 60)
        if w.state in ("round_over", "match_over"):
            break
    rw = getattr(w, "round_winner", None)
    if w.state == "match_over" and rw not in (0, 1):
        rw = getattr(w, "match_winner", None)
    if rw not in (0, 1):
        s = [common.score(w, t, mode) if mode != "default" else sum(p.hp / p.max_hp for p in w.players if p.team == t and p.alive) for t in (0, 1)]
        rw = 0 if s[0] > s[1] + 1e-6 else 1 if s[1] > s[0] + 1e-6 else -1
    return rw, w.time


def job(t):
    B = common.load_game()
    try:
        r, tm = play(B, t["mode"], t["la"], t["lb"], t["seed"], {t["nt"]: t["kn"], 1 - t["nt"]: t["bk"]})
        return dict(t, w=r, t=tm)
    except Exception as e:
        import traceback
        return dict(t, err=traceback.format_exc()[-600:])


def init():
    B = common.load_game()
    B._normalize_unique_lineup = lambda lineups, loadouts=None: (lineups, loadouts)


def tasks(cands, base, modes, n, seed0, ids):
    kn = lambda s: {k: float(v) for k, v in (x.split(":") for x in s.split(",") if x)}
    T = []
    for m in modes:
        for s in range(n):
            R = random.Random("%s|%d" % (m, seed0 * 100000 + s))
            la = R.sample(ids, 3)
            for c in cands:
                nm, k = c.split("=", 1)
                for nt in (0, 1):
                    T.append(dict(mode=m, seed=seed0 * 100000 + s, la=la, lb=la, nt=nt, kn=kn(k), bk=kn(base), exp=nm))
    return T


def show(R):
    res = {}
    for r in R:
        for key in ("ALL", r["mode"]):
            q = res.setdefault(r["exp"], {}).setdefault(key, [0, 0, 0])
            q[2 if r["w"] < 0 else 0 if r["w"] == r["nt"] else 1] += 1
    for e, d in res.items():
        v = d["ALL"]
        ci = common.wilson(v[0], v[0] + v[1]) or (0, 0)
        print("%-10s %.1f%% [%.1f-%.1f] n=%d  " % (e, 100 * v[0] / max(1, v[0] + v[1]), 100 * ci[0], 100 * ci[1], sum(v)) +
              "  ".join("%s %.0f%%" % (k, 100 * q[0] / max(1, q[0] + q[1])) for k, q in sorted(d.items()) if k != "ALL"), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cands", nargs="+")
    ap.add_argument("--base", default="")
    ap.add_argument("--modes", default="default,gemgrab,hotzone,yujunball")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed0", type=int, default=1)
    a = ap.parse_args()
    ids = common.brawlers(common.load_game())
    T = tasks(a.cands, a.base, a.modes.split(","), a.n, a.seed0, ids)
    t0 = time.time()
    R, err = [], 0
    with Pool(os.cpu_count(), initializer=init) as P:
        for r in P.imap_unordered(job, T, chunksize=1):
            if "err" in r:
                err += 1
                if err < 3:
                    print(r["err"], flush=True)
            else:
                R.append(r)
    show(R)
    print("err", err, "secs", int(time.time() - t0))
