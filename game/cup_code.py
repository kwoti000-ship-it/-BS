# ======================= V134: 컵 대회 — 여덟 명이 겨루는 토너먼트. 캐릭터 셋을 들고 나가 세 판 두 승 =======================
_CUPM_LV = [("동네 컵", (190, 130, 80)), ("도시 컵", (190, 204, 226)), ("나라 컵", (255, 206, 80)), ("세계 컵", (110, 224, 236)), ("전설 컵", (226, 130, 255))]
_CUPM_NM = ["번개손", "새벽반장", "김치전사", "무표정", "구석지기", "한방인생", "달빛토끼", "느긋한곰", "쌍권총", "모래바람", "라면왕", "돌직구", "눈치백단", "막판뒤집기", "조용한파도", "회오리감자", "철벽이", "낮잠대장", "꼬마장군", "별사탕",
          "참새방앗간", "두더지", "콩나물", "바람잡이", "붕어빵", "사다리", "북극성", "종이비행기"]
_CUPM_RND = ("8강", "4강", "결승")


def _cupm_rec():
    d = _pg_load().get("cup")
    if not isinstance(d, dict):
        d = _pg_load()["cup"] = {}
    for k in ("lv", "win", "best"):
        d[k] = int(d.get(k, 0) or 0)
    return d


