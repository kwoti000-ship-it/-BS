# -*- coding: utf-8 -*-
"""자동 공식 릴리스: BUILD 올림 → 패치노트 → 패치 적용 → 동기화(2P/3P)·메뉴·크래시 검사 → APK 빌드·검증 → PC용 PY
→ 저장소 vN/ 보관 + 공개 최신 APK + latest.json → 커밋·푸시. 검사 하나라도 실패하면 공개 파일은 건드리지 않고 멈춤.
사용: python3 evo/release.py --version 71 --title "제목" --item "개선|내용" --item "수정|내용" [--notes "latest.json 한 줄"] [--no-public]"""
import os, sys, re, json, subprocess, shutil, argparse, datetime, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import REPO

BSAPK = os.environ.get("BSAPK", "/home/claude/bsapk")
GAME = os.path.join(BSAPK, "game")
PROBE = os.path.join(BSAPK, "probe")
APK_OUT = os.path.join(PROBE, "bin", "yujunbs-1.0-arm64-v8a-debug.apk")
PC_OUT = "/mnt/user-data/outputs/yujun_stars_BS.py"
ENV = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")


def sh(cmd, cwd=None, timeout=900):
    r = subprocess.run(cmd, shell=True, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def step(name, ok, info=""):
    print(("OK   " if ok else "FAIL ") + name + ((" — " + info.strip().splitlines()[-1][:160]) if info.strip() else ""), flush=True)
    if not ok:
        raise SystemExit("릴리스 중단: " + name)


def bump(version, title, items):
    p = os.path.join(GAME, "netplay.py")
    s = open(p, encoding="utf-8").read()
    s2, n = re.subn(r"^BUILD = \d+", "BUILD = %d" % version, s, count=1, flags=re.M)
    step("BUILD 번호 %d" % version, n == 1)
    open(p, "w", encoding="utf-8").write(s2)
    p = os.path.join(GAME, "extra_patch.py")
    s = open(p, encoding="utf-8").read()
    if '{"ver": %d,' % version not in s:
        today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
        body = "".join('        (%s, %s),\n' % (json.dumps(k, ensure_ascii=False), json.dumps(t, ensure_ascii=False)) for k, t in items)
        blk = '{"ver": %d, "date": "%s", "title": %s, "items": [\n%s    ]},\n    ' % (version, today, json.dumps(title, ensure_ascii=False), body)
        i = s.index('{"ver": ')
        s = s[:i] + blk + s[i:]
        open(p, "w", encoding="utf-8").write(s)
    step("패치노트", True)


def checks():
    rc, o = sh("python3 apply_patches.py", GAME)
    step("패치 적용", rc == 0 and "OK patched" in o, o)
    rc, o = sh("python3 -c \"import ast;ast.parse(open('brawl.py',encoding='utf-8').read())\"", GAME)
    step("문법 검사", rc == 0, o)
    rc, o = sh("timeout 200 python3 test_net3.py 0.05 0.05 8 2", GAME, 260)
    step("온라인 동기화 2P", "fixes [0, 0] bad [0, 0]" in o, o)
    rc, o = sh("timeout 200 python3 test_net3.py 0.05 0.05 8 2 3", GAME, 260)
    step("온라인 동기화 3P", "fixes [0, 0] bad [0, 0]" in o, o)
    rc, o = sh("timeout 200 python3 test_menu.py", GAME, 260)
    step("메뉴 검사", o.strip().endswith("ok"), o)
    rc, o = sh("timeout 900 python3 %s 2" % os.path.join(REPO, "evo", "crash.py"), None, 960)
    step("크래시 검사(전 모드)", rc == 0, o)


def build(version):
    for f in ("brawl.py", "netplay.py", "touchui.py", "dynui.py", "rating.py"):
        shutil.copy(os.path.join(GAME, f), PROBE)
    shutil.copy(os.path.join(GAME, "main_android.py"), os.path.join(PROBE, "main.py"))
    if os.path.exists(APK_OUT):
        os.remove(APK_OUT)
    rc, o = sh("timeout 590 bash ../tools/buildloop.sh . | tail -1", PROBE, 620)
    step("APK 빌드", "BUILD_OK" in o and os.path.exists(APK_OUT), o)
    size = os.path.getsize(APK_OUT)
    step("APK 크기 %d" % size, size > 15_000_000)
    src = open(os.path.join(PROBE, "netplay.py"), encoding="utf-8").read()
    step("APK 소스 BUILD=%d" % version, re.search(r"^BUILD = %d\b" % version, src, re.M) is not None)
    rc, o = sh("python3 tools/make_pc_single.py", BSAPK)
    step("PC용 PY", rc == 0 and os.path.exists(PC_OUT), o)
    return size


def publish(version, notes, title, items, public=True):
    V = os.path.join(REPO, "v%d" % version)
    os.makedirs(os.path.join(V, "game"), exist_ok=True)
    apk = os.path.join(V, "yujun-stars-BS-v%d.apk" % version)
    shutil.copy(APK_OUT, apk)
    shutil.copy(PC_OUT, os.path.join(V, "yujun_stars_BS_v%d.py" % version))
    for f in os.listdir(GAME):
        if f.endswith(".py") or f == "ai_tables.json":
            shutil.copy(os.path.join(GAME, f), os.path.join(V, "game", f))
            shutil.copy(os.path.join(GAME, f), os.path.join(REPO, "game", f))
    md5 = hashlib.md5(open(apk, "rb").read()).hexdigest()[:12]
    open(os.path.join(V, "VERSION"), "w").write("version: v%d\nBUILD: %d\napk_md5: %s\napk_bytes: %d\n" % (version, version, md5, os.path.getsize(apk)))
    open(os.path.join(V, "CHANGELOG.md"), "w", encoding="utf-8").write("# V%d — %s\n" % (version, title) + "".join("- [%s] %s\n" % (k, t) for k, t in items))
    if public:
        os.makedirs(os.path.join(REPO, "final_release"), exist_ok=True)
        open(os.path.join(REPO, "final_release", "README.md"), "w", encoding="utf-8").write(
            "# 현재 공식 릴리스: V%d (BUILD %d)\n\n파일은 ../v%d/ (APK, PC용 PY, 전체 소스, VERSION, CHANGELOG).\n공개 최신 APK: ../apk/yujun-stars-BS-latest.apk · latest.json\n분석: ../analytics/index.html\n" % (version, version, version))
        shutil.copy(apk, os.path.join(REPO, "apk", "yujun-stars-BS-latest.apk"))
        json.dump({"build": version, "url": "https://github.com/kwoti000-ship-it/-BS/raw/refs/heads/main/apk/yujun-stars-BS-latest.apk", "notes": notes},
                  open(os.path.join(REPO, "latest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        shutil.copy(apk, os.path.join(REPO, "test", "yujun-stars-BS-test.apk"))
        shutil.copy(PC_OUT, os.path.join(REPO, "test", "yujun_stars_BS_test.py"))
    rc, o = sh("git add -A && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm %s && "
               "git fetch -q origin main:refs/remotes/origin/main && git -c user.name=Claude -c user.email=noreply@anthropic.com rebase -q refs/remotes/origin/main && "
               "git push -q origin HEAD:main" % json.dumps("V%d: %s" % (version, title), ensure_ascii=False), REPO, 300)   # 깃허브 봇 커밋을 먼저 받아서 위에 얹음
    rc2, head = sh("git rev-parse --short HEAD", REPO)
    rc3, remote = sh("git ls-remote origin main | cut -c1-7", REPO)
    step("깃허브 푸시 %s" % head.strip(), head.strip() == remote.strip(), o)
    return head.strip(), md5


def cloud_tier(version):
    """공식 빌드마다 자동: 지금 소스를 올려 깃허브 서버가 바뀐/신규 브롤러를 1대1로 다시 재게 하고,
    끝나면 데이터 받아서 실력표 계산 → 티어표 갱신 + 신규 브롤러 밴픽표 추가."""
    import time, urllib.request
    shutil.copy(os.path.join(GAME, "brawl.py"), os.path.join(REPO, "game", "brawl.py"))
    g = "git -c user.name=Claude -c user.email=noreply@anthropic.com "
    sh(g + "add -A && " + g + "commit -qm 'V%d 후보: 티어 측정용 소스' || true" % version, REPO)
    sh("git fetch -q origin main:refs/remotes/origin/main && " + g + "rebase -q refs/remotes/origin/main && git push -q origin HEAD:main", REPO, 300)
    sha = sh("git rev-parse HEAD", REPO)[1].strip()
    t0 = time.time()
    done = False
    while time.time() - t0 < 50 * 60:
        time.sleep(30)
        try:
            d = json.load(urllib.request.urlopen("https://api.github.com/repos/kwoti000-ship-it/-BS/actions/runs?head_sha=%s&per_page=5" % sha, timeout=30))
            rs = [r for r in d.get("workflow_runs", []) if r.get("name") == "evo-sweep"]
            if rs and all(r["status"] == "completed" for r in rs):
                done = True
                break
        except Exception:
            pass
    step("클라우드 1대1 측정", done)
    sh("git fetch -q origin main:refs/remotes/origin/main && " + g + "rebase -q refs/remotes/origin/main", REPO, 300)
    rc, o = sh("python3 evo/fit.py", REPO, 900)
    step("실력표 계산", rc == 0, o[-300:])
    rc, o = sh("python3 evo/fingerprint.py --save", REPO)
    T = json.load(open(os.path.join(REPO, "evo", "data", "tables.json"), encoding="utf-8"))
    rc, o = sh("python3 evo/tier.py --version %d --label %s" % (version, json.dumps("V%d 1대1 AI 시뮬 %s판 실측 (보스사냥 포함 5개 모드)" % (version, format(T.get("games", 0), ",")), ensure_ascii=False)), REPO)
    step("티어표 갱신", rc == 0, o[-300:])
    # 밴픽표: 표에 없는 브롤러(신규)만 새 실측값으로 추가 (기존 값은 검증된 표 유지)
    import math, statistics
    cp = os.path.join(GAME, "ai_tables.json")
    cur = json.load(open(cp, encoding="utf-8"))
    nxt = json.load(open(os.path.join(REPO, "evo", "data", "ai_tables_next.json"), encoding="utf-8"))
    added = []
    for m, md in cur["modes"].items():
        gn = nxt["modes"].get(m, {}).get("g", {})
        com = [x for x in md["g"] if x in gn]
        sft = statistics.median(math.log(md["g"][x]) - math.log(gn[x]) for x in com) if com else 0.0
        for x in gn:
            if x not in md["g"]:
                md["g"][x] = round(gn[x] * math.exp(sft), 5)
                for k, v in nxt["modes"][m]["pair"].items():
                    if x in k.split("|"):
                        md["pair"][k] = v
                if x not in added:
                    added.append(x)
    json.dump(cur, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    step("밴픽표 신규 추가 %s" % (",".join(added) or "없음"), True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--item", action="append", default=[])
    ap.add_argument("--notes", default=None)
    ap.add_argument("--no-public", action="store_true")
    ap.add_argument("--no-tier", action="store_true", help="티어표 자동 갱신 끄기 (기본: 공식 빌드마다 클라우드 재측정 → 티어표 갱신)")
    a = ap.parse_args()
    items = [tuple(x.split("|", 1)) for x in a.item]
    bump(a.version, a.title, items)
    if not a.no_tier:
        cloud_tier(a.version)
    checks()
    size = build(a.version)
    head, md5 = publish(a.version, a.notes or a.title, a.title, items, not a.no_public)
    print(json.dumps({"version": a.version, "apk_bytes": size, "md5": md5, "commit": head, "public": not a.no_public}, ensure_ascii=False))


if __name__ == "__main__":
    main()
