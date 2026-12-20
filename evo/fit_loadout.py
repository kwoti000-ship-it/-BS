# -*- coding: utf-8 -*-
"""브롤러별 스타파워·가젯 효과 추정 (장비가 기록된 1대1 시뮬만 사용).
상대 실력 차이는 BT 예상 승률로 빼고(잔차), 같은 브롤러가 0번/1번 장비를 들었을 때 잔차 평균을 비교.
표본이 모자라면 '판정 보류'. 결과: evo/data/loadout_effects.json"""
import os, sys, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, cfg
import fingerprint, sweep


def run(min_n=60):
    T = json.load(open(os.path.join(DATA, "tables.json"), encoding="utf-8"))
    recs = [r for r in sweep.load_valid(fingerprint.compute(), cfg()["ai_tag"]) if r.get("la") and r.get("lb")]
    acc = collections.defaultdict(lambda: {"sp": [[], []], "gd": [[], []]})
    for r in recs:
        g = T["modes"][r["m"]]["g"]
        s = 0.5 if r["w"] == -1 else (1.0 if r["w"] == 0 else 0.0)
        pa = g[r["a"]] / (g[r["a"]] + g[r["b"]])
        for who, lo, res in ((r["a"], r["la"], s - pa), (r["b"], r["lb"], (1 - s) - (1 - pa))):
            acc[who]["sp"][int(lo[0])].append(res)
            acc[who]["gd"][int(lo[1])].append(res)
    out = {}
    for a, d in acc.items():
        o = {}
        for k in ("sp", "gd"):
            x0, x1 = d[k]
            if len(x0) < min_n // 2 or len(x1) < min_n // 2:
                o[k] = {"verdict": "판정 보류", "n": [len(x0), len(x1)]}
                continue
            m0, m1 = sum(x0) / len(x0), sum(x1) / len(x1)
            se = math.sqrt(0.25 / len(x0) + 0.25 / len(x1))
            z = (m1 - m0) / se
            o[k] = {"n": [len(x0), len(x1)], "diff": round(m1 - m0, 4), "z": round(z, 2),
                    "best": (1 if m1 > m0 else 0) if abs(z) > 2.5 else None, "verdict": "확실" if abs(z) > 2.5 else "차이 불분명"}
        out[a] = o
    json.dump({"records_with_loadout": len(recs), "effects": out}, open(os.path.join(DATA, "loadout_effects.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    sure = sum(1 for a in out.values() for k in ("sp", "gd") if a[k].get("best") is not None)
    print("장비 기록 있는 경기", len(recs), "· 확실한 브롤러별 장비 효과", sure)


if __name__ == "__main__":
    run()
