# ================ V162: 플레이오프 진출 확률 — 남은 일정을 리그 점수로 400번 굴려 봄 ================
_LGPO = {}


def _lgpo_odds(d):
    """{팀: 4위 안에 들 확률}. 결과가 하나 늘 때만 다시 계산"""
    k = (d["no"], d["rd"], len(d["res"]))
    if _LGPO.get("k") != k:
        E, R, L = _lg_rec().get("elo") or {}, random.Random(k[1] * 100 + k[2]), []
        done = {(q[0], q[1]) for q in d["res"]}
        e = {t: float(E.get(_LG_T[t][1], 1000)) for t in d["tm"]}
        for r in range(d["rd"], 9):
            for i, (a, b) in enumerate(_lgs_today(dict(d, rd=r))):
                if (r, i) not in done:
                    L.append((a, b, 1.0 / (1.0 + 10 ** ((e[b] - e[a]) / 400.0))))
        n, N = dict.fromkeys(d["tm"], 0), 400
        for _ in range(N):
            w = {t: d["tb"][str(t)][0] + d["tb"][str(t)][2] * 0.01 + R.random() * 0.02 for t in d["tm"]}
            for a, b, p in L:
                w[a if R.random() < p else b] += 1
            for t in sorted(w, key=lambda t: -w[t])[:4]:
                n[t] += 1
        _LGPO.update(k=k, v={t: x / float(N) for t, x in n.items()} if L else {})
    return _LGPO["v"]


def _lgpo_draw(screen, d, t, x, y):
    if d["ch"] >= 0 or not 2 <= d["rd"] < 9:                                        # 초반 이틀은 볼 게 없어서 안 보여 줌
        return
    p = _lgpo_odds(d).get(t)
    if p is not None:
        s = "진출 확률 %d%%" % round(p * 100) if 0.005 < p < 0.995 else "진출 거의 확실" if p > 0.5 else "진출 거의 어려움"
        _lg_t(screen, s, (x, y), 20, (120, 235, 160) if p > 0.66 else (255, 214, 140) if p > 0.25 else (255, 150, 140), al="l", sh=False)
