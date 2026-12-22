# -*- coding: utf-8 -*-
"""경쟁전(3대3) 로그 → 자리별 맞대결 무게 w (모드별 6개, 좌우 대칭) + 브롤러별·자리별 경쟁전 세기 v.  1대1 승률표(fit_matrix.py 결과)에 합쳐 저장.
로짓(이길 확률) = Σ w_ij (승률_ij − 0.5) + Σ v[i][내 선수] − Σ v[j][상대 선수],   v = 공통 세기 + 모드별 세기 + 자리별 세기 (모드 5개를 한꺼번에 맞춤)
사용: python3 evo/fit_match.py --table evo/data/ai_tables_v86.json [--out 파일] [--extra 추가.jsonl ..] [--adopt] [--cv]"""
import os, sys, json, argparse, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import numpy as np
import scipy.sparse as sp
import scipy.linalg as sl
from common import MODES, game_dir
import ab_batch
from fit_seat import mats, IX, ll


def load(ix, extra=(), only=None):
    R = [r for r in ab_batch.load() if r.get("kind") == "draft"]
    for f in extra:
        R += [json.loads(l) for l in open(f, encoding="utf-8")]
    seen, out = set(), []
    for r in R:
        if not r.get("lineups") or r.get("winner") not in (0, 1) or any(x not in ix for l in r["lineups"] for x in l) or r["mode"] not in MODES:
            continue
        k = (r["mode"], tuple(r["lineups"][0]), tuple(r["lineups"][1]), r["seed"])
        if k not in seen and (only is None or only(r)):
            seen.add(k)
            out.append(r)
    return out


def design(ix, P, R):
    """열: 모드별 상성 6×5 | 공통 세기 n | 모드별 세기 5n | 모드·자리별 세기 15n"""
    n, N = len(ix), len(R)
    mm = np.array([MODES.index(r["mode"]) for r in R])
    A = np.array([[ix[x] for x in r["lineups"][0]] for r in R])
    B = np.array([[ix[x] for x in r["lineups"][1]] for r in R])
    PP = np.stack([P[m] for m in MODES]) - 0.5
    p9 = np.stack([PP[mm, A[:, i], B[:, j]] for i in range(3) for j in range(3)], 1)
    S = np.stack([p9[:, list(g)].sum(1) for g in IX], 1)
    I, ro, co, va = np.arange(N), [], [], []

    def put(c, v):
        ro.append(I), co.append(c), va.append(np.broadcast_to(np.asarray(v, float), (N,)))
    for g in range(6):
        put(mm * 6 + g, S[:, g])
    for M, s in ((A, 1.0), (B, -1.0)):
        for i in range(3):
            put(30 + M[:, i], s)
            put(30 + n + mm * n + M[:, i], s)
            put(30 + 6 * n + (mm * 3 + i) * n + M[:, i], s)
    X = sp.csr_matrix((np.concatenate(va), (np.concatenate(ro), np.concatenate(co))), shape=(N, 30 + 21 * n))
    return X, np.array([1.0 if r["winner"] == 0 else 0.0 for r in R]), mm


def fit(X, y, l2, keep=None):
    b, n = np.zeros(X.shape[1]), X.shape[1]
    kp = np.ones(n, bool) if keep is None else keep
    Xk, lk, bk = X[:, kp], l2[kp], b[kp]
    for _ in range(40):
        p = 1 / (1 + np.exp(-(Xk @ bk)))
        H = np.asarray(((Xk.multiply((p * (1 - p))[:, None])).T @ Xk).todense())
        H[np.diag_indices_from(H)] += lk
        d = sl.solve(H, Xk.T @ (y - p) - lk * bk, assume_a="pos", overwrite_a=True)
        bk = bk + d
        if np.abs(d).max() < 1e-5:
            break
    b[kp] = bk
    return b


def fit_pos(X, y, l2):
    """상성 무게는 음수가 안 되게 (음수면 0 으로 고정하고 다시)"""
    keep = np.ones(X.shape[1], bool)
    while True:
        b = fit(X, y, l2, keep)
        bad = np.flatnonzero(b[:30] < 0)
        if not len(bad):
            return b
        keep[bad] = False


def l2vec(n, ls, lu, lv):
    return np.r_[[2.0] * 30, [ls] * n, [lu] * 5 * n, [lv] * 15 * n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--l2", default="8,10,20", help="공통,모드별,자리별 규제")
    ap.add_argument("--cv", action="store_true")
    ap.add_argument("--adopt", action="store_true", help="게임 폴더 ai_tables.json 으로 복사")
    a = ap.parse_args()
    ix, P = mats(a.table)
    ids, n = list(ix), len(ix)
    R = load(ix, a.extra)
    X, y, mm = design(ix, P, R)
    lam = [float(x) for x in a.l2.split(",")]
    if a.cv:                                       # 같은 씨앗(비슷한 밴픽)은 한 묶음으로 묶어 교차검증
        sd = np.array([r["seed"] for r in R])
        us = np.unique(sd)
        gm = dict(zip(us, np.random.default_rng(1).integers(0, 5, len(us))))
        f = np.array([gm[x] for x in sd])
        for l in ([1e6] * 3, lam, [lam[0], lam[1] * 1.5, lam[2] * 1.5], [lam[0], lam[1] * .6, lam[2] * .6]):
            o = np.zeros(len(y))
            for k in range(5):
                o[f == k] = 1 / (1 + np.exp(-(X[f == k] @ fit(X[f != k], y[f != k], l2vec(n, *l)))))
            print("규제", l, "전체 %.4f/%.3f" % (ll(o, y), float(((o > .5) == (y > .5)).mean())), {m: "%.4f/%.3f" % (ll(o[mm == i], y[mm == i]), float(((o > .5) == (y > .5))[mm == i].mean())) for i, m in enumerate(MODES)}, flush=True)
    b = fit_pos(X, y, l2vec(n, *lam))
    T = json.load(open(a.table, encoding="utf-8"))
    T["w"], T["v"], T["matches"] = {}, {}, len(y)
    cnt = np.zeros((5, n), int)
    for r in R:
        for l in r["lineups"]:
            for x in l:
                cnt[MODES.index(r["mode"]), ix[x]] += 1
    for i, m in enumerate(MODES):
        v = (b[30:30 + n] + b[30 + n + i * n:30 + n + (i + 1) * n])[None, :] + b[30 + 6 * n + i * 3 * n:30 + 6 * n + (i + 1) * 3 * n].reshape(3, n)
        T["w"][m] = [round(float(x), 3) for x in b[i * 6:i * 6 + 6]]
        T["v"][m] = {ids[k]: [round(float(v[s][k]), 2) for s in range(3)] for k in range(n)}
        top = sorted(((round(float(v[:, k].mean()), 2), ids[k], int(cnt[i][k])) for k in range(n)), reverse=True)
        print(m, "경기", int((mm == i).sum()), "브롤러당 최소", int(cnt[i].min()), "무게", T["w"][m], "경쟁전에서 더 센", top[:5], "더 약한", top[-4:], flush=True)
    out = a.out or a.table
    json.dump(T, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("저장", out, os.path.getsize(out), "경기", T["matches"])
    if a.adopt:
        shutil.copy(out, os.path.join(game_dir(), "ai_tables.json"))


if __name__ == "__main__":
    main()
