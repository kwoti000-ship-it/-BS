# ================ V161: 명예의 전당 — 시즌마다 우승팀 · 결승 상대 · MVP · 킬 1위 ================
_lghf_put, _lghf_clean = _lgs_put, _pg_clean


def _lgs_put(d, i, a, b, s):
    _lghf_put(d, i, a, b, s)
    if d["rd"] != 10 or d["ch"] < 0:
        return
    A = {q[0]: q for q in _lgn_awards()}
    o = lambda k: ["%s" % A[k][1], _LG_T[A[k][2]][1], A[k][3]] if k in A else None
    c = d["ch"]
    r = _lg_rec()
    H = [q for q in (r.get("hf") or []) if q[0] != d["no"]]
    H.append([d["no"], _LG_T[c][1], _LG_T[b if c == a else a][1], list(_LG_T[c][6]), "%d:%d" % (max(s), min(s)), o("시즌 MVP"), o("킬 1위")])
    r["hf"] = H[-60:]


def _lghf_draw(sc, pg):
    """기록실 '명예의 전당' 한 쪽 (최근 시즌부터 5개씩)"""
    H = (_lg_rec().get("hf") or [])[::-1]
    ix = {q[1]: k for k, q in enumerate(_LG_T)}
    if not H:
        _lg_box(sc, pygame.Rect(64, 140, WIDTH - 128, 830))
        _lg_t(sc, "아직 끝난 시즌이 없어요. 시즌 결승까지 보면 여기에 이름이 남습니다", (WIDTH // 2, 530), 36)
        return
    n = {}
    for q in H:
        n[q[1]] = n.get(q[1], 0) + 1
    k = max(sorted(n), key=lambda x: n[x])
    if n[k] >= 2 and k in ix and list(n.values()).count(n[k]) == 1:
        _lg_t(sc, _lg_josa("최다 우승  %s %d번" % (_LG_T[ix[k]][0], n[k])), (WIDTH // 2, 106), 28, (255, 226, 120))
    for i, (no, c, l, P, s, mv, kl) in enumerate(H[pg * 5:pg * 5 + 5]):
        r = pygame.Rect(64, 150 + i * 166, WIDTH - 128, 154)
        t = ix.get(c, 0)
        pygame.draw.rect(sc, tuple(int(v * 0.26) for v in _LG_T[t][2]), r, border_radius=28)
        pygame.draw.rect(sc, _LG_T[t][2], r, 3, border_radius=28)
        _lg_t(sc, "시즌 %d" % no, (r.x + 110, r.y + 52), 40, (255, 232, 150))
        g = _lg_logo(t, 130)
        sc.blit(g, g.get_rect(center=(r.x + 300, r.centery)))
        _lg_t(sc, _LG_T[t][0], (r.x + 390, r.y + 18), 48, al="l", mw=430)
        _lg_t(sc, "   ".join(P), (r.x + 390, r.y + 78), 27, (226, 232, 250), al="l", mw=430)
        _lg_t(sc, "결승 %s  %s" % (s, _LG_T[ix[l]][0] if l in ix else l), (r.x + 390, r.y + 114), 24, (180, 190, 220), al="l", sh=False)
        for x, h, q in ((r.x + 1040, "시즌 MVP", mv), (r.x + 1500, "킬 1위", kl)):
            _lg_t(sc, h, (x, r.y + 16), 24, (255, 226, 120))
            _lg_t(sc, q[0] if q else "기록 없음", (x, r.y + 46), 42 if q else 30, (255, 255, 255) if q else (150, 158, 190), mw=360)
            if q:
                _lg_t(sc, "%s  ·  %s" % (_LG_T[ix[q[1]]][0] if q[1] in ix else q[1], q[2]), (x, r.y + 108), 24, (200, 210, 236), mw=420, sh=False)


def _pg_clean(s):
    out = _lghf_clean(s)
    try:
        TG, L = {q[1] for q in _LGT0}, []
        W = lambda q: [str(q[0])[:12], str(q[1]), str(q[2])[:20]] if q and q[1] in TG else None
        for q in list(s["lg"].get("hf") or [])[-60:]:
            if q[1] in TG and q[2] in TG:
                L.append([max(1, min(9999, int(q[0]))), q[1], q[2], [str(x)[:12] for x in q[3][:3]], str(q[4])[:6], W(q[5]), W(q[6])])
        if L:
            out["lg"]["hf"] = L
    except Exception:
        pass
    return out
