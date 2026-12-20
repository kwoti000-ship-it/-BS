# -*- coding: utf-8 -*-
"""브롤러별 지문: brawl.py 안에서 그 브롤러 id 가 따옴표로 등장하는 모든 줄의 해시.
스탯·스킬·판정 코드가 바뀌면 지문이 바뀌고, 그 브롤러가 낀 옛 데이터는 자동으로 무효가 된다.
신규 브롤러는 옛 지문이 없으니 '신규'로 잡힌다."""
import os, re, json, hashlib, ast, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import game_dir, DATA, EXCLUDE

_SKIP = ("_TL_", "_V70_T", "_V71_JSON", "_BS_PAIR", "_BS_MODE_STR", "_BS_STR", "_DR_", "BRAWLER_KO_NAME", "_bs_official")
_TOK = re.compile(r"""['"]([a-z][a-z0-9_]{1,40})['"]""")


def brawler_ids(src):
    i = src.index("BRAWLER_TYPES = [")
    j = src.index("]", i)
    return [t for t in ast.literal_eval(src[i + len("BRAWLER_TYPES = "):j + 1]) if t not in EXCLUDE]


def compute(gd=None):
    gd = gd or game_dir()
    src = open(os.path.join(gd, "brawl.py"), encoding="utf-8").read()
    ids = brawler_ids(src)
    idset = set(ids)
    acc = {a: hashlib.sha1() for a in ids}
    for line in src.split("\n"):
        if len(line) > 3000 or any(k in line for k in _SKIP):
            continue        # 티어표·밴픽 실력표 같은 데이터 줄은 게임 동작이 아니라서 제외
        toks = set(_TOK.findall(line)) & idset
        if toks:
            s = line.strip().encode("utf-8")
            for t in toks:
                acc[t].update(s)
                acc[t].update(b"\n")
    return {a: acc[a].hexdigest()[:12] for a in ids}


def stored():
    p = os.path.join(DATA, "fingerprints.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def save(fp):
    os.makedirs(DATA, exist_ok=True)
    json.dump(fp, open(os.path.join(DATA, "fingerprints.json"), "w", encoding="utf-8"), indent=0, sort_keys=True)


def diff(cur=None, old=None):
    cur = cur or compute()
    old = stored() if old is None else old
    new = sorted(a for a in cur if a not in old)
    changed = sorted(a for a in cur if a in old and old[a] != cur[a])
    removed = sorted(a for a in old if a not in cur)
    return {"new": new, "changed": changed, "removed": removed}


if __name__ == "__main__":
    c = compute()
    d = diff(c)
    print(json.dumps({"brawlers": len(c), **d}, ensure_ascii=False))
    if "--save" in sys.argv:
        save(c)
        print("saved")
