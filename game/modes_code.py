# ======================= V95: 맵 (평지 + 모드마다 2개) =======================
# 왼쪽 위 1/4 만 적으면 좌우·상하로 대칭이 되게 만든다.  '#' 벽  'b' 부쉬(숨을 수 있음)  '.' 바닥


def _mk_map(blocks=(), bushes=(), goal=False):
    W, H = MAP_W, MAP_H
    g = [list(r) for r in generate_empty_map()]

    def put(x, y, w, h, ch):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                for a, b in ((xx, yy), (W - 1 - xx, yy), (xx, H - 1 - yy), (W - 1 - xx, H - 1 - yy)):
                    if 0 < a < W - 1 and 0 < b < H - 1:
                        g[b][a] = ch
    for q in bushes:
        put(*q, "b")
    for q in blocks:
        put(*q, "#")
    if goal:                                  # 유준볼: 양 끝 두 줄은 골대(가운데 6칸)만 뚫림
        for y in range(1, H - 1):
            if not (_YB_ROW0 <= y <= _YB_ROW1):
                for x in (1, 2):
                    g[y][x] = g[y][W - 1 - x] = "#"
    return ["".join(r) for r in g]


_YB_ROW0, _YB_ROW1 = 9, 14
MAP_DATA_DICT = {
    "knockout": [("평지", generate_empty_map()),
                 ("기둥 광장", _mk_map([(13, 5, 2, 2), (21, 11, 1, 1)], [(7, 3, 2, 2)])),
                 ("두 갈래 길", _mk_map([(16, 7, 5, 1)], [(20, 3, 2, 2), (10, 11, 1, 1)]))],
    "gemgrab": [("평지", generate_empty_map()),
                ("보석 골짜기", _mk_map([(15, 5, 2, 4)], [(9, 10, 2, 2)])),
                ("네 모서리", _mk_map([(16, 6, 3, 1), (16, 7, 1, 2)], [(20, 3, 2, 1)]))],
    "hotzone": [("평지", generate_empty_map()),
                ("방패 언덕", _mk_map([(14, 10, 1, 2), (19, 4, 1, 2)], [(8, 6, 2, 2)])),
                ("네 기둥", _mk_map([(16, 6, 2, 1)], [(20, 3, 2, 1), (11, 11, 1, 1)]))],
    "heist": [("평지", generate_empty_map()),
              ("금고 담장", _mk_map([(8, 7, 1, 4)], [(14, 4, 2, 2)])),
              ("쌍둥이 벽", _mk_map([(13, 4, 1, 4), (21, 7, 1, 2)], [(6, 3, 2, 1)]))],
    "boss": [("평지", generate_empty_map()),
             ("투기장", _mk_map([(12, 5, 2, 2)], [(20, 3, 2, 1)])),
             ("폐허", _mk_map([(15, 6, 1, 2), (9, 9, 2, 1)], [(5, 4, 2, 2)]))],
    "yujunball": [("평지", _mk_map(goal=True)),
                  ("유준 스타디움", _mk_map([(14, 5, 2, 3)], [(9, 3, 3, 2), (20, 4, 2, 1)], goal=True)),
                  ("골문 수비", _mk_map([(9, 8, 1, 2), (18, 4, 1, 4)], [(13, 11, 2, 1)], goal=True))],
}
# V96: 모드마다 3개씩 추가 (이름, 벽, 부쉬)
_MAPS96 = {'knockout': [('번개 협곡', [(12, 8, 1, 3), (17, 4, 2, 1)], [(15, 10, 2, 1)]), ('대나무 숲', [(13, 9, 1, 1), (18, 6, 1, 1)], [(9, 4, 3, 2), (15, 8, 2, 2), (20, 3, 2, 1)]), ('모래시계', [(14, 3, 1, 2), (15, 5, 1, 1), (16, 6, 1, 1)], [(9, 10, 2, 2)])],
    'gemgrab': [('수정 동굴', [(13, 8, 1, 2), (18, 4, 2, 1)], [(9, 5, 2, 2)]), ('광산 통로', [(11, 6, 4, 1)], [(17, 3, 2, 1), (13, 10, 1, 2)]), ('보석 제단', [(16, 5, 2, 1), (10, 4, 1, 1)], [(10, 9, 2, 1), (20, 3, 2, 1)])],
    'hotzone': [('안개 습지', [(11, 5, 1, 2)], [(14, 8, 2, 3), (19, 3, 3, 1)]), ('언덕 요새', [(13, 6, 2, 1), (20, 4, 2, 1)], [(8, 10, 1, 2)]), ('긴 회랑', [(10, 8, 3, 1), (17, 4, 1, 2)], [(14, 3, 2, 1)])],
    'heist': [('지하 금고', [(9, 5, 2, 1), (14, 9, 1, 3)], [(18, 4, 2, 2)]), ('철창 통로', [(12, 6, 3, 1), (19, 9, 1, 2)], [(9, 3, 2, 1)]), ('보물 창고', [(10, 9, 1, 1), (16, 5, 2, 2)], [(12, 10, 2, 2)])],
    'boss': [('용의 둥지', [(11, 7, 1, 3), (17, 4, 2, 1)], [(7, 3, 2, 2)]), ('무너진 탑', [(13, 4, 1, 2), (10, 10, 1, 1)], [(16, 3, 2, 1)]), ('늑대 숲', [(14, 7, 1, 1)], [(9, 5, 2, 2), (17, 3, 3, 1), (10, 10, 1, 2)])],
    'yujunball': [('해변 구장', [(12, 6, 1, 2)], [(17, 4, 2, 2), (8, 10, 1, 2)]), ('핀볼 구장', [(11, 5, 1, 1), (15, 8, 1, 1), (19, 4, 1, 1)], [(8, 3, 2, 1)]), ('중앙선', [(21, 4, 1, 3), (13, 9, 1, 2)], [(16, 3, 2, 2)])]}
for _m, _l in _MAPS96.items():
    for _n, _w, _b in _l:
        MAP_DATA_DICT[_m].append((_n, _mk_map(_w, _b, goal=_m == "yujunball")))
_BS_ALL_MODES = ["knockout", "gemgrab", "hotzone", "heist", "boss", "yujunball"]
_BS_MODE_KO = {"knockout": "녹아웃", "gemgrab": "젬 그랩", "hotzone": "핫 존", "heist": "하이스트", "boss": "보스 사냥", "yujunball": "유준볼",
               "mirror3": "미러전 3판", "mirror5": "미러전 5판", "free": "자유 대결", "default": "섬멸전", "random": "랜덤"}


def pick_map(mode, rng=None):
    """(맵 이름, 맵 데이터): 평지 포함 그 모드 맵 중 하나. 온라인은 같은 시드라 양쪽이 같은 맵"""
    L = MAP_DATA_DICT.get(mode)
    if not L:
        return "평지", generate_empty_map()
    return (rng or random).choice(L)


_mp_build_prev = GridMap.build


def _mp_build(self):
    _mp_build_prev(self)
    if self.map_data is not None:
        for y, row in enumerate(self.map_data):
            for x, ch in enumerate(row):
                if ch == "b":
                    gx, gy = x + self.map_offset_x, y + self.map_offset_y
                    if 0 <= gx < MAP_W and 0 <= gy < MAP_H:
                        self.grid[gy][gx] = 0
                        self.bushes.add((gx, gy))
    self.walls = any(self.grid[y][x] == 1 for y in range(2, MAP_H - 2) for x in range(3, MAP_W - 3))      # 안쪽에 벽이 있는 맵인가


GridMap.build = _mp_build


