# -*- coding: utf-8 -*-
"""티어표 자동 생성: 모드별 BT 실력(평균 상대 상대 예상 승률)으로 S+~D 를 매긴다.
- 전체 티어 = 모드별 승률의 평균 (경쟁전·1대1은 5개 모드 중 무작위라 동등 가중)
- tier_code.py 의 _TL_NOW / _TL_MODE / _TL_STATS 를 다시 쓰고, 바뀐 브롤러는 _TL_DELTAS 에 이번 버전으로 기록
사용: python3 evo/tier.py --version 71 [--label "..."] [--dry]"""
import os, sys, json, re, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, game_dir, cfg

ORDER = ["S+", "S", "A", "B", "C", "D"]
DEF_TH = [("S+", 0.74), ("S", 0.64), ("A", 0.555), ("B", 0.445), ("C", 0.36)]


def tier_of(p, th):
    for t, v in th:
        if p >= v:
            return t
    return "D"


def compute(tables=None):
    T = tables or json.load(open(os.path.join(DATA, "tables.json"), encoding="utf-8"))
    th = [(t, v) for t, v in cfg().get("tier_thresholds", DEF_TH)]
    ids = sorted(T["fp"])
    per = {m: {a: T["modes"][m]["p"][a] for a in ids} for m in MODES}
    overall = {a: sum(per[m][a] for m in MODES) / len(MODES) for a in ids}
    now = {a: tier_of(overall[a], th) for a in ids}
    mode_t = {m: {a: tier_of(per[m][a], th) for a in ids} for m in MODES}
    stats = {a: [round(overall[a] * 100)] + [round(per[m][a] * 100) for m in MODES] for a in ids}
    games = {a: sum(T["modes"][m]["games"].get(a, 0) for m in MODES) for a in ids}
    return now, mode_t, stats, games, overall


def _block(d):
    rows = []
    for t in ORDER:
        mem = sorted(a for a, v in d.items() if v == t)
        if mem:
            rows.append('    "%s": "%s",' % (t, " ".join(mem)))
    return "{\n" + "\n".join(rows) + "\n}"


def parse_now(src):
    m = re.search(r"^_TL_NOW = \{\n(.*?)\n\}", src, re.S | re.M)
    d = {}
    for t, s in re.findall(r'"([SABCD+]+)":\s*"([^"]*)"', m.group(1)):
        for a in s.split():
            d[a] = t
    return d


def write(version, label, dry=False):
    now, mode_t, stats, games, overall = compute()
    p = os.path.join(game_dir(), "tier_code.py")
    src = open(p, encoding="utf-8").read()
    old = parse_now(src)
    moved = {a: old.get(a) for a in now if old.get(a) != now[a]}
    _nb = "_TL_NOW = " + _block(now)
    src = re.sub(r"^_TL_NOW = \{\n.*?\n\}", lambda _m: _nb, src, count=1, flags=re.S | re.M)
    mode_src = "_TL_MODE = {\n" + "\n".join('    "%s": %s,' % (m, _block(mode_t[m]).replace("\n", "\n    ")) for m in MODES) + "\n}\n"
    stat_src = "_TL_STATS = %s  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%%)\n_TL_GAMES = %s\n" % (
        json.dumps(stats, separators=(",", ":")), json.dumps(games, separators=(",", ":")))
    blk = "# evo:begin (evo/tier.py 가 자동 생성)\n" + mode_src + stat_src + "# evo:end\n"
    if "# evo:begin" in src:
        src = re.sub(r"# evo:begin.*?# evo:end\n", lambda _m: blk, src, count=1, flags=re.S)
    else:
        i = src.index("# 패치마다 맨 앞에 추가")
        src = src[:i] + blk + src[i:]
    entry = '    (%d, %s, %s),\n' % (version, json.dumps(label, ensure_ascii=False), json.dumps(moved, ensure_ascii=False))
    src = re.sub(r"^    \(%d, .*\),\n" % version, "", src, flags=re.M)
    src = src.replace("_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)\n",
                      "_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)\n" + (entry if moved else ""), 1)
    cnt = {t: sum(1 for v in now.values() if v == t) for t in ORDER}
    if not dry:
        open(p, "w", encoding="utf-8").write(src)
    return {"counts": cnt, "moved": len(moved), "new": sorted(a for a, v in moved.items() if v is None)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, required=True)
    ap.add_argument("--label", default="AI 시뮬 실측 티어 (모드별 1대1)")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    print(json.dumps(write(a.version, a.label, a.dry), ensure_ascii=False))
