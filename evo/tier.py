# -*- coding: utf-8 -*-
"""티어표 자동 생성: 모드별 BT 실력(평균 상대 상대 예상 승률)으로 S+~D 를 매긴다.
- 전체 티어 = 모드별 승률의 평균 (경쟁전·1대1은 5개 모드 중 무작위라 동등 가중)
- tier_code.py 의 _TL_NOW / _TL_MODE / _TL_STATS 를 다시 쓰고, 바뀐 브롤러는 _TL_DELTAS 에 이번 버전으로 기록
사용: python3 evo/tier.py --version 71 [--label "..."] [--dry]"""
import os, sys, json, re, argparse, ast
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


def parse_mode(src):
    i = src.index("_TL_MODE = {")
    j = src.index("\n}\n", i)
    out = {}
    for m, body in re.findall(r'^    "(\w+)": \{\n(.*?)\n    \},', src[i:j + 3], re.S | re.M):
        d = {}
        for t, ss in re.findall(r'"([SABCD+]+)":\s*"([^"]*)"', body):
            for a in ss.split():
                d[a] = t
        out[m] = d
    return out


def parse_json_line(src, name):
    i = src.index(name + " = ") + len(name + " = ")
    return json.JSONDecoder().raw_decode(src[i:])[0]


def write(version, label, dry=False, only_new=False):
    now, mode_t, stats, games, overall = compute()
    p = os.path.join(game_dir(), "tier_code.py")
    src = open(p, encoding="utf-8").read()
    old = parse_now(src)
    if only_new:
        # 테스트 빌드용: 이미 있는 브롤러 티어는 그대로 두고, 티어표에 없는 신규 브롤러만 실측값으로 추가
        new = [a for a in now if a not in old]
        om, ost, ogm = parse_mode(src), parse_json_line(src, "_TL_STATS"), parse_json_line(src, "_TL_GAMES")
        now = dict(old, **{a: now[a] for a in new})
        mode_t = {m: dict(om.get(m, {}), **{a: mode_t[m][a] for a in new}) for m in MODES}
        stats = dict(ost, **{a: stats[a] for a in new})
        games = dict(ogm, **{a: games[a] for a in new})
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
    m0 = re.search(r"^    \(%d, (\".*?\"), (\{.*\})\),\n" % version, src, flags=re.M)
    if only_new and m0:
        # 같은 버전 기록이 있으면 합침 (기존 변동 + 신규)
        moved = dict(ast.literal_eval(m0.group(2)), **moved)
        label = json.loads(m0.group(1)) + (" · " + label if label else "")
    # 파이썬 리터럴로 기록 (신규 브롤러 = None)
    _mv = "{" + ", ".join("%s: %s" % (json.dumps(k, ensure_ascii=False), "None" if v is None else json.dumps(v, ensure_ascii=False)) for k, v in moved.items()) + "}"
    entry = '    (%d, %s, %s),\n' % (version, json.dumps(label, ensure_ascii=False), _mv)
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
    ap.add_argument("--only-new", action="store_true", help="기존 티어는 유지, 티어표에 없는 신규 브롤러만 추가 (테스트 빌드)")
    a = ap.parse_args()
    print(json.dumps(write(a.version, a.label, a.dry, a.only_new), ensure_ascii=False))