# ======================= V95: 유준볼 (브롤볼 방식) =======================
# world.yb 하나에 모든 상태를 담아 다른 모드와 섞이지 않게 한다. 규칙:
#   공은 닿으면 자동으로 잡고, 공을 들면 슛 버튼 하나만 남아 조준한 방향으로 슛·패스 (톡 누르면 자동 조준). 2골 선승, 2분 30초 + 연장 1분(골든골, 벽 제거).
YB_TIME, YB_OT, YB_NEED = 150.0, 60.0, 2
YB_LINE = 3 * TILE                                  # 골라인 x (오른쪽은 WIDTH - YB_LINE)
YB_Y0, YB_Y1 = _YB_ROW0 * TILE, (_YB_ROW1 + 1) * TILE
YB_R, YB_V0, YB_FR = 15.0, 900.0, 950.0            # 공 반지름, 슛 속도, 마찰(초당 감속)
YB_REPICK, YB_CELEB, YB_CARRY = 0.32, 2.4, 0.80       # 재획득 딜레이, 세리머니 시간, 공 든 사람 이동속도 배율
_YB_NO = ("heist_safe", "sandbag", "bruiser_turret", "zeropang_summon", "infinity_drone")


def _yb_on(w):
    return getattr(w, "mode", "") == "yujunball"


def _yb_can(p):
    return p.archetype not in _YB_NO and not getattr(p, "is_minion", False) and not getattr(p, "is_boss", False)


def _yb_atk(team):
    return 1.0 if team == 0 else -1.0


def _yb_goal(team):
    """team 이 지키는 골대 입구 가운데"""
    return vec2(YB_LINE if team == 0 else WIDTH - YB_LINE, (YB_Y0 + YB_Y1) / 2.0)


def _yb_new():
    return {"pos": vec2(WIDTH / 2.0, HEIGHT / 2.0), "vel": vec2(0, 0), "own": None, "last": None, "lastp": None, "lockp": None, "lockt": -9.0,
            "score": {0: 0, 1: 0}, "clock": YB_TIME, "ot": False, "phase": "play", "pt": 0.0, "gteam": None, "spin": 0.0, "msg": None, "pick": -9.0}


