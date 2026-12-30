# ================ V143: 중계 선수의 두뇌 — 살아남기·뭉치기·마무리·성격 (중계 경기에서만) ================
# 몸이 닿는 싸움 자체(피하기·조준·스킬)는 원래 AI 가 하고, 여기서는 '지금 싸울 때인가'만 정함
_LGB_TRAIT = {    # 성격: (이름, 물러나는 체력, 불리함을 참는 정도, 혼자 다니는 거리, 마무리 욕심)
    "ace": ("승부사", 0.24, 1.25, 640.0, 0.42),
    "calm": ("침착한 지휘관", 0.40, 0.95, 480.0, 0.30),
    "guard": ("든든한 방패", 0.27, 1.10, 440.0, 0.26),
    "ghost": ("그림자", 0.36, 1.00, 760.0, 0.40),
    "wild": ("불꽃", 0.20, 1.45, 620.0, 0.46),
    "brain": ("계산기", 0.42, 0.88, 520.0, 0.32),
}
_LGB_HP = {"default": 1.5, "gemgrab": 1.5, "hotzone": 1.5, "yujunball": 1.5}      # 체력 배율 (양 팀 똑같이)
_LGB_RG = [2.5, 0.08]                                                             # 이만큼 안 맞으면 1초에 이만큼 회복
_LGB_BACK = 1.5                                                                   # 부활이 이만큼 늦어짐: 쓰러지는 값이 커짐
_LGB_SET = [("ace", "calm", "guard"), ("wild", "brain", "guard"), ("ghost", "calm", "ace"), ("brain", "ace", "ghost")]


def _lgb_trait(team, seat):
    """팀·자리로 정해지는 성격 (경기가 바뀌어도 같은 선수는 같은 성격)"""
    L = _LGB_SET[(team * 7 + len(_LG_T[team][1])) % len(_LGB_SET)]
    return L[(seat + team) % 3]


def _lgb_dps(p, d):
    A = _a6_tab(p.archetype)
    return max(1.0, _a6_at(A, d)) if A is not None else 60.0


# 판단 묶음 (시뮬레이션으로 고름): home 아군 쪽으로 빠지는 세기, alone 혼자일 때도 빠지나, press 숫자가 많을 때 몰아치기, grp 뭉치는 거리 배율, sv 저체력 후퇴
_LGB_V = {1: {"home": 1.0, "alone": 1, "press": 0.0, "grp": 0.8, "sv": 1, "fl": 1},
          2: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 0.7, "sv": 1, "fl": 1},
          3: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 0.7, "sv": 0, "fl": 1},
          4: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 0.7, "sv": 1, "fl": 0},
          6: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 0.7, "sv": 1, "fl": 1, "carry": 0},
          7: {"home": 3.0, "alone": 0, "press": 0.0, "grp": 9.0, "sv": 0, "fl": 0, "carry": 0},
          8: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 0.7, "sv": 1, "fl": 1, "team": 1},
          9: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 0.7, "sv": 1, "fl": 1, "team": 1, "rh": 1},
          5: {"home": 3.0, "alone": 0, "press": 0.35, "grp": 9.0, "sv": 0, "fl": 0}}


