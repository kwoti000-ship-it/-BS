# -*- coding: utf-8 -*-
"""A/B 판정 (병렬). 경쟁전 한 경기 끝까지, 평지, 같은 시드에서 진영(과 선픽)만 바꿔 공정하게 비교.
  밴픽:  python3 evo/ab.py draft --new v71 --base v70 --modes knockout,hotzone --seeds 12 --seed0 1000
  전투:  python3 evo/ab.py combat --knob _bs_obj_k=1.4 --modes hotzone --seeds 12
  대조군: python3 evo/ab.py draft --new v70 --base v70 ...   (반반이 나와야 도구가 공정)
채택 규칙(gate): 탐색 + 새 시드 재검증 둘 다 이긴 판 비율 > 50%, 합친 결과의 95% 신뢰구간 하한 > 50%."""
import os, sys, json, random, time, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, MODES, wilson, read_jsonl
_W = {}


def _init():
    import common
    common.limit_memory()
    time.sleep(random.random() * 3)      # 일꾼들이 통계 DB를 동시에 열지 않게
    _W["B"] = common.load_game()


_TBL = {}


def _tbl(path):
    if not os.path.isabs(path):
        from common import REPO
        path = os.path.join(REPO, path)      # 저장소 기준 상대 경로 (클라우드)
    if path not in _TBL:
        _TBL[path] = json.load(open(path, encoding="utf-8"))
    return _TBL[path]


def _w84(spec):
    """'v84:m=0.7,carry=0.55' 같은 가중치 지정 → dict (숫자 아닌 값은 문자열 그대로)"""
    if ":" not in spec:
        return {}
    out = {}
    for x in spec.split(":", 1)[1].split(","):
        if "=" not in x:
            continue
        k, v = x.split("=", 1)
        try:
            out[k] = float(v)
        except ValueError:
            out[k] = v
    return out


class _WX:
    """V85_W 등 임의 가중치 dict 를 잠깐 바꿨다가 되돌림"""
    def __init__(self, D, w):
        self.D, self.w = D, {k: v for k, v in w.items() if not isinstance(v, str) and k != "known"}

    def __enter__(self):
        self.old = dict(self.D) if self.D is not None else None
        if self.D is not None:
            self.D.update(self.w)
        return self

    def __exit__(self, *a):
        if self.old is not None:
            self.D.clear()
            self.D.update(self.old)
        return False


class _W84:
    def __init__(self, B, w):
        self.B, self.w = B, w

    def __enter__(self):
        W = getattr(self.B, "_V84_W", None)
        self.old = dict(W) if W is not None else None
        if W is not None:
            W.update(self.w)
        return self

    def __exit__(self, *a):
        if self.old is not None:
            self.B._V84_W.clear()
            self.B._V84_W.update(self.old)
        return False


def _policy(B, name):
    """이름 → 함수(ban, un, pool, my, en, mode, first).  first = 이 팀이 먼저 고르나 (동전 결과, 공개 정보)"""
    f = _policy0(B, name)
    if getattr(f, "wants_first", False):
        return f
    return lambda ban, un, pool, my, en, mode, first=None: f(ban, un, pool, my, en, mode)


