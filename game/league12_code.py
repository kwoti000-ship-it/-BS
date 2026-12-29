# ================ V151: 틀어 놓기 — 누르지 않아도 다음 화면·다음 경기로 이어짐 ================
_LGA = {"cont": False}
_LG_SET["auto"] = False
_LGA_R = pygame.Rect(WIDTH // 2 + 290, 950, 372, 84)
_lga_ev_prev, _lga_bdraw_prev, _lga_home_prev, _lga_hd_prev, _lga_ht_prev = _lg_events, _LgBtns.draw, _lg_home, _lgx_home_draw, _lgx_home_tap


def _lga_job(bt):
    """이 화면에서 대신 누를 단추와 기다릴 시간"""
    if not _LG_SET["auto"]:
        return None
    N = [k for k, _ in bt.L]
    if "pause" in N or not N or "skip" in N and "man" not in N or "pv" in N or "tm" in N:      # 경기 중 · 다시보기 · 기록실은 그대로
        return None
    k = next((x for x in ("next", "go", "new") if x in N), None)
    if "man" in N:                                                                 # 밴픽
        return "next", 2.4
    if k is None:
        return ("ok", 14.0) if N == ["quit"] else None                             # 토너먼트 우승 화면
    return k, 16.0 if k == "new" or "rec" in N and "quit" not in N else 10.0 if "rec" in N else 6.0


def _lg_events(bt, keys=()):
    out = _lga_ev_prev(bt, keys)
    now = _bs_time.time()
    d = bt.__dict__
    N = tuple(k for k, _ in bt.L)
    if out and any(k in ("btn", "down", "wheel") for k, _ in out):
        d["a0"] = now
        _LGA["cont"] = False
    if now - d.get("a1", -9.0) > 1.0 or d.get("aN") != N:                          # 새로 들어온 화면이면 처음부터 셈
        d["a0"], d["aN"] = now, N
    d["a1"] = now
    j = _lga_job(bt)
    if j is not None and now - d["a0"] >= j[1] / max(1.0, min(2.0, _LG_SET["spd"])):
        d["a0"] = now
        _LGA["cont"] = True
        out.append(("btn", j[0]))
    return out


def _lga_bdraw(self, sc, ui, L, y=None):
    r = _lga_bdraw_prev(self, sc, ui, L, y)
    j = _lga_job(self)
    if j is not None and "a0" in self.__dict__:                                    # 단추 위에 남은 시간 줄
        q = next((q for k, q in self.L if k == j[0]), None)
        if q is not None:
            u = min(1.0, (_bs_time.time() - self.a0) * max(1.0, min(2.0, _LG_SET["spd"])) / j[1])
            pygame.draw.rect(sc, (255, 226, 120), (q.x + 8, q.y - 4, int((q.w - 16) * (1 - u)), 6), border_radius=3)
    return r


_LgBtns.draw = _lga_bdraw


def _lgx_home_draw(screen, ui, st):
    _lga_hd_prev(screen, ui, st)
    on = _LG_SET["auto"]
    ui.button(screen, _LGA_R, "틀어 놓기  켜짐" if on else "틀어 놓기  꺼짐", "lg_auto", (34, 150, 96) if on else (46, 50, 92), size=34)


def _lgx_home_tap(st, pos):
    if _LGA_R.collidepoint(pos):
        _LG_SET["auto"] = not _LG_SET["auto"]
        _sfx("tick", 0.8)
    return _lga_ht_prev(st, pos)


def _lg_home(screen, st):
    c, _LGA["cont"] = _LGA["cont"], False
    if c and _LG_SET["auto"]:                                                      # 토너먼트·단판이 저절로 끝났으면 바로 새로 시작
        return True
    return _lga_home_prev(screen, st)
