# -*- coding: utf-8 -*-
"""경쟁전(3대3) 로그 → 자리별 맞대결 무게 w (6개, 좌우 대칭) + 브롤러별·자리별 경쟁전 세기 v.  1대1 승률표(fit_matrix.py 결과)에 합쳐 저장.
로짓(이길 확률) = Σ w_ij (승률_ij − 0.5) + Σ v[i][내 선수] − Σ v[j][상대 선수]
사용: python3 evo/fit_match.py --table evo/data/ai_tables_v86.json [--out 파일] [--adopt] [--cv]"""
import os, sys, json, argparse, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import numpy as np
from common import MODES, game_dir
import ab_batch
from fit_seat import mats, IX, ll


def fit(X, y, l2):
    b = np.zeros(X.shape[1])
    L = np.diag(l2)
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ b))
        d = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + L, X.T @ (y - p) - l2 * b)
        b += d
        if np.abs(d).max() < 1e-6:
            break
    return b


def load(ix, extra=()):
    R = [r for r in ab_batch.load() if r.get("kind") == "draft"]
    for f in extra:
        R += [json.loads(l) for l in open(f, encoding="utf-8")]
    seen, out = set(), {m: [] for m in MODES}
    for r in R:
        if not r.get("lineups") or r.get("winner") not in (0, 1) or any(x not in ix for l in r["lineups"] for x in l):
            continue
        k = (r["mode"], tuple(r["lineups"][0]), tuple(r["lineups"][1]), r["seed"])
        if k not in seen:
            seen.add(k)
            out[r["mode"]].append(r)
    return out


def design(ix, P, rs):
    n, N = len(ix), len(rs)
    A = np.array([[ix[x] for x in r["lineups"][0]] for r in rs])
    B = np.array([[ix[x] for x in r["lineups"][1]] for r in rs])
    p9 = np.stack([P[A[:, i], B[:, j]] - .5 for i in range(3) for j in range(3)], 1)
    S = np.stack([p9[:, list(g)].sum(1) for g in IX], 1)
    one, slot, I = np.zeros((N, n)), np.zeros((N, 3 * n)), np.arange(N)
    for i in range(3):
        for M, off in ((one, 0), (slot, i * n)):
            np.add.at(M, (I, off + A[:, i]), 1)
            np.add.at(M, (I, off + B[:, i]), -1)
    return S, one, slot, np.array([1.0 if r["winner"] == 0 else 0.0 for r in rs]), np.array([r["seed"] for r in rs])


def solve(S, one, slot, y, lu, lv):
    """w 는 음수가 안 되게 (음수면 0 으로 고정하고 다시)"""
    n = one.shape[1]
    k = np.ones(6, bool)
    while True:
        b = fit(np.c_[S[:, k], one, slot], y, np.r_[[2.0] * int(k.sum()), [lu] * n, [lv] * 3 * n])
        w = np.zeros(6)
        w[k] = b[:int(k.sum())]
        if (w >= 0).all():
            u = b[int(k.sum()):int(k.sum()) + n]
            return w, u[None, :] + b[int(k.sum()) + n:].reshape(3, n)
        k &= w > 0


def predict(S, one, slot, w, v):
    return 1 / (1 + np.exp(-(S @ w + slot @ v.reshape(-1))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--lu", type=float, default=10.0)
    ap.add_argument("--lv", type=float, default=20.0)
    ap.add_argument("--cv", action="store_true")
    ap.add_argument("--adopt", action="store_true", help="게임 폴더 ai_tables.json 으로 복사")
    a = ap.parse_args()
    ix, P = mats(a.table)
    ids, n = list(ix), len(ix)
    D = load(ix, a.extra)
    T = json.load(open(a.table, encoding="utf-8"))
    T["w"], T["v"], T["matches"] = {}, {}, 0
    for m in MODES:
        S, one, slot, y, sd = design(ix, P[m], D[m])
        if a.cv:                                   # 같은 씨앗(비슷한 밴픽)은 한 묶음으로 묶어 교차검증
            us = np.unique(sd)
            gm = dict(zip(us, np.random.default_rng(1).integers(0, 5, len(us))))
            f = np.array([gm[x] for x in sd])
            line = []
            for lu, lv in ((1e6, 1e6), (3, 10), (5, 15), (10, 20), (10, 40), (20, 40)):
                o = np.zeros(len(y))
                for k in range(5):
                    tr = f != k
                    w, v = solve(S[tr], one[tr], slot[tr], y[tr], lu, lv)
                    o[f == k] = predict(S[f == k], one[f == k], slot[f == k], w, v)
                line.append("%s %.4f/%.3f" % ("상성만" if lu > 1e5 else "%g,%g" % (lu, lv), ll(o, y), float(((o > .5) == (y > .5)).mean())))
            print(m, len(y), " | ".join(line), flush=True)
        w, v = solve(S, one, slot, y, a.lu, a.lv)
        T["w"][m] = [round(float(x), 3) for x in w]
        T["v"][m] = {ids[i]: [round(float(v[s][i]), 2) for s in range(3)] for i in range(n)}
        T["matches"] += len(y)
        cnt = one.astype(bool).sum(0)
        top = sorted(((round(float(v[:, i].mean()), 2), ids[i], int(cnt[i])) for i in range(n)), reverse=True)
        print(m, "경기", len(y), "브롤러당 최소", int(cnt.min()), "무게", T["w"][m], "경쟁전에서 더 센", top[:5], "더 약한", top[-4:], flush=True)
    out = a.out or a.table
    json.dump(T, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("저장", out, os.path.getsize(out), "경기", T["matches"])
    if a.adopt:
        shutil.copy(out, os.path.join(game_dir(), "ai_tables.json"))


if __name__ == "__main__":
    main()