def _policy0(B, name):
    if name.startswith("v86"):              # v86[:k=v..]@표 : 자리별 무게 + 탐색 (상대 = 고른 순서대로 나온다고 봄)
        spec, path = name.split("@", 1)
        kw = _w84(spec)
        tbl = _tbl(path)

        def f86(ban, un, pool, my, en, mode, first=None):
            old, ok = B._V71_T[0], dict(B._V86_K)
            B._V71_T[0] = tbl
            B._V86_K.update({k: v for k, v in kw.items() if k in B._V86_K})
            try:
                ps = set(pool)
                return B._v86_pick(ban, [x for x in B._v86_eng(mode).ids if x not in ps or x in un], my, en, mode, None if kw.get("nofirst") else first)
            finally:
                B._V71_T[0] = old
                B._V86_K.clear()
                B._V86_K.update(ok)
        f86.wants_first = True
        return f86
    if name.startswith("top"):              # top:k=25@표 : 티어표 상위에서 아무거나 고르는 사람
        spec, path = name.split("@", 1)
        k = int(_w84(spec).get("k", 25))
        tbl = _tbl(path)

        def ftop(ban, un, pool, my, en, mode):
            g = tbl["modes"][mode]["g"]
            c = sorted((a for a in pool if a not in un), key=lambda a: -g.get(a, 1.0))[:k]
            return random.choice(c)
        return ftop
    if "@" in name and name.split("@", 1)[0].split(":")[0] == "v85":
        spec, path = name.split("@", 1)
        w = _w84(spec)
        tbl = _tbl(path)
        known = bool(w.get("known", 0))

        def f85(ban, un, pool, my, en, mode):
            old = B._V71_T[0]
            ok = B._V85_KNOWN[0]
            B._V71_T[0] = tbl
            B._V85_KNOWN[0] = known
            try:
                with _WX(B._V85_W, w):
                    return B._v85_pick(ban, un, pool, my, en, pool[0])
            finally:
                B._V71_T[0] = old
                B._V85_KNOWN[0] = ok
        return f85
    if "@" in name and name.split("@", 1)[0].split(":")[0] in ("v71", "v84"):
        spec, path = name.split("@", 1)
        fnm = spec.split(":")[0]
        w = _w84(spec)
        tbl = _tbl(path)
        fn = getattr(B, "_%s_pick" % fnm)

        def f(ban, un, pool, my, en, mode):
            old = B._V71_T[0]
            B._V71_T[0] = tbl
            try:
                with _W84(B, w):
                    return fn(ban, un, pool, my, en, pool[0])
            finally:
                B._V71_T[0] = old
        return f
    if name.startswith("v71:"):
        kv = dict(x.split("=") for x in name[4:].split(","))

        def g(ban, un, pool, my, en, mode):
            old = dict(B._V71_W)
            B._V71_W.update({k: float(v) for k, v in kv.items()})
            try:
                return B._v71_pick(ban, un, pool, my, en, pool[0])
            finally:
                B._V71_W.clear()
                B._V71_W.update(old)
        return g
    if name.startswith("hzboss:"):      # 보스 사냥을 핫존으로 보는 예전 동작
        inner = _policy(B, name[7:])

        def h(ban, un, pool, my, en, mode):
            old = B._BS_CUR_MODE[0]
            if old == "boss":
                B._BS_CUR_MODE[0] = "hotzone"
            try:
                return inner(ban, un, pool, my, en, mode)
            finally:
                B._BS_CUR_MODE[0] = old
        return h
    if name == "v69":
        return lambda ban, un, pool, my, en, mode: B._bs_ai_pick(ban, un, pool, my, en, pool[0])
    fn = getattr(B, "_%s_pick" % name)
    return lambda ban, un, pool, my, en, mode: fn(ban, un, pool, my, en, pool[0])


def _draft(B, pols, first, pool, mode):
    B._BS_CUR_MODE[0] = mode
    bans, picks = {0: [], 1: []}, {0: [], 1: []}
    for tm in (0, 1):
        for _ in range(3):
            un = bans[0] + bans[1]
            bans[tm].append(pols[tm](True, un, pool, picks[tm], picks[1 - tm], mode, first == tm))
    cur = first
    while len(picks[0]) < 3 or len(picks[1]) < 3:
        un = bans[0] + bans[1] + picks[0] + picks[1]
        picks[cur].append(pols[cur](False, un, pool, picks[cur], picks[1 - cur], mode, first == cur))
        cur = 1 - cur
    return bans, picks


class _JobTimeout(BaseException):     # 게임 코드의 except Exception 에 삼켜지지 않게
    pass


def _alarm(sig, frm):
    import common
    raise _JobTimeout("task wall time over %ds | %s" % (JOB_WALL, common.world_summary()))


JOB_WALL = int(os.environ.get("EVO_JOB_WALL", "900"))     # 한 판이 이보다 오래 걸리면 멈춘 판으로 보고 기록 후 건너뜀


def _job(t):
    import signal
    try:
        signal.signal(signal.SIGALRM, _alarm)
        signal.alarm(JOB_WALL)
    except Exception:
        pass
    try:
        import common
        common.watch_task()
        with common.exact_mirror(_W["B"], t.get("mirror") == "exact"):
            return _job_body(t)
    finally:
        try:
            import common
            common.unwatch_task()
        except Exception:
            pass
        try:
            signal.alarm(0)
        except Exception:
            pass


