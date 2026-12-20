# -*- coding: utf-8 -*-
"""evo 한 번에 돌리기.
  python3 evo/run.py status                       # 신규/변경 브롤러, 데이터 충분한지
  python3 evo/run.py update --version 72 --minutes 60
      → 지문 비교 → 모자란 곳(신규·변경 브롤러 우선) 병렬 시뮬 → 모드별 실력 재계산 → 티어표 재생성 → 지문 저장
  python3 evo/run.py auto --version 72 --minutes 60
      → 위 전부 + 후보 실력표 A/B(채택 시 교체) + 티어표 + 검사·빌드·공식 릴리스까지 한 번에
  python3 evo/run.py gate --new v71@evo/data/tables_next.json --base v71 --seeds 12
      → 밴픽 A/B (탐색 시드 + 새 시드 재검증) 후 채택 여부 판정
릴리스는 evo/release.py (검사 통과해야만 공개 APK·latest.json 갱신)."""
import os, sys, json, subprocess, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, fingerprint, sweep
HERE = os.path.dirname(os.path.abspath(__file__))


def status():
    c = common.cfg()
    fp = fingerprint.compute()
    d = fingerprint.diff(fp)
    recs = sweep.load_valid(fp, c["ai_tag"])
    cov = sweep.coverage(recs, sorted(fp))
    print(json.dumps({"ai_tag": c["ai_tag"], "brawlers": len(fp), "valid_games": len(recs), **d}, ensure_ascii=False))
    for m in common.MODES:
        v = list(cov[m].values())
        low = sorted(cov[m].items(), key=lambda x: x[1])[:5]
        print("%-9s min %3d  mean %5.1f  lowest %s" % (m, min(v), sum(v) / len(v), low))


def update(version, minutes, workers, target):
    d = fingerprint.diff()
    print("신규", d["new"], "변경", d["changed"], flush=True)
    cmd = [sys.executable, os.path.join(HERE, "sweep.py"), "--minutes", str(minutes), "--workers", str(workers)]
    if target:
        cmd += ["--target", str(target)]
    subprocess.run(cmd, check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "fit.py")], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "tier.py"), "--version", str(version)], check=True)
    fingerprint.save(fingerprint.compute())


def gate(new, base, seeds, modes, workers):
    res = []
    for s0 in (11000, 23000):
        o = subprocess.run([sys.executable, os.path.join(HERE, "ab.py"), "draft", "--new", new, "--base", base, "--seeds", str(seeds),
                            "--seed0", str(s0), "--modes", modes, "--workers", str(workers)], capture_output=True, text=True)
        line = [l for l in o.stdout.splitlines() if l.startswith("{")]
        res.append(json.loads(line[-1]) if line else {"error": o.stderr[-500:]})
        print(json.dumps(res[-1], ensure_ascii=False), flush=True)
    try:
        w = sum(r["all"]["w"] for r in res)
        l = sum(r["all"]["l"] for r in res)
        ci = common.wilson(w, w + l)
        ok = all(r["all"]["wr"] > 0.5 for r in res) and ci[0] > 0.5
    except Exception:
        ok, ci = False, None
    print(json.dumps({"adopt": ok, "pooled_ci": ci}, ensure_ascii=False))
    return ok


def auto(version, minutes, workers, seeds):
    """한 번에: 변경 감지 → 시뮬 → 후보 실력표 → 지금 표와 밴픽 A/B → 채택 시 교체 → 티어표 → 검사·빌드·공식 릴리스"""
    import shutil
    gd = common.game_dir()
    d = fingerprint.diff()
    print("신규", d["new"], "변경", d["changed"], flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, "sweep.py"), "--minutes", str(minutes), "--workers", str(workers)], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "fit.py")], check=True)
    nxt = os.path.join(common.DATA, "ai_tables_next.json")
    cur = os.path.join(gd, "ai_tables.json")
    adopt = False
    if not os.path.exists(cur):
        adopt = True
    else:
        res_ok = gate("v71@" + nxt, "v71@" + cur, seeds, ",".join(common.MODES), workers)
        adopt = res_ok or bool(d["new"] or d["changed"])   # 신규·변경 브롤러가 있으면 새 표가 있어야 그 브롤러를 제대로 평가함
    items = []
    if adopt:
        shutil.copy(nxt, cur)
        items.append("개선|밴픽 AI 실력표를 최신 시뮬로 갱신" + (" (신규 %s, 변경 %s)" % (", ".join(d["new"]) or "-", ", ".join(d["changed"]) or "-") if (d["new"] or d["changed"]) else ""))
    fingerprint.save(fingerprint.compute())
    subprocess.run([sys.executable, os.path.join(HERE, "report.py")])
    if not items:
        # 실력표가 안 바뀌면 티어 숫자만 흔들리는 릴리스는 안 함 (경계 근처 변동은 대부분 잡음)
        print("채택된 변경이 없어서 릴리스 안 함")
        return
    tr = subprocess.run([sys.executable, os.path.join(HERE, "tier.py"), "--version", str(version)], capture_output=True, text=True)
    print(tr.stdout.strip(), flush=True)
    moved = json.loads(tr.stdout.strip().splitlines()[-1]).get("moved", 0) if tr.stdout.strip() else 0
    if moved:
        items.append("변경|티어표 자동 갱신 (%d명 변동)" % moved)
    title = "AI 실력표·티어표 자동 갱신"
    subprocess.run([sys.executable, os.path.join(HERE, "release.py"), "--version", str(version), "--title", title, "--notes", title] +
                   sum([["--item", it] for it in items], []), check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["status", "update", "gate", "auto"])
    ap.add_argument("--version", type=int)
    ap.add_argument("--minutes", type=float, default=60)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--target", type=int, default=None)
    ap.add_argument("--new")
    ap.add_argument("--base")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--modes", default=",".join(common.MODES))
    a = ap.parse_args()
    if a.cmd == "status":
        status()
    elif a.cmd == "update":
        update(a.version, a.minutes, a.workers, a.target)
    elif a.cmd == "auto":
        auto(a.version, a.minutes, a.workers, a.seeds)
    else:
        sys.exit(0 if gate(a.new, a.base, a.seeds, a.modes, a.workers) else 1)
