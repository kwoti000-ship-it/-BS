# ================ V157: 이적 시장 — 시즌이 바뀔 때 선수들이 팀을 옮김 (이름·성격·장기·기록이 함께 이동) ================
_LGT0 = [tuple(q) for q in _LG_T]
_lgt_trait0, _lgt_sig0 = _lga2_trait, _lg_sig
_lgt_new_prev, _lgt_run_prev, _lgt_pts_prev, _lgt_clean_prev = _lgs_new, run_league, _lgn_points, _pg_clean


def _lgt_mv():
    r = _lg_rec()
    if not isinstance(r.get("mv"), dict):
        r["mv"] = {}
    return r["mv"]                                                                 # {"BUL0": "OWL2"} = 불타는 황소 0번 자리에 지금 한밤 부엉이단 출신 2번 선수


_LGT_IX = {q[1]: i for i, q in enumerate(_LGT0)}


def _lgt_org(t, j):
    """이 자리에 있는 선수의 원래 (팀, 자리)"""
    k = _lgt_mv().get("%s%d" % (_LGT0[t][1], j)) if t < _LGA_N else None
    return (_LGT_IX[k[:-1]], int(k[-1])) if k else (t, j)


def _lgt_apply():
    for t in range(_LGA_N):
        n = tuple(_LGT0[a][6][b] for a, b in (_lgt_org(t, j) for j in range(3)))
        if _LG_T[t][6] != n:
            _LG_T[t] = _LGT0[t][:6] + (n,)


def _lgb_trait(team, seat):
    if team >= _LGA_N:
        team, seat = _LGA_FROM.get((team, seat), (0, seat))
    return _lgt_trait0(*_lgt_org(team, seat))


def _lg_sig(team, seat):
    return _lgt_sig0(*_lgt_org(team, seat)) if team < _LGA_N else _lgt_sig0(team, seat)


def _lgt_swap(a, b):
    """두 자리의 선수를 맞바꿈. 통산·맞대결 기록도 선수를 따라감"""
    r, M = _lg_rec(), _lgt_mv()
    x, y = _lgn_pk(*a), _lgn_pk(*b)
    p, q = _lgt_org(*a), _lgt_org(*b)
    for k, o, s in ((x, q, a), (y, p, b)):
        if o == s:
            M.pop(k, None)
        else:
            M[k] = "%s%d" % (_LGT0[o[0]][1], o[1])
    f = lambda k: y if k == x else x if k == y else k
    for n in ("pl", "sp"):
        if isinstance(r.get(n), dict):
            r[n] = {f(k): v for k, v in r[n].items()}
    if isinstance(r.get("du"), dict):
        r["du"] = {">".join(f(k) for k in z.split(">")): v for z, v in r["du"].items()}
    _lgt_apply()


def _lgt_market(d):
    """지난 시즌 순위와 기록으로 세 건: 윗팀이 아랫팀 에이스를 데려오고, 나머지는 분위기 바꾸기"""
    T, sp, R = _lgs_table(d), _lgn_rec()["sp"], random.Random()
    P = [(0, 9, True), (2, 7, False), (4, 5, False)]
    out = []

    def val(t, j):
        v = sp.get(_lgn_pk(t, j))
        return (v[3] * 3 + v[1] / float(max(1, v[0]))) if v and v[0] >= 2 else None
    for hi, lo, ace in P:
        a, b = T[hi], T[lo]
        A, B = [val(a, j) for j in range(3)], [val(b, j) for j in range(3)]
        if ace and None not in A and None not in B:
            i, j = min(range(3), key=lambda k: A[k]), max(range(3), key=lambda k: B[k])
            v = sp[_lgn_pk(b, j)]
            why = "지난 시즌 %d경기 %d킬" % (v[0], v[1])
        else:
            i, j, why = R.randrange(3), R.randrange(3), "맞교환"
        out.append([_LG_T[b][6][j], b, a, _LG_T[a][6][i], why])                    # [온 선수, 전 팀, 새 팀, 맞바꾼 선수, 이유]
        _lgt_swap((a, i), (b, j))
    return out


