# ================ V158: 황금 뱃지 켜고 끄기 + 리그 설정 기억 ================
_LG_SET["gold"] = True
_LGC_R = pygame.Rect(WIDTH // 2 - 290 - 372, 950, 372, 84)
_lgcf_gold, _lgcf_draw, _lgcf_tap, _lgcf_home, _lgcf_clean = _lg_gold, _lgx_home_draw, _lgx_home_tap, _lg_home, _pg_clean
_LGCF_OK = {"kind": ("season", "tour", "t16", "one"), "mode": ("mix",) + tuple(_LG_MODE), "need": (1, 2, 3), "rule": tuple(_LGX_RULE), "ev": ("auto", "me", "off")}


def _lg_gold(w, m):
    if _LG_SET["gold"]:
        return _lgcf_gold(w, m)


def _lgx_home_draw(screen, ui, st):
    _lgcf_draw(screen, ui, st)
    on = _LG_SET["gold"]
    ui.button(screen, _LGC_R, "황금 뱃지  켜짐" if on else "황금 뱃지  꺼짐", "lg_gold", (214, 150, 30) if on else (46, 50, 92), size=34)


def _lgx_home_tap(st, pos):
    if _LGC_R.collidepoint(pos):
        _LG_SET["gold"] = not _LG_SET["gold"]
        _sfx("tick", 0.8)
    return _lgcf_tap(st, pos)


def _lgcf_load(st):
    c = _lg_rec().get("cfg")
    if isinstance(c, dict):
        for k, L in _LGCF_OK.items():
            if c.get(k) in L:
                st[k] = c[k]
        for k in ("auto", "gold"):
            if isinstance(c.get(k), bool):
                _LG_SET[k] = c[k]


def _lg_home(screen, st):
    if not st.get("cfg"):                                                          # 게임을 켜고 처음 들어왔을 때만 지난 설정을 불러옴
        st["cfg"] = True
        _lgcf_load(st)
    r = _lgcf_home(screen, st)
    c = {k: st[k] for k in _LGCF_OK}
    c.update(auto=bool(_LG_SET["auto"]), gold=bool(_LG_SET["gold"]))
    if _lg_rec().get("cfg") != c:
        _lg_rec()["cfg"] = c
        _pg_save()
    return r


def _pg_clean(s):
    out = _lgcf_clean(s)
    try:
        c = s["lg"]["cfg"]
        if all(c.get(k) in L for k, L in _LGCF_OK.items()):
            out["lg"]["cfg"] = {**{k: c[k] for k in _LGCF_OK}, "auto": bool(c.get("auto")), "gold": bool(c.get("gold", True))}
    except Exception:
        pass
    return out


# ---------------- 승리 예측 기록 ----------------
_lgcf_save, _lgcf_clean2 = _lgc_save, _pg_clean


def _lgc_save(rec, m, win):
    if m.get("guess") is not None:
        g = rec.get("gs")
        if not (isinstance(g, list) and len(g) == 4):
            g = [0, 0, 0, 0]                                                       # 예측한 경기, 맞힌 경기, 지금 연속, 최고 연속
        g[0] += 1
        ok = m["guess"] == win
        g[1] += ok
        g[2] = g[2] + 1 if ok else 0
        g[3] = max(g[3], g[2])
        rec["gs"] = g
    return _lgcf_save(rec, m, win)


def _lgcf_guess():
    g = _lg_rec().get("gs") or [0, 0, 0, 0]
    return "%s통산 %d번 중 %d번 적중  ·  최고 %d연속" % ("%d연속 적중!  ·  " % g[2] if g[2] >= 2 else "", g[0], g[1], g[3])


def _pg_clean(s):
    out = _lgcf_clean2(s)
    try:
        g = [max(0, min(999999, int(v))) for v in s["lg"]["gs"]]
        if len(g) == 4 and g[1] <= g[0]:
            out["lg"]["gs"] = g
    except Exception:
        pass
    return out
