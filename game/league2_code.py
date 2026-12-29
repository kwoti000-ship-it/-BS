# ================ V143: AI 리그 변수 — 돌발 이벤트 + 중계 전용 규칙 ================
# 경기 도중의 변수는 두 팀에 똑같이 걸리고, 변수가 직접 쓰러뜨리지는 않음 (체력 1은 남김)
_LGX_EV = {   # 이름: (제목, 설명, 색, 지속 시간)
    "meteor": ("운석 비", "빨간 원에서 벗어나야 해요", (255, 120, 60), 7.0),
    "giant": ("거인화", "팀마다 한 명이 거대해져요", (120, 220, 110), 9.0),
    "turbo": ("초고속", "모두 1.5배 빨라져요", (90, 210, 255), 8.0),
    "spring": ("치유의 샘", "가운데 서 있으면 회복", (110, 240, 160), 9.0),
    "hyper": ("하이퍼 축제", "모두 하이퍼차지 충전", (206, 120, 255), 1.0),
    "swap": ("자리 바꾸기", "두 팀 위치가 서로 바뀌어요", (255, 210, 90), 0.6),
    "bell": ("부활의 종", "밀리는 팀 한 명이 돌아와요", (255, 236, 150), 1.0),
    "raid": ("난입자", "쓰러뜨린 팀은 회복 + 공격 1.3배", (255, 80, 110), 18.0),
    "hole": ("블랙홀", "끌려가다가 마지막에 펑", (150, 110, 255), 5.0),
    "bomb": ("폭탄 돌리기", "부딪히면 옮겨 가요. 8초 뒤 펑", (255, 90, 60), 8.0),
    "glass": ("유리 몸", "모두 받는 피해 1.6배", (190, 235, 255), 8.0),
}
_LGX_RULE = {
    "off": ("정식 규칙", "", (90, 110, 230)),
    "king": ("왕 지키기", "왕이 쓰러지면 팀 전체가 탈락 (섬멸전)", (255, 190, 50)),
    "giant": ("거인전", "팀마다 거인이 한 명씩", (90, 190, 90)),
    "mirror": ("거울전", "두 팀이 똑같은 캐릭터 셋", (90, 200, 220)),
    "lucky": ("복불복", "밴픽 없이 판마다 랜덤 캐릭터", (220, 90, 200)),
    "mix": ("뒤죽박죽", "세트마다 규칙이 바뀜", (230, 110, 60)),
}
_LGX_SAY = {
    "meteor": ["하늘에서 운석이 쏟아집니다! 싸울 때가 아니에요, 피해야 합니다!", "운석 비! 자리를 못 잡으면 체력부터 녹습니다!"],
    "giant": ["거인이 나타났습니다! 양 팀 한 명씩 몸집이 커집니다!", "거인화! 앞장설 선수가 정해졌네요!"],
    "turbo": ["전원 가속! 눈으로 따라가기도 벅찹니다!", "초고속 모드! 조준이 정말 어려워집니다!"],
    "spring": ["가운데 치유의 샘이 열렸습니다! 저 자리는 뺏기면 안 돼요!", "샘물이 솟습니다! 체력 없는 팀은 무조건 가운데로!"],
    "hyper": ["전원 하이퍼차지 충전! 이제 누가 먼저 켜느냐입니다!", "하이퍼 축제! 여기서부터는 난장판이에요!"],
    "swap": ["자리가 뒤바뀌었습니다! 다들 어리둥절합니다!", "어라? 상대 진영에 서 있습니다!"],
    "bell": ["부활의 종이 울립니다! 쓰러졌던 선수가 돌아옵니다!", "아직 안 끝났습니다! 한 명이 다시 일어섭니다!"],
    "raid": ["난입자입니다! 누구 편도 아니에요!", "경기장에 불청객이 들어왔습니다! 막타를 노려야 합니다!"],
    "hole": ["블랙홀이 열립니다! 빨려 들어가면 큰일 나요!", "가운데로 끌려갑니다! 마지막 폭발을 조심해야 해요!"],
    "bomb": ["폭탄 돌리기 시작! 빨리 상대에게 떠넘겨야 합니다!", "폭탄을 받은 선수, 당황스럽겠는데요!"],
    "glass": ["모두 유리 몸이 됐습니다! 한 대가 치명적입니다!", "지금은 먼저 때리는 쪽이 이깁니다!"],
}