def _job_body(t):
    import common
    B = _W["B"]
    try:
        mode = t["mode"]
        if t["kind"] == "draft":
            random.seed(t["seed"] * 4 + t["first"] * 2 + (t["new_team"] if t.get("new") == t.get("base") else 1))          # 무작위로 고르는 상대도 같은 판이면 같게 (양쪽 다 무작위면 판마다 다르게)
            pols = {t["new_team"]: _policy(B, t["new"]), 1 - t["new_team"]: _policy(B, t["base"])}
            bans, picks = _draft(B, pols, t["first"], t["pool"], mode)
            om = "hotzone" if mode == "boss" else mode      # 실제 게임: 보스 사냥 출전 순서는 핫존 기준
            la, lb = B._v69_order(picks[0], om), B._v69_order(picks[1], om)
            no = t.get("new_order") or ""
            if no == "pick":
                if t["new_team"] == 0:
                    la = list(picks[0])
                else:
                    lb = list(picks[1])
            elif no == "v72":
                if t["new_team"] == 0:
                    la = B._v72_order(picks[0], lb, mode)
                else:
                    lb = B._v72_order(picks[1], la, mode)
            elif no.startswith("v84"):          # V84: 상대가 강한 순으로 나온다고 보고 내 순서 최적화 (표 v84@경로, 가중치 v84:carry=0.55@경로)
                old = B._V71_T[0]
                if "@" in no:
                    B._V71_T[0] = _tbl(no.split("@", 1)[1])
                try:
                    with _W84(B, _w84(no.split("@", 1)[0])):
                        if t["new_team"] == 0:
                            la = B._v84_order(picks[0], picks[1], om)
                        else:
                            lb = B._v84_order(picks[1], picks[0], om)
                finally:
                    B._V71_T[0] = old
            elif no.startswith("v86"):          # V86: 상대(고른 순서대로)를 보고 자리별 무게로 최선 배치
                old = B._V71_T[0]
                B._V71_T[0] = _tbl(no.split("@", 1)[1])
                try:
                    nt = t["new_team"]
                    o = B._v86_order(picks[nt], picks[1 - nt], mode)
                    if nt == 0:
                        la = o
                    else:
                        lb = o
                finally:
                    B._V71_T[0] = old
            elif no.startswith("v85"):          # V85: 순서 수 싸움 균형(how=nash) / 상대 수읽기(how=l2) / 상대 순서를 아는 경우(base_order=pick)
                old = B._V71_T[0]
                if "@" in no:
                    B._V71_T[0] = _tbl(no.split("@", 1)[1])
                w85 = _w84(no.split("@", 1)[0])
                try:
                    with _WX(B._V85_W, w85):
                        nt = t["new_team"]
                        mine, theirs = picks[nt], picks[1 - nt]
                        fixed = list(theirs) if t.get("base_order") == "pick" else None
                        o = B._v85_order(mine, theirs, "hotzone" if mode == "boss" and w85.get("bossbug") else mode, en_fixed=fixed, how=str(w85.get("how", "nash")), salt=int(t["seed"]))
                        if nt == 0:
                            la = o
                        else:
                            lb = o
                finally:
                    B._V71_T[0] = old
            bo = t.get("base_order") or ""
            if bo:                               # 이전 버전 쪽 출전 순서: pick=픽 순서 그대로(사람처럼), v84@표=V84 방식
                bt = 1 - t["new_team"]
                if bo == "pick":
                    ob = list(picks[bt])
                elif bo.startswith("v84"):
                    old = B._V71_T[0]
                    if "@" in bo:
                        B._V71_T[0] = _tbl(bo.split("@", 1)[1])
                    try:
                        with _W84(B, _w84(bo.split("@", 1)[0])):
                            ob = B._v84_order(picks[bt], picks[1 - bt], mode)      # 실제 게임 V84 와 같게 (모드 그대로)
                    finally:
                        B._V71_T[0] = old
                else:
                    ob = None
                if ob is not None:
                    if bt == 0:
                        la = ob
                    else:
                        lb = ob
            knobs = None
            if t.get("knobs") or t.get("base_knobs"):     # 밴픽 + 전투 손잡이 같이 (새 버전 vs 이전 버전 통째 비교)
                knobs = {t["new_team"]: t.get("knobs") or {}, 1 - t["new_team"]: t.get("base_knobs") or {}}
        else:
            bans, picks = None, None
            knobs = {t["new_team"]: t["knobs"], 1 - t["new_team"]: t.get("base_knobs") or {}}
            if t.get("unit") == "team3":                      # 3대3 동시 전투 (evo/team3.py)
                import team3
                la = t["pool"][:3]
                rw, tt = team3.play(B, mode, la, la, t["seed"], knobs)
                return dict(t, pool=None, bans=None, picks=None, lineups=[la, la], winner=rw, how="team3", t=round(tt, 1), rounds={},
                            new_won=rw == t["new_team"], draw=rw == -1)
            if t.get("unit") == "round":
                a = t["pool"][0]
                b = a if t.get("mirror") else t["pool"][1]
                rw, how, tt = common.run_round(B, mode, a, b, t["seed"], knobs)
                return dict(t, pool=None, bans=None, picks=None, lineups=[[a], [b]], winner=rw, how=how, t=tt, rounds={},
                            new_won=rw == t["new_team"], draw=rw == -1)
            la, lb = B._v69_order(t["pool"][:3], mode), B._v69_order(t["pool"][3:6], mode)
            if t.get("mirror"):
                lb = list(la)
        rw, how, tt, rounds = common.run_match(B, mode, la, lb, t["seed"], knobs)
        return dict(t, pool=None, bans=bans, picks=picks, lineups=[la, lb], winner=rw, how=how, t=tt, rounds={str(k): v for k, v in rounds.items()},
                    new_won=rw == t["new_team"], draw=rw == -1)
    except _JobTimeout as e:
        import traceback
        tb = traceback.format_exc()[-1500:]
        return dict(t, pool=t.get("pool"), err="TIMEOUT " + repr(e)[:1500], tb=tb)
    except BaseException as e:          # SystemExit 등도 일꾼을 죽이지 않게 결과로 돌려줌
        import traceback
        return dict(t, pool=t.get("pool"), err=repr(e)[:300], tb=traceback.format_exc()[-1200:])


