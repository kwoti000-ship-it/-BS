# -*- coding: utf-8 -*-
"""전 브롤러 상성표(matrix) + 무작위 대진(duels) → 모드별 실력(BT)·최종 1대1 승률표·경기 자리 무게 → 게임 ai_tables.json (새 형식)
새 형식: {"ai","games","k","ids":[...], "w":{모드:[11,12,13,22,23,33]}, "modes":{모드:{"g":{브롤러:실력}, "mat": base64(위쪽 삼각, 1바이트=승률*255), "pair":{}}}}
승률 = (직접 붙은 기록 + k × 예상) / (판 + k).  예상 = 실력차 + 저차원 상성 + 다른 모드에서의 같은 쌍 기록 (교차검증으로 고름)
사용: python3 evo/fit_matrix.py --out evo/data/ai_tables_v86.json [--cv]"""
import os, sys, json, math, base64, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import DATA, MODES, cfg
import matrix


def bt(C, W, prior=2.0, it=200):
    """C[a][b] 판 수, W[a][b] a 승수 → 실력 로짓 (평균 0)"""
    n = len(C)
    s = np.zeros(n)
    for _ in range(it):
        p = 1 / (1 + np.exp(-(s[:, None] - s[None, :])))
        q = 1 / (1 + np.exp(-s))
        g = (W - C * p).sum(1) + 2 * prior * (0.5 - q)
        h = (C * p * (1 - p)).sum(1) + 2 * prior * q * (1 - q)
        d = g / (h + 1e-9)
        s += 0.8 * np.clip(d, -1, 1)
        s -= s.mean()
        if np.abs(d).max() < 1e-6:
            break
    return s


def lowrank(C, W, s0, r=8, lam=4.0, it=500, lr=0.05, off=None, seed=0):
    """로짓 = s_a − s_b + u_a·v_b − u_b·v_a (+ off)"""
    n = len(C)
    g0 = np.random.default_rng(seed)
    P = [s0.copy(), g0.normal(0, .1, (n, r)), g0.normal(0, .1, (n, r))]
    M = [np.zeros_like(x) for x in P]
    V = [np.zeros_like(x) for x in P]
    off = np.zeros((n, n)) if off is None else off
    for t in range(1, it + 1):
        s, u, v = P
        A = u @ v.T
        Z = s[:, None] - s[None, :] + A - A.T + off
        E = W - C / (1 + np.exp(-Z))                 # 반대칭
        gs = E.sum(1) - 0.3 * s
        gu = E @ v - lam * u
        gv = E.T @ u - lam * v
        for i, g in enumerate((gs, gu, gv)):
            M[i] = .9 * M[i] + .1 * g
            V[i] = .999 * V[i] + .001 * g * g
            P[i] = P[i] + lr * (M[i] / (1 - .9 ** t)) / (np.sqrt(V[i] / (1 - .999 ** t)) + 1e-8)
    s, u, v = P
    A = u @ v.T
    return s[:, None] - s[None, :] + A - A.T + off


def sig(z):
    return 1 / (1 + np.exp(-z))


def arrays(cnt, ids):
    ix = {a: i for i, a in enumerate(ids)}
    n = len(ids)
    out = {}
    for m in MODES:
        C, W = np.zeros((n, n)), np.zeros((n, n))
        for (a, b), (w, k) in cnt[m].items():
            i, j = ix.get(a), ix.get(b)
            if i is None or j is None:
                continue
            C[i, j] += k
            C[j, i] += k
            W[i, j] += w
            W[j, i] += k - w
        out[m] = (C, W)
    return out


def predict(D, m, par):
    """모드 m 의 최종 승률표. par = (저차원 r, 규제, 다른모드 λ, 다른모드 세기, k)"""
    r, lam, xl, xc, k = par
    C, W = D[m]
    off = None
    if xc:
        R, I = 0, 0
        for q in MODES:
            if q == m:
                continue
            Cq, Wq = D[q]
            p = sig(np.subtract.outer(*(lambda s: (s, s))(bt(Cq, Wq))))
            R = R + (Wq - Cq * p)
            I = I + Cq * p * (1 - p)
        off = xc * R / (I + xl)
    s = bt(C, W)
    Z = lowrank(C, W, s, r, lam, off=off) if r else s[:, None] - s[None, :] + (off if off is not None else 0)
    P0 = sig(Z)
    P = (W + k * P0) / (C + k)
    np.fill_diagonal(P, 0.5)
    return P, s


