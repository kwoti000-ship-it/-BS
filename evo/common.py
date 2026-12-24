# -*- coding: utf-8 -*-
"""evo 공용: 게임 헤드리스 로드, 경기 실행, 통계."""
import os, sys, json, math, random, hashlib, re, time

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data")
MODES = ["knockout", "gemgrab", "hotzone", "heist", "boss"]   # boss = 보스 사냥 (핫존 맵 + 중립 보스, 막타 +34점)
MODE_KO = {"knockout": "녹아웃", "gemgrab": "젬그랩", "hotzone": "핫존", "heist": "하이스트", "boss": "보스사냥", "yujunball": "유준볼"}
EXCLUDE = ("heist_safe", "sandbag", "random")
ROUND_CAP = {"knockout": 60, "gemgrab": 90, "hotzone": 90, "heist": 90, "boss": 120, "yujunball": 235}      # 1대1 한 라운드 제한(초)
MATCH_CAP = {"knockout": 240, "gemgrab": 480, "hotzone": 480, "heist": 480, "boss": 480, "yujunball": 235}  # 경쟁전 한 경기 제한(초)


def game_dir():
    g = os.environ.get("BS_GAME")
    if g:
        return os.path.abspath(g)
    for c in ("/home/claude/bsapk/game", os.path.join(REPO, "game")):
        if os.path.exists(os.path.join(c, "brawl.py")):
            return c
    raise SystemExit("brawl.py 를 찾지 못함 (BS_GAME 환경변수로 지정)")


def _has_ball():
    """게임에 유준볼이 들어 있으면(V95~) 측정 모드에 추가"""
    try:
        return 'def _yb_step(' in open(os.path.join(game_dir(), "brawl.py"), encoding="utf-8").read()
    except BaseException:
        return False


if _has_ball():
    MODES.append("yujunball")


def cfg():
    p = os.path.join(DATA, "config.json")
    d = {"ai_tag": "v70", "ai_tag_mode": {}, "target_per_mode": 40, "prior_games": 2.0, "pair_k": 3.0}
    if os.path.exists(p):
        d.update(json.load(open(p, encoding="utf-8")))
    return d


def ai_tag_for(c, mode):
    return (c.get("ai_tag_mode") or {}).get(mode, c["ai_tag"])


