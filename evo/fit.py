# -*- coding: utf-8 -*-
"""(기본: 후보표 ai_tables_next.json 로 씀. --adopt 면 바로 ai_tables.json)
모드별 Bradley–Terry 실력 추정 + 쌍별 상성 표 → evo/data/tables.json, 게임 폴더 ai_tables.json
- 각 브롤러 실력 g (평균 상대 = 1), 평균 상대 상대 승률 p = g/(g+1), 95% 신뢰구간
- 데이터가 적은 브롤러는 가상 경기(prior)로 평균 쪽으로 당김 → 신규 브롤러도 안전"""
import os, sys, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, cfg, game_dir
import fingerprint, sweep


def fit_mode(G, ids, prior):
    W = collections.Counter()
    N = collections.defaultdict(collections.Counter)
    P = collections.defaultdict(lambda: [0.0, 0])
    for r in G:
        a, b, w = r["a"], r["b"], r["w"]
        s = 0.5 if w == -1 else (1.0 if w == 0 else 0.0)
        W[a] += s
        W[b] += 1 - s
        N[a][b] += 1
        N[b][a] += 1
        P[a + "|" + b][0] += s
        P[a + "|" + b][1] += 1
        P[b + "|" + a][0] += 1 - s
        P[b + "|" + a][1] += 1
    g = {a: 1.0 for a in ids}
    for _ in range(300):
        ng = {}
        for a in ids:
            den = sum(n / (g[a] + g[q]) for q, n in N[a].items()) + 2 * prior / (g[a] + 1.0)
            ng[a] = (W[a] + prior) / den
        s = sum(math.log(v) for v in ng.values()) / len(ng)
        delta = max(abs(math.log(ng[a]) - s - math.log(g[a])) for a in ids)
        g = {a: v / math.exp(s) for a, v in ng.items()}
        if delta < 1e-7:
            break
    se = {}
    for a in ids:
        I = 2 * prior * (g[a] / (g[a] + 1)) * (1 / (g[a] + 1))
        for q, n in N[a].items():
            p = g[a] / (g[a] + g[q])
            I += n * p * (1 - p)
        se[a] = 1 / math.sqrt(max(I, 1e-9))
    games = {a: sum(N[a].values()) for a in ids}
    return g, se, games, P


def p_vs_avg(g):
    return g / (g + 1.0)


def run(write_game=True, game_name="ai_tables_next.json"):
    c = cfg()
    fp = fingerprint.compute()
    ids = sorted(fp)
    recs = sweep.load_valid(fp, c["ai_tag"])
    out = {"ai": c["ai_tag"], "games": len(recs), "fp": fp, "modes": {}}
    for m in MODES:
        G = [r for r in recs if r["m"] == m]
        g, se, games, P = fit_mode(G, ids, c["prior_games"])
        out["modes"][m] = {
            "n_games": len(G),
            "g": {a: round(g[a], 5) for a in ids},
            "p": {a: round(p_vs_avg(g[a]), 4) for a in ids},
            "ci": {a: [round(p_vs_avg(g[a] * math.exp(-1.96 * se[a])), 4), round(p_vs_avg(g[a] * math.exp(1.96 * se[a])), 4)] for a in ids},
            "games": games,
            "pair": {k: [round(v[0], 2), v[1]] for k, v in P.items()},
        }
    os.makedirs(DATA, exist_ok=True)
    json.dump(out, open(os.path.join(DATA, "tables.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if write_game:
        slim = {"ai": out["ai"], "games": out["games"], "k": c["pair_k"],
                "modes": {m: {"g": v["g"], "pair": v["pair"]} for m, v in out["modes"].items()}}
        json.dump(slim, open(os.path.join(game_dir(), game_name), "w", encoding="utf-8"), separators=(",", ":"))
        json.dump(slim, open(os.path.join(DATA, "ai_tables_next.json"), "w", encoding="utf-8"), separators=(",", ":"))
    return out


if __name__ == "__main__":
    o = run("--no-game" not in sys.argv, "ai_tables.json" if "--adopt" in sys.argv else "ai_tables_next.json")
    for m, v in o["modes"].items():
        top = sorted(v["p"].items(), key=lambda x: -x[1])[:5]
        print(m, v["n_games"], "games;", ", ".join("%s %.0f%%" % (a, p * 100) for a, p in top))
    print("total valid games", o["games"])