def split(D, rng, frac=0.25):
    """판을 학습/시험으로 나눔 (쌍마다 이항 추출)"""
    tr, te = {}, {}
    for m, (C, W) in D.items():
        n = len(C)
        iu = np.triu_indices(n, 1)
        c, w = C[iu].astype(int), np.floor(W[iu] + 0.5).astype(int)
        w = np.minimum(w, c)
        tw = rng.hypergeometric(np.maximum(w, 0), np.maximum(c - w, 0), np.floor(c * frac + rng.random(len(c))).astype(int).clip(0, c)) if len(c) else c
        tc = np.floor(c * frac + 0.5).astype(int).clip(0, c)
        tw = np.array([rng.hypergeometric(a, b - a, t) if b > 0 and t > 0 else 0 for a, b, t in zip(w, c, tc)])
        Ct, Wt = np.zeros((n, n)), np.zeros((n, n))
        Ct[iu], Wt[iu] = tc, tw
        Ct, Wt = Ct + Ct.T, Wt + np.tril((Ct + Ct.T) - Wt.T, -1)
        Cc, Wc = np.zeros((n, n)), np.zeros((n, n))
        Cc[iu], Wc[iu] = c - tc, w - tw
        Cc, Wc = Cc + Cc.T, Wc + np.tril((Cc + Cc.T) - Wc.T, -1)
        tr[m], te[m] = (Cc, Wc), (Ct, Wt)
    return tr, te


def cv(D):
    rng = np.random.default_rng(3)
    tr, te = split(D, rng)
    res = {}
    for par in ((0, 0, 4, 0, 1.0), (0, 0, 4, 0, 2.0), (0, 0, 4, 0, 3.0), (0, 0, 4, 0.8, 2.0), (0, 0, 4, 0.8, 3.0), (0, 0, 2, 1.0, 2.0), (8, 4, 4, 0, 3.0), (8, 4, 4, 0.7, 2.0), (8, 4, 4, 0.7, 3.0),
                (8, 4, 4, 0.7, 5.0), (12, 3, 4, 0.7, 3.0), (12, 3, 4, 0.7, 5.0), (4, 4, 4, 0.7, 3.0)):
        ls = []
        for m in MODES:
            P, _ = predict(tr, m, par)
            p = np.clip(P, .01, .99)
            C, W = te[m]
            u = np.triu(np.ones_like(C), 1) > 0
            ls.append(-(W[u] * np.log(p[u]) + (C[u] - W[u]) * np.log(1 - p[u])).sum() / C[u].sum())
        res[par] = ls
        print(par, "평균 %.4f" % np.mean(ls), [round(x, 4) for x in ls], flush=True)
    return min(res, key=lambda k: np.mean(res[k]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DATA, "ai_tables_v86.json"))
    ap.add_argument("--cv", action="store_true")
    ap.add_argument("--par", default="")
    ap.add_argument("--w", default="", help="자리 무게 JSON 파일 (evo/fit_seat.py 결과)")
    a = ap.parse_args()
    tag = cfg()["ai_tag"]
    cnt = matrix.load_counts(tag)
    ids = sorted({x for m in MODES for k in cnt[m] for x in k})
    D = arrays(cnt, ids)
    for m in MODES:
        c = D[m][0][np.triu_indices(len(ids), 1)]
        print(m, "브롤러", len(ids), "판", int(c.sum()), "쌍당 최소", int(c.min()), "중앙", int(np.median(c)), "빈 쌍", int((c == 0).sum()))
    par = tuple(float(x) if i else int(x) for i, x in enumerate(a.par.split(","))) if a.par else (cv(D) if a.cv else (8, 4, 4, 0.7, 3.0))
    print("쓰는 설정", par)
    out = {"ai": tag, "games": int(sum(D[m][0].sum() / 2 for m in MODES)), "k": 3.0, "ids": ids, "modes": {}}
    if a.w and os.path.exists(a.w):
        out["w"] = json.load(open(a.w, encoding="utf-8"))
    tb = {"ai": tag, "games": out["games"], "fp": {x: 1 for x in ids}, "modes": {}}
    import fingerprint
    tb["fp"] = fingerprint.compute()
    for m in MODES:
        P, s = predict(D, m, par)
        n = len(ids)
        by = bytes(int(round(255 * min(1.0, max(0.0, P[i, j])))) for i in range(n) for j in range(i + 1, n))
        g = {x: round(float(math.exp(s[i])), 5) for i, x in enumerate(ids)}
        out["modes"][m] = {"g": g, "mat": base64.b64encode(by).decode(), "pair": {}}
        gm = {x: int(D[m][0][i].sum()) for i, x in enumerate(ids)}
        tb["modes"][m] = {"n_games": int(D[m][0].sum() / 2), "g": g, "p": {x: round(v / (v + 1), 4) for x, v in g.items()}, "games": gm}
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(tb, open(os.path.join(DATA, "tables.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("저장", a.out, os.path.getsize(a.out), "바이트")


if __name__ == "__main__":
    main()
