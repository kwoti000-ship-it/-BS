# ================ V145: AI 리그 시즌 — 10팀이 한 번씩 다 붙고 상위 4팀이 플레이오프 ================
def _lgs_rec():
    d = _lg_rec().get("ss")
    return d if isinstance(d, dict) and d.get("tm") else None


def _lgs_new(no):
    """새 시즌: 지난 시즌 1~3위는 남고 나머지는 새로 뽑음. 일정은 한 번씩 다 붙는 돌림판"""
    R = random.Random()
    old = _lgs_rec()
    keep = _lgs_table(old)[:3] if old else []
    n = len(_LG_T)
    L = keep + R.sample([i for i in range(n) if i not in keep], 10 - len(keep))
    R.shuffle(L)
    d = {"no": no, "tm": L, "rd": 0, "tb": {str(t): [0, 0, 0] for t in L}, "res": [], "po": [], "ch": -1}
    _lg_rec()["ss"] = d
    _pg_save()
    return d


def _lgs_table(d):
    """순위: 승수 → 세트 차 → 리그 점수"""
    E = _lg_rec().get("elo") or {}
    return sorted(d["tm"], key=lambda t: (-d["tb"][str(t)][0], -d["tb"][str(t)][2], -float(E.get(_LG_T[t][1], 1000)), t))


def _lgs_today(d):
    """오늘의 경기 [(왼쪽, 오른쪽)]"""
    r = d["rd"]
    if r < 9:
        L = d["tm"]
        q = [L[0]] + L[1:][-r:] + L[1:][:-r] if r else list(L)
        return [(q[i], q[9 - i]) if (i + r) % 2 else (q[9 - i], q[i]) for i in range(5)]
    if r == 9:
        T = _lgs_table(d)
        return [(T[0], T[3]), (T[1], T[2])]
    return [tuple(d["po"][-2:])]


def _lgs_name(r):
    return "%d일차" % (r + 1) if r < 9 else "플레이오프 4강" if r == 9 else "시즌 결승"


def _lgs_put(d, i, a, b, s):
    """경기 결과를 적음"""
    d["res"].append([d["rd"], i, a, b, int(s[0]), int(s[1])])
    w, l = (a, b) if s[0] > s[1] else (b, a)
    if d["rd"] < 9:
        k = abs(int(s[0]) - int(s[1]))
        d["tb"][str(w)][0] += 1
        d["tb"][str(l)][1] += 1
        d["tb"][str(w)][2] += k
        d["tb"][str(l)][2] -= k
    else:
        d["po"].append(w)
        if d["rd"] == 10:
            d["ch"] = w
            r = _lg_rec()
            r["cup"][_LG_T[w][1]] = int(r["cup"].get(_LG_T[w][1], 0) or 0) + 1


def _lgs_story(d, a, b):
    """이 경기가 왜 볼 만한지 한 줄 (실제 순위·전적에서)"""
    T = _lgs_table(d)
    x, y = T.index(a) + 1, T.index(b) + 1
    h = _lgc_h2h(a, b)
    if d["rd"] == 10:
        return "이기면 시즌 우승"
    if d["rd"] == 9:
        return "지면 탈락, 이기면 결승"
    if d["rd"] >= 2:
        if x + y <= 3:
            return "1위와 2위의 맞대결"
        if d["rd"] >= 6 and {x, y} & {4, 5}:
            return "플레이오프 막차가 걸린 경기"
        if min(x, y) == 1 and max(x, y) >= 8:
            return "선두를 잡으면 대이변"
        if abs(x - y) <= 1:
            return "%d위와 %d위, 순위가 바뀔 수 있음" % (min(x, y), max(x, y))
    if sum(h) >= 2 and h[0] == h[1]:
        return "상대 전적 %d 대 %d 동률" % h
    if sum(h) >= 2:
        return "상대 전적 %d 대 %d" % h
    return "'%s'  vs  '%s'" % (_LG_T[a][4], _LG_T[b][4])


