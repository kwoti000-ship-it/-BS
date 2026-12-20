# -*- coding: utf-8 -*-
"""evo 한 번에 돌리기.
  python3 evo/run.py status                       # 신규/변경 브롤러, 데이터 충분한지
  python3 evo/run.py update --version 72 --minutes 60
      → 지문 비교 → 모자란 곳(신규·변경 브롤러 우선) 병렬 시뮬 → 모드별 실력 재계산 → 티어표 재생성 → 지문 저장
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["status", "update", "gate"])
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
    else:
        sys.exit(0 if gate(a.new, a.base, a.seeds, a.modes, a.workers) else 1)
