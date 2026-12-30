# ================ V153: 시즌 메타 — 시즌이 바뀔 때마다 지난 기록으로 캐릭터 힘을 다시 맞춤 (중계 경기에서만) ================
_LGM = {"k": 0.28, "step": 0.12, "cap": 0.35, "min": 3}


def _lgm_rec():
    r = _lg_rec()
    q = r.get("mt")
    if not isinstance(q, dict):
        q = r["mt"] = {}
    q.setdefault("c", {})                                                          # 이번 시즌 기록 {캐릭터: [판, 승]}
    q.setdefault("d", {})                                                          # 지금까지 쌓인 조정 {캐릭터: 로그 배율}
    q.setdefault("last", [])                                                       # 이번 시즌 변화 [캐릭터, 변화, 판, 승]
    q.setdefault("n", 0)
    return q


_lgm_play_prev, _lgm_new_prev, _lgm_k_prev, _lgm_score_prev, _lgm_clean_prev = _lg_play, _lgs_new, _lgp_k, _lg_score_of, _pg_clean


def _lg_play(screen, font, kc, m, cast):
    win = _lgm_play_prev(screen, font, kc, m, cast)
    try:
        A, C = [set(q) for q in m["pk"]], _lgm_rec()["c"]
        for t in (0, 1):
            for a in A[t] - A[1 - t]:                                              # 양쪽에 다 나온 캐릭터는 세지 않음
                q = C.setdefault(a, [0, 0])
                q[0] += 1
                q[1] += t == win
    except Exception:
        pass
    return win


def _lgm_turn():
    """시즌 교체: 많이 이긴 캐릭터는 조금 약하게, 많이 진 캐릭터는 조금 세게. 적게 나온 캐릭터는 덜 바꿈"""
    q, I = _lgm_rec(), set(_lg_ids())
    out = []
    for a, (n, w) in q["c"].items():
        if n < _LGM["min"] or a not in I:
            continue
        v = -_LGM["k"] * (2.0 * w - n) / (n + 6.0)
        v = max(-_LGM["step"], min(_LGM["step"], v))
        o = float(q["d"].get(a, 0.0))
        e = max(-_LGM["cap"], min(_LGM["cap"], o + v))
        if abs(e - o) >= 0.012:
            q["d"][a] = round(e, 4)
            out.append([a, round(e - o, 4), n, w])
    out.sort(key=lambda x: -abs(x[1]))
    q["last"], q["n"], q["c"] = out[:60], sum(v[0] for v in q["c"].values()) // 6, {}


def _lgs_new(no):
    if no > 1:
        _lgm_turn()
    return _lgm_new_prev(no)


def _lgp_k(a, mode):
    return _lgm_k_prev(a, mode) * math.exp(float(_lgm_rec()["d"].get(a, 0.0)))


def _lg_score_of(mode, a, team, mine, foes, ban, plan="mix", why=None):
    """감독도 패치 노트를 봄: 이번 시즌 상향된 캐릭터에 조금 더 손이 감"""
    d = next((q[1] for q in _lgm_rec()["last"] if q[0] == a), 0.0)
    return _lgm_score_prev(mode, a, team, mine, foes, ban, plan, why) + 0.25 * d


def _lgm_show(screen, no):
    """시즌 밸런스 화면: 왼쪽 상향, 오른쪽 하향"""
    ui = _ui_for_screen()
    clk, bt = pygame.time.Clock(), _LgBtns()
    q = _lgm_rec()
    U = [x for x in q["last"] if x[1] > 0 and x[0] in BRAWLER_TYPES]
    D = [x for x in q["last"] if x[1] < 0 and x[0] in BRAWLER_TYPES]
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        u = _bs_time.time() - t0
        for k, v in _lg_events(bt):
            if k == "btn" and u > 0.3:
                return
        ui.update_mouse()
        ui.background(screen)
        _lg_t(screen, "시즌 %d 밸런스 변화" % no, (WIDTH // 2, 26), 64)
        _lg_t(screen, "지난 시즌 중계 %d판의 기록으로 맞췄어요. 중계 경기에만 적용됩니다" % q["n"], (WIDTH // 2, 112), 28, (200, 210, 236))
        for L, x, h, c in ((U, 64, "상향", (110, 235, 150)), (D, WIDTH // 2 + 16, "하향", (255, 130, 130))):
            r = pygame.Rect(x, 164, WIDTH // 2 - 80, 820)
            _lg_box(screen, r)
            _lg_t(screen, "%s %d명" % (h, len(L)), (r.centerx, r.y + 14), 36, c)
            if not L:
                _lg_t(screen, "이번에는 없어요", (r.centerx, r.centery - 20), 34, (170, 180, 210))
            for i, (a, v, n, w) in enumerate(L[:8]):
                y = r.y + 72 + i * 92
                f = _lg_face(a, 80)
                screen.blit(f, f.get_rect(midbottom=(r.x + 70, y + 82)))
                _lg_t(screen, _lg_nm(a), (r.x + 130, y + 8), 34, al="l", mw=430)
                _lg_t(screen, "지난 시즌 %d판 %d승" % (n, w), (r.x + 130, y + 50), 24, (176, 186, 220), al="l", sh=False)
                _lg_t(screen, "%+.0f%%" % ((math.exp(v) - 1) * 100), (r.right - 36, y + 16), 46, c, al="r")
        bt.draw(screen, ui, [("go", "확인", True)])
        pygame.display.flip()


def _pg_clean(s):
    out = _lgm_clean_prev(s)
    try:                                                                           # 모양이 이상한 줄만 버림
        r = s["lg"]["mt"]
        C, D = {}, {}
        for a, v in dict(r.get("c") or {}).items():
            if a in BRAWLER_TYPES:
                n = max(0, min(9999, int(v[0])))
                C[a] = [n, max(0, min(n, int(v[1])))]
        for a, v in dict(r.get("d") or {}).items():
            v = float(v)
            if a in BRAWLER_TYPES and v == v:
                D[a] = max(-_LGM["cap"], min(_LGM["cap"], v))
        L = [[q[0], max(-0.2, min(0.2, float(q[1]))), int(q[2]), int(q[3])] for q in list(r.get("last") or [])[:60] if q[0] in BRAWLER_TYPES and float(q[1]) == float(q[1])]
        out["lg"]["mt"] = {"c": C, "d": D, "last": L, "n": max(0, int(r.get("n", 0)))}
    except Exception:
        pass
    return out