def _lgb_think(p, w):
    """반환 (상태, 가고 싶은 방향 또는 None)"""
    t = w.time
    T = p._lgb_t
    V = _LGB_V[int(w._lgb[p.team])]
    foes = [e for e in w.players if e.alive and e.team != p.team and e.archetype not in ("sandbag", "bruiser_turret")]
    mates = [q for q in w.players if q.alive and q.team == p.team and q is not p and q.__dict__.get("_lg")]
    if not foes:
        return "fight", None
    dist = [((e.pos - p.pos).length(), e) for e in foes]
    dist.sort(key=lambda q: q[0])
    d0, e0 = dist[0]
    hp = p.hp / max(1.0, p.max_hp)
    F = [e for d, e in dist if d < 640]
    M = [q for q in mates if (q.pos - p.pos).length() < 500]
    # 둘레의 힘겨루기: (체력 합 × 화력 합) 비율
    def side(L):
        return sum(max(1.0, q.hp) for q in L) * sum(_lgb_dps(q, 330.0) for q in L)
    pw = side([p] + M) / max(1.0, side(F)) if F else 9.0
    yb = w.yb if w.mode == "yujunball" else None
    duty = (yb is not None and (yb.get("own") is p)) or (w.mode == "gemgrab" and w.gem_countdown_active and w.gem_countdown_team != p.team) or (w.mode == "hotzone" and w.hotzone_progress.get(1 - p.team, 0) > 82)
    # 한 방이면 끝나는 상대: 욕심내도 되는 순간
    if e0.hp < e0.max_hp * T[4] and d0 < max(420.0, p.range * 1.1) and e0.hp < p.hp * 1.6 and len(F) <= len(M) + 1:
        return "finish", None
    if V.get("carry") and w.mode == "gemgrab":
        g = int(getattr(p, "gems_count", 0) or 0)
        tot = [sum(int(getattr(q, "gems_count", 0) or 0) for q in w.players if q.team == s and q.alive) for s in (0, 1)]
        if w.gem_countdown_active and w.gem_countdown_team != p.team:                # 상대 카운트다운: 젬을 가장 많이 든 상대를 다 같이 쫓음
            c = max(foes, key=lambda e: int(getattr(e, "gems_count", 0) or 0))
            v = c.pos - p.pos
            L = v.length()
            if L > p.range * 0.7:
                return "hunt", v / L
            return "fight", None
        mine = w.gem_countdown_active and w.gem_countdown_team == p.team
        if g >= (3 if mine else 5) and tot[p.team] >= tot[1 - p.team] and mates and d0 < (900 if mine else 620):
            return "carry", _lgb_away(p, w, foes, mates)                           # 젬 주인: 앞에 나서지 않고 동료 뒤로
    if duty:
        return "fight", None
    tired = t < p._lgb_brave                                                       # 너무 오래 물러났으면 잠깐은 싸움
    if not tired and F:
        by = [q for q in mates if (q.pos - p.pos).length() < 800]                  # 도와줄 수 있는 아군
        hurt = V["sv"] and hp < T[1] and d0 < max(420.0, float(e0.range) * 1.2) and pw < 2.2
        swarm = V["fl"] and len(F) >= len(M) + 2 and pw < T[2]
        lose = V["fl"] and pw < 0.42 * T[2] and len(F) > len(M)
        if (hurt or swarm or lose) and (by if not V["alone"] else mates or w.mode != "default"):
            return ("save" if hurt else "fall"), _lgb_away(p, w, foes, mates)
        if not mates and len(F) >= 2 and w.mode == "default":                      # 마지막 한 명: 벽을 끼고 한 명씩
            return "clutch", _lgb_away(p, w, foes, mates, 0.55)
    if mates and not F and len(foes) >= 2:                                         # 혼자 먼저 들어가지 않기
        q = min(mates, key=lambda q: (q.pos - p.pos).length_squared())
        v = q.pos - p.pos
        L = v.length()
        ahead = (q.pos - e0.pos).length() > d0 + 90                                # 내가 아군보다 앞에 나와 있음
        if L > T[3] * V["grp"] and ahead and d0 < 1150 and w.mode != "hotzone":
            return "group", v / L
    if V["press"] and hp > 0.35 and len(M) + 1 > len(F) >= 1 and len(mates) + 1 > len(foes):      # 수가 많을 때는 회복할 틈을 주지 않음
        q = min(F, key=lambda e: e.hp)
        v = q.pos - p.pos
        L = v.length()
        if L > p.range * 0.6:
            return "press", v / L
    return "fight", None