def summarize(R):
    w = sum(1 for r in R if r.get("new_won"))
    d = sum(1 for r in R if r.get("draw"))
    l = len(R) - w - d
    return {"n": len(R), "w": w, "d": d, "l": l, "wr": round(w / max(1, w + l), 4), "ci": wilson(w, w + l)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["draft", "combat"])
    ap.add_argument("--new", default="v71")
    ap.add_argument("--base", default="v70")
    ap.add_argument("--knob", action="append", default=[])
    ap.add_argument("--base-knob", action="append", default=[])
    ap.add_argument("--modes", default=",".join(MODES))
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--seed0", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--new-order", default=None, help="v72 = 새 쪽만 상대 라인업 보고 출전 순서 최적화")
    ap.add_argument("--unit", default="match", choices=["match", "round"], help="전투 A/B 단위: 경기 끝까지 / 한 라운드")
    ap.add_argument("--mirror", action="store_true", help="전투 A/B 를 같은 캐릭터끼리")
    a = ap.parse_args()
    import common
    B0 = common.load_game()
    ids = common.brawlers(B0)
    knobs = {}
    for kv in a.knob:
        k, v = kv.split("=")
        knobs[k] = float(v)
    bknobs = {}
    for kv in a.base_knob:
        k, v = kv.split("=")
        bknobs[k] = float(v)
    tasks = []
    for m in a.modes.split(","):
        for s in range(a.seeds):
            R = random.Random(a.seed0 * 1000003 + s * 7 + MODES.index(m))
            pool = R.sample(ids, 60) if a.kind == "draft" else R.sample(ids, 6)
            for nt in (0, 1):
                for first in ((0, 1) if a.kind == "draft" else (0,)):
                    tasks.append({"kind": a.kind, "mode": m, "seed": a.seed0 * 1000 + s, "new_team": nt, "first": first,
                                  "new_first": nt == first, "new": a.new, "base": a.base, "knobs": knobs, "base_knobs": bknobs, "pool": pool, "new_order": a.new_order,
                                  "unit": a.unit, "mirror": a.mirror})
    tag = a.tag or "%s_%s_vs_%s_%d" % (a.kind, a.new if a.kind == "draft" else "+".join(a.knob), a.base, a.seed0)
    os.makedirs(os.path.join(DATA, "ab"), exist_ok=True)
    path = os.path.join(DATA, "ab", tag.replace("/", "_") + ".jsonl")
    out = open(path, "a", encoding="utf-8")
    from multiprocessing import Pool
    R = []
    t0 = time.time()
    with Pool(a.workers, initializer=_init) as pool:
        for r in pool.imap_unordered(_job, tasks):
            if "err" in r:
                print("ERR", r["err"], flush=True)
                continue
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            R.append(r)
    res = {"tag": tag, "all": summarize(R), "secs": round(time.time() - t0)}
    for m in a.modes.split(","):
        res[m] = summarize([r for r in R if r["mode"] == m])
    if a.kind == "draft":
        res["new_first"] = summarize([r for r in R if r["new_first"]])
        res["new_second"] = summarize([r for r in R if not r["new_first"]])
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