def _cupm_ids():
    return [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random")]


def _cupm_new(deck, lv, seed=None):
    """대진표. 0번이 나. 나머지 일곱은 이름 · 캐릭터 셋 · 실력"""
    R = random.Random(seed)
    nm = R.sample(_CUPM_NM, 7)
    P = [{"nm": "나", "deck": list(deck), "pw": 0.5}]
    for i in range(7):
        P.append({"nm": nm[i], "deck": R.sample(_cupm_ids(), 3), "pw": R.uniform(0.25, 0.8)})
    top = max(range(1, 8), key=lambda i: P[i]["pw"])                               # 가장 센 선수는 반대편에 → 결승에서 만날 때가 많음
    if top < 4:
        o = R.randrange(4, 8)
        P[top], P[o] = P[o], P[top]
    return {"P": P, "lv": lv, "r": 0, "tree": [list(range(8))], "sc": {}, "R": R}


def _cupm_foe(c):
    L = c["tree"][-1]
    i = L.index(0)
    return L[i ^ 1]


def _cupm_sim_round(c, win):
    """내 경기 결과를 넣고 같은 라운드의 다른 경기를 정함"""
    L, R, out = c["tree"][-1], c["R"], []
    for i in range(0, len(L), 2):
        a, b = L[i], L[i + 1]
        if 0 in (a, b):
            w = 0 if win else (a or b)
        else:
            p = c["P"][a]["pw"] / (c["P"][a]["pw"] + c["P"][b]["pw"])
            w = a if R.random() < p else b
            c["sc"][(len(c["tree"]) - 1, i // 2)] = (2, R.choice((0, 1))) if w == a else (R.choice((0, 1)), 2)
        out.append(w)
    c["tree"].append(out)


def _cupm_world(screen, font, kc, me, foe, c, sim=False):
    globals()["_BOSS_NEXT"] = False
    _BS_OFF[0] = not sim
    w = World(screen, font, mode="knockout", two_players=sim, practice_pair=None, competitive_lineups=([me], [foe]),
              competitive_loadouts={0: [random_loadout_for_brawler(me)], 1: [random_loadout_for_brawler(foe)]}, key_config=kc, is_3p=False, is_training=False, training_brawler=None)
    w.grid = GridMap(mode="knockout", map_data=pick_map("knockout")[1])
    _bs_relocate(w)
    w.is_duel_mode = False
    w.gas_start = 40.0
    w._tw_on = True
    w._stats_recorded_for_this_match = True
    w.check_round_end = lambda: None
    h = next(p for p in w.players if p.team == 0)
    e = next(p for p in w.players if p.team == 1)
    e._bs_force_pro = True
    h._tw, e._tw = {}, {}
    h._tw_dm = 1.0
    k = 0.80 + 0.07 * c["lv"] + 0.06 * c["r"]                                    # 컵과 라운드가 오를수록 상대가 세짐
    e._tw_dm = k
    e.max_hp *= 0.88 + 0.05 * c["lv"] + 0.05 * c["r"]
    e.hp = e.max_hp
    return w, h, e


def _cupm_fight(screen, font, kc, me, foe, c, sc):
    """한 판. 'win' / 'lose' / 'quit'"""
    w, h, e = _cupm_world(screen, font, kc, me, foe, c)
    fo = c["P"][_cupm_foe(c)]
    e.name = fo["nm"]
    clk = pygame.time.Clock()
    TOUCHUI.in_match = True
    TOUCHUI.release_all()
    _bs_music("clutch" if c["r"] == 2 else "battle")
    _sfx("vs" if c["r"] == 2 else "go", 1.0)
    ui, end, t0 = _ui_for_screen(), None, _bs_time.time()
    try:
        while True:
            dt = min(0.05, clk.tick(FPS) / 1000.0)
            w.fps = 1.0 / dt if dt > 0 else 0.0
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if (ev.type in _UX_BG and end is None) or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)):
                    if end is None and _pause_menu(screen, font, w, False) == "quit":
                        return "quit"
                    clk.tick()
                    break
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_r, -1):
                    continue
                w.handle_event(ev)
            n = max(1, min(4, int(dt * 60.0 + 0.5))) if TOUCHUI.ANDROID else 1
            for _ in range(n):
                w.update(dt / n * (0.35 if end is not None else 1.0))
            if w.state in ("round_over", "match_over"):
                w.state = "playing"
            w.remaining = max(w.remaining, 60.0)
            now = _bs_time.time()
            if end is None:
                fl = [p for p in w.players if p.team == 1 and p.alive and _tw_main(p)]
                if not h.alive:
                    end = ("lose", now)
                    _sfx("lose", 1.0)
                elif not fl:
                    end = ("win", now)
                    _sfx("win", 1.0)
            screen.fill((0, 0, 0))
            w.draw()
            ui.text(screen, "%s %s  ·  나 %d : %d %s" % (_CUPM_LV[c["lv"]][0], _CUPM_RND[c["r"]], sc[0], sc[1], fo["nm"]), (WIDTH // 2, 118), 38, (255, 255, 255), center=True)
            if now - t0 < 1.6 and end is None:
                ui.text(screen, "%s  vs  %s" % (_tl_name(me), _tl_name(foe)), (WIDTH // 2, int(HEIGHT * 0.3)), 72, (255, 228, 120), center=True)
            if end is not None:
                ui.text(screen, "이겼다!" if end[0] == "win" else "졌다…", (WIDTH // 2, int(HEIGHT * 0.38)), 130, (255, 228, 120) if end[0] == "win" else (255, 150, 140), center=True)
            pygame.display.flip()
            if end is not None and now - end[1] > 1.4:
                return end[0]
    finally:
        TOUCHUI.in_match = False
        TOUCHUI.release_all()


def _cupm_cup(sc, x, y, r, col):
    """우승컵"""
    dk, hi = tuple(int(v * 0.55) for v in col), tuple(min(255, int(v * 0.5 + 140)) for v in col)
    for s in (-1, 1):
        pygame.draw.circle(sc, dk, (x + s * r * 0.72, y - r * 0.38), r * 0.34, max(3, int(r * 0.13)))
    pygame.draw.polygon(sc, dk, [(x - r * 0.72, y - r * 0.85), (x + r * 0.72, y - r * 0.85), (x + r * 0.36, y + r * 0.24), (x - r * 0.36, y + r * 0.24)])
    pygame.draw.polygon(sc, col, [(x - r * 0.64, y - r * 0.8), (x + r * 0.64, y - r * 0.8), (x + r * 0.3, y + r * 0.18), (x - r * 0.3, y + r * 0.18)])
    pygame.draw.polygon(sc, hi, [(x - r * 0.5, y - r * 0.74), (x - r * 0.24, y - r * 0.74), (x - r * 0.14, y + r * 0.08), (x - r * 0.24, y + r * 0.08)])
    pygame.draw.rect(sc, dk, (x - r * 0.1, y + r * 0.2, r * 0.2, r * 0.3))
    pygame.draw.rect(sc, dk, (x - r * 0.46, y + r * 0.48, r * 0.92, r * 0.26), border_radius=int(r * 0.08))
    pygame.draw.rect(sc, col, (x - r * 0.4, y + r * 0.5, r * 0.8, r * 0.14), border_radius=int(r * 0.06))


def _cupm_face(sc, a, x, y, s):
    f = _hero(a, s) or _v100_face(a, int(s * 0.8), False)
    sc.blit(f, f.get_rect(center=(int(x), int(y))))


def _cupm_wait(ui, clk, back, extra):
    """버튼 화면 공통 입력. extra: [(이름, 자리)] → 누른 이름 / 'back' / None"""
    clk.tick(60)
    out = None
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return "back"
            if ev.key in (pygame.K_RETURN, pygame.K_SPACE) and extra:
                out = extra[0][0]
        if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
            if back is not None and back.collidepoint(ev.pos):
                return "back"
            for k, r in extra:
                if r.collidepoint(ev.pos):
                    out = k
    ui.update_mouse()
    return out


def _cupm_bracket(screen, c, msg, btn):
    """대진표. 버튼을 누르면 True, 뒤로면 False"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    go = pygame.Rect(WIDTH // 2 - 230, 930, 460, 110)
    nm, col = _CUPM_LV[c["lv"]]
    X = (70, 560, 980, 1380)
    pos = {}
    for r in range(4):
        n = 8 >> r
        for i in range(n):
            pos[(r, i)] = 196 + (i + 0.5) * (720.0 / n)
    t0 = _bs_time.time()
    while True:
        k = _cupm_wait(ui, clk, back, [("go", go)])
        if k == "back":
            return False
        if k == "go" and _bs_time.time() - t0 > 0.35:
            return True
        ui.background(screen)
        now = _bs_time.time()
        ui.button(screen, back, "그만두기", "cp_b", (52, 54, 66), size=30)
        ui.text(screen, nm, (WIDTH // 2, 30), 66, col, center=True)
        ui.text(screen, msg, (WIDTH // 2, 116), 34, (226, 232, 250), center=True, bold=False)
        for r, L in enumerate(c["tree"]):
            for i, p in enumerate(L):
                y = pos[(r, i)]
                b = pygame.Rect(X[r], int(y - 39), 400 if r == 0 else 330, 78)
                q = c["P"][p]
                out = r + 1 < len(c["tree"]) and c["tree"][r + 1][i // 2] != p
                me = p == 0
                if r + 1 < 4:                                                     # 이음선
                    y2, x2 = pos[(r + 1, i // 2)], X[r + 1]
                    m = (b.right + x2) // 2
                    lc = (255, 226, 120) if r + 1 < len(c["tree"]) and not out else (84, 92, 140)
                    pygame.draw.lines(screen, lc, False, [(b.right, y), (m, y), (m, y2), (x2, y2)], 5 if lc[0] > 200 else 3)
                GLASSUI.rect(screen, (86, 104, 214) if me else (30, 34, 66) if out else (48, 58, 116), b, border_radius=22, lip=4)
                if r == 0:
                    for j, a in enumerate(q["deck"]):
                        _cupm_face(screen, a, b.x + 42 + j * 60, y, 62)
                    ui.text(screen, q["nm"], (b.x + 212, b.y + 23), 26 if len(q["nm"]) > 4 else 30, (150, 156, 184) if out else (255, 255, 255))
                else:
                    _cupm_face(screen, q["deck"][0], b.x + 44, y, 62)
                    ui.text(screen, q["nm"], (b.x + 88, b.y + 20), 32, (150, 156, 184) if out else (255, 255, 255))
                s = c["sc"].get((r, i // 2))
                if s:
                    ui.text(screen, str(s[i % 2]), (b.right - 34, b.y + 16), 36, (255, 226, 120) if s[i % 2] == 2 else (170, 178, 206), center=True)
        for r in range(len(c["tree"]), 4):                                        # 아직 빈 칸
            for i in range(8 >> r):
                b = pygame.Rect(X[r], int(pos[(r, i)] - 39), 330, 78)
                pygame.draw.rect(screen, (60, 68, 112), b, 3, border_radius=22)
                ui.text(screen, "?" if r < 3 else "우승", b.center if 0 else (b.centerx, b.y + 20), 30, (110, 120, 164), center=True)
        _cupm_cup(screen, 1545, 690 + 6 * math.sin(now * 2), 90, col)
        ui.button(screen, go, btn, "cp_go", (49, 130, 246), size=44)
        _mi_strip(screen)
        pygame.display.flip()


def _cupm_order(screen, c, used, fused, sc):
    """이번 판에 내보낼 캐릭터 고르기. 반환 캐릭터 / None"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    fo = c["P"][_cupm_foe(c)]
    A = [pygame.Rect(WIDTH // 2 - 600 + i * 410, 560, 380, 400) for i in range(3)]
    back = pygame.Rect(60, 40, 170, 70)
    deck = c["P"][0]["deck"]
    t0 = _bs_time.time()
    while True:
        k = _cupm_wait(ui, clk, back, [(a, r) for a, r in zip(deck, A) if a not in used])
        if k == "back":
            return None
        if k is not None and _bs_time.time() - t0 > 0.35:
            _sfx("pick", 0.9)
            return k
        ui.background(screen)
        ui.button(screen, back, "그만두기", "cp_ob", (52, 54, 66), size=30)
        ui.text(screen, "%s  ·  나 %d : %d %s" % (_CUPM_RND[c["r"]], sc[0], sc[1], fo["nm"]), (WIDTH // 2, 36), 64, (255, 255, 255), center=True)
        ui.text(screen, "상대가 가진 캐릭터 (누가 나올지는 몰라요)", (WIDTH // 2, 150), 30, (206, 214, 240), center=True, bold=False)
        for i, a in enumerate(fo["deck"]):
            r = pygame.Rect(WIDTH // 2 - 480 + i * 330, 200, 300, 240)
            GLASSUI.rect(screen, (34, 30, 44) if a in fused else (112, 44, 66), r, border_radius=28, lip=5)
            _cupm_face(screen, a, r.centerx, r.y + 100, 150)
            ui.text(screen, _tl_name(a), (r.centerx, r.y + 188), 28, (140, 140, 160) if a in fused else (255, 255, 255), center=True)
            if a in fused:
                ui.text(screen, "이미 나옴", (r.centerx, r.y + 90), 34, (255, 200, 200), center=True)
        ui.text(screen, "내보낼 캐릭터를 골라요 (한 번 나온 캐릭터는 못 나와요)", (WIDTH // 2, 484), 36, (255, 232, 150), center=True)
        for a, r in zip(deck, A):
            o = a in used
            hv = 0 if o else ui._h("cpo" + a, r)
            q = r.move(0, int(-10 * hv))
            screen.blit(GLASSUI.slab(q.w, q.h, (40, 42, 60) if o else (70, 90, 210), 230, 36, 6, glow=(255, 236, 160) if hv > 0.5 else None), q.topleft)
            _cupm_face(screen, a, q.centerx, q.y + 150, 220)
            ui.text(screen, _tl_name(a), (q.centerx, q.y + 282), 38, (140, 146, 170) if o else (255, 255, 255), center=True)
            ui.text(screen, "이미 나옴" if o else "누르면 바로 시작", (q.centerx, q.y + 338), 25, (190, 198, 226), center=True, bold=False)
        pygame.display.flip()


def _cupm_home(screen):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    R = [pygame.Rect(WIDTH // 2 - 936 + i * 376, 250, 368, 560) for i in range(5)]
    while True:
        rec = _cupm_rec()
        k = _cupm_wait(ui, clk, back, [(min(rec["lv"], 4), R[min(rec["lv"], 4)])] + [(i, r) for i, r in enumerate(R)])
        if k == "back":
            return None
        if k is not None:
            if k <= rec["lv"]:
                return k
            ui.toast("%s 우승하면 열려요" % _CUPM_LV[k - 1][0])
        ui.background(screen)
        now = _bs_time.time()
        ui.button(screen, back, "← 뒤로", "cp_hb", (52, 54, 66), size=30)
        ui.text(screen, "컵 대회", (WIDTH // 2, 36), 80, (255, 255, 255), center=True)
        ui.text(screen, "캐릭터 셋을 들고 나가는 8강 토너먼트  ·  세 판 두 승", (WIDTH // 2, 150), 32, (206, 214, 240), center=True, bold=False)
        for i, r in enumerate(R):
            op = i <= rec["lv"]
            nm, col = _CUPM_LV[i]
            hv = ui._h("cph%d" % i, r) if op else 0
            q = r.move(0, int(-8 * hv))
            screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(v * (0.42 if op else 0.16)) for v in col), 226, 44, 8, glow=col if hv > 0.5 else None), q.topleft)
            _cupm_cup(screen, q.centerx, q.y + 210 + (6 * math.sin(now * 2 + i) if op else 0), 120, col if op else (70, 74, 100))
            ui.text(screen, nm, (q.centerx, q.y + 372), 48, (255, 255, 255) if op else (130, 138, 170), center=True)
            ui.text(screen, ("우승!" if i < rec["best"] else "도전할 수 있어요") if op else "잠김", (q.centerx, q.y + 440), 30, (255, 230, 140) if i < rec["best"] else (200, 210, 236) if op else (130, 138, 170), center=True, bold=False)
            ui.text(screen, "우승 별가루 %d" % (100 + 50 * i), (q.centerx, q.y + 490), 26, (214, 222, 246) if op else (110, 116, 150), center=True, bold=False)
        ui.text(screen, "지금까지 우승 %d번" % rec["win"], (WIDTH // 2, 870), 36, (255, 232, 150), center=True)
        ui.draw_toasts(screen)
        _mi_strip(screen)
        pygame.display.flip()


def run_cup(screen, font, kc):
    while True:
        lv = _cupm_home(screen)
        if lv is None:
            return
        deck = []
        while len(deck) < 3:
            a = _bs_pick(screen, _CUPM_LV[lv][0], "%d번째 캐릭터를 골라요 (셋이 한 팀)" % (len(deck) + 1), exclude=("heist_safe", "sandbag", "random") + tuple(deck), random_token=True)
            if a is None:
                if not deck:
                    break
                deck.pop()
                continue
            deck.append(random.choice([x for x in _cupm_ids() if x not in deck]) if a == "random" else a)
        if len(deck) < 3:
            continue
        c = _cupm_new(deck, lv)
        for a in deck:
            _ux_recent(a)
        won = _cupm_play(screen, font, kc, c)
        _bs_music("menu")
        _ac_check()
        _pg_save()
        if won is not None:
            _cupm_bracket(screen, c, "%s 우승! 별가루 +%d" % (_CUPM_LV[lv][0], 100 + 50 * lv) if won else "%s에서 떨어졌어요. 다시 도전해 봐요" % _CUPM_RND[c["r"]], "확인")


def _cupm_play(screen, font, kc, c):
    """대회 하나. True 우승 / False 탈락 / None 그만둠"""
    while True:
        fo = c["P"][_cupm_foe(c)]
        if not _cupm_bracket(screen, c, "%s 상대: %s" % (_CUPM_RND[c["r"]], fo["nm"]), "%s 시작" % _CUPM_RND[c["r"]]):
            return None
        sc, used, fused = [0, 0], [], []
        while max(sc) < 2:
            a = _cupm_order(screen, c, used, fused, sc)
            if a is None:
                return None
            b = c["R"].choice([x for x in fo["deck"] if x not in fused])
            res = _cupm_fight(screen, font, kc, a, b, c, sc)
            _bs_music("menu")
            if res == "quit":
                return None
            used.append(a)
            fused.append(b)
            sc[0 if res == "win" else 1] += 1
            _ml_gain(a, 35 if res == "win" else 12)
            _mi_add("chars", arch=a)
        win = sc[0] == 2
        i = c["tree"][-1].index(0)
        c["sc"][(c["r"], i // 2)] = tuple(sc) if i % 2 == 0 else (sc[1], sc[0])
        _mi_add("play")
        if win:
            _mi_add("win")
        _cupm_sim_round(c, win)
        if not win:
            return False
        if c["r"] == 2:
            rec = _cupm_rec()
            rec["win"] += 1
            rec["best"] = max(rec["best"], c["lv"] + 1)
            rec["lv"] = min(4, max(rec["lv"], c["lv"] + 1))
            _mi_data()["dust"] += 100 + 50 * c["lv"]
            _sfx("tier", 1.0)
            return True
        _mi_data()["dust"] += 15
        c["r"] += 1


_cupm_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _cupm_pgclean_prev(s)
    r = s.get("cup") if isinstance(s.get("cup"), dict) else {}
    out["cup"] = {"lv": _bk_int(r.get("lv"), 0, 4, 0), "win": _bk_int(r.get("win"), 0, 99999, 0), "best": _bk_int(r.get("best"), 0, 5, 0)}
    return out
