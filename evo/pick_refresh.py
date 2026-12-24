# -*- coding: utf-8 -*-
"""밴픽표 새로고침: 상성표(mat)를 잰 뒤로 스킬·스탯이 바뀐 브롤러(stale)와 신규 브롤러를 최신 1대1 실측값으로 바꾼다.
- mat 를 잰 시점의 지문 = evo/data/matrix_fp.json (matrix 를 다시 재면 갱신)
- stale 브롤러: 상성은 mat 대신 최신 실력(g)+쌍 기록(pair), 경쟁전 세기(v)는 실력이 많이 바뀔수록 회귀 추정값 쪽으로 옮김"""
import os, sys, json, math, statistics, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, REPO
import fingerprint

FP = os.path.join(DATA, "matrix_fp.json")


def matrix_fp():
    if not os.path.exists(FP):
        src = subprocess.check_output(["git", "show", "4f89528:game/brawl.py"], cwd=REPO).decode("utf-8")      # V86 = 상성표를 잰 버전
        json.dump(fingerprint.compute(src=src), open(FP, "w", encoding="utf-8"), indent=0, sort_keys=True)
    return json.load(open(FP, encoding="utf-8"))


def refresh(cur, nxt, now_fp):
    old = matrix_fp()
    stale = sorted(a for a in now_fp if old.get(a) != now_fp[a])
    S = set(stale)
    for m, n in (nxt.get("modes") or {}).items():      # 표에 아직 없는 새 모드(유준볼 등): 1대1 실측 실력(g)+쌍 기록으로 시작
        if m not in cur["modes"] and n.get("g"):
            cur["modes"][m] = {"g": dict(n["g"]), "pair": dict(n.get("pair") or {})}
    for m, md in cur["modes"].items():
        n = (nxt.get("modes") or {}).get(m) or {}
        gn = n.get("g") or {}
        com = [x for x in md["g"] if x in gn and x not in S]
        sft = statistics.median(math.log(md["g"][x]) - math.log(gn[x]) for x in com) if com else 0.0
        og = {x: md["g"].get(x) for x in stale}
        for x in stale:
            if x in gn:
                md["g"][x] = round(gn[x] * math.exp(sft), 5)
        md["pair"] = {k: v for k, v in (md.get("pair") or {}).items() if not (S & set(k.split("|")))}
        for k, v in (n.get("pair") or {}).items():
            if S & set(k.split("|")):
                md["pair"][k] = v
        V = (cur.get("v") or {}).get(m)
        if V:
            xs = [x for x in V if x not in S and x in md["g"]]
            lx = [math.log(max(1e-4, md["g"][x])) for x in xs]
            mx = sum(lx) / len(lx)
            sxx = sum((a - mx) ** 2 for a in lx) or 1.0
            for x in stale:
                if x not in md["g"]:
                    continue
                out = []
                for i in range(3):
                    ys = [float(V[q][i]) for q in xs]
                    my = sum(ys) / len(ys)
                    b = sum((a - mx) * (y - my) for a, y in zip(lx, ys)) / sxx
                    y = my + b * (math.log(max(1e-4, md["g"][x])) - mx)
                    if x in V and og.get(x):            # 조금만 바뀐 브롤러는 실측값을 대부분 유지, 크게 바뀔수록 추정값으로
                        k = math.exp(-abs(math.log(max(1e-4, md["g"][x])) - math.log(max(1e-4, og[x]))))
                        y = k * float(V[x][i]) + (1 - k) * y
                    out.append(round(max(-1.5, min(1.5, y)), 2))
                V[x] = out
    cur["stale"] = stale
    return stale


if __name__ == "__main__":
    p = sys.argv[1]
    cur = json.load(open(p, encoding="utf-8"))
    nxt = json.load(open(os.path.join(DATA, "ai_tables_next.json"), encoding="utf-8"))
    s = refresh(cur, nxt, fingerprint.compute())
    json.dump(cur, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    print("stale", len(s), ",".join(s))