def _lgx_setup(w, m):
    """판 시작: 규칙과 변수 준비"""
    R = random.Random(m["R"].randrange(1 << 30))
    X = w._lgx = {"rule": m.get("ru", "off"), "how": m.get("evm", "off"), "R": R, "next": w.time + R.uniform(8.0, 11.0), "cur": None, "warn": None, "msg": [], "used": [], "offer": [], "rocks": [],
                  "king": {}, "undo": [], "frag": 1.0, "pow": [], "m": m}
    P = [p for p in w.players if p.__dict__.get("_lg")]
    if X["rule"] == "king":
        for t in (0, 1):
            L = sorted((p for p in P if p.team == t), key=lambda p: -p.max_hp)
            k = L[0]                                                               # 가장 튼튼한 선수가 왕
            X["king"][t] = k
            k.max_hp = int(k.max_hp * 1.5)
            k.hp = k.max_hp
        X["msg"].append(("king", None))
    elif X["rule"] == "giant":
        for t in (0, 1):
            _lgx_grow(X, R.choice([p for p in P if p.team == t]), 1.45, 1.9, 0.88, None)
    _lgx_offer(w, X)


def _lgx_grow(X, p, r, hp, sp, until):
    """몸집·체력·속도 배율. until 이 있으면 그때 되돌림"""
    p.radius, p.max_hp, p.hp, p.speed = int(p.radius * r), int(p.max_hp * hp), p.hp * hp, p.speed * sp
    if until is not None:
        X["undo"].append((until, p, r, hp, sp))


def _lgx_can(w, k):
    if k == "raid":
        return w.mode == "default" and not any(p.__dict__.get("_lgx_r") for p in w.players)
    if k == "bell":
        return w.mode == "default" and w._lgx["rule"] != "king" and "bell" not in w._lgx["used"][:-1 if w._lgx["warn"] and w._lgx["warn"][0] == "bell" else None] and any(not p.alive and p.__dict__.get("_lg") for p in w.players)
    if k in ("swap", "hole"):
        return w.mode != "yujunball"
    if k == "giant":
        return w._lgx["rule"] != "giant"
    return True


def _lgx_offer(w, X):
    L = [k for k in _LGX_EV if _lgx_can(w, k) and k not in X["used"][-4:]]
    X["R"].shuffle(L)
    X["offer"] = L[:3]


def _lgx_call(w, k):
    """변수 예고 → 2초 뒤 시작"""
    X = w._lgx
    if X["cur"] is None and X["warn"] is None and _lgx_can(w, k):
        X["warn"] = (k, w.time + 2.0)
        X["used"].append(k)
        X["msg"].append(("warn", k))
        return True
    return False


def _lgx_free(w, x, y, r=20):
    if not (50 < x < WIDTH - 50 and 50 < y < HEIGHT - 50):
        return False
    return not any(w.grid.blocked(*w.grid.world_to_grid(vec2(x + dx, y + dy))) for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)))


def _lgx_hurt(p, f):
    """변수의 피해: 최대 체력 비율, 체력 1은 남김"""
    if p.alive and p.world.time >= float(getattr(p, "shield_until", 0.0) or 0.0):
        p.hp = max(1.0, p.hp - p.max_hp * f)