def _lgs_new(no):
    d = _lgs_rec()
    r = _lg_rec()
    r["tn"] = _lgt_market(d) if no > 1 and d and d["ch"] >= 0 else []
    return _lgt_new_prev(no)


def _lgt_show(screen, no):
    """이적 소식 화면"""
    L = _lg_rec().get("tn") or []
    if not L:
        return
    ui = _ui_for_screen()
    clk, bt = pygame.time.Clock(), _LgBtns()
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        u = _bs_time.time() - t0
        for k, v in _lg_events(bt):
            if k == "btn" and u > 0.3:
                return
        ui.update_mouse()
        ui.background(screen)
        _lg_t(screen, "시즌 %d 이적 소식" % no, (WIDTH // 2, 30), 64)
        _lg_t(screen, "성격과 장기 캐릭터, 통산 기록은 선수를 따라가요", (WIDTH // 2, 116), 28, (200, 210, 236))
        for i, (p, a, b, q, why) in enumerate(L):
            e = min(1.0, max(0.0, u - 0.15 - i * 0.25) / 0.3)
            r = pygame.Rect(170, 190 + i * 268, WIDTH - 340, 244)
            r.x += int((1 - e) ** 3 * WIDTH)
            pygame.draw.rect(screen, (13, 16, 36), r, border_radius=30)
            pygame.draw.rect(screen, _LG_T[b][2], r, 4, border_radius=30)
            for t, x in ((a, r.x + 150), (b, r.right - 150)):
                g = _lg_logo(t, 150)
                screen.blit(g, g.get_rect(center=(x, r.y + 100)))
                _lg_t(screen, _LG_T[t][0], (x, r.y + 188), 28, (200, 210, 236), mw=270)
            _lg_t(screen, p, (r.centerx, r.y + 24), 62)
            y = r.y + 122
            pygame.draw.line(screen, _LG_T[b][2], (r.centerx - 230, y), (r.centerx + 210, y), 8)
            pygame.draw.polygon(screen, _LG_T[b][2], [(r.centerx + 240, y), (r.centerx + 202, y - 20), (r.centerx + 202, y + 20)])
            _lg_t(screen, "%s   ·   반대로 간 선수: %s" % (why, q), (r.centerx, r.y + 154), 30, (255, 232, 150), mw=760)
        bt.draw(screen, ui, [("go", "확인", True)])
        pygame.display.flip()


def _lgn_points(m):
    """친정팀을 만나면 관전 포인트 맨 앞에"""
    out, T = _lgt_pts_prev(m), m["t"]
    for p, a, b, q, _ in _lg_rec().get("tn") or []:
        for nm, frm, to in ((p, a, b), (q, b, a)):
            if set(T) == {frm, to} and nm in _LG_T[to][6]:
                return [_lg_josa("%s, 친정팀 %s 상대로 만난다" % (nm, _LG_T[frm][0]))] + out[:2]
    return out


def run_league(*a, **k):
    _lgt_apply()
    return _lgt_run_prev(*a, **k)


def _pg_clean(s):
    out = _lgt_clean_prev(s)
    try:
        r = s["lg"]
        M = {str(k): str(v) for k, v in dict(r.get("mv") or {}).items()}
        ok = lambda k: k[:-1] in _LGT_IX and k[-1:] in ("0", "1", "2")
        if M and all(ok(k) and ok(v) and k != v for k, v in M.items()) and set(M) == set(M.values()):      # 자리와 선수가 꼭 맞아떨어질 때만
            out["lg"]["mv"] = M
        L = [[str(q[0])[:12], int(q[1]), int(q[2]), str(q[3])[:12], str(q[4])[:40]] for q in list(r.get("tn") or [])[:6]]
        if L and all(0 <= q[1] < _LGA_N and 0 <= q[2] < _LGA_N for q in L):
            out["lg"]["tn"] = L
    except Exception:
        pass
    return out
