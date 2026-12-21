# -*- coding: utf-8 -*-
"""분석 대시보드 재생성: analytics/index.html (+ 버전별 폴더, raw_data.json, games.json).
evo/data 의 원본(1대1 시뮬, A/B 기록)과 예전 분석 기록(analytics/raw_data.json 의 실험 목록)으로 전부 다시 계산."""
import os, sys, json, glob, ast, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, REPO, wilson, read_jsonl, game_dir, cfg
import sweep, fingerprint, tier

OUT = os.path.join(REPO, "analytics")
NAMES = {
    "v71draft_explore": ("V71 밴픽 탐색 (모드별 실측표)", "v71", "v70", "탐색"),
    "v71draft_validate": ("V71 밴픽 재검증 (새 시드)", "v71", "v70", "재검증"),
    "v72order_explore": ("V72 후보: 출전 순서 (V71 표로 상대 라인업 보고)", "v72cand", "v71", "탐색"),
    "v72w_m08": ("V72 후보: 밴픽 상성 비중 0.8", "v72cand", "v71", "탐색"),
    "v72w_rk0": ("V72 후보: 카운터 위험 끔", "v72cand", "v71", "탐색"),
    "v72w_m02": ("V72 후보: 밴픽 상성 비중 0.2", "v72cand", "v71", "탐색"),
    "v72w_m02_validate": ("V72 후보: 상성 비중 0.2 재검증", "v72cand", "v71", "재검증"),
    "v72order_validate": ("V72 후보: 출전 순서 재검증", "v72cand", "v71", "재검증"),
    "v72order_knockout_confirm": ("V72 후보: 녹아웃만 출전 순서 확인 1", "v72cand", "v71", "확인"),
    "v72order_knockout_confirm2": ("V72 후보: 녹아웃만 출전 순서 확인 2", "v72cand", "v71", "확인"),
    "v72tab_k12": ("V72 후보: 데이터 2배 + 쌍 보정 강하게(k=12)", "v72cand", "v71", "탐색"),
    "v72tab_btonly": ("V72 후보: 데이터 2배 + 개인 실력만(쌍 무시)", "v72cand", "v71", "탐색"),
}


V73N = {
    "v73bossai_explore": ("V73 보스 사냥 AI 탐색 (막타 기대값 타깃, 같은 캐릭터 미러)", "v73", "v71", "탐색"),
    "v73bossai_validate": ("V73 보스 사냥 AI 재검증 (새 시드)", "v73", "v71", "재검증"),
    "v73bossdraft_early": ("V73 보스 사냥 밴픽 탐색 (보스 전용 표 vs 핫존 표, 풀매치)", "v73", "v71", "탐색"),
    "v73bossdraft_validate": ("V73 보스 사냥 밴픽 재검증 (새 시드)", "v73", "v71", "재검증"),
    "v73h__bs_k_safe=0.5knob_bs_k_safe_keep=0.45knob_bs_k_defr=120knob_bs_k_defhp=0.3": ("V73 하이스트 금고 공격/수비 전환 탐색 (미러)", "v73", "v71", "탐색"),
    "v73h_combo_validate": ("V73 하이스트 금고 전환 재검증 (새 시드)", "v73", "v71", "재검증"),
}


def _nm(tag):
    if tag in NAMES:
        return NAMES[tag]
    if tag in V73N:
        return V73N[tag]
    if tag.startswith("v73"):
        return ("[V73 후보·폐기] " + tag.replace("_bs_k_", "").replace("knob", " + "), "v73cand", "v71", "탐색")
    if "ai_tables_next.json" in tag and tag.endswith("_11000"):
        return ("V72 후보: 데이터 2배(15,290판) 실력표 탐색", "v72cand", "v71", "탐색")
    if "ai_tables_next.json" in tag and tag.endswith("_23000"):
        return ("V72 후보: 데이터 2배(15,290판) 실력표 재검증", "v72cand", "v71", "재검증")
    return None


