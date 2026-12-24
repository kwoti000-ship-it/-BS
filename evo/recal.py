# -*- coding: utf-8 -*-
"""밴픽표 다시 맞추기: 맵·AI 가 바뀌면 전 조합표(mat)의 상성은 살리고 브롤러별 세기만 최신 실측으로 옮긴다.
  logit p(a,b) = logit mat(a,b) + d[a] - d[b],  d 는 최신 1대1 기록으로 맞춘 값 (릿지: 표본이 적으면 0 쪽)
  새 모드(유준볼)는 mat 이 없으니  Σ β[m]·logit mat_m(a,b) + d[a] - d[b]  로 만든다.
  절반으로 맞추고 나머지 절반의 적중(로그우도)이 나아질 때만 적용.
사용: python3 evo/recal.py <ai_tables.json> [--dry]"""
import os, sys, json, math, base64, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, cfg
import fingerprint, sweep

BASE = ["knockout", "gemgrab", "hotzone", "heist", "boss"]


def lg(p):
    p = np.clip(p, 0.02, 0.98)
    return np.log(p / (1 - p))


def sg(x):
    return 1 / (1 + np.exp(-x))


def load_mat(t, m):
    n = len(t["ids"])
    by = np.frombuffer(base64.b64decode(t["modes"][m]["mat"]), dtype=np.uint8) / 255.0
    M = np.full((n, n), 0.5)
    iu = np.triu_indices(n, 1)
    M[iu] = by
    M[(iu[1], iu[0])] = 1 - by
    return M


def dump_mat(M):
    n = len(M)
    iu = np.triu_indices(n, 1)
    return base64.b64encode(np.clip(np.rint(M[iu] * 255), 2, 253).astype(np.uint8).tobytes()).decode()


def fit(off, X, ia, ib, y, n, lam, lb=1.0, it=30):
    """로지스틱: y ~ off + X·β + d[a] - d[b],  벌점 lam·|d|² + lb·|β-β0|² (β0 = 1/k)"""
    k = X.shape[1]
    b0 = np.full(k, 1.0 / k) if k else np.zeros(0)
    b, d = b0.copy(), np.zeros(n)
    N = len(y)
    D = np.zeros((N, n))
    D[np.arange(N), ia] += 1
    D[np.arange(N), ib] -= 1
    Z = np.hstack([X, D])
    pen = np.concatenate([np.full(k, lb), np.full(n, lam)])
    th0 = np.concatenate([b0, np.zeros(n)])
    th = np.concatenate([b, d])
    for _ in range(it):
        p = sg(off + Z @ th)
        g = Z.T @ (y - p) - pen * (th - th0)
        H = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen)
        s = np.linalg.solve(H, g)
        th = th + s
        if np.abs(s).max() < 1e-6:
            break
    return th[:k], th[k:]


def ll(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return float(np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def main(path, dry=False):
    t = json.load(open(path, encoding="utf-8"))
    ids = t["ids"]
    ix = {a: i for i, a in enumerate(ids)}
    n = len(ids)
    stale = set(t.get("stale") or ())
    recs = sweep.load_valid(fingerprint.compute(), cfg()["ai_tag"])
    mats = {m: load_mat(t, m) for m in BASE}
    R = random.Random(3)
    rep = {}
    for m in BASE + ["yujunball"]:
        G = [r for r in recs if r["m"] == m and r["a"] in ix and r["b"] in ix and r["a"] not in stale and r["b"] not in stale]
        if len(G) < 800:
            continue
        ia = np.array([ix[r["a"]] for r in G])
        ib = np.array([ix[r["b"]] for r in G])
        y = np.array([0.5 if r["w"] == -1 else float(r["w"] == 0) for r in G])
        if m in mats:
            off, X = lg(mats[m][ia, ib]), np.zeros((len(G), 0))
        else:
            off, X = np.zeros(len(G)), np.stack([lg(mats[q][ia, ib]) for q in BASE], 1)
        best = None
        for lam in (0.3, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 40.0, 1e6):
            s, s0 = 0.0, 0.0
            R.seed(5)
            fold = np.array([R.randrange(4) for _ in G])
            for f in range(4):
                tr, te = fold != f, fold == f
                b, d = fit(off[tr], X[tr], ia[tr], ib[tr], y[tr], n, lam)
                s += ll(sg(off[te] + X[te] @ b + d[ia[te]] - d[ib[te]]), y[te]) / 4
            if best is None or s > best[0]:
                best = (s, lam)
            if lam == 1e6:
                base = s
        lam = best[1]
        b, d = fit(off, X, ia, ib, y, n, lam)
        acc0 = float(np.mean((sg(off + (X @ np.full(X.shape[1], 1.0 / max(1, X.shape[1])) if X.shape[1] else 0)) > .5) == (y > .5)))
        rep[m] = dict(n=len(G), lam=lam, ll_before=round(base, 4), ll_after=round(best[0], 4), acc_before=round(acc0, 3), beta=[round(float(q), 2) for q in b],
                      top=[(ids[i], round(float(d[i]), 2)) for i in np.argsort(d)[:4]] + [(ids[i], round(float(d[i]), 2)) for i in np.argsort(-d)[:4]])
        print(m, rep[m])
        if m in mats:
            if best[0] <= base + 1e-4:
                continue
            L = lg(mats[m]) + d[:, None] - d[None, :]
            for a in ids:
                if a in t["modes"][m]["g"] and a not in stale:
                    t["modes"][m]["g"][a] = round(t["modes"][m]["g"][a] * math.exp(float(d[ix[a]])), 5)
        else:
            L = sum(float(b[k]) * lg(mats[q]) for k, q in enumerate(BASE)) + d[:, None] - d[None, :]
            t["modes"].setdefault(m, {})
        P = sg(L)
        np.fill_diagonal(P, 0.5)
        t["modes"][m]["mat"] = dump_mat(P)
    t["recal"] = {"ai": cfg()["ai_tag"], "games": len(recs), "modes": {m: [r["ll_before"], r["ll_after"], r["lam"]] for m, r in rep.items()}}
    if not dry:
        json.dump(t, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    return t


if __name__ == "__main__":
    main(sys.argv[1], "--dry" in sys.argv)