def save_cfg(d):
    os.makedirs(DATA, exist_ok=True)
    json.dump(d, open(os.path.join(DATA, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


_B = [None]


def limit_memory(gb=None):
    """일꾼 하나가 쓸 수 있는 메모리 상한 (거대한 할당이 스왑으로 멈추는 대신 바로 MemoryError 로 실패하게)"""
    try:
        import resource
        gb = float(gb or os.environ.get("EVO_MEM_GB", "3.5"))
        lim = int(gb * 1024 ** 3)
        resource.setrlimit(resource.RLIMIT_AS, (lim, lim))
    except Exception:
        pass


def watch_task(seconds=None):
    """판이 오래 걸리면 (C 코드 안에서 멈춰도) 모든 스레드의 파이썬 스택을 로그로 남김"""
    try:
        import faulthandler
        faulthandler.dump_traceback_later(int(seconds or os.environ.get("EVO_DUMP_S", "420")), repeat=False, file=sys.stderr, exit=False)
    except Exception:
        pass


def unwatch_task():
    try:
        import faulthandler
        faulthandler.cancel_dump_traceback_later()
    except Exception:
        pass


def load_game():
    os.environ.setdefault("SDL_NO_SIGNAL_HANDLERS", "1")      # SDL 이 SIGTERM 을 삼키면 일꾼을 못 멈춤
    if _B[0] is not None:
        return _B[0]
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    gd = game_dir()
    if gd not in sys.path:
        sys.path.insert(0, gd)
    os.chdir(gd)
    import pygame
    pygame.init()
    screen = pygame.display.set_mode((1980, 1080))
    import brawl as B
    B._EVO_SCREEN = screen
    B._EVO_FONT = pygame.font.Font(None, 24)
    try:
        pygame.mixer.quit()       # 시뮬엔 소리 불필요 — 오디오 스레드 콜백과 믹서 호출이 맞물려 멈추는 일 방지
    except Exception:
        pass
    _B[0] = B
    return B


def brawlers(B):
    return [a for a in B.BRAWLER_TYPES if a not in EXCLUDE]


def new_world(B, mode, la, lb, loadouts=None):
    mode0 = mode
    if mode == "boss":                      # 게임과 똑같이: 핫존으로 만들되 보스 사냥 플래그
        B._BOSS_NEXT = True
        mode = "hotzone"
    if loadouts is None:
        loadouts = {0: [B.random_loadout_for_brawler(x) for x in la], 1: [B.random_loadout_for_brawler(x) for x in lb]}
    w = B.World(B._EVO_SCREEN, B._EVO_FONT, mode=mode, two_players=True, practice_pair=None,
                competitive_lineups=(list(la), list(lb)), competitive_loadouts=loadouts,
                key_config=B.load_key_config(), is_3p=False, is_training=False, training_brawler=None)
    md = MAP_PIN[0](B, mode0) if MAP_PIN[0] else (B.pick_map(mode0)[1] if hasattr(B, "pick_map") else B.generate_empty_map())     # V95~: 그 모드 맵 중 하나 (시드로 정해짐)
    w.grid = B.GridMap(mode=mode, map_data=md)
    if hasattr(B, "_bs_relocate"):
        B._bs_relocate(w)
    w.is_duel_mode = True
    _CUR[0] = w
    return w


_CUR = [None]
MAP_PIN = [None]          # 시험용: f(B, mode) → 맵 데이터 고정


def world_summary():
    """멈춤/느림 진단용: 현재 시뮬 월드의 시간·상태·큰 목록 크기·플레이어"""
    w = _CUR[0]
    if w is None:
        return "no world"
    try:
        big = {k: len(v) for k, v in vars(w).items() if isinstance(v, (list, dict)) and len(v) > 30}
        ps = [(p.team, p.archetype, int(p.hp), p.alive) for p in w.players][:12]
        return "t=%.1f state=%s mode=%s big=%s players=%s" % (w.time, w.state, getattr(w, "mode", "?"), big, ps)
    except Exception as e:
        return "summary err %r" % e


class exact_mirror:
    """시뮬 전용: 양 팀 같은 브롤러 허용 (게임은 크로스팀 중복을 다른 브롤러로 바꿈) → AI 실력만 비교"""
    def __init__(self, B, on=True):
        self.B, self.on = B, on

    def __enter__(self):
        if self.on:
            self.f = self.B._normalize_unique_lineup
            self.B._normalize_unique_lineup = lambda lineups, loadouts=None: (lineups, loadouts)
        return self

    def __exit__(self, *a):
        if self.on:
            self.B._normalize_unique_lineup = self.f
        return False


def _prep(w, knobs):
    for p in w.players:
        if p.is_human:
            p.net_ai = True
        p._bs_force_pro = True
        p._bs_v69 = True
        kn = knobs.get(p.team) if knobs else None
        if kn:
            for k, v in kn.items():
                setattr(p, k, v)


def score(w, t, mode):
    if mode == "gemgrab":
        return sum(getattr(p, "gems_count", 0) for p in w.players if p.team == t and p.archetype != "heist_safe")
    if mode in ("hotzone", "boss"):
        return w.hotzone_progress.get(t, 0.0)
    if mode == "yujunball":
        return float(w.rounds_won.get(t, 0))
    if mode == "heist":
        s = [p for p in w.players if p.team == t and p.archetype == "heist_safe"]
        return (s[0].hp / max(1, s[0].max_hp)) if s and s[0].alive else 0.0
    d = getattr(w, "competitive_data", None) or {}
    left = len(d.get("lineups", {}).get(t, [])) - d.get("next_index", {}).get(t, 0)
    cur = [p for p in w.players if p.team == t and p.alive and p.archetype != "heist_safe"]
    return left + (cur[0].hp / max(1, cur[0].max_hp) if cur else 0)


def run_round(B, mode, a, b, seed, knobs=None, loadouts=None, info=None):
    """1대1 한 라운드 (경쟁전 각 라운드와 같은 단위). 반환 (승자 0/1/-1, 판정방식, 시간). info 에 장비 기록"""
    random.seed(seed)
    if loadouts is None:
        loadouts = {0: [B.random_loadout_for_brawler(a)], 1: [B.random_loadout_for_brawler(b)]}
    if info is not None:
        info["la"] = [loadouts[0][0].get("star_power", 0), loadouts[0][0].get("gadget", 0)]
        info["lb"] = [loadouts[1][0].get("star_power", 0), loadouts[1][0].get("gadget", 0)]
    w = new_world(B, mode, [a], [b], loadouts)
    for _ in range(60 * ROUND_CAP[mode]):
        _prep(w, knobs)
        w.update(1 / 60)
        if w.state in ("round_over", "match_over"):
            break
    rw = getattr(w, "round_winner", None)
    how = "rule"
    if rw not in (0, 1):
        s0, s1 = score(w, 0, mode), score(w, 1, mode)
        how = "tiebreak"
        rw = 0 if s0 > s1 + 1e-6 else (1 if s1 > s0 + 1e-6 else -1)
    return rw, how, round(w.time, 1)


def run_match(B, mode, la, lb, seed, knobs=None, loadouts=None):
    """경쟁전 한 경기 끝까지 (3명 릴레이, 라운드 여러 번). 반환 (승자, 판정방식, 시간, 라운드)"""
    random.seed(seed)
    w = new_world(B, mode, la, lb, loadouts)
    for _ in range(60 * MATCH_CAP[mode]):
        _prep(w, knobs)
        w.update(1 / 60)
        if w.state == "match_over":
            break
    rw = getattr(w, "match_winner", None) if w.state == "match_over" else None
    how = "rule"
    rwd = dict(getattr(w, "rounds_won", {}) or {})
    if rw not in (0, 1):
        how = "tiebreak"
        r0, r1 = rwd.get(0, 0), rwd.get(1, 0)
        if r0 != r1:
            rw = 0 if r0 > r1 else 1
        else:
            s0, s1 = score(w, 0, mode), score(w, 1, mode)
            rw = 0 if s0 > s1 + 1e-6 else (1 if s1 > s0 + 1e-6 else -1)
    return rw, how, round(w.time, 1), rwd


def wilson(w, n, z=1.96):
    if n <= 0:
        return None
    p = w / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def read_jsonl(path):
    out = []
    if not os.path.exists(path):
        return out
    for l in open(path, encoding="utf-8"):
        l = l.strip()
        if l:
            try:
                out.append(json.loads(l))
            except Exception:
                pass
    return out