def _lgs_run(screen, font, kc, need, want):
    ui = _ui_for_screen()
    ui.enter()
    clk, bt = pygame.time.Clock(), _LgBtns()
    d = _lgs_rec() or _lgs_new(1)
    R = random.Random()
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        now = _bs_time.time()
        G = _lgs_today(d) if d["ch"] < 0 else []
        done = {q[1]: q for q in d["res"] if q[0] == d["rd"]}
        todo = [i for i in range(len(G)) if i not in done]
        play = None
        BX = [pygame.Rect(1010, 214 + i * 148, 906, 134) for i in range(len(G))]
        for k, v in _lg_events(bt):
            if k == "btn":
                if v == "quit":
                    return
                if v == "new" or v == "ok" and d["ch"] >= 0:
                    d = _lgs_new(d["no"] + 1)
                    _lgt_show(screen, d["no"])
                    _lgm_show(screen, d["no"])
                    t0 = now
                    break
                if v == "star":
                    _lgas_play(screen, font, kc, d, need, want)
                    _bs_music("menu")
                    t0 = _bs_time.time()
                    break
                if v == "meta":
                    _lgt_show(screen, d["no"])
                    _lgm_show(screen, d["no"])
                    break
                if v == "rest" and todo:
                    for i in todo:
                        _lgs_put(d, i, G[i][0], G[i][1], _lg_quick({"R": R, "need": need, "want": want}, *G[i]))
                    _pg_save()
                    _sfx("round", 0.8)
                    break
                if v in ("next", "ok"):
                    if todo:
                        play = todo[0]
                    else:
                        d["rd"] += 1
                        _pg_save()
                        _sfx("round", 0.8)
                        break
            elif k == "down":
                play = next((i for i in todo if BX[i].collidepoint(v)), play)
        if play is not None:
            a, b = G[play]
            m = _lg_new(a, b, need, want, "시즌 %d  %s" % (d["no"], _lgs_name(d["rd"])))
            _lg_match(screen, font, kc, m)
            _lgs_put(d, play, a, b, m["s"])
            _pg_save()
            _bs_music("menu")
            t0 = _bs_time.time()
            continue
        ui.update_mouse()
        ui.background(screen)
        T = _lgs_table(d)
        _lg_t(screen, "AI 리그 시즌 %d" % d["no"], (WIDTH // 2, 26), 64)
        if d["ch"] >= 0:                                                           # 시즌 우승
            c = d["ch"]
            u = now - t0
            q = _lg_logo(c, 420)
            screen.blit(q, q.get_rect(center=(WIDTH // 2 + 470, 470 + int(10 * math.sin(now * 2)))))
            _lg_t(screen, "시즌 우승", (WIDTH // 2 + 470, 150), 60, (255, 226, 120))
            _lg_t(screen, _LG_T[c][0], (WIDTH // 2 + 470, 720), 84)
            _lg_t(screen, "    ".join(_LG_T[c][6]), (WIDTH // 2 + 470, 840), 36, (226, 232, 250))
            for i in range(40):
                x = 1000 + (i * 137 + int(u * 60) * (1 + i % 3)) % 940
                y = (i * 211 + int(u * (120 + i % 5 * 40))) % 960
                pygame.draw.rect(screen, ((255, 226, 120), (120, 220, 255), (255, 130, 170))[i % 3], (x, y, 12, 18))
        else:
            _lg_t(screen, "%s   %s" % (_lgs_name(d["rd"]), "보고 싶은 경기를 누르세요" if todo else "오늘 경기가 끝났어요"), (1010, 150), 36, (255, 232, 150), al="l")
            for i, (a, b) in enumerate(G):
                r = BX[i]
                q = done.get(i)
                pygame.draw.rect(screen, (13, 16, 36), r, border_radius=26)
                pygame.draw.rect(screen, (90, 100, 150) if q else (214, 60, 80), r, 3, border_radius=26)
                for t, x, al in ((a, r.x + 62, "l"), (b, r.right - 62, "r")):
                    g = _lg_logo(t, 96)
                    lose = q and (q[4] < q[5]) == (t == a)
                    screen.blit(g, g.get_rect(center=(x, r.y + 56)))
                    _lg_t(screen, _LG_T[t][0], (x + (62 if al == "l" else -62), r.y + 18), 32, (130, 138, 170) if lose else (255, 255, 255), al=al, mw=250)
                    v = d["tb"][str(t)]
                    _lg_t(screen, "%d위  %d승 %d패" % (T.index(t) + 1, v[0], v[1]), (x + (62 if al == "l" else -62), r.y + 58), 22, (176, 186, 220), al=al, sh=False)
                _lg_t(screen, "%d : %d" % (q[4], q[5]) if q else "VS", (r.centerx, r.y + 22), 46, (255, 232, 150) if q else (255, 255, 255))
                _lg_t(screen, "끝남" if q else _lgs_story(d, a, b), (r.centerx, r.y + 94), 24, (150, 160, 196) if q else (255, 214, 140), mw=700)
        bx = pygame.Rect(64, 140, 920, 846)                                        # 순위표
        _lg_box(screen, bx)
        for x, h in ((bx.x + 60, "순위"), (bx.x + 560, "승"), (bx.x + 660, "패"), (bx.x + 770, "세트 차"), (bx.x + 866, "최근")):
            _lg_t(screen, h, (x, bx.y + 14), 24, (255, 232, 150))
        for i, t in enumerate(T):
            y = bx.y + 56 + i * 78
            if i < 4:
                pygame.draw.rect(screen, (30, 40, 84), (bx.x + 12, y, bx.w - 24, 72), border_radius=18)
            _lg_t(screen, str(i + 1), (bx.x + 60, y + 14), 38, (255, 226, 120) if i < 4 else (190, 198, 226))
            g = _lg_logo(t, 66)
            screen.blit(g, g.get_rect(center=(bx.x + 140, y + 36)))
            _lg_t(screen, _LG_T[t][0], (bx.x + 190, y + (6 if d["ch"] < 0 and 2 <= d["rd"] < 9 else 14)), 34, al="l", mw=310)
            _lgpo_draw(screen, d, t, bx.x + 190, y + 47)
            v = d["tb"][str(t)]
            for x, s in ((bx.x + 560, str(v[0])), (bx.x + 660, str(v[1])), (bx.x + 770, "%+d" % v[2] if v[2] else "0")):
                _lg_t(screen, s, (x, y + 16), 34)
            F = [(q[4] > q[5]) == (q[2] == t) for q in d["res"] if t in (q[2], q[3])][-3:]
            for j, o in enumerate(F):
                pygame.draw.circle(screen, (96, 226, 140) if o else (255, 100, 100), (bx.x + 844 + j * 24, y + 36), 9)
        _lg_t(screen, "위 4팀이 플레이오프에 올라가요", (bx.centerx, bx.bottom + 6), 22, (190, 200, 230), sh=False)
        if d["ch"] >= 0:
            B = [("quit", "나가기", False), ("new", "다음 시즌", True)]
        elif todo:
            B = [("quit", "나가기", False), ("rest", "나머지는 결과만", False), ("next", "다음 경기 보기", True)]
        else:
            B = [("quit", "나가기", False), ("next", "우승팀 보기" if d["rd"] == 10 else "다음: " + _lgs_name(d["rd"] + 1), True)]
        _lgn_draw(screen, d, now)
        if _lgas_ready(d):
            B.insert(1, ("star", "올스타전 보기", True))
        if d["no"] > 1:
            B.insert(1, ("meta", "이적 · 밸런스", False))
        bt.draw(screen, ui, B)
        pygame.display.flip()


_lgs_clean_prev = _pg_clean


def _pg_clean(s):
    out = _lgs_clean_prev(s)
    r = s.get("lg") if isinstance(s.get("lg"), dict) else {}
    d = r.get("ss")
    try:                                                                           # 모양이 조금이라도 이상하면 시즌만 버림
        n = len(_LG_T)
        tm = [int(t) for t in d["tm"]]
        assert len(set(tm)) == 10 and all(0 <= t < n for t in tm)
        tb = {str(t): [max(-99, min(99, int(x))) for x in d["tb"][str(t)][:3]] for t in tm}
        assert all(len(v) == 3 for v in tb.values())
        res = [[int(x) for x in q] for q in d["res"][:60] if len(q) == 6 and int(q[2]) in tm and int(q[3]) in tm]
        po = [int(t) for t in d["po"][:3] if int(t) in tm]
        rd, ch = max(0, min(10, int(d["rd"]))), int(d["ch"])
        assert rd < 10 or len(po) >= 2
        out["lg"]["ss"] = {"no": max(1, min(9999, int(d["no"]))), "tm": tm, "rd": rd, "tb": tb, "res": res, "po": po, "ch": ch if ch in tm else -1}
    except Exception:
        pass
    return out
