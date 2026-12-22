# -*- coding: utf-8 -*-
"""경쟁전 경기 로그 → '내 i번 선수 대 상대 j번 선수' 1대1 상성이 경기 승부에 주는 무게 (모드별 6개, 좌우 대칭)
로짓(이길 확률) = Σ w_ij × (승률_ij − 0.5).   사용: python3 evo/fit_seat.py --table evo/data/ai_tables_v86.json --batches r12,r13,r16,r18 --out evo/data/seat_w.json"""
import os, sys, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import numpy as np
from common import DATA, MODES
import ab_batch, base64

IX = [(0,), (1, 3), (2, 6), (4,), (5, 7), (8,)]


def mats(path):
    T = json.load(open(path, encoding="utf-8"))
    ids = T.get("ids")
    out = {}
    for m, d in T["modes"].items():
        n = len(ids)
        P = np.full((n, n), 0.5)
        iu = np.triu_indices(n, 1)
        P[iu] = np.frombuffer(base64.b64decode(d["mat"]), dtype=np.uint8) / 255.0
        P = np.triu(P, 1) + np.tril(1 - P.T, -1) + np.eye(n) * 0.5
        out[m] = P
    return {a: i for i, a in enumerate(ids)}, out


def fit(X, y, l2=2.0):
    w = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ w))
        w += np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(len(w)), X.T @ (y - p) - l2 * w)
    return w


def ll(p, y):
    p = np.clip(p, .01, .99)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def feats(P, la, lb):
    X = P[np.ix_(la, lb)].reshape(9) - 0.5
    return [sum(X[i] for i in g) for g in IX]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--batches", default="r12,r13,r16,r18")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ix, P = mats(a.table)
    bs = a.batches.split(",")
    R = [r for r in ab_batch.load() if r.get("kind") == "draft" and r.get("lineups") and r.get("winner") in (0, 1) and any(str(r["batch"]).endswith(b) for b in bs)]
    W = {}
    for m in MODES:
        rs = [r for r in R if r["mode"] == m and all(x in ix for l in r["lineups"] for x in l)]
        X = np.array([feats(P[m], [ix[x] for x in r["lineups"][0]], [ix[x] for x in r["lineups"][1]]) for r in rs])
        y = np.array([1.0 if r["winner"] == 0 else 0.0 for r in rs])
        f = np.random.default_rng(0).integers(0, 5, len(rs))
        o = np.zeros(len(rs))
        for k in range(5):
            o[f == k] = 1 / (1 + np.exp(-X[f == k] @ fit(X[f != k], y[f != k])))
        w = np.maximum(fit(X, y), 0.0)
        W[m] = [round(float(v), 3) for v in w]
        # 보정 확인: 예상 승률 구간별 실제 승률
        cal = [(round(float(o[s].mean()), 2), round(float(y[s].mean()), 2), int(s.sum())) for lo, hi in ((0, .3), (.3, .45), (.45, .55), (.55, .7), (.7, 1.01)) for s in [(o >= lo) & (o < hi)] if s.sum() > 20]
        print("%-9s 경기 %d  예측오차 %.4f (찍기 0.6931)  맞힘 %.3f  무게 %s\n          예상→실제 %s" % (m, len(rs), ll(o, y), float(((o > .5) == (y > .5)).mean()), W[m], cal), flush=True)
    if a.out:
        json.dump(W, open(a.out, "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