def _lgx_begin(w, k):
    X, R = w._lgx, w._lgx["R"]
    P = [p for p in w.players if p.__dict__.get("_lg")]
    A = [p for p in P if p.alive]
    X["cur"] = {"k": k, "t": w.time, "end": w.time + _LGX_EV[k][3], "tk": w.time}
    X["msg"].append(("go", k))
    c = X["cur"]
    if k == "giant":
        for t in (0, 1):
            L = [p for p in A if p.team == t]
            if L:
                _lgx_grow(X, R.choice(L), 1.4, 1.8, 0.95, c["end"])
    elif k == "turbo":
        for p in P:
            _lgx_grow(X, p, 1.0, 1.0, 1.5, c["end"])
    elif k == "hyper":
        for p in A:
            p.hyper_charge = float(getattr(p, "hyper_charge_max", 100.0) or 100.0)
    elif k == "swap":
        for i in range(3):
            q = [p for p in A if p._lg[1] == i]
            if len(q) == 2:
                q[0].pos, q[1].pos = vec2(q[1].pos), vec2(q[0].pos)
                for p in q:
                    w.skill_fx.append([vec2(p.pos), 0.0, 70.0, (255, 220, 110), 0.5])
    elif k == "bell":
        n = [sum(1 for p in A if p.team == t) for t in (0, 1)]
        for t in ((0, 1) if n[0] == n[1] else (0,) if n[0] < n[1] else (1,)):
            D = [p for p in P if p.team == t and not p.alive]
            if D:
                p = R.choice(D)
                p.alive, p.hp, p.pos = True, p.max_hp * 0.6, vec2(w.spawn_for_team(t))
                p.shield_until = w.time + 1.5
                w.skill_fx.append([vec2(p.pos), 0.0, 90.0, (255, 236, 150), 0.7])
    elif k == "raid":
        a = R.choice([x for x in ("obsidian", "magma", "charger", "warden", "guardian") if x in BRAWLER_TYPES])
        pos = next(((x, y) for x, y in ((WIDTH / 2 + R.uniform(-260, 260), HEIGHT / 2 + R.uniform(-260, 260)) for _ in range(80)) if _lgx_free(w, x, y, 40)), (WIDTH / 2, HEIGHT / 2))
        p = w.create_player("난입자", 2, vec2(*pos), a, is_human=False, loadout=random_loadout_for_brawler(a))
        p.lane, p.control, p._lgx_r = 1, None, True
        _lgx_grow(X, p, 1.5, 2.4, 0.9, None)
        p.damage = int(p.damage * 0.8)
        w.players.append(p)
        c["p"] = p
    elif k == "bomb":
        if A:
            c["p"], c["mv"] = R.choice(A), w.time
    elif k == "glass":
        X["frag"] = 1.6