def _lgb_away(p, w, foes, mates, keep=0.0):
    """열두 방향 중 적의 사거리에서 가장 벗어나고, 아군 쪽이고, 벽에 가려지는 쪽"""
    g, c = w.grid, vec2(WIDTH / 2, HEIGHT / 2)
    best, bs = None, -1e9
    gas = w.time >= w.gas_start - 2.0
    near = sorted(foes, key=lambda e: (e.pos - p.pos).length_squared())[:3]
    old = p.__dict__.get("_lgb_dir")
    for i in range(12):
        a = i * math.tau / 12
        u = vec2(math.cos(a), math.sin(a))
        q = p.pos + u * 150
        h = p.pos + u * 60
        if q.x < 60 or q.y < 60 or q.x > WIDTH - 60 or q.y > HEIGHT - 60 or g.blocked(int(h.x // TILE), int(h.y // TILE)):
            continue
        s = -0.7 if g.blocked(int(q.x // TILE), int(q.y // TILE)) else 0.0
        for k, e in enumerate(near):
            r = max(260.0, float(e.range))
            s += (0.9 if k == 0 else 0.5) * min(1.35, (e.pos - q).length() / r)
        if keep:                                                                   # 도망만 치지 않고 내 사거리 끝을 지킴
            s -= abs((near[0].pos - q).length() - p.range * 0.9) / 300.0 * keep
        if mates:
            s -= min((m.pos - q).length() for m in mates) / 900.0 * _LGB_V[int(w._lgb[p.team])]["home"]
        if not g.los((q.x, q.y), (near[0].pos.x, near[0].pos.y)):
            s += 0.45
        if gas and (q - c).length() > w.gas_radius * 0.86:
            s -= 1.6
        if old is not None:
            s += 0.22 * (u.x * old.x + u.y * old.y)
        if s > bs:
            bs, best = s, u
    p._lgb_dir = best
    return best


_lgb_move_prev = Player.move


def _lgb_move(self, dt, grid, input_vec):
    d = self.__dict__
    if "_lgb_tr" in d and self.alive and self.world._lgb[self.team]:
        w = self.world
        t = w.time
        if t >= self._lgb_at:
            self._lgb_at = t + 0.12
            try:
                self._lgb_st = _lgb_think(self, w)
            except Exception:
                self._lgb_st = ("fight", None)
            if self._lgb_st[0] in ("save", "fall", "clutch"):                       # 4초 넘게 물러나기만 하면 1.6초는 맞섬
                self._lgb_run += 0.12
                if self._lgb_run > (4.0 if self._lgb_st[0] != "clutch" else 2.6):
                    self._lgb_run, self._lgb_brave = 0.0, t + 1.6
            else:
                self._lgb_run = max(0.0, self._lgb_run - 0.06)
        k, v = self._lgb_st
        if v is not None and t >= getattr(self, "frozen_until", 0.0):
            wt = {"save": 0.92, "fall": 0.8, "clutch": 0.6, "group": 0.75, "hunt": 0.7, "carry": 0.8, "open": 0.95, "go": 0.75, "cover": 0.95, "reset": 0.85, "flank": 0.85, "press": _LGB_V[int(self.world._lgb[self.team])]["press"]}[k]
            if getattr(self, "_aih_kind", "") == "dodge" and t < getattr(self, "_aih_until", 0.0):
                wt *= 0.45                                                         # 날아오는 탄은 먼저 피함
            elif k in ("save", "fall", "open", "carry", "cover", "reset", "flank"):
                self._aih_on = False
            n = vec2(input_vec[0], input_vec[1]) if input_vec is not None else vec2(0, 0)
            n = n.normalize() if n.length_squared() > 1e-6 else vec2(0, 0)
            input_vec = n * (1 - wt) + v * wt
    return _lgb_move_prev(self, dt, grid, input_vec)


Player.move = _lgb_move
_lgb_setup_prev, _lgb_tick_prev = _lgx_setup, _lgx_tick


def _lgx_setup(w, m):
    r = _lgb_setup_prev(w, m)
    w._lgb_rg0 = w.time
    if "_lgb" not in w.__dict__:
        w._lgb = [9, 9]
    hk = _LGB_HP[w.mode]                                                           # 중계 경기는 모두 더 튼튼하게: 한 방 싸움보다 주고받는 싸움
    for p in w.players:
        g = p.__dict__.get("_lg")
        if g:
            p._lgb_tr, p._lgb_at, p._lgb_st, p._lgb_run, p._lgb_brave = _lgb_trait(m["t"][g[0]], g[1]), g[1] * 0.04 + g[0] * 0.02, ("fight", None), 0.0, 0.0
            p._lgb_low = False
            p.max_hp = int(p.max_hp * hk) if p.max_hp > 20 else 1                   # 체력 1로 싸우는 캐릭터는 그대로 1
            p.hp = p.max_hp
            q, k = _LGB_TRAIT[p._lgb_tr], (m.get("mood") or [0, 0])[g[0]]              # 성격 + 이번 판 작전
            p._lgb_t = (q[0], q[1] - 0.09 * k, q[2] + 0.22 * k, q[3] * (1 + 0.15 * k), q[4] + 0.06 * k)
    return r


def _lgx_tick(w, dt):
    """숨 고르기: 3.5초 동안 안 맞으면 1초에 6%씩 회복 (양 팀 똑같이). 살아 돌아오는 게 의미 있게"""
    for p in w.players:
        if p.__dict__.get("_lgb_ko") and not p.alive:                              # 부활 시각을 한 번만 늦춤
            for k in ("respawn_at", "kof_respawn_at"):
                if float(getattr(p, k, 0.0) or 0.0) > w.time:
                    setattr(p, k, getattr(p, k) + _LGB_BACK)
            p._lgb_ko = None
        if p.alive and "_lgb_tr" in p.__dict__ and p.hp < p.max_hp and w.time - float(getattr(p, "last_damage_time", 0.0) or 0.0) > _LGB_RG[0] and w.time - w._lgb_rg0 > 3.5:
            p.hp = min(p.max_hp, p.hp + p.max_hp * _LGB_RG[1] * dt)
    return _lgb_tick_prev(w, dt)


_lgb_read_prev = _lg_read


def _lg_read(w, m):
    """선수의 판단을 읽는 해설 (실제로 그 상태일 때만)"""
    out = _lgb_read_prev(w, m)
    P = [p for p in w.players if "_lgb_tr" in p.__dict__]
    pn = lambda p: _LG_T[m["t"][p._lg[0]]][6][p._lg[1]]
    R = R_VIS
    new = []
    for p in P:
        if not p.alive:
            continue
        k, h, tr = p._lgb_st[0], p.hp / max(1.0, p.max_hp), _LGB_TRAIT[p._lgb_tr][0]
        if k == "clutch":
            new.append(("clutch2", R.choice(["%s, 1대%d입니다! 벽을 끼고 한 명씩 떼어 냅니다" % (pn(p), sum(1 for e in P if e.alive and e.team != p.team)), "%s 선수 도망이 아닙니다. 각을 만들고 있어요!" % pn(p)])))
        elif k == "save" and h < 0.4:
            new.append(("save" + str(p._lg), R.choice(["%s 체력 %d%%! 욕심 버리고 바로 빠집니다. 좋은 판단이에요" % (pn(p), max(1, h * 100)), "%s, 여기서 죽으면 안 됩니다! 숨 고르러 나옵니다" % pn(p), "%s 뒤로 물러섭니다! 3초만 버티면 회복이 시작돼요" % pn(p)])))
        elif k == "finish":
            new.append(("fin" + str(p._lg), R.choice(["%s, 냄새 맡았습니다! 끝까지 따라갑니다!" % pn(p), "%s %s답네요. 약해진 상대를 놓아주질 않아요" % (tr, pn(p))])))
        elif k == "fall":
            new.append(("fall" + str(p.team), R.choice(["%s, 숫자가 안 맞자 바로 물러납니다. 동료를 기다려요" % pn(p), "%s 혼자 들어가지 않습니다. 이게 큰 경기 경험이죠" % pn(p)])))
        elif p._lgb_low and h > 0.6:
            p._lgb_low = False
            new.insert(0, ("back" + str(p._lg), "죽다 살아난 %s! 어느새 체력이 %d%%까지 돌아왔습니다!" % (pn(p), h * 100)))
        if h < 0.15:
            p._lgb_low = True
    R.shuffle(new)
    return new[:2] + out


# ---------------- 판 사이: 감독의 수 (교체 1번 · 작전 바꾸기) ----------------
_LGB_MOOD = {-1: ("신중하게", "일찍 빠지고 뭉쳐서 싸운다"), 0: ("하던 대로", "작전을 바꾸지 않는다"), 1: ("과감하게", "늦게 빠지고 끝까지 문다")}


def _lgb_adjust(m, win):
    """진 팀이 실제 기록을 보고 바꿈. 반환 {팀: (설명 줄, 새 캐릭터 또는 None, 옛 캐릭터, 자리)}"""
    R, lo, md, T = m["R"], 1 - win, m["mode"], m["t"]
    D = m["last"]
    dm = [sum(D[(t, j)][2] for j in range(3)) for t in (0, 1)]
    mood = m.setdefault("mood", [0, 0])
    old = mood[lo]
    mood[lo] = 1 if dm[lo] < dm[win] * 0.8 and mood[lo] < 1 else -1 if mood[lo] > -1 else 0
    out = {lo: [_LGB_MOOD[mood[lo]][0] + " 간다: " + _LGB_MOOD[mood[lo]][1], None, None, 0], win: ["이기고 있으니 그대로 간다", None, None, 0]}
    if mood[win]:
        mood[win] = 0
    if m["ru"] in ("mirror", "lucky", "king") or m["sub"][lo] <= 0:
        return out
    un = set(m["pk"][0]) | set(m["pk"][1]) | m["used"] | set(m.get("bans") or ())
    P = [a for a in (m.get("pool") or _lg_ids()) if a not in un]
    base = _lg_prob(m["pk"][lo], m["pk"][win], md)
    best = None
    for j in range(3):
        rest = m["pk"][lo][:j] + m["pk"][lo][j + 1:]
        bad = D[(lo, j)][2] / max(1.0, dm[lo] / 3.0)                                   # 피해를 못 넣은 자리부터
        for a in P:
            s = _lg_prob(rest + [a], m["pk"][win], md) - base - 0.05 * min(1.5, bad) + R.gauss(0, 0.015) - 0.03 * _LG_SEEN.get(a, 0.0)
            if best is None or s > best[0]:
                best = (s, j, a)
    if best is not None and best[0] > 0.013:
        _, j, a = best
        o = m["pk"][lo][j]
        m["pk"][lo][j] = a
        m["sub"][lo] -= 1
        m["used"].add(o)
        out[lo] = ["%s 빼고 %s 투입!" % (_lg_nm(o), _lg_nm(a)), a, o, j]
    return out


def _lgb_break(screen, m, win, cast):
    """판 사이 짧은 화면: 점수 · 무엇을 바꾸나. 누르면 바로 넘어감"""
    ad = _lgb_adjust(m, win)
    ui = _ui_for_screen()
    clk, bt = pygame.time.Clock(), _LgBtns()
    T = m["t"]
    t0 = _bs_time.time()
    nd = _LG_G2W[m["mode"]]
    hot = max(m["g"]) == nd - 1 or min(m["g"]) == nd - 1
    p = _lg_prob(m["pk"][0], m["pk"][1], m["mode"])
    _sfx("round", 0.8)
    N = [len(ad[t][5]) for t in (0, 1)]
    if sum(N):
        z = 0 if N[0] >= N[1] else 1
        cast.talk([("sub", "두 감독이 동시에 움직입니다! %s %d명, %s %d명 교체" % (_LG_T[T[0]][0], N[0], _LG_T[T[1]][0], N[1]) if min(N) else "%s 감독이 기록을 보고 %d명을 바꿉니다" % (_LG_T[T[z]][0], N[z]))], 6, 1)
    while True:
        clk.tick(60)
        now = _bs_time.time()
        u = now - t0
        for k, v in _lg_events(bt):
            if k == "btn" and v == "quit":
                if _lg_ask_quit(screen, ui):
                    raise _LgQuit
            elif u > 0.3 and (k == "btn" or k == "down"):
                return
        if u > 6.5:
            return
        _lg_split(screen, T[0], T[1], now)
        ms = min(m["g"]) == nd - 1
        _lg_t(screen, "마지막 판!" if ms else "%s 매치 포인트" % _LG_T[T[0 if m["g"][0] > m["g"][1] else 1]][0] if hot else "%d판 끝" % m["game"], (WIDTH // 2, 60), 80, (255, 226, 120) if hot else (255, 255, 255))
        for t in (0, 1):
            x = WIDTH // 4 if t == 0 else WIDTH * 3 // 4
            q = _lg_logo(T[t], 200)
            screen.blit(q, q.get_rect(center=(x, 300)))
            _lg_t(screen, str(m["g"][t]), (WIDTH // 2 - 130 if t == 0 else WIDTH // 2 + 130, 210), 150, tuple(min(255, c + 70) for c in _LG_T[T[t]][2]))
            _lg_t(screen, _LG_T[T[t]][0], (x, 416), 46)
            e = min(1.0, max(0.0, u - 0.4 - 0.3 * (t == 1 - win)) / 0.3)
            r = pygame.Rect(0, 0, int(840 * e), 92)
            r.center = (x, 540)
            if e > 0.1:
                pygame.draw.rect(screen, (13, 16, 36), r, border_radius=26)
                pygame.draw.rect(screen, _LG_T[T[t]][2], r, 3, border_radius=26)
            if e >= 1:
                _lg_t(screen, ad[t][4], (r.x + 26, r.y + 6), 22, (255, 232, 150), al="l", mw=560)
                _lg_t(screen, "남은 교체 %d" % ad[t][6], (r.right - 26, r.y + 6), 22, (200, 210, 236), al="r")
                _lg_t(screen, ad[t][0], (x, r.y + 34), 36, mw=790)
            for j in range(3):
                a = m["pk"][t][j]
                new = ad[t][5].get(j)
                c = (x - 210 + j * 210, 800)
                if new and u < 1.7:
                    a = new[1]
                pygame.draw.circle(screen, (255, 226, 120) if new and u >= 1.7 else (13, 16, 36), c, 92)
                pygame.draw.circle(screen, tuple(int(v * 0.5) for v in _LG_T[T[t]][2]), c, 84)
                f = _lg_face(a, 140)
                screen.blit(f, f.get_rect(midbottom=(c[0], c[1] + 72)))
                _lg_t(screen, _lg_nm(a), (c[0], c[1] + 94), 26, mw=200)
        _lg_probbar(screen, pygame.Rect(WIDTH // 2 - 420, 950, 840, 34), p, T, "다음 판 예상")
        tt = _lgv_turn_txt(m)
        if tt:
            r = pygame.Rect(0, 0, 1240, 52)
            r.center = (WIDTH // 2, 622)
            pygame.draw.rect(screen, (13, 16, 36), r, border_radius=16)
            _lg_t(screen, _lg_josa(tt), (r.centerx, r.y + 8), 28, (255, 226, 120), mw=1190)
        cast.draw(screen, 656)
        bt.draw(screen, ui, [("quit", "나가기", False), ("go", "다음 판", True)])
        pygame.display.flip()


_lgb_kill_prev = World.on_kill


def _lgb_on_kill(self, attacker, victim):
    r = _lgb_kill_prev(self, attacker, victim)
    if "_lgb" in self.__dict__ and "_lgb_tr" in victim.__dict__ and self.mode != "default":
        victim._lgb_ko = self.time
    return r


World.on_kill = _lgb_on_kill


# ---- 벼랑 끝: 섬멸전에서 수가 모자란 팀은 한 명 차이마다 주는 피해가 늘고 받는 피해가 줄어듦 ----
_LGB_EDGE = [1.5]                                                                # 측정: 첫 처치 팀이 이기는 비율 87% → 68%, 1대2 이상 뒤집기 6% → 16%
_lgb_take_prev = Player.take_damage


def _lgb_take(self, dmg, attacker, *a, **k):
    w = self.world
    if "_lgb" in w.__dict__ and w.mode == "default" and self.team in (0, 1):
        g = w.__dict__.get("_lgb_gap")
        if g is None or g[0] != w.time:
            n = [0, 0]
            for p in w.players:
                if p.alive and "_lgb_tr" in p.__dict__:
                    n[p.team] += 1
            g = w._lgb_gap = (w.time, n[0] - n[1])
        d = g[1] if self.team == 0 else -g[1]                                      # 내 팀이 몇 명 더 많은가
        if d and getattr(attacker, "team", None) == 1 - self.team:
            dmg = dmg * _LGB_EDGE[0] ** d
    return _lgb_take_prev(self, dmg, attacker, *a, **k)


Player.take_damage = _lgb_take