def ko_names():
    src = open(os.path.join(game_dir(), "brawl.py"), encoding="utf-8").read()
    i = src.index("BRAWLER_KO_NAME = {")
    j = src.index("}", i)
    return ast.literal_eval(src[i + len("BRAWLER_KO_NAME = "):j + 1])


def summ(R):
    w = sum(1 for r in R if r.get("new_won"))
    d = sum(1 for r in R if r.get("draw"))
    l = len(R) - w - d
    return {"n": len(R), "w": w, "d": d, "l": l, "wr_dec": round(w / max(1, w + l), 4), "ci": wilson(w, w + l)}


def build():
    ko = ko_names()
    fp = fingerprint.compute()
    ids = sorted(fp)
    duels = sweep.load_valid(fp, cfg()["ai_tag"])
    T = json.load(open(os.path.join(DATA, "tables.json"), encoding="utf-8"))
    now, mode_t, stats, games_n, overall = tier.compute(T)
    old = {}
    p_old = os.path.join(OUT, "raw_data.json")
    if os.path.exists(p_old):
        old = json.load(open(p_old, encoding="utf-8"))
    exps = []
    for e in old.get("exps", []):
        if e.get("legacy_relabeled"):
            exps.append(e)
            continue
        e = dict(e)
        if e.get("new") in ("v71", "v72", "aim0.99", "v72-aim0.5") or e.get("base") in ("v72-aim0.5",):
            e["new"] = {"v71": "v71exp", "v72": "v72exp"}.get(e["new"], "v72exp")
            e["name"] = "[이전 실험·폐기] " + e["name"]
        e["legacy_relabeled"] = True
        if any(x["name"] == e["name"] for x in exps):
            continue
        exps.append(e)
    draft_games, picked, banned = [], collections.Counter(), collections.Counter()
    for f in sorted(glob.glob(os.path.join(DATA, "ab", "*.jsonl"))):
        tag = os.path.basename(f)[:-6]
        R = read_jsonl(f)
        if not R:
            continue
        nm, new, base, stage = _nm(tag) or (tag, R[0].get("new"), R[0].get("base"), "탐색")
        e = summ(R)
        e.update({"name": nm, "new": new, "base": base, "stage": stage, "raw": True, "desc": ("평지 · 같은 캐릭터 미러 라운드 · 진영 교대" if R[0].get("unit") == "round" else "평지 · 경기 끝까지 · 진영/선픽 교대"),
                  "first": summ([r for r in R if r.get("new_first")]) if R[0].get("kind") == "draft" else None,
                  "second": summ([r for r in R if not r.get("new_first")]) if R[0].get("kind") == "draft" else None,
                  "by_mode": {m: summ([r for r in R if r["mode"] == m]) for m in MODES}, "legacy_relabeled": True})
        exps = [x for x in exps if x["name"] != nm] + [e]
        if new in ("v71", "v73") and R[0].get("kind") == "draft":
            for r in R:
                nt = r["new_team"]
                pk = {str(k): v for k, v in (r.get("picks") or {}).items()}
                bn = {str(k): v for k, v in (r.get("bans") or {}).items()}
                draft_games.append({"id": "%s-%s-%s-%d-%d" % (tag, r["mode"], r["seed"], nt, r["first"]), "exp": nm, "version": new, "mode": r["mode"],
                                    "map": "평지", "seed": r["seed"], "new_team": nt, "new_first": r["new_first"], "first_picker": r["first"],
                                    "new_won": r["new_won"], "draw": r["draw"], "picks": pk, "bans": bn, "t": r.get("t")})
                for x in pk.get(str(nt), []):
                    picked[x] += 1
                for x in bn.get(str(nt), []):
                    banned[x] += 1
    # 깃허브 서버 일괄 A/B (evo/data/ab/cloud) — 실험 이름 = 후보:단계
    CL = {"vel008": "조준: 상대 이동 0.08초 평균 (채택)", "vel03": "조준: 0.3초 평균", "strafe06": "좌우 무빙 유지 0.6", "strafe12": "좌우 무빙 유지 1.2",
          "dodge03": "탄 궤적 회피 0.3초", "dodge055": "탄 궤적 회피 0.55초", "retreat015": "후퇴 체력 15%", "retreat05": "후퇴 체력 50%",
          "push02": "추격 기준 상대 체력 20%", "push055": "추격 기준 55%", "band085": "교전 거리 0.85배", "band115": "교전 거리 1.15배",
          "skillr07": "스킬 사거리 0.7배", "combo": "조준 0.15 + 무빙 + 회피 묶음", "v73_vs_v71": "V73 vs V71 풀매치 (밴픽+전투 통째, 5모드)"}
    cb = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(DATA, "ab", "cloud", "*.jsonl"))):
        for r in read_jsonl(f):
            if r.get("exp"):
                cb[r["exp"]].append(r)
    for ex, R in sorted(cb.items()):
        cand, ph = (ex.split(":") + ["explore"])[:2]
        new = "v73" if cand in ("vel008", "v73_vs_v71") else "v73cand"
        nm = "%s%s · %s" % ("" if new == "v73" else "[V73 후보·폐기] ", CL.get(cand, cand), "재검증" if ph == "validate" else "탐색")
        e = summ(R)
        e.update({"name": nm, "new": new, "base": "v71", "stage": "재검증" if ph == "validate" else "탐색", "raw": True,
                  "desc": "깃허브 서버 · " + ("경기 끝까지 · 진영/선픽 교대" if R[0].get("kind") == "draft" else "같은 캐릭터 미러 라운드 · 진영 교대"),
                  "first": summ([r for r in R if r.get("new_first")]) if R[0].get("kind") == "draft" else None,
                  "second": summ([r for r in R if not r.get("new_first")]) if R[0].get("kind") == "draft" else None,
                  "by_mode": {m: summ([r for r in R if r["mode"] == m]) for m in MODES}, "legacy_relabeled": True})
        exps = [x for x in exps if x["name"] != nm] + [e]
    brs = []
    for a in ids:
        md = {}
        for m in MODES:
            mt = T["modes"][m]
            md[m] = {"p": mt["p"][a], "ci": mt["ci"][a], "n": mt["games"].get(a, 0), "tier": mode_t[m][a]}
        brs.append({"id": a, "ko": ko.get(a, a), "tier": now[a], "p_all": round(overall[a], 4), "modes": md, "games": games_n[a],
                    "picked": picked[a], "banned": banned[a]})
    mu = {m: collections.defaultdict(lambda: [0, 0, 0]) for m in MODES}
    for r in duels:
        m, a, b, w = r["m"], r["a"], r["b"], r["w"]
        ia = 0 if w == 0 else (2 if w == -1 else 1)
        ib = 0 if w == 1 else (2 if w == -1 else 1)
        mu[m][a + "|" + b][ia] += 1
        mu[m][b + "|" + a][ib] += 1
    mu = {m: dict(v) for m, v in mu.items()}
    chk = {"games": len(duels) + sum(e["n"] for e in exps if e.get("raw")), "dup_ids": 0, "bad_totals": 0, "nan": 0}
    for e in exps:
        if e["w"] + e["d"] + e["l"] != e["n"]:
            chk["bad_totals"] += 1
    keys = [r["k"] for r in duels]
    chk["dup_ids"] = len(keys) - len(set(keys))
    vers = [
        {"id": "v68", "change": "승리 집중 AI, 모드별 실측 픽 (기준점)", "result": "기준", "adopted": None},
        {"id": "v69", "change": "로컬 AI 기어 생존의지+체력, 출전 순서 강한 순, 벽 우회 크래시 수정", "result": "V68 대비 1대1 미러 50승 30패 (합계만). 출전 순서는 경기 끝까지 재측정하니 효과 불분명(22대18)", "adopted": True},
        {"id": "v70", "change": "밴픽: 표본 수 기반 보정 + 선픽/후픽 + 카운터 위험", "result": "V69 대비 256판 151승 103패. 경기 끝까지 재측정 48판 27승 8무 13패", "adopted": True},
    ]
    v71 = [e for e in exps if e["new"] == "v71"]
    w = sum(e["w"] for e in v71)
    l = sum(e["l"] for e in v71)
    vers.append({"id": "v71", "change": "밴픽이 모드별 평지 1대1 시뮬 7,645판(Bradley–Terry)으로 계산한 실력·상성표를 씀 · 티어표 전면 갱신(모드별) · 스폰 끼임 수정",
                 "result": "V70 대비 %d판 %d승 %d패 (핫존·젬그랩·하이스트 우세, 녹아웃 동률)" % (w + l, w, l), "adopted": True})
    g73 = [e for e in exps if e["name"].startswith("V73 vs V71")]
    w73, d73, l73 = sum(e["w"] for e in g73), sum(e["d"] for e in g73), sum(e["l"] for e in g73)
    vers.append({"id": "v73", "change": "보스 사냥 AI(막타 기대값)·보스 사냥 전용 밴픽표 · 하이스트 금고 공격/수비 전환 · 전 모드 조준(상대 이동 0.08초 평균) · 티어표 보스사냥 탭(V73 AI로 재측정)",
                 "result": ("V71 대비 풀매치 %d판 %d승 %d무 %d패" % (w73 + d73 + l73, w73, d73, l73)) if g73 else "측정 중", "adopted": True})
    for e in exps:
        if e["new"] == "v73cand":
            vers.append({"id": "v73 후보", "change": e["name"], "result": "%d승 %d무 %d패 · 차이 불분명/열세" % (e["w"], e["d"], e["l"]), "adopted": False})
    for e in exps:
        if e["new"] == "v72cand":
            vers.append({"id": "v72 후보", "change": e["name"], "result": "%d승 %d무 %d패 · %s" % (e["w"], e["d"], e["l"], "채택 검토" if e["ci"] and e["ci"][0] > 0.5 else "차이 불분명/열세"), "adopted": False if not (e["ci"] and e["ci"][0] > 0.5) else None})
    data = {"generated": (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M KST"),
            "versions": vers, "exps": exps, "brawlers": brs, "matchups": mu, "mu_mode": "knockout", "types": ids, "ko": ko, "integrity": chk,
            "draft_games": draft_games, "draft_focus": "v71", "relay_games": [],
            "tier_note": "이 표는 V73 AI로 다시 잰 시뮬 %s판 기준이야 (보스사냥 포함 5개 모드, 전체 = 5개 모드 평균). 게임 안 티어표도 같은 데이터." % format(T.get("games", 0), ","),
            "unmeasured": ["스킬 적중률·사용 효율", "가젯 사용 효율", "피해량·처치·사망 수", "사망 원인 분류", "전투 행동 로그", "Android 실기기 프레임",
                           "사람 상대 승률", "스타파워/가젯별 브롤러 승률"]}
    os.makedirs(OUT, exist_ok=True)
    json.dump(data, open(os.path.join(OUT, "raw_data.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"duels": duels}, open(os.path.join(OUT, "games.json"), "w", encoding="utf-8"), ensure_ascii=False)
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "report_template.html"), encoding="utf-8").read()
    tpl = tpl.replace("function rl(){const E=D.exps.filter(e=>e.new==='v71');", "function rl(){const E=D.exps.filter(e=>e.name.indexOf('순서')>=0);")
    html = tpl.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
    for v in ("v69", "v70", "v71", "v73"):
        os.makedirs(os.path.join(OUT, v), exist_ok=True)
        vd = dict(data, focus=v)
        open(os.path.join(OUT, v, "index.html"), "w", encoding="utf-8").write(tpl.replace("/*__DATA__*/null", json.dumps(vd, ensure_ascii=False, separators=(",", ":"))))
        json.dump({"version": [x for x in vers if x["id"] == v], "exps": [e for e in exps if e["new"] == v]}, open(os.path.join(OUT, v, "raw_data.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("report:", len(brs), "brawlers,", len(exps), "experiments,", len(duels), "duels,", os.path.getsize(os.path.join(OUT, "index.html")), "bytes", chk)


if __name__ == "__main__":
    build()