def _lgx_tick(w, dt):
    X = w._lgx
    t, R = w.time, X["R"]
    P = [p for p in w.players if p.__dict__.get("_lg")]
    A = [p for p in P if p.alive]
    for u in [u for u in X["undo"] if t >= u[0]]:                                  # 시간 끝난 효과 되돌리기
        X["undo"].remove(u)
        _, p, r, hp, sp = u
        p.radius, p.max_hp, p.hp, p.speed = max(8, int(round(p.radius / r))), int(p.max_hp / hp), p.hp / hp, p.speed / sp
        if p.alive:
            p.hp = max(1.0, min(p.hp, p.max_hp))
    for u in [u for u in X["pow"] if t >= u[0]]:
        X["pow"].remove(u)
        u[1].damage = u[1].damage / 1.3
    for s, k in X["king"].items():                                                 # 왕이 쓰러지면 팀 전체 탈락
        if not k.alive and w.state == "playing" and not X.get("fall"):
            X["fall"] = True
            X["msg"].append(("fall", s))
            for p in A:
                if p.team == s:
                    p.hp, p.alive = 0.0, False
                    w.skill_fx.append([vec2(p.pos), 0.0, 60.0, (255, 210, 90), 0.6])
    c = X["cur"]
    if c is None:
        if X["warn"] is not None:
            if t >= X["warn"][1]:
                k, X["warn"] = X["warn"][0], None
                if _lgx_can(w, k):
                    _lgx_begin(w, k)
        elif X["how"] == "auto" and t >= X["next"]:
            _lgx_offer(w, X)
            if X["offer"]:
                _lgx_call(w, X["offer"][0])
        return
    k = c["k"]
    mid = vec2(WIDTH / 2, HEIGHT / 2)
    if k == "meteor":
        if t >= c["tk"] and t < c["end"] - 1.0:
            c["tk"] = t + 0.42
            q = R.choice(A).pos if A and R.random() < 0.6 else mid + vec2(R.uniform(-620, 620), R.uniform(-380, 380))
            X["rocks"].append([vec2(q) + vec2(R.uniform(-90, 90), R.uniform(-90, 90)), t + 1.0])
    elif k == "spring":
        for p in A:
            if (p.pos - mid).length_squared() < 180 * 180:
                p.hp = min(p.max_hp, p.hp + p.max_hp * 0.08 * dt)
    elif k == "hole":
        for p in A:
            d = mid - p.pos
            L = d.length()
            if 30 < L < 720:
                q = p.pos + d / L * (150.0 * dt)
                if _lgx_free(w, q.x, q.y, 14):
                    p.pos = q
        if t >= c["end"]:
            for p in A:
                if (p.pos - mid).length() < 230:
                    _lgx_hurt(p, 0.28)
            w.skill_fx.append([vec2(mid), 0.0, 230.0, (170, 120, 255), 0.6])
            X["msg"].append(("boom", None))
    elif k == "bomb":
        p = c.get("p")
        if p is None or not p.alive:
            c["end"] = t if not A else c["end"]
            c["p"] = R.choice(A) if A else None
        else:
            if t - c["mv"] > 0.8:                                                  # 가까이 스치면 옮겨 붙음
                q = min((e for e in A if e is not p), key=lambda e: (e.pos - p.pos).length_squared(), default=None)
                if q is not None and (q.pos - p.pos).length() < p.radius + q.radius + 46:
                    c["p"], c["mv"] = q, t
                    X["msg"].append(("pass", q._lg))
            if t >= c["end"]:
                p = c["p"]
                for e in A:
                    if (e.pos - p.pos).length() < 170:
                        _lgx_hurt(e, 0.45 if e is p else 0.22)
                w.skill_fx.append([vec2(p.pos), 0.0, 170.0, (255, 130, 60), 0.6])
                X["msg"].append(("boom", p._lg))
    elif k == "raid":
        p = c.get("p")
        if p is None or not p.alive:
            c["end"] = t
    for q in [q for q in X["rocks"] if t >= q[1]]:
        X["rocks"].remove(q)
        for p in A:
            if (p.pos - q[0]).length() < 95 + p.radius * 0.5:
                _lgx_hurt(p, 0.16)
        w.skill_fx.append([vec2(q[0]), 0.0, 95.0, (255, 140, 70), 0.4])
    if t >= c["end"]:
        if k == "glass":
            X["frag"] = 1.0
        elif k == "raid" and c.get("p") is not None and c["p"].alive:              # 시간이 다 되면 물러남
            w.skill_fx.append([vec2(c["p"].pos), 0.0, 90.0, (255, 120, 140), 0.5])
            w.players[:] = [e for e in w.players if e is not c["p"]]
        X["cur"], X["rocks"] = None, []
        X["next"] = t + R.uniform(9.0, 14.0)
        _lgx_offer(w, X)


_lgx_upd_prev = World.update


def _lgx_update(self, dt):
    r = _lgx_upd_prev(self, dt)
    if "_lgx" in self.__dict__ and self.state == "playing":
        _lgx_tick(self, dt)
    return r


World.update = _lgx_update
_lgx_dmg_prev = Player.take_damage


def _lgx_take(self, dmg, attacker, *a, **k):
    X = self.world.__dict__.get("_lgx")
    if X is not None and X["frag"] != 1.0:
        dmg = dmg * X["frag"]
    return _lgx_dmg_prev(self, dmg, attacker, *a, **k)


Player.take_damage = _lgx_take
_lgx_kill_prev = World.on_kill


def _lgx_on_kill(self, attacker, victim):
    r = _lgx_kill_prev(self, attacker, victim)
    if victim.__dict__.get("_lgx_r") and "_lgx" in self.__dict__:
        t = getattr(attacker, "team", None)
        if t in (0, 1):
            for p in self.players:
                if p.team == t and p.alive and p.__dict__.get("_lg"):
                    p.hp = min(p.max_hp, p.hp + p.max_hp * 0.4)
                    p.damage = p.damage * 1.3
                    self._lgx["pow"].append((self.time + 10.0, p))
            self._lgx["msg"].append(("slay", t))
    return r


