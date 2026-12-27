# -*- coding: utf-8 -*-
"""밴픽 표를 새 버전 기록으로 빠르게 보정. 예전 상성표(mat)를 바탕으로 '브롤러마다 얼마나 세지고 약해졌나'만 새 판으로 배움.
python3 evo/refresh.py --table game/ai_tables.json --duel 배치이름 --draft 배치이름 --out evo/data/ai_tables_v99.json [--logs 폴더]
 1) 1대1 라운드: logit(승률) = a·logit(예전 승률) + (d_i − d_j),  d = 공통 + 모드별 (능형 회귀)
 2) 3대3 경쟁전: 새 승률표 + 예전 자리별 세기 v 에 브롤러별 변화 dv 를 더해 맞춤"""
import os, sys, json, glob, base64, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import common
MODES = ["knockout", "gemgrab", "hotzone", "heist", "boss", "yujunball"]


def logs(d, batch):
    out = []
    for f in glob.glob(os.path.join(d, "*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if any('"batch": "%s"' % b in l for b in batch.split(",")):
                r = json.loads(l)
                if r.get("winner") in (0, 1):
                    out.append(r)
    return out


def newton(X, off, y, lam, it=12):
    w = np.zeros(X.shape[1])
    for _ in range(it):
        z = off + X @ w
        p = 1 / (1 + np.exp(-z))
        g = X.T @ (p - y) + lam * w
        H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(lam)
        w -= np.linalg.solve(H, g)
    return w


def ll(z, y):
    return float(np.mean(np.log(1 / (1 + np.exp(-np.where(y > 0.5, z, -z))) + 1e-12)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default="game/ai_tables.json"); ap.add_argument("--duel", required=True); ap.add_argument("--draft", default="")
    ap.add_argument("--sweep", default=""); ap.add_argument("--out", required=True); ap.add_argument("--logs", default=os.path.join(common.DATA, "ab", "cloud"))
    a = ap.parse_args()
    root = common.REPO
    tpath, outp = [os.path.join(root, p) if not os.path.isabs(p) else p for p in (a.table, a.out)]
    B = common.load_game()
    T = json.load(open(tpath, encoding="utf-8"))
    ids = common.brawlers(B); n = len(ids); ix = {x: i for i, x in enumerate(ids)}
    P = {}
    for m in MODES:
        mt = T["modes"].get(m) or T["modes"]["knockout"]
        P[m] = np.array([[B._v86_p(T, mt, x, y) if x != y else 0.5 for y in ids] for x in ids]).clip(0.03, 0.97)
    lg = lambda p: np.log(p / (1 - p))
    R = [r for r in logs(a.logs, a.duel) if r["lineups"][0][0] != r["lineups"][1][0]]
    for f in glob.glob(a.sweep) if a.sweep else []:
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if r.get("w") in (0, 1) and r["a"] != r["b"] and r["a"] in ix and r["b"] in ix and r["m"] in MODES:
                R.append({"mode": r["m"], "seed": r["k"], "lineups": [[r["a"]], [r["b"]]], "winner": r["w"]})
    print("duel rounds", len(R))
    rng = np.random.default_rng(1)

    def design(R):
        X = np.zeros((len(R), 1 + n + n * len(MODES)), dtype=np.float32); off = np.zeros(len(R)); y = np.zeros(len(R))
        for k, r in enumerate(R):
            i, j, m = ix[r["lineups"][0][0]], ix[r["lineups"][1][0]], MODES.index(r["mode"])
            off[k] = 0.0; X[k, 0] = lg(P[r["mode"]][i, j]); y[k] = r["winner"] == 0
            X[k, 1 + i] += 1; X[k, 1 + j] -= 1
            X[k, 1 + n * (m + 1) + i] += 1; X[k, 1 + n * (m + 1) + j] -= 1
        return X, off, y
    X, off, y = design(R)
    best = None
    te = np.array([hash((r['seed'], r['mode'])) % 5 == 0 for r in R])      # 같은 시드(자리만 바꾼 판)는 한쪽에만
    print("old ll %.4f" % ll(X[te, 0], y[te]))
    for l1 in (0.7, 1.5, 4):
        for l2 in (3, 7, 15, 40):
            lam = np.concatenate([[0.01], np.full(n, l1), np.full(n * len(MODES), l2)])
            v = ll(X[te] @ newton(X[~te], off[~te], y[~te], lam), y[te])
            if best is None or v > best[0]:
                best = (v, l1, l2)
    print("new ll %.4f lam %s" % best[0:1] + str(best[1:]) if False else ("new ll", round(best[0], 4), best[1:]))
    lam = np.concatenate([[0.01], np.full(n, best[1]), np.full(n * len(MODES), best[2])])
    wt = newton(X[~te], off[~te], y[~te], lam)
    mi = np.array([MODES.index(r["mode"]) for r in R])
    for q, m in enumerate(MODES):
        k = te & (mi == q); print("  %-10s n=%d old %.4f new %.4f" % (m, k.sum(), ll(X[k, 0], y[k]), ll(X[k] @ wt, y[k])))
    w = newton(X, off, y, lam)
    print("alpha %.2f" % w[0])
    N = {}
    for k, m in enumerate(MODES):
        d = w[1:1 + n] + w[1 + n * (k + 1):1 + n * (k + 2)]
        N[m] = 1 / (1 + np.exp(-(w[0] * lg(P[m]) + d[:, None] - d[None, :])))
    T["ids"] = ids; T["stale"] = []
    for m in MODES:
        by = bytearray()
        for i in range(n):
            for j in range(i + 1, n):
                by.append(int(round(max(0.0, min(1.0, N[m][i, j])) * 255)))
        mt = T["modes"].setdefault(m, {})
        mt["mat"] = base64.b64encode(bytes(by)).decode()
        s = (N[m].sum(1) - 0.5) / (n - 1)
        mt["g"] = {x: round(float(s[i] / max(0.02, 1 - s[i])), 4) for x, i in ix.items()}
        mt["pair"] = {}
        mt.pop("_dec", None)
    top = np.argsort(-w[1:1 + n])
    print("세짐:", [(ids[i], round(float(w[1 + i]), 2)) for i in top[:8]], "약해짐:", [(ids[i], round(float(w[1 + i]), 2)) for i in top[-8:]])
    if a.draft:
        D = [r for r in logs(a.logs, a.draft) if len(r["lineups"][0]) == 3 and r["exp"].endswith(":data")]
        print("matches", len(D))
        IX = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
        X = np.zeros((len(D), 6 * len(MODES) + n + n * len(MODES))); off = np.zeros(len(D)); y = np.zeros(len(D))
        for k, r in enumerate(D):
            m = r["mode"]; q = MODES.index(m); A, C = r["lineups"]
            V = (T.get("v") or {}).get(m) or {}
            W = (T.get("w") or {}).get(m) or B._V86_W.get(m)
            for t, (i, j) in enumerate(IX):
                s = N[m][ix[A[i]], ix[C[j]]] - 0.5 + ((N[m][ix[A[j]], ix[C[i]]] - 0.5) if i != j else 0)
                X[k, 6 * q + t] = s; off[k] += W[t] * s
            for i in range(3):
                off[k] += (V.get(A[i]) or (0, 0, 0))[i] - (V.get(C[i]) or (0, 0, 0))[i]
                for x, sg in ((A[i], 1), (C[i], -1)):
                    X[k, 36 + ix[x]] += sg; X[k, 36 + n * (q + 1) + ix[x]] += sg
            y[k] = r["winner"] == 0
        te = np.array([hash((r['seed'], r['mode'])) % 5 == 0 for r in D]); best = None
        print("old v ll %.4f acc %.3f" % (ll(off[te], y[te]), np.mean((off[te] > 0) == y[te])))
        for lw in (8, 30):
            for l1 in (3, 8, 20):
                for l2 in (15, 60):
                    lam = np.concatenate([np.full(36, lw), np.full(n, l1), np.full(n * len(MODES), l2)])
                    z = off[te] + X[te] @ newton(X[~te], off[~te], y[~te], lam); v = ll(z, y[te])
                    if best is None or v > best[0]:
                        best = (v, lw, l1, l2, np.mean((z > 0) == y[te]))
        print("new v", best)
        lam = np.concatenate([np.full(36, best[1]), np.full(n, best[2]), np.full(n * len(MODES), best[3])])
        w = newton(X, off, y, lam)
        T.setdefault("w", {}); T.setdefault("v", {})
        for q, m in enumerate(MODES):
            W = T["w"].get(m) or B._V86_W.get(m)
            T["w"][m] = [round(float(W[t] + w[6 * q + t]), 3) for t in range(6)]
            V = T["v"].get(m) or {}
            T["v"][m] = {x: [round(float((V.get(x) or (0, 0, 0))[i] + w[36 + ix[x]] + w[36 + n * (q + 1) + ix[x]]), 3) for i in range(3)] for x in ids}
    json.dump(T, open(outp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("saved", outp, os.path.getsize(outp))