def _yb_solid(w, x, y):
    return w.grid.blocked(int(x // TILE), int(y // TILE))


def _yb_cc(p, t):
    return (t < getattr(p, "frozen_until", 0.0) or t < getattr(p, "knockback_until", 0.0) or t < getattr(p, "spiderman_pull_until", 0.0)
            or t < getattr(p, "mp_root_until", 0.0))


def _yb_free_spot(w, q):
    """벽 속이면 가장 가까운 빈 칸 가운데로"""
    q = vec2(max(TILE * 1.5, min(WIDTH - TILE * 1.5, q.x)), max(TILE * 1.5, min(HEIGHT - TILE * 1.5, q.y)))
    if not _yb_solid(w, q.x, q.y):
        return q
    gx, gy = int(q.x // TILE), int(q.y // TILE)
    best, bd = None, 1e18
    for r in range(1, 6):
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if max(abs(dx), abs(dy)) == r and not w.grid.blocked(gx + dx, gy + dy):
                    c = w.grid.grid_to_world_center(gx + dx, gy + dy)
                    d = (c - q).length_squared()
                    if d < bd:
                        bd, best = d, c
        if best is not None:
            return vec2(best.x, best.y)
    return vec2(WIDTH / 2.0, HEIGHT / 2.0)


def _yb_drop(w, vel=None):
    yb = w.yb
    o = yb["own"]
    yb["own"] = None
    yb["pos"] = _yb_free_spot(w, yb["pos"])
    yb["vel"] = vec2(vel) if vel is not None else vec2(0, 0)
    if o is not None:
        yb["lockp"], yb["lockt"] = o, w.time + YB_REPICK


def _yb_assist(w, p, d):
    """8방향 입력을 살짝만 보정: 골문이나 앞쪽 아군이 13도 안이면 그쪽으로"""
    p0 = p.pos
    g = _yb_goal(1 - p.team)
    best, bc = None, math.cos(math.radians(13))
    for y in (g.y, g.y - 70, g.y + 70, g.y - 110, g.y + 110):
        v = vec2(g.x, y) - p0
        L = v.length()
        if 1 < L < 760 and d.dot(v / L) > bc:
            bc, best = d.dot(v / L), v / L
    if best is None:
        for q in w.players:
            if q is not p and q.alive and q.team == p.team and _yb_can(q):
                v = q.pos + q.vel * 0.3 - p0
                L = v.length()
                if 90 < L < 620 and d.dot(v / L) > bc:
                    bc, best = d.dot(v / L), v / L
    return best if best is not None else d


def _yb_shoot(w, p, d, power=1.0):
    yb = w.yb
    t = w.time
    d = d.normalize() if d.length_squared() > 1e-6 else vec2(_yb_atk(p.team), 0)
    q = p.pos + d * (p.radius + YB_R + 3)
    yb["own"] = None
    yb["pos"] = q if not _yb_solid(w, q.x + d.x * YB_R, q.y + d.y * YB_R) else _yb_free_spot(w, vec2(p.pos))
    yb["vel"] = d * (YB_V0 * power)
    yb["last"], yb["lastp"], yb["lockp"], yb["lockt"] = p.team, p, p, t + YB_REPICK
    p._yb_sk = t + YB_REPICK                                         # 찬 직후 평타·스킬이 따라 나가지 않게
    p.next_fire = max(p.next_fire, t + 0.18)
    p._fire_req = None
    p.last_move_dir = vec2(d)
    w.skill_fx.append([vec2(yb["pos"]), 0.0, 70.0, (255, 255, 255), 0.3])
    w.skill_fx.append([vec2(yb["pos"]), 0.0, 44.0, (100, 180, 255) if p.team == 0 else (255, 120, 110), 0.35])
    w.trigger_shake(7, 0.12)


# ---- 공을 들면 슛 버튼 하나만: 평타·스킬·이동기는 잠기고, 조준해서 놓으면 슛 ----
def _yb_owns(p):
    w = p.world
    yb = getattr(w, "yb", None)
    return yb is not None and _yb_on(w) and yb["own"] is p


def _yb_lock(prev, ret=None):
    def f(self, t, *a, **k):
        if _yb_owns(self) or (_yb_on(self.world) and getattr(self.world, "yb", None) is not None and t < getattr(self, "_yb_sk", -9.0)):
            return ret
        return prev(self, t, *a, **k)
    return f


Player.cast_skill_q = _yb_lock(Player.cast_skill_q, False)
Player.cast_skill_e = _yb_lock(Player.cast_skill_e, False)
Player.fire = _yb_lock(Player.fire)
Player.blink = _yb_lock(Player.blink)
Player.slide = _yb_lock(Player.slide)


def _yb_auto_dir(w, p):
    """톡 눌렀을 때: 열린 골문 > 앞쪽의 비어 있는 아군 > 이동 방향"""
    t = w.time
    foes = [e for e in w.players if e.alive and e.team != p.team and _yb_can(e) and not _yb_cc(e, t)]
    eg = _yb_goal(1 - p.team)
    reach = _yb_dist_stop(YB_V0) * 0.96
    best, bv = None, 0.2
    for oy in (0, -62, 62, -112, 112):
        g = vec2(eg.x, eg.y + oy)
        L = (g - p.pos).length()
        if L < reach and _yb_clear(w, p.pos, g, YB_R * 0.9):
            v = 1.0 - _yb_blocked_by(w, p, g, foes)
            if v > bv:
                bv, best = v, g
    if best is None:
        bv = 0.25
        for q in w.players:
            if q is not p and q.alive and q.team == p.team and _yb_can(q):
                tq = q.pos + q.vel * 0.35
                L = (tq - p.pos).length()
                if 90 < L < reach and _yb_clear(w, p.pos, tq):
                    v = 0.7 - _yb_blocked_by(w, p, tq, foes) + (tq.x - p.pos.x) * _yb_atk(p.team) / 900.0
                    if v > bv:
                        bv, best = v, tq
    if best is not None:
        return best - p.pos
    d = getattr(p, "last_move_dir", None)
    return vec2(d) if d is not None and d.length_squared() > 1e-6 and d.x * _yb_atk(p.team) > -0.5 else vec2(_yb_atk(p.team), 0)


def _yb_human_shot(w, p, code):
    """수동 슛. 코드 1 = 자동, 2~255 = 조준한 방향 그대로 (보정 없음 → 보이는 길 그대로 날아감)"""
    yb = w.yb
    if yb["phase"] != "play" or w.time - yb["pick"] < 0.05:
        return
    if code == 1:
        d = _yb_auto_dir(w, p)
    else:
        x, y = TOUCHUI.code_dir(code)
        d = vec2(x, y)
    _yb_shoot(w, p, d)


def _yb_trace(w, p, d, dt=1.0 / 60.0):
    """이 방향으로 차면 공이 실제로 지나갈 길 (튕김·감속 포함). 반환 (점들, 'goal'|'foe'|'mate'|'stop', 걸린 사람)"""
    d = d.normalize() if d.length_squared() > 1e-6 else vec2(1, 0)
    q = p.pos + d * (p.radius + YB_R + 3)
    if _yb_solid(w, q.x + d.x * YB_R, q.y + d.y * YB_R):
        q = _yb_free_spot(w, vec2(p.pos))
    fake = _YbSim(w, q, d * YB_V0, p.team)
    pts = [vec2(q)]
    for i in range(int(YB_V0 / YB_FR * 60) + 4):
        _yb_fly(fake, dt)
        b = fake.yb["pos"]
        if fake.goal is not None:
            pts.append(vec2(b))
            return pts, "goal", None
        pts.append(vec2(b))
        if fake.yb["vel"].length_squared() < 4:
            break
        for e in w.players:
            if e is not p and e.alive and _yb_can(e) and (e.pos + e.vel * (i * dt * 0.5) - b).length() <= e.radius + YB_R + 5 and not _yb_cc(e, w.time):
                return pts, "mate" if e.team == p.team else "foe", e
    return pts, "stop", None


class _YbSim:
    """공만 따로 굴려 보는 가짜 세계 (_yb_fly 를 그대로 씀)"""
    __slots__ = ("grid", "yb", "goal", "mode", "time")

    def __init__(self, w, pos, vel, team):
        self.grid, self.goal, self.mode, self.time = w.grid, None, "yujunball", w.time
        self.yb = {"pos": vec2(pos), "vel": vec2(vel), "last": team, "spin": 0.0}


# ---- 스폰·부활 ----
_yb_spawn_prev = World.spawn_for_team


def _yb_spawn(self, team):
    if not _yb_on(self):
        return _yb_spawn_prev(self, team)
    return self.grid.grid_to_world_center(6 if team == 0 else MAP_W - 7, MAP_H // 2 - (self.round + team) % 2)


World.spawn_for_team = _yb_spawn


def _yb_place(w):
    """전원 본진 복귀 (팀마다 위아래로 벌려 세움)"""
    for tm in (0, 1):
        L = [p for p in w.players if p.team == tm and _yb_can(p)]
        for i, p in enumerate(L):
            q = w.spawn_for_team(tm)
            if len(L) > 1:
                q = vec2(q.x, q.y + (0, -170, 170, -90, 90)[i % 5])
            p.pos = _yb_free_spot(w, q)
            p.vel = vec2(0, 0)
            if hasattr(p, "path"):
                p.path = []
            if hasattr(p, "last_pos_for_stuck"):
                p.last_pos_for_stuck = p.pos.copy()


def _yb_kickoff(w):
    """골 다음: 공 가운데, 전원 복귀·회복. 점수와 시간은 그대로"""
    yb = w.yb
    keep, tir, rem = yb, w.time_in_round, w.remaining
    w.reset_round_state()
    w.yb, w.time_in_round, w.remaining = keep, tir, rem
    t = w.time
    for p in w.players:
        if not _yb_can(p):
            continue
        if not p.alive and not w.is_competitive:
            p.alive = True
        if p.alive:
            p.hp = p.max_hp
            p.frozen_until = p.knockback_until = p.slow_until = 0.0
            p.shield_until = max(getattr(p, "shield_until", 0.0), t + 1.2)
        elif w.is_competitive:
            p.kof_respawn_at = t
    _yb_place(w)
    n = _yb_new()
    for k in ("pos", "vel", "own", "last", "lastp", "lockp", "lockt", "phase", "pt", "gteam", "msg"):
        yb[k] = n[k]


def _yb_score(w, team):
    yb = w.yb
    yb["score"][team] += 1
    w.rounds_won[team] = yb["score"][team]
    yb["phase"], yb["pt"], yb["gteam"], yb["own"], yb["vel"] = "goal", YB_CELEB, team, None, vec2(0, 0)
    yb["msg"] = ("GOAL!", (110, 190, 255) if team == 0 else (255, 120, 110), w.time)
    g = _yb_goal(1 - team)
    for i in range(4):
        w.skill_fx.append([vec2(g), 0.0, 90.0 + 60 * i, (255, 230, 120) if i % 2 else yb["msg"][1], 0.7 + 0.15 * i])
    w.trigger_shake(16, 0.4)
    if yb["ot"] or yb["score"][team] >= YB_NEED:
        yb["phase"] = "final"
    for p in w.players:                              # 세리머니 동안은 서로 못 죽임
        if p.alive:
            p.shield_until = max(getattr(p, "shield_until", 0.0), w.time + YB_CELEB + 0.3)


def _yb_finish(w, team):
    yb = w.yb
    yb["phase"] = "over"
    w.round_winner = team
    w.match_winner = team
    w.state = "match_over"
    w.round_end_time = w.time


def _yb_clear_walls(w):
    """연장전: 테두리와 골대 틀만 남기고 안쪽 벽·엄폐물을 전부 없앰"""
    g = w.grid
    n = 0
    for y in range(1, MAP_H - 1):
        for x in range(3, MAP_W - 3):
            if g.grid[y][x] == 1:
                g.grid[y][x] = 0
                n += 1
                if n <= 26:
                    w.skill_fx.append([g.grid_to_world_center(x, y), 0.0, 40.0, (210, 220, 240), 0.5])
    g.covers = set()
    g._yb_clr = True
    g.walls = False
    if n:
        g._bake()
    for p in w.players:
        if hasattr(p, "path"):
            p.path = []


def _yb_step(w, dt):
    yb = w.yb
    t = w.time
    if w.state != "playing":
        return
    if yb["ot"] and not getattr(w.grid, "_yb_clr", False):
        _yb_clear_walls(w)
    if not w.is_competitive:                          # 3대3: 죽으면 5초 뒤 자기 골대 근처에서 부활
        for p in w.players:
            if not p.alive and _yb_can(p) and t >= getattr(p, "respawn_at", 0.0):
                p.alive, p.hp = True, p.max_hp
                p.pos = _yb_free_spot(w, w.spawn_for_team(p.team))
                p.frozen_until = p.knockback_until = 0.0
                p.shield_until = t + 2.0
                w.skill_fx.append([p.pos.copy(), 0.0, 60.0, (255, 255, 255), 0.5])
    if yb["phase"] in ("goal", "final"):
        yb["pt"] -= dt
        if yb["pt"] <= 0:
            if yb["phase"] == "final":
                _yb_finish(w, yb["gteam"])
            else:
                _yb_kickoff(w)
        return
    if yb["phase"] != "play":
        return
    # ---- 시계 ----
    yb["clock"] -= dt
    if yb["clock"] <= 0:
        s = yb["score"]
        if s[0] != s[1]:
            return _yb_finish(w, 0 if s[0] > s[1] else 1)
        if not yb["ot"]:
            yb["ot"], yb["clock"] = True, YB_OT
            yb["msg"] = ("연장전! 먼저 넣으면 승리", (255, 215, 90), t)
            _yb_clear_walls(w)
        else:
            return _yb_finish(w, -1)
    # ---- 소유 중 ----
    o = yb["own"]
    for p in w.players:
        p._yb_sp = YB_CARRY if p is o else 1.0
    if o is not None and (not o.alive or o not in w.players or _yb_cc(o, t)):
        _yb_drop(w)
        o = None
    if o is not None:
        d = getattr(o, "last_move_dir", None)
        d = d.normalize() if d is not None and d.length_squared() > 1e-6 else vec2(_yb_atk(o.team), 0)
        q = o.pos + d * (o.radius + YB_R * 0.5)
        if _yb_solid(w, q.x, q.y):
            q = vec2(o.pos)
        yb["spin"] += (q - yb["pos"]).length() * 0.02
        yb["pos"], yb["vel"], yb["last"], yb["lastp"] = q, vec2(0, 0), o.team, o
        _yb_line(w, carried=True)
    else:
        _yb_fly(w, dt)
        if yb["phase"] == "play":
            _yb_pickup(w)
    for p in w.players:
        if p.alive and _yb_can(p) and (not p.is_human or getattr(p, "net_ai", False)):
            _yb_ai_act(w, p)


def _yb_line(w, carried=False):
    """골라인 판정. 자기 팀이 마지막에 만진 공은 자기 골대에 안 들어가고 튕겨 나옴"""
    yb = w.yb
    x, y = yb["pos"].x, yb["pos"].y
    if YB_LINE < x < WIDTH - YB_LINE:
        return False
    side = 0 if x <= YB_LINE else 1                    # 이 골대를 지키는 팀
    if yb["last"] == side:                             # 자책골 방지
        s = 1.0 if side == 0 else -1.0
        yb["pos"] = vec2(YB_LINE + YB_R + 1 if side == 0 else WIDTH - YB_LINE - YB_R - 1, y)
        if not carried:
            yb["vel"] = vec2(abs(yb["vel"].x) * 0.62 * s, yb["vel"].y * 0.8)
        return False
    if YB_Y0 - 2 <= y <= YB_Y1 + 2:
        if type(w) is _YbSim:
            w.goal = 1 - side
            return True
        _yb_score(w, 1 - side)
        return True
    return False


def _yb_fly(w, dt):
    """굴러가는 공: 마찰로 감속, 벽에 입사각=반사각으로 튕김(속도 20% 감소), 벽에 끼면 밖으로 밀어냄"""
    yb = w.yb
    v = yb["vel"]
    s = v.length()
    if s < 1.0:
        yb["vel"] = vec2(0, 0)
        if _yb_solid(w, yb["pos"].x, yb["pos"].y):
            yb["pos"] = _yb_free_spot(w, yb["pos"])
        return
    s2 = max(0.0, s - YB_FR * dt)
    v = v * (s2 / s)
    x, y, vx, vy = yb["pos"].x, yb["pos"].y, v.x, v.y
    n = max(1, int(math.ceil(s2 * dt / 9.0)))
    h = dt / n
    r, k = YB_R, YB_R * 0.7
    yb["spin"] += s2 * dt * 0.02
    for _ in range(n):
        nx = x + vx * h
        if vx:
            sg = 1.0 if vx > 0 else -1.0
            fx = nx + sg * r
            if _yb_solid(w, fx, y) or _yb_solid(w, fx, y - k) or _yb_solid(w, fx, y + k):
                e = int(fx // TILE)
                nx = (e * TILE - r - 0.5) if sg > 0 else ((e + 1) * TILE + r + 0.5)
                vx, vy = -vx * 0.8, vy * 0.94
        x = nx
        ny = y + vy * h
        if vy:
            sg = 1.0 if vy > 0 else -1.0
            fy = ny + sg * r
            if _yb_solid(w, x, fy) or _yb_solid(w, x - k, fy) or _yb_solid(w, x + k, fy):
                e = int(fy // TILE)
                ny = (e * TILE - r - 0.5) if sg > 0 else ((e + 1) * TILE + r + 0.5)
                vx, vy = vx * 0.94, -vy * 0.8
        y = ny
        yb["pos"], yb["vel"] = vec2(x, y), vec2(vx, vy)
        if _yb_solid(w, x, y):
            yb["pos"] = _yb_free_spot(w, yb["pos"])
            x, y = yb["pos"].x, yb["pos"].y
        if _yb_line(w):
            return
        x, y, vx, vy = yb["pos"].x, yb["pos"].y, yb["vel"].x, yb["vel"].y


def _yb_pickup(w):
    """닿은 사람 중 공에 제일 가까운 사람이 가져감"""
    yb = w.yb
    t = w.time
    best, bd = None, 1e18
    for p in w.players:
        if not p.alive or not _yb_can(p) or _yb_cc(p, t) or (p is yb["lockp"] and t < yb["lockt"]):
            continue
        d = (p.pos - yb["pos"]).length()
        if d <= p.radius + YB_R + 5 and d < bd:
            bd, best = d, p
    if best is not None:
        yb["own"], yb["vel"], yb["last"], yb["lastp"], yb["pick"] = best, vec2(0, 0), best.team, best, t
        w.skill_fx.append([vec2(yb["pos"]), 0.0, 40.0, (110, 190, 255) if best.team == 0 else (255, 130, 120), 0.25])


_yb_up_prev = World.update


def _yb_update(self, dt):
    if not _yb_on(self):
        return _yb_up_prev(self, dt)
    if getattr(self, "yb", None) is None:
        self.yb = _yb_new()
        self.gas_start = self.gas_radius = 99999.0
        _yb_place(self)
    t0 = self.time
    r = _yb_up_prev(self, dt)
    _yb_step(self, max(0.0, self.time - t0))
    if self.state == "playing":
        self.remaining = max(0.0, self.yb["clock"])
    return r


World.update = _yb_update
_yb_reset_prev = World.reset_round_state


def _yb_reset(self):
    _yb_reset_prev(self)
    self.yb = None


World.reset_round_state = _yb_reset
_yb_cre_prev = World.check_round_end


def _yb_check_round_end(self):
    if _yb_on(self):
        return                                      # 승패는 _yb_step 이 전담 (전멸해도 경기는 계속)
    return _yb_cre_prev(self)


World.check_round_end = _yb_check_round_end


# ---- AI ----
def _yb_clear(w, a, b, r=YB_R):
    """a→b 로 공이 벽에 안 걸리고 가는가"""
    d = b - a
    L = d.length()
    if L < 1:
        return True
    n = max(1, int(L / 15.0))
    ox, oy = -d.y / L * r, d.x / L * r
    for i in range(1, n + 1):
        x, y = a.x + d.x * i / n, a.y + d.y * i / n
        if _yb_solid(w, x + ox, y + oy) or _yb_solid(w, x - ox, y - oy):
            return False
    return True


def _yb_blocked_by(w, p, tgt, foes):
    """상대가 공 길을 막을 수 있는 정도 (0 = 완전히 열림)"""
    a = p.pos
    d = tgt - a
    L = d.length() or 1.0
    n = d / L
    worst = 0.0
    for f in foes:
        v = f.pos - a
        al = v.dot(n)
        if al < 8 or al > L + 10:
            continue
        side = abs(v.x * -n.y + v.y * n.x)
        reach = f.radius + YB_R + float(getattr(f, "speed", 220)) * (al / (YB_V0 * 0.8)) * 0.55
        if side < reach:
            worst = max(worst, 1.0 - side / reach * 0.8)
    return worst


def _yb_dist_stop(v):
    return v * v / (2.0 * YB_FR)


def _yb_ball_at(yb, s):
    v = yb["vel"]
    sp = v.length()
    if sp < 1:
        return yb["pos"]
    s = min(s, sp / YB_FR)
    return yb["pos"] + v * (s - YB_FR * s * s / (2.0 * sp))


def _yb_ai_act(w, p):
    """AI 가 공을 들었을 때: 골이 열려 있으면 바로 슛, 위험하면 아군에게 패스, 혼자면 앞으로 걷어내기. 자기 골대 쪽으로는 절대 안 참"""
    yb = w.yb
    t = w.time
    if yb["own"] is not p or t < getattr(p, "_yb_ai_t", 0.0) or t - yb["pick"] < 0.16:
        return
    p._yb_ai_t = t + 0.07
    atk = _yb_atk(p.team)
    eg = _yb_goal(1 - p.team)
    foes = [e for e in w.players if e.alive and e.team != p.team and _yb_can(e) and not _yb_cc(e, t)]
    held = t - yb["pick"]
    reach = _yb_dist_stop(YB_V0) * 0.93
    best, bv = None, 0.0
    for oy in (0, -62, 62, -112, 112):
        g = vec2(eg.x + atk * 26, eg.y + oy)
        L = (g - p.pos).length()
        if L > reach or not _yb_clear(w, p.pos, g, YB_R * 0.9):
            continue
        bl = _yb_blocked_by(w, p, g, foes)
        v = 1.15 - L / 900.0 - bl * 1.1 - abs(oy) * 0.0006 + min(0.35, held * 0.06)
        if v > bv:
            bv, best = v, g
    if best is not None and (bv > 0.42 or (best - p.pos).length() < 210):
        return _yb_shoot(w, p, best - p.pos)
    if _ai3_k(p, '_ai6_yb') and abs(eg.x - p.pos.x) < reach + 40:            # 바로 넣을 길이 없으면 벽에 튕겨 넣는 길을 찾음
        if t >= getattr(p, "_yb_bk", 0.0):
            p._yb_bk = t + 0.22
            base = math.atan2(eg.y - p.pos.y, eg.x - p.pos.x)
            for a in (0.0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 1.2, -1.2):
                a += random.uniform(-0.12, 0.12)
                d = vec2(math.cos(base + a), math.sin(base + a))
                if _yb_trace(w, p, d, 1.0 / 30.0)[1] == "goal":
                    return _yb_shoot(w, p, d)
    mk = float(_ai3_k(p, '_ai6_yk') or 0.0)
    if mk and held > 0.12 and t >= getattr(p, "_yb_kk", 0.0) and (eg.x - p.pos.x) * atk > reach * 0.8:      # 차 놓고 달리기: 공이 멈출 자리에 내가 먼저 가면 드리블보다 두 배 빠름
        p._yb_kk = t + 0.2
        base = math.atan2(eg.y - p.pos.y, eg.x - p.pos.x)
        allf = [e for e in w.players if e.alive and e.team != p.team and _yb_can(e)]
        bk, bs = None, 0.0
        for a in (0.0, 0.35, -0.35, 0.7, -0.7):
            d = vec2(math.cos(base + a), math.sin(base + a))
            pts, res, who = _yb_trace(w, p, d, 1.0 / 30.0)
            if res == "foe":
                continue
            q = pts[-1]
            gain = (q.x - p.pos.x) * atk
            tm = min(((q - m.pos).length() / max(80.0, m.speed) for m in w.players if m.alive and m.team == p.team and _yb_can(m)), default=9.0)
            tf = min(((q - e.pos).length() / max(80.0, e.speed) for e in allf), default=9.0)
            if gain > 190 and tm + 0.35 * mk < tf:
                v = gain / 400.0 + min(1.0, tf - tm) * 0.3 - abs(q.y - eg.y) / 1200.0
                if v > bs:
                    bs, bk = v, d
        if bk is not None:
            return _yb_shoot(w, p, bk)
    near = min(((e.pos - p.pos).length() for e in foes), default=9999.0)
    danger = near < 135 or p.hp < p.max_hp * 0.3 and near < 300
    ahead = _ai3_k(p, '_ai6_yb') and held > 0.45 and abs(eg.x - p.pos.x) > reach      # 앞에 빈 아군이 있으면 쫓기기 전에 미리 패스
    if (danger and held > 0.3) or ahead:
        mates = [q for q in w.players if q is not p and q.alive and q.team == p.team and _yb_can(q) and not _yb_cc(q, t)]
        bq, bs = None, 0.25
        for q in mates:
            tq = q.pos + q.vel * 0.35
            d = tq - p.pos
            L = d.length()
            if not 110 < L < reach or d.x * atk < -90 or not _yb_clear(w, p.pos, tq):
                continue
            op = min(((e.pos - q.pos).length() for e in foes), default=600.0)
            v = min(1.0, op / 320.0) * 0.6 + max(-0.2, min(0.5, d.x * atk / 500.0)) - _yb_blocked_by(w, p, tq, foes) * 0.8
            if ahead and not danger:
                v -= 0.0 if d.x * atk > 160 and op > 260 else 9.0
            if v > bs:
                bs, bq = v, tq
        if bq is not None:
            L = (bq - p.pos).length()
            return _yb_shoot(w, p, bq - p.pos, min(1.0, (math.sqrt(2.0 * YB_FR * L) + 190.0) / YB_V0))
        if not mates and p.hp < p.max_hp * 0.22 and near < 170:             # 혼자 죽기 직전: 빈 앞쪽으로 걷어냄
            bd, bs = None, -9.0
            for a in (0.0, 0.5, -0.5, 0.95, -0.95):
                d = vec2(math.cos(a) * atk, math.sin(a))
                g = p.pos + d * 420
                if not _yb_clear(w, p.pos, p.pos + d * 200):
                    continue
                v = min(((e.pos - g).length() for e in foes), default=500.0) / 500.0 + d.x * atk * 0.3
                if v > bs:
                    bs, bd = v, d
            if bd is not None:
                return _yb_shoot(w, p, bd, 0.9)


def _yb_stake(p):
    """유준볼에서 지금 얼마나 급한가: 상대가 우리 골대 가까이 공을 들고 있을수록 맞더라도 막으러 감"""
    yb = p.world.yb
    o = yb["own"]
    if o is None:
        d = (yb["pos"] - p.pos).length()
        return 0.75 if d < 420 else 0.5
    if o is p:
        return 0.55 if p.hp > p.max_hp * 0.3 else 0.35
    if o.team != p.team:
        return 1.0 if (o.pos - _yb_goal(p.team)).length() < 700 else 0.7
    return 0.2


def _yb_ai_goal(p):
    """(가야 할 곳, 그쪽으로 가는 비중) — 우선순위: 드리블 > 아군 지원 > 압박·수비 > 공 줍기"""
    w = p.world
    yb = w.yb
    t = w.time
    atk = _yb_atk(p.team)
    eg, mg = _yb_goal(1 - p.team), _yb_goal(p.team)
    own = yb["own"]
    mates = [q for q in w.players if q.team == p.team and q.alive and _yb_can(q)]
    foes = [q for q in w.players if q.team != p.team and q.alive and _yb_can(q)]
    b = yb["pos"]
    if yb["phase"] != "play":
        return w.spawn_for_team(p.team), 0.5
    if own is p:                                                   # 1) 드리블: 상대 골대 쪽에서 적이 적은 길
        best, bs = eg, -1e9
        for a in (0.0, 0.45, -0.45, 0.9, -0.9, 1.3, -1.3):
            base = math.atan2(eg.y - p.pos.y, eg.x - p.pos.x)
            d = vec2(math.cos(base + a), math.sin(base + a))
            q = p.pos + d * 210
            if not _yb_clear(w, p.pos, p.pos + d * 130, 18):
                continue
            op = min(((e.pos - q).length() for e in foes), default=600.0)
            v = -abs(a) * 0.55 + min(1.0, op / 300.0) * 0.8 - (eg - q).length() / 1400.0
            if v > bs:
                bs, best = v, q
        return best, 0.93
    if own is not None and own.team == p.team:                     # 2) 아군이 공을 듦: 앞쪽 옆으로 벌려 패스 길 만들기
        L = sorted((q for q in mates if q is not own), key=lambda q: q.pos.y)
        i = L.index(p) if p in L else 0
        side = -1 if (i == 0 and len(L) > 1) or (len(L) == 1 and own.pos.y > HEIGHT / 2) else 1
        q = vec2(own.pos.x + atk * 200, own.pos.y + side * 210)
        return _yb_free_spot(w, vec2(max(YB_LINE + 60, min(WIDTH - YB_LINE - 60, q.x)), max(90, min(HEIGHT - 90, q.y)))), 0.62
    order = sorted(mates, key=lambda q: (q.pos - b).length_squared())
    rank = order.index(p) if p in order else 0
    if own is not None:                                            # 3) 상대가 공을 듦
        if rank == 0:
            v = mg - own.pos
            D = v.length() or 1.0
            if len(mates) == 1 or D < 640:                          # 슛 길목에 서면서 압박 (뒤처졌으면 앞질러서 막음)
                ahead = (p.pos - own.pos).dot(v / D)
                k = 105.0 if ahead > 25 else 230.0
                return own.pos + own.vel * 0.25 + v / D * min(k, D * 0.55), 0.95
            return own.pos + own.vel * 0.25, 0.86
        v = b - mg
        D = v.length() or 1.0
        if rank == len(order) - 1:                                  # 최소 1명은 골대와 공 사이: 공에 다가가 슛 각을 좁힘
            return b - v / D * max(115.0, min(D - 50.0, D * 0.45)), 0.9
        return b + (mg - b) / max(1.0, (mg - b).length()) * 220 + vec2(0, 120 if p.pos.y > b.y else -120), 0.6
    t0, q = _yb_eta(p, yb)                                          # 4) 바닥의 공: 굴러가는 길에서 제일 먼저 만나는 사람이 감
    etas = {id(m): (_yb_eta(m, yb)[0] if m is not p else t0) for m in mates}
    rank = sum(1 for m in mates if etas[id(m)] < t0 - 1e-6)
    if (yb["vel"].x * atk < -200) and yb["last"] != p.team:         # 우리 골대로 날아오는 슛: 막을 수 있으면 누구든 막음
        ty = (YB_LINE - b.x if p.team == 0 else WIDTH - YB_LINE - b.x) / (yb["vel"].x or 1.0)
        if 0 < ty < 1.2 and t0 < ty * 1.35 + 0.05:
            return q, 0.98
    if rank == 0:
        return q, 0.95
    en = min(((e.pos - b).length() for e in foes), default=9999.0)
    if en < min(((m.pos - b).length() for m in mates), default=9999.0) and rank == len(mates) - 1:
        v = b - mg
        return mg + v * 0.45, 0.8
    return _yb_free_spot(w, vec2(b.x + atk * 150, b.y + (170 if p.pos.y > b.y else -170))), 0.6


def _yb_eta(p, yb):
    """굴러가는 공을 제일 빨리 만나는 (시간, 지점)"""
    sp = max(120.0, float(getattr(p, "speed", 220)))
    r = p.radius + YB_R + 3
    q = yb["pos"]
    for s in (0.0, 0.08, 0.16, 0.25, 0.35, 0.5, 0.7, 0.95, 1.3):
        q = _yb_ball_at(yb, s)
        d = (q - p.pos).length()
        if d <= sp * s + r:
            return s, q
    return 1.3 + max(0.0, (q - p.pos).length() - r - sp * 1.3) / sp, q


_yb_move_prev = Player.move


def _yb_move(self, dt, grid, input_vec):
    w = self.world
    if _yb_on(w) and getattr(w, "yb", None) is not None and self.alive and (not self.is_human or getattr(self, "net_ai", False)) and _yb_can(self) \
            and w.time >= getattr(self, "frozen_until", 0.0):
        try:
            c = getattr(self, "_yb_gc", None)
            if c is None or w.time >= c[0]:
                g, k = _yb_ai_goal(self)
                g = _bs_obj_waypoint(self, g) if getattr(w.grid, "walls", False) else g
                c = self._yb_gc = (w.time + 0.07, g, k)
            v = c[1] - self.pos
            L = v.length()
            mv = vec2(input_vec[0], input_vec[1]) if input_vec is not None else vec2(0, 0)
            m = mv.normalize() * (1.0 - c[2]) if mv.length_squared() > 1e-6 else vec2(0, 0)
            input_vec = m if L < 12 else m + v / L * c[2]
        except Exception:
            pass
    return _yb_move_prev(self, dt, grid, input_vec)


Player.move = _yb_move


# ---- 화면 ----
_YB_SPR = {}


def _yb_ball_sprite(k):
    s = _YB_SPR.get(k)
    if s is None:
        R = 17
        S = 3
        b = pygame.Surface((R * 2 * S + 6, R * 2 * S + 6), pygame.SRCALPHA)
        c = R * S + 3
        pygame.draw.circle(b, (28, 30, 44), (c, c), R * S + 2)
        pygame.draw.circle(b, (236, 240, 250), (c, c), R * S - 2)
        a0 = k / 12.0 * math.tau
        for i in range(6):
            a = a0 + i * math.tau / 5
            rr = 0 if i == 5 else R * S * 0.72
            px, py = c + math.cos(a) * rr, c + math.sin(a) * rr
            q = R * S * (0.30 if i == 5 else 0.24)
            pygame.draw.polygon(b, (38, 42, 60), [(px + math.cos(a + j * math.tau / 5) * q, py + math.sin(a + j * math.tau / 5) * q) for j in range(5)])
        sh = pygame.Surface(b.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(sh, (0, 0, 0, 70), (c + 10, c + 16), R * S)
        pygame.draw.circle(sh, (0, 0, 0, 0), (c - 8, c - 12), R * S)
        b.blit(sh, (0, 0))
        pygame.draw.ellipse(b, (255, 255, 255, 230), (c - R * S * 0.55, c - R * S * 0.72, R * S * 0.6, R * S * 0.36))
        s = _YB_SPR[k] = pygame.transform.smoothscale(b, (R * 2 + 2, R * 2 + 2))
    return s


def _yb_draw_field(w):
    yb = w.yb
    sc, t = w.screen, w.time
    f = _YB_SPR.get("field")
    if f is None:
        f = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(f, (255, 255, 255, 46), (WIDTH // 2, TILE), (WIDTH // 2, HEIGHT - TILE), 5)
        pygame.draw.circle(f, (255, 255, 255, 46), (WIDTH // 2, HEIGHT // 2), 150, 5)
        pygame.draw.circle(f, (255, 255, 255, 60), (WIDTH // 2, HEIGHT // 2), 10)
        for tm, col in ((0, (90, 170, 255)), (1, (255, 105, 95))):
            x0 = TILE if tm == 0 else WIDTH - YB_LINE
            w_ = YB_LINE - TILE
            pygame.draw.rect(f, col + (44,), (x0, YB_Y0, w_, YB_Y1 - YB_Y0))
            for i in range(0, w_ + 1, 15):
                pygame.draw.line(f, (255, 255, 255, 60), (x0 + i, YB_Y0), (x0 + i, YB_Y1), 1)
            for j in range(0, YB_Y1 - YB_Y0 + 1, 15):
                pygame.draw.line(f, (255, 255, 255, 60), (x0, YB_Y0 + j), (x0 + w_, YB_Y0 + j), 1)
            lx = YB_LINE if tm == 0 else WIDTH - YB_LINE
            pygame.draw.line(f, col + (255,), (lx, YB_Y0), (lx, YB_Y1), 7)
            for yy in (YB_Y0, YB_Y1):
                pygame.draw.circle(f, (20, 24, 40, 255), (lx, yy + 4), 13)
                pygame.draw.circle(f, (245, 248, 255, 255), (lx, yy), 12)
                pygame.draw.circle(f, col + (255,), (lx, yy), 7)
            bx = pygame.Rect(YB_LINE if tm == 0 else WIDTH - YB_LINE - 215, HEIGHT // 2 - 250, 215, 500)
            pygame.draw.rect(f, (255, 255, 255, 34), bx, 4)
        _YB_SPR["field"] = f
    sc.blit(f, (0, 0))
    p = yb["pos"]
    x, y = int(p.x), int(p.y)
    o = yb["own"]
    v = yb["vel"].length()
    if v > 220:
        n = yb["vel"] / v
        for i in range(5, 0, -1):
            q = p - n * (i * 13)
            pygame.draw.circle(sc, (255, 255, 255) if yb["last"] is None else (150, 205, 255) if yb["last"] == 0 else (255, 170, 160), (int(q.x), int(q.y)), max(2, 13 - i * 2))
    col = (255, 236, 130) if o is None else (90, 175, 255) if o.team == 0 else (255, 110, 100)
    k = 0.5 + 0.5 * math.sin(t * 6)
    pygame.draw.circle(sc, (0, 0, 0), (x, y + 6), 19)
    pygame.draw.circle(sc, col, (x, y), int(24 + 5 * k), 4)
    if o is not None:
        pygame.draw.circle(sc, col, (int(o.pos.x), int(o.pos.y)), int(o.radius + 13 + 3 * k), 3)
    s = _yb_ball_sprite(int(yb["spin"] * 2) % 12)
    sc.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))
    me = w._find_me()


def _yb_aim_guide(w):
    """내가 공을 들고 조준 중일 때: 튕김까지 포함한 실제 공 길과 결과"""
    yb = w.yb
    me = w._find_me()
    if me is None or yb["own"] is not me or yb["phase"] != "play":
        return
    code = TOUCHUI.aim_preview((me.pos.x, me.pos.y))
    aiming = bool(code)
    if aiming:
        x, y = TOUCHUI.code_dir(code)
        d = vec2(x, y)
    if aiming:
        pts, res, who = _yb_trace(w, me, d)
    else:                                             # 조준 전의 옅은 안내선은 0.1초마다만 다시 계산
        c = w.__dict__.get("_yb_gc2")
        if c is None or not c[0] <= w.time < c[0] + 0.1:
            c = w._yb_gc2 = (w.time, _yb_trace(w, me, _yb_auto_dir(w, me), 1.0 / 30.0), vec2(me.pos))
        pts, res, who = c[1]
        off = me.pos - c[2]
        pts = [q + off for q in pts]
    sc = w.screen
    col = {"goal": (120, 255, 140), "foe": (255, 95, 85), "mate": (110, 195, 255), "stop": (255, 255, 255)}[res]
    step = 3
    n = len(pts)
    for i in range(1, n, step):
        q = pts[i]
        r = max(2, int((9 if aiming else 5) * (1.0 - 0.55 * i / n)))
        pygame.draw.circle(sc, (12, 14, 30), (int(q.x), int(q.y)), r + 2)
        pygame.draw.circle(sc, col, (int(q.x), int(q.y)), r)
    if not aiming:
        return
    e = pts[-1]
    pygame.draw.circle(sc, (12, 14, 30), (int(e.x), int(e.y)), int(YB_R) + 6, 7)
    pygame.draw.circle(sc, col, (int(e.x), int(e.y)), int(YB_R) + 4, 3)
    if who is not None:
        pygame.draw.circle(sc, col, (int(who.pos.x), int(who.pos.y)), int(who.radius) + 12, 4)
    txt = {"goal": "골!", "foe": "막힘", "mate": "패스", "stop": ""}[res]
    if txt:
        ts = _ui_font_big(30).render(txt, True, col)
        bx = max(4, min(WIDTH - ts.get_width() - 24, int(e.x) - ts.get_width() // 2 - 10))
        by = int(e.y) - 66 if e.y > 200 else int(e.y) + 30
        pygame.draw.rect(sc, (20, 18, 44), (bx, by, ts.get_width() + 20, ts.get_height() + 6), border_radius=12)
        sc.blit(ts, (bx + 10, by + 3))


_yb_fx_prev = World.draw_skill_fx


def _yb_draw_fx(self):
    if _yb_on(self) and getattr(self, "yb", None) is not None:
        try:
            _yb_draw_field(self)
        except Exception:
            pass
    return _yb_fx_prev(self)


World.draw_skill_fx = _yb_draw_fx
_yb_mark_prev = World._draw_markers


def _yb_markers(self):
    _yb_mark_prev(self)
    if not _yb_on(self) or getattr(self, "yb", None) is None:
        return
    r, Z = self._cam_rect, self.CAM_ZOOM                              # 공이 화면 밖이면 가장자리에 방향 표시
    p = self.yb["pos"]
    sx, sy = (p.x - r.x) * Z, (p.y - r.y) * Z
    if 0 <= sx <= WIDTH and 0 <= sy <= HEIGHT:
        return
    cx, cy = WIDTH / 2.0, HEIGHT / 2.0
    dx, dy = sx - cx, sy - cy
    k = min((WIDTH / 2.0 - 90) / max(1e-3, abs(dx)), (HEIGHT / 2.0 - 150) / max(1e-3, abs(dy)))
    ex, ey = int(cx + dx * k), int(cy + dy * k)
    o = self.yb["own"]
    pygame.draw.circle(self.screen, (12, 16, 32), (ex, ey), 34)
    pygame.draw.circle(self.screen, (255, 236, 130) if o is None else (90, 175, 255) if o.team == 0 else (255, 110, 100), (ex, ey), 34, 5)
    s = _yb_ball_sprite(0)
    self.screen.blit(s, (ex - s.get_width() // 2, ey - s.get_height() // 2))
    a = math.atan2(dy, dx)
    pygame.draw.polygon(self.screen, (255, 255, 255), [(ex + math.cos(a) * 56, ey + math.sin(a) * 56), (ex + math.cos(a + 0.35) * 40, ey + math.sin(a + 0.35) * 40), (ex + math.cos(a - 0.35) * 40, ey + math.sin(a - 0.35) * 40)])


World._draw_markers = _yb_markers
_yb_sync_prev = World._touch_sync


def _yb_touch_sync(self):
    _yb_sync_prev(self)
    if not _yb_on(self) or getattr(self, "yb", None) is None:
        return
    me = self._find_me()
    if me is not None and self.yb["own"] is me:
        TOUCHUI.HINT = {}


World._touch_sync = _yb_touch_sync
_yb_pl_prev = World.draw_players


def _yb_draw_players(self):
    on = _yb_on(self) and getattr(self, "yb", None) is not None
    TOUCHUI.ball_mode(on and self.state == "playing" and self.yb["own"] is not None and self.yb["own"] is self._find_me())
    r = _yb_pl_prev(self)
    if on:
        try:
            _yb_aim_guide(self)
        except Exception:
            pass
    return r


World.draw_players = _yb_draw_players
_yb_hud_prev = _bs_top_hud


def _bs_top_hud(self, teams, team_color):
    r = _yb_hud_prev(self, teams, team_color)
    yb = getattr(self, "yb", None)
    if not _yb_on(self) or yb is None:
        return r
    k = 1.45 if TOUCHUI.ANDROID else 1.0
    cx = WIDTH // 2
    gap = int(75 * k) + 14
    bw, bh = int(118 * k), int(46 * k)
    for tm in (0, 1):                                                 # 0 : 1 큰 점수판
        x = cx - gap - bw if tm == 0 else cx + gap
        self.screen.blit(_bs_panel(bw, bh, (14, 18, 32), 220, team_color[tm]), (x, 8))
        for i in range(YB_NEED):
            c = (x + int(bw * (0.62 + 0.2 * i)) if tm == 0 else x + int(bw * (0.38 - 0.2 * i)), 8 + bh // 2)
            pygame.draw.circle(self.screen, (60, 66, 90), c, int(8 * k), 2)
            if yb["score"][tm] > i:
                pygame.draw.circle(self.screen, team_color[tm], c, int(8 * k))
        self.blit_text_with_outline(str(yb["score"][tm]), (x + int(bw * (0.26 if tm == 0 else 0.74)), 8 + bh // 2 - self.get_font(int(32 * k), True).get_height() // 2), (255, 255, 255), font=self.get_font(int(32 * k), True), center=True)
    if yb["ot"]:
        self.blit_text_with_outline("연장전 · 골든골", (cx, 8 + int(80 * k)), (255, 215, 90), font=self.get_font(int(20 * k), True), center=True)
    m = yb["msg"]
    if m is not None:
        a = self.time - m[2]
        if a < 2.2:
            z = 1.0 + 0.5 * max(0.0, 1.0 - a / 0.18)
            f = _ui_font_big(int((130 if m[0] == "GOAL!" else 64) * z))
            y = int(HEIGHT * 0.30)
            o = f.render(m[0], True, (8, 10, 22))
            s = f.render(m[0], True, m[1])
            for ox, oy in ((-5, 0), (5, 0), (0, -5), (0, 8)):
                self.screen.blit(o, (cx - o.get_width() // 2 + ox, y + oy))
            self.screen.blit(s, (cx - s.get_width() // 2, y))
    return r


# ======================= V95: 서든데스 미러전 (매 판 같은 랜덤 캐릭터) =======================
_MIRROR = [None]                                    # 다음에 만드는 월드에 적용: 필요한 승수 (2 = 3판 2선승, 3 = 5판 3선승)
_MIRROR_RAW = [False]


def _mirror_lineups(need):
    pool = [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random")]
    L = random.sample(pool, need * 2 + 3)           # 무승부 판이 나와도 남게 넉넉히
    lo = [random_loadout_for_brawler(a) for a in L]
    return (list(L), list(L)), {0: [dict(x) for x in lo], 1: [dict(x) for x in lo]}


_mr_norm_prev = _normalize_unique_lineup


def _normalize_unique_lineup(lineups, loadouts=None):
    if _MIRROR_RAW[0]:
        return lineups, loadouts
    return _mr_norm_prev(lineups, loadouts)


_mr_init_prev = World.__init__


def _mr_init(self, *a, **k):
    self.yb = None
    self.mirror = _MIRROR[0]
    _MIRROR[0] = None
    _MIRROR_RAW[0] = self.mirror is not None
    try:
        _mr_init_prev(self, *a, **k)
    finally:
        _MIRROR_RAW[0] = False


World.__init__ = _mr_init
_mr_ucs_prev = World.update_competitive_state


def _mr_ucs(self):
    if getattr(self, "mirror", None) is None:
        return _mr_ucs_prev(self)
    if self.state == "playing" and self.round_winner is None:
        al = {t: next((p for p in self.players if p.team == t and p.alive and p.archetype not in _YB_NO), None) for t in (0, 1)}
        live = [t for t in (0, 1) if al[t] is not None]
        win = None
        if len(live) == 1:
            win = live[0]
        elif not live:
            win = -1
        elif self.remaining <= 0:
            h = [al[t].hp / max(1.0, al[t].max_hp) for t in (0, 1)]
            win = 0 if h[0] > h[1] + 1e-6 else 1 if h[1] > h[0] + 1e-6 else -1
        if win is not None:
            self.round_winner = win
            if win in (0, 1):
                self.rounds_won[win] += 1
            self.state, self.round_end_time = "round_over", self.time
    if self.state == "round_over":
        for t in (0, 1):
            if self.rounds_won.get(t, 0) >= self.mirror:
                self.match_winner, self.state = t, "match_over"
        if self.state != "match_over" and self.round >= self.mirror * 2 + 3:      # 무승부가 계속되면 앞선 쪽 승
            a, b = self.rounds_won.get(0, 0), self.rounds_won.get(1, 0)
            self.match_winner, self.state = (0 if a > b else 1 if b > a else -1), "match_over"


World.update_competitive_state = _mr_ucs
_mr_snr_prev = World.start_new_round


def _mr_start_new_round(self):
    if getattr(self, "mirror", None) is None:
        return _mr_snr_prev(self)
    self.round += 1
    self.reset_round_state()
    d = self.competitive_data
    new = []
    for t in (0, 1):
        L = d["lineups"][t]
        i = (self.round - 1) % len(L)
        p = self.create_player(BRAWLER_KO_NAME.get(L[i], L[i]), t, self.spawn_for_team(t), L[i], is_human=True, loadout=d["loadouts"][t][i])
        d["all_players"].append(p)
        d["next_index"][t] = i + 1
        p.lane, p.control = 0, "wasd" if t == 0 else "arrows"
        new.append(p)
    self.players, self.humans = list(new), list(new)
    self.human = new[0]


World.start_new_round = _mr_start_new_round


# ======================= V95: 부쉬에 숨은 적 (온라인 손님 화면에서도 내 기준으로) =======================
_mp_dp_prev = World.draw_players


def _mp_draw_players(self):
    me = self._find_me() if getattr(self, "_online", False) else None
    if me is None or not self.grid.bushes:
        return _mp_dp_prev(self)
    old, self.human = self.human, me
    try:
        return _mp_dp_prev(self)
    finally:
        self.human = old


World.draw_players = _mp_draw_players


# ======================= V95: 혼자 할 때 모드 고르기 =======================
_MODE_CARD = {
    "random": ("랜덤", "매번 다른 모드", (92, 110, 235)), "free": ("자유 대결", "규칙 없이 계속 1대1", (84, 130, 160)), "default": ("섬멸전", "상대 팀 전멸이 목표", (70, 130, 200)),
    "knockout": ("녹아웃", "한 명도 안 남기면 승리", (240, 140, 60)), "gemgrab": ("젬 그랩", "보석 10개를 모아 버티기", (160, 100, 255)),
    "hotzone": ("핫 존", "구역을 오래 차지하기", (0, 184, 110)), "heist": ("하이스트", "상대 금고 먼저 부수기", (236, 84, 84)),
    "boss": ("보스 사냥", "보스 막타를 노리기", (190, 60, 70)), "yujunball": ("유준볼", "공을 차서 2골 먼저", (60, 170, 230)),
    "mirror3": ("미러전", "매 판 같은 랜덤 캐릭 · 3판 2선승", (214, 90, 190)),
}


def select_play_mode(screen, title, sub, keys):
    """모드 카드 고르기. 반환: 고른 키 (뒤로 가면 None)"""
    ui = _ui_for_screen()
    ui.enter()
    clock = pygame.time.Clock()
    n = len(keys)
    cols = 4 if n > 6 else 3
    cw, ch, gap = 410, 220, 26
    rows = (n + cols - 1) // cols
    x0 = (WIDTH - (cw * cols + gap * (cols - 1))) // 2
    y0 = 270 + max(0, (3 - rows)) * 60
    R = [pygame.Rect(x0 + (i % cols) * (cw + gap), y0 + (i // cols) * (ch + gap), cw, ch) for i in range(n)]
    back = pygame.Rect(60, 60, 190, 84)
    while True:
        clock.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if pygame.K_1 <= ev.key <= pygame.K_9 and ev.key - pygame.K_1 < n:
                    return keys[ev.key - pygame.K_1]
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                for k, r in zip(keys, R):
                    if r.collidepoint(ev.pos):
                        ui.press("pm_" + k)
                        return k
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, title, (WIDTH // 2, 96), 66, (255, 255, 255), center=True, shadow=False)
        ui.text(screen, sub, (WIDTH // 2, 186), 28, (150, 162, 190), center=True, bold=False, shadow=False)
        ui.button(screen, back, "뒤로", "pm_back", (52, 58, 88), size=34)
        for i, (k, r) in enumerate(zip(keys, R)):
            nm, ds, col = _MODE_CARD[k]
            ui.card(screen, r, nm, "pm_" + k, col, sub=ds, idx=i, icon="m_" + k)
        ui.draw_toasts(screen)
        pygame.display.flip()
