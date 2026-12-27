# -*- coding: utf-8 -*-
"""티어표를 보정된 상성표(refresh.py 결과)에서 만듦: 한 명이 나머지 전원을 상대로 낸 예상 승률의 평균.
python3 evo/tier_table.py --table evo/data/ai_tables_v99b.json --version 100 --sweep "evo/data/duels/gh-520227316*.jsonl" --duel v99-duel --label "..." [--dry]"""
import os, sys, json, glob, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
for x in ("--table", "--label"): ap.add_argument(x, required=True)
ap.add_argument("--version", type=int, required=True); ap.add_argument("--sweep", default=""); ap.add_argument("--duel", default=""); ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
R0 = os.getcwd()
T = json.load(open(a.table, encoding="utf-8"))
files = [os.path.join(R0, f) for f in glob.glob(a.sweep)]
import common, tier, refresh
B = common.load_game()
M = ["knockout", "gemgrab", "hotzone", "heist", "boss", "yujunball"]
tier.MODES = M
ids = sorted(T["ids"])
per = {m: {x: sum(B._v86_p(T, T["modes"][m], x, y) for y in ids if y != x) / (len(ids) - 1) for x in ids} for m in M}
g = {x: 0 for x in ids}; n = 0
for f in files:
    for l in open(f, encoding="utf-8"):
        r = json.loads(l); n += 1
        for x in (r["a"], r["b"]): g[x] = g.get(x, 0) + 1
for r in refresh.logs(os.path.join(common.DATA, "ab", "cloud"), a.duel) if a.duel else []:
    n += 1
    for t in (0, 1): g[r["lineups"][t][0]] += 1
th = [(t, v) for t, v in common.cfg().get("tier_thresholds", tier.DEF_TH)]
ov = {x: sum(per[m][x] for m in M) / len(M) for x in ids}
tier.compute = lambda: ({x: tier.tier_of(ov[x], th) for x in ids}, {m: {x: tier.tier_of(per[m][x], th) for x in ids} for m in M},
                        {x: [round(ov[x] * 100)] + [round(per[m][x] * 100) for m in M] for x in ids}, g, ov)
os.chdir(R0)
print(n, json.dumps(tier.write(a.version, a.label.replace("{n}", format(n, ",")), a.dry), ensure_ascii=False))
z = sorted(ids, key=lambda x: -ov[x]); print([(x, round(ov[x], 2)) for x in z[:12]], [(x, round(ov[x], 2)) for x in z[-10:]])