World.on_kill = _lgx_on_kill
_lgx_wdraw_prev = _lg_wdraw


def _lg_wdraw(w, buf, r, slow):
    _lgx_wdraw_prev(w, buf, r, slow)
    X = w.__dict__.get("_lgx")
    if X is None:
        return
    buf.set_clip(r)
    t = w.time
    try:
        for q, u in X["rocks"]:                                                    # 떨어질 자리 예고
            e = max(0.0, min(1.0, 1 - (u - t)))
            c = (int(q.x), int(q.y))
            pygame.draw.circle(buf, (255, 90, 60), c, 95, 4)
            pygame.draw.circle(buf, (255, 170, 80), c, max(4, int(95 * e)), 3)
            y = int(q.y - 620 * (1 - e))
            pygame.draw.line(buf, (255, 190, 90), (c[0] + int(120 * (1 - e)), y - 70), (c[0], y), 9)
            pygame.draw.circle(buf, (120, 66, 50), (c[0], y), 20)
            pygame.draw.circle(buf, (255, 150, 70), (c[0], y), 20, 4)
        c = X["cur"]
        k = c["k"] if c else ""
        M = (WIDTH // 2, HEIGHT // 2)
        if k == "spring":
            for i in range(3):
                pygame.draw.circle(buf, (110, 240, 160), M, 180 - int((t * 60 + i * 60) % 180), 3)
            pygame.draw.circle(buf, (190, 255, 210), M, 180, 5)
        elif k == "hole":
            for i in range(5):
                a = t * 3 + i * math.tau / 5
                pygame.draw.lines(buf, (170, 130, 255), False, [(M[0] + math.cos(a + j * 0.35) * (230 - j * 40), M[1] + math.sin(a + j * 0.35) * (230 - j * 40)) for j in range(6)], 5)
            pygame.draw.circle(buf, (14, 8, 30), M, 46)
            pygame.draw.circle(buf, (190, 150, 255), M, 46, 4)
        elif k == "bomb" and c.get("p") is not None:
            p = c["p"]
            x, y = int(p.pos.x), int(p.pos.y - p.radius - 62)
            left = max(0.0, c["end"] - t)
            on = int(t * (3 if left > 3 else 8)) % 2
            pygame.draw.circle(buf, (255, 90, 60) if on else (40, 40, 52), (x, y), 21)
            pygame.draw.circle(buf, (255, 255, 255), (x, y), 21, 3)
            pygame.draw.line(buf, (255, 210, 110), (x + 13, y - 15), (x + 23, y - 28), 5)
            n = _lg_numim(str(math.ceil(left)), 26, (255, 255, 255))
            buf.blit(n, n.get_rect(center=(x, y)))
            pygame.draw.circle(buf, (255, 90, 60), (int(p.pos.x), int(p.pos.y)), 170, 2)
        elif k == "raid" and c.get("p") is not None and c["p"].alive:
            p = c["p"]
            pygame.draw.circle(buf, (255, 80, 110), (int(p.pos.x), int(p.pos.y)), int(p.radius * 1.5 + 4 * math.sin(t * 6)), 4)
        for p in X["king"].values():
            if p.alive:
                x, y = int(p.pos.x), int(p.pos.y - p.radius - 58 + 3 * math.sin(t * 4))
                Q = [(x - 24, y + 14), (x - 28, y - 12), (x - 12, y), (x, y - 20), (x + 12, y), (x + 28, y - 12), (x + 24, y + 14)]
                pygame.draw.polygon(buf, (255, 208, 60), Q)
                pygame.draw.polygon(buf, (70, 44, 0), Q, 3)
    finally:
        buf.set_clip(None)


# ---------------- 해설 · 화면 ----------------
_lgx_say_prev, _lgx_read_prev = _lg_say_events, _lg_read


def _lg_say_events(w, m, cast, pop, mem):
    X = w.__dict__.get("_lgx")
    if X is not None:
        L, X["msg"] = X["msg"], []
        T = m["t"]
        pn = lambda q: _LG_T[T[q[0]]][6][q[1]]
        for k, v in L:
            if k == "warn":
                pop.put(_LGX_EV[v][0] + "!", _LGX_EV[v][2], None, _LGX_EV[v][1])
                pop.slim = True
                _sfx("vs", 0.9)
                cast.talk([("w" + v, X["R"].choice(["변수가 옵니다! 이번에는 %s!", "잠깐만요, %s 예고가 떴습니다!", "2초 뒤 %s! 다들 준비해야 합니다!", "경기장이 심상치 않습니다. %s!", "%s! 이러면 계산이 다시 시작이에요"]) % _LGX_EV[v][0])], 4, 0)
            elif k == "go":
                cast.talk([("g" + v, X["R"].choice(_LGX_SAY[v]))], 5, 0)
                _sfx("cheer", 0.7)
            elif k == "king":
                K = X["king"]
                cast.talk([("king", "왕은 %s와 %s 선수. 왕이 쓰러지면 그대로 끝납니다!" % (pn(K[0]._lg), pn(K[1]._lg)))], 6, 1)
            elif k == "fall":
                pop.put("왕이 쓰러졌다!!", _LG_T[T[1 - v]][2], None, "%s 전원 탈락" % _LG_T[T[v]][0])
                _sfx("cheer", 1.0)
            elif k == "slay":
                pop.put("난입자 처치!", _LG_T[T[v]][2], None, "%s 회복 + 10초 동안 공격 1.3배" % _LG_T[T[v]][0])
                cast.talk([("slay", "%s가 막타를 챙겼습니다! 회복에 공격력까지, 이건 큽니다!" % _LG_T[T[v]][0])], 5, 0)
                _sfx("cheer", 1.0)
            elif k == "pass":
                cast.talk([("pass%d" % X["R"].randrange(9), "폭탄이 %s 선수에게 넘어갔습니다!" % pn(v))], 3, 0)
            elif k == "boom":
                _sfx("boom", 0.8)
                cast.talk([("boom", "펑! %s 선수가 제대로 맞았습니다!" % pn(v) if v else "블랙홀 폭발! 가까이 있던 선수들 체력이 확 빠졌습니다!")], 5, 0)
    return _lgx_say_prev(w, m, cast, pop, mem)


def _lg_read(w, m):
    out = _lgx_read_prev(w, m)
    X = w.__dict__.get("_lgx")
    if X is not None:
        for t, k in X["king"].items():
            f = k.hp / max(1.0, k.max_hp)
            nm = _LG_T[m["t"][t]][6][k._lg[1]]
            if k.alive and f < 0.45:
                out.insert(0, ("klow", "%s 왕 체력이 %d%%! 지금은 왕을 뒤로 빼야 합니다" % (_LG_T[m["t"][t]][0], max(1, f * 100))))
            elif k.alive and f > 0.9:
                out.append(("kok", "왕 %s 선수는 아직 멀쩡합니다. 호위가 잘 되고 있어요" % nm))
        c = X["cur"]
        if c and c["k"] == "bomb" and c.get("p") is not None and c["p"].__dict__.get("_lg"):
            out.insert(0, ("bh", "폭탄은 %s 선수에게 있습니다. 상대 쪽으로 붙으면 오히려 무기예요" % _LG_T[m["t"][c["p"]._lg[0]]][6][c["p"]._lg[1]]))
        elif c and c["k"] == "raid" and c.get("p") is not None:
            out.insert(0, ("rh", "난입자 체력 %d%%. 막타를 누가 가져가느냐가 승부예요" % (100 * max(0.0, c["p"].hp) / max(1.0, c["p"].max_hp))))
    return out


def _lgx_btn(i):
    return pygame.Rect(14, 566 + i * 82, 262, 74)


def _lgx_tap(w, pos):
    """내가 고르기: 변수 단추를 눌렀나"""
    X = w.__dict__.get("_lgx")
    if X is None or X["how"] != "me" or X["cur"] is not None or X["warn"] is not None or _LG_SET["hud"] != 2:
        return False
    for i, k in enumerate(X["offer"]):
        if _lgx_btn(i).collidepoint(pos):
            if w.time >= X["next"] and _lgx_call(w, k):
                _sfx("pick", 1.0)
            return True
    return False


def _lgx_hud(sc, w):
    """왼쪽 아래: 진행 중인 변수 · 남은 시간 · 내가 고르는 단추"""
    X = w.__dict__.get("_lgx")
    if X is None or _LG_SET["hud"] == 0:
        return
    c, wn = X["cur"], X["warn"]
    if X["rule"] != "off" and not (w.mode == "gemgrab" and w.gem_countdown_active):
        _lg_t(sc, _LGX_RULE[X["rule"]][0], (WIDTH // 2, 158 if w.mode == "yujunball" else 146), 26, (255, 228, 130))
    if X["how"] == "off":
        return
    r = pygame.Rect(14, 512, 262, 46)
    if c is not None or wn is not None:
        k = c["k"] if c else wn[0]
        nm, ds, col, du = _LGX_EV[k]
        f = max(0.0, min(1.0, (c["end"] - w.time) / max(0.1, du))) if c else 1.0
        pygame.draw.rect(sc, (13, 16, 36), r, border_radius=16)
        pygame.draw.rect(sc, tuple(int(v * 0.6) for v in col), (r.x, r.y, max(32, int(r.w * f)), r.h), border_radius=16)
        pygame.draw.rect(sc, col, r, 3, border_radius=16)
        _lg_t(sc, nm if c else nm + " 곧 시작", (r.centerx, r.y + 6), 27)
        return
    s = max(0, math.ceil(X["next"] - w.time))
    if X["how"] == "auto" or s:
        pygame.draw.rect(sc, (13, 16, 36), r, border_radius=16)
        _lg_t(sc, "다음 변수 %d초" % s, (r.centerx, r.y + 7), 25, (206, 214, 240))
    if X["how"] == "me" and not s and _LG_SET["hud"] == 2:
        pygame.draw.rect(sc, (13, 16, 36), r, border_radius=16)
        _lg_t(sc, "변수를 골라 던지세요", (r.centerx, r.y + 7), 25, (255, 232, 150))
        for i, k in enumerate(X["offer"]):
            q = _lgx_btn(i)
            nm, ds, col, _ = _LGX_EV[k]
            pygame.draw.rect(sc, tuple(int(v * 0.42) for v in col), q, border_radius=18)
            pygame.draw.rect(sc, col, q, 3, border_radius=18)
            _lg_t(sc, nm, (q.centerx, q.y + 5), 30)
            _lg_t(sc, ds, (q.centerx, q.y + 43), 19, (232, 236, 250), mw=246, sh=False)


# ---------------- 규칙별 캐릭터 정하기 ----------------
def _lgx_lineup(m):
    """거울전: 두 팀 같은 셋 / 복불복: 예상 승률이 비슷한 랜덤 셋 둘"""
    R, md = m["R"], m["mode"]
    I = [a for a in _lg_ids() if a not in m["used"]]
    if m["ru"] == "mirror":
        L = R.sample(I, 3)
        return L, list(L)
    best = None
    for _ in range(40):
        q = R.sample(I, 6)
        d = abs(_lg_prob(q[:3], q[3:], md) - 0.5)
        if best is None or d < best[0]:
            best = (d, q)
        if d < 0.05:
            break
    return best[1][:3], best[1][3:]


def _lgx_reveal(screen, m, cast):
    """밴픽 대신: 룰렛이 돌다가 캐릭터가 하나씩 멈춤"""
    a, b = m["pk"]
    T = m["t"]
    ui = _ui_for_screen()
    clk, bt = pygame.time.Clock(), _LgBtns()
    I = R_VIS.sample(_lg_ids(), 18)
    t0, n0 = _bs_time.time(), 0
    m["dr"] = []
    nm, ds, col = _LGX_RULE[m["ru"]]
    while True:
        clk.tick(60)
        now = _bs_time.time()
        u = now - t0
        for k, v in _lg_events(bt):
            if k == "btn" and v == "quit":
                if _lg_ask_quit(screen, ui):
                    raise _LgQuit
            elif k == "btn" and v in ("ok", "go") and u > 0.3:
                if u < 2.6:
                    t0 = now - 2.6
                else:
                    return
        if u > (6.0 if not _LG_SET["man"] else 1e9):
            return
        n = max(0, min(3, int((u - 0.8) / 0.55) + 1)) if u > 0.8 else 0
        if n > n0:
            n0 = n
            _sfx("pick", 1.0)
        _lg_split(screen, T[0], T[1], now)
        _lg_t(screen, nm, (WIDTH // 2, 40), 84, tuple(min(255, c + 50) for c in col))
        _lg_t(screen, ds, (WIDTH // 2, 150), 32, (232, 236, 250))
        for t, L in ((0, a), (1, b)):
            _lg_t(screen, _LG_T[T[t]][0], (WIDTH // 4 if t == 0 else WIDTH * 3 // 4, 230), 48)
            for j in range(3):
                r = pygame.Rect((64 if t == 0 else 1056) + j * 292, 320, 276, 420)
                pygame.draw.rect(screen, (13, 16, 36), r, border_radius=28)
                ok = j < n
                x = L[j] if ok else I[(int(u * 16) + j * 5 + t * 7) % 18]
                f = _lg_face(x, 240)
                screen.blit(f, f.get_rect(midbottom=(r.centerx, r.y + 280)))
                pygame.draw.rect(screen, _LG_T[T[t]][2] if ok else (70, 78, 120), r, 5, border_radius=28)
                if ok:
                    _lg_t(screen, _lg_nm(x), (r.centerx, r.y + 300), 36, mw=260)
                    _lg_t(screen, _LG_T[T[t]][6][j], (r.centerx, r.y + 356), 27, (200, 208, 236))
        if n >= 3:
            p = _lg_prob(a, b, m["mode"])
            _lg_t(screen, "%s   예상 승률 %d 대 %d" % (_LG_MODE[m["mode"]][0], round(p * 100), 100 - round(p * 100)), (WIDTH // 2, 800), 40, (255, 232, 150))
        bt.draw(screen, ui, [("quit", "나가기", False), ("go", "경기 시작" if n >= 3 else "바로 보기", True)])
        pygame.display.flip()


# ---------------- 시작 화면의 두 줄 ----------------
_LGX_HOW = [("auto", "돌발 변수 자동"), ("me", "내가 골라 던지기"), ("off", "변수 없음")]
_LGX_RR = {k: pygame.Rect(330 + i * 256, 410, 246, 66) for i, k in enumerate(_LGX_RULE)}
_LGX_HR = {k: pygame.Rect(330 + i * 350, 492, 336, 66) for i, (k, _) in enumerate(_LGX_HOW)}


def _lgx_home_tap(st, pos):
    for D, key in ((_LGX_RR, "rule"), (_LGX_HR, "ev")):
        for k, r in D.items():
            if r.collidepoint(pos):
                st[key] = k
                _sfx("tick", 0.8)


def _lgx_home_draw(screen, ui, st):
    ui.text(screen, "중계 규칙", (118, 424), 30, (206, 214, 240))
    for k, r in _LGX_RR.items():
        ui.button(screen, r, _LGX_RULE[k][0], "lgx_" + k, tuple(int(v * 0.8) for v in _LGX_RULE[k][2]) if st["rule"] == k else (46, 50, 92), size=29)
    ui.text(screen, "경기 중 변수", (118, 506), 30, (206, 214, 240))
    for k, s in _LGX_HOW:
        ui.button(screen, _LGX_HR[k], s, "lgx_h" + k, (214, 90, 40) if st["ev"] == k else (46, 50, 92), size=29)
    if st["rule"] != "off":
        _lg_t(screen, _LGX_RULE[st["rule"]][1], (WIDTH - 60, 506), 25, (255, 232, 150), al="r", mw=430)
