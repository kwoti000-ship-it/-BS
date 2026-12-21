# ---- 공통: 관성 스크롤 (토스처럼 손가락 따라가고, 놓으면 부드럽게 미끄러짐) ----
class _Scroll:
    def __init__(self):
        self.y = 0.0
        self.v = 0.0
        self.max = 0.0
        self.drag = None
        self.moved = False
        self.tap = None

    def event(self, ev, area):
        self.tap = None
        if ev.type == pygame.MOUSEWHEEL:
            self.v -= ev.y * 900.0
        elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) in (4, 5):
            self.v += -900.0 if ev.button == 4 else 900.0
        elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and area.collidepoint(ev.pos):
            import time as _t
            self.drag = [ev.pos[1], self.y, _t.time(), ev.pos[1], ev.pos]
            self.moved = False
            self.v = 0.0
        elif ev.type == pygame.MOUSEMOTION and self.drag is not None:
            import time as _t
            dy = ev.pos[1] - self.drag[0]
            if abs(dy) > 18:
                self.moved = True
            if self.moved:
                now = _t.time()
                ny = self.drag[1] - dy
                if ny < 0 or ny > self.max:            # 끝에서는 고무줄처럼 덜 끌림
                    over = (ny if ny < 0 else ny - self.max)
                    ny = (0 if ny < 0 else self.max) + over * 0.35
                dt = max(0.008, now - self.drag[2])
                self.v = self.v * 0.4 + (-(ev.pos[1] - self.drag[3]) / dt) * 0.6
                self.drag[2], self.drag[3] = now, ev.pos[1]
                self.y = ny
        elif ev.type == pygame.MOUSEBUTTONUP and self.drag is not None:
            if not self.moved:
                self.tap = self.drag[4]
                self.v = 0.0
            self.drag = None

    def update(self, dt):
        if self.drag is None:
            self.y += self.v * dt
            self.v *= max(0.0, 1.0 - 4.2 * dt)
            if abs(self.v) < 8:
                self.v = 0.0
            if self.y < 0:
                self.y += (0 - self.y) * min(1.0, dt * 14)
                self.v *= 0.5
            elif self.y > self.max:
                self.y += (self.max - self.y) * min(1.0, dt * 14)
                self.v *= 0.5


# ---- 리더보드 (모바일용 토스 스타일) ----
def _run_leaderboard(screen, font):
    import time as _t
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    q = StatsQuery()

    def load():
        try:
            r, u = StatsAggregator.leaderboard(q, min_matches=1)
            tot = StatsAggregator.global_totals(q)
        except Exception:
            r, u, tot = [], [], {}
        return r, u, tot

    ranked, unranked, tot = load()
    rows = [(i + 1, s) for i, s in enumerate(ranked)] + [(None, s) for s in unranked]
    sc = _Scroll()
    sel = None
    back = pygame.Rect(60, 40, 170, 70)
    area = pygame.Rect(60, 300, WIDTH - 120, HEIGHT - 330)
    RH = 104
    fb = _ui_font_big
    last = _t.time()
    while True:
        dt = clk.tick(60) / 1000.0
        if _t.time() - last > 8 and sel is None:
            last = _t.time()
            ranked, unranked, tot = load()
            rows = [(i + 1, s) for i, s in enumerate(ranked)] + [(None, s) for s in unranked]
        sc.max = max(0, len(rows) * (RH + 12) - area.h)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                if sel is not None:
                    sel = None; ui.enter()
                else:
                    return True
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1 and back.collidepoint(ev.pos):
                ui.press("lb_back")
                if sel is not None:
                    sel = None; ui.enter()
                    continue
                return True
            if sel is not None:
                if ev.type == pygame.MOUSEBUTTONUP:
                    pass
                continue
            sc.event(ev, area)
            if sc.tap is not None:
                for i, (rk, s) in enumerate(rows):
                    r = pygame.Rect(area.x, area.y + i * (RH + 12) - int(sc.y), area.w, RH)
                    if r.collidepoint(sc.tap):
                        sel = s; ui.enter()
                        try:
                            _w, best = StatsAggregator.counters(s["brawler_id"], q, min_matches=1)
                        except Exception:
                            _w, best = [], []
                        _all = {}
                        for _row in list(_w or []) + list(best or []):
                            if isinstance(_row, dict):
                                _all[_row["foe"]] = _row
                        _al = list(_all.values())
                        sel = dict(s, _good=sorted([x for x in _al if x.get("winrate_vs", 0) > 50], key=lambda x: (-x.get("winrate_vs", 0), -x.get("matches", 0)))[:4],
                                   _bad=sorted([x for x in _al if x.get("winrate_vs", 0) < 50], key=lambda x: (x.get("winrate_vs", 0), -x.get("matches", 0)))[:4])
        sc.update(dt)
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "lb_back", (52, 54, 66), size=30)
        if sel is None:
            ui.text(screen, "리더보드", (260, 44), 56, (255, 255, 255), shadow=False)
            ui.text(screen, "모든 게임 누적 · 눌러서 상세 보기", (262, 112), 26, (139, 149, 161), bold=False, shadow=False)
            stats = [("누적 경기", "%d" % tot.get("total_matches", 0)), ("오늘", "%d" % tot.get("today_matches", 0)),
                     ("플레이 일수", "%d" % tot.get("days_played", 0)), ("누적 대미지", "{:,}".format(int(tot.get("total_damage", 0))))]
            cw = (WIDTH - 120 - 16 * 3) // 4
            for i, (lab, val) in enumerate(stats):
                r = pygame.Rect(60 + i * (cw + 16), 160, cw, 116)
                pygame.draw.rect(screen, (38, 40, 49), r, border_radius=24)
                ui.text(screen, lab, (r.x + 24, r.y + 18), 24, (139, 149, 161), bold=False, shadow=False)
                ui.text(screen, val, (r.x + 24, r.y + 52), 44, (255, 255, 255), shadow=False)
            screen.set_clip(area)
            now = _t.time() - ui.state_t0
            if not rows:
                ui.text(screen, "아직 기록이 없어요 · 한 판 해보세요!", (WIDTH // 2, area.y + 120), 34, (139, 149, 161), center=True, shadow=False)
            for i, (rk, s) in enumerate(rows):
                y = area.y + i * (RH + 12) - int(sc.y)
                if y + RH < area.y or y > area.bottom:
                    continue
                k = max(0.0, min(1.0, (now - min(i, 12) * 0.03) * 4.0))
                k = 1 - (1 - k) ** 3
                r = pygame.Rect(area.x, y + int((1 - k) * 30), area.w, RH)
                pygame.draw.rect(screen, (38, 40, 49), r, border_radius=24)
                rc = {1: (255, 196, 0), 2: (176, 184, 193), 3: (205, 127, 50)}.get(rk, (49, 130, 246) if rk else (80, 84, 96))
                chip = pygame.Rect(r.x + 22, r.y + 22, 60, 60)
                pygame.draw.rect(screen, rc, chip, border_radius=18)
                ui.text(screen, str(rk) if rk else "-", (chip.centerx, chip.y + 12), 30, (255, 255, 255), center=True, shadow=False)
                ui.text(screen, _tl_name(s["brawler_id"]), (r.x + 106, r.y + 18), 36, (255, 255, 255), shadow=False)
                ui.text(screen, "%d경기 · %d승 %d패%s" % (s["matches"], s["wins"], s["losses"], "" if rk else " · 데이터 부족"), (r.x + 106, r.y + 62), 24, (139, 149, 161), bold=False, shadow=False)
                wr = s["winrate"]
                wc = (49, 130, 246) if wr >= 53 else ((240, 82, 82) if wr <= 47 else (255, 255, 255))
                bw = 260
                bx = r.right - bw - 230
                pygame.draw.rect(screen, (55, 58, 70), (bx, r.centery - 7, bw, 14), border_radius=7)
                pygame.draw.rect(screen, wc, (bx, r.centery - 7, int(bw * max(0.0, min(1.0, wr / 100.0))), 14), border_radius=7)
                ui.text(screen, "%.1f%%" % wr, (r.right - 200, r.y + 22), 40, wc, shadow=False)
                ui.text(screen, "KDA %.2f" % s["kda"], (r.right - 200, r.y + 66), 22, (139, 149, 161), bold=False, shadow=False)
            screen.set_clip(None)
        else:
            s = sel
            ui.text(screen, _tl_name(s["brawler_id"]), (260, 44), 56, (255, 255, 255), shadow=False)
            ui.text(screen, BRAWLER_KO_NAME.get(s["brawler_id"], ""), (262, 112), 26, (139, 149, 161), bold=False, shadow=False)
            items = [("승률", "%.1f%%" % s["winrate"]), ("경기", "%d" % s["matches"]), ("승 / 패", "%d / %d" % (s["wins"], s["losses"])),
                     ("픽률", "%.1f%%" % s["pickrate"]), ("KDA", "%.2f" % s["kda"]), ("평균 대미지", "{:,}".format(int(s["avg_damage"])))]
            cw = (WIDTH - 120 - 16 * 2) // 3
            for i, (lab, val) in enumerate(items):
                cx, cy = divmod(i, 2)
                r = pygame.Rect(60 + (i % 3) * (cw + 16), 180 + (i // 3) * 150, cw, 134)
                pygame.draw.rect(screen, (38, 40, 49), r, border_radius=24)
                ui.text(screen, lab, (r.x + 26, r.y + 22), 26, (139, 149, 161), bold=False, shadow=False)
                ui.text(screen, val, (r.x + 26, r.y + 58), 52, (255, 255, 255), shadow=False)
            for j, (ttl, lst, col) in enumerate((("잘 이기는 상대", s.get("_good", []), (49, 130, 246)), ("힘든 상대", s.get("_bad", []), (240, 82, 82)))):
                r = pygame.Rect(60 + j * ((WIDTH - 136) // 2 + 16), 500, (WIDTH - 136) // 2, HEIGHT - 540)
                pygame.draw.rect(screen, (38, 40, 49), r, border_radius=24)
                ui.text(screen, ttl, (r.x + 26, r.y + 22), 32, col, shadow=False)
                if not lst:
                    ui.text(screen, "아직 데이터가 적어요", (r.x + 26, r.y + 84), 26, (139, 149, 161), bold=False, shadow=False)
                for n, row in enumerate(lst):
                    ui.text(screen, "%s   %.0f%% (%d판)" % (_tl_name(row["foe"]), row.get("winrate_vs", 0), row.get("matches", 0)), (r.x + 26, r.y + 84 + n * 54), 30, (255, 255, 255), bold=False, shadow=False)
        ui.draw_toasts(screen)
        pygame.display.flip()


# ---- 경쟁전 추천: 티어표(1대1 기준) + 전적 + 역할 상성 + 조합 ----
_TL_SCORE = {"S+": 74.0, "S": 66.0, "A": 58.0, "B": 50.0, "C": 43.0, "D": 36.0}


def _dr_tier_of(a):
    for t, v in _TL_NOW.items():
        if a in v.split():
            return t
    return "B"


def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):
    mode_key = _dr_mode_key(rec_mode)
    unavailable = set(bans) | set(picks)
    available = [a for a in BRAWLER_TYPES if a not in unavailable]
    perf = dict(_dr_perf_table(mode_key)) or dict(_dr_perf_table(None))
    cb = _dr_counter_boost(mode_key, enemy_picks)
    my_roles = [_drafter_role(a) for a in my_picks]
    en_roles = [_drafter_role(a) for a in enemy_picks]

    def score(a, ban=False):
        prior = _TL_SCORE.get(_dr_tier_of(a), 50.0)
        s = perf.get(a) or {}
        n = s.get("matches") or 0
        conf = min(0.75, n / 20.0)                 # 데이터가 쌓일수록 실전 승률 비중 ↑ (최대 75%)
        wr = s.get("wilson") or s.get("winrate") or prior
        base = prior * (1 - conf) + float(wr) * conf
        r = _drafter_role(a)
        if en_roles:
            base += sum((_DR_COUNTER.get(r, {}).get(er, 1.0) - 1.0) for er in en_roles) * 9.0
        base += (cb.get(a, 0) or 0) * 2.5 * max(conf, 0.3)
        if not ban:
            if my_roles.count(r) >= 1:
                base -= 4.0 * my_roles.count(r)
            if my_picks and "tank" not in my_roles and r == "tank":
                base += 3.0
            if my_picks and not any(x in my_roles for x in ("marksman", "zone")) and r in ("marksman", "zone"):
                base += 3.0
        return base, n

    result = {"mode_key": mode_key, "phase": phase, "bans": [], "picks": [], "counters": [], "tip": "",
              "counter_boost": cb, "my_picks": list(my_picks), "enemy_picks": list(enemy_picks)}
    sc = sorted(((score(a, phase < 3), a) for a in available), key=lambda x: -x[0][0])
    if not sc:
        return result
    if phase >= 3:
        result["picks"] = [(a, _drafter_role(a), v[0]) for v, a in sc[:3]]
        result["counters"] = _dr_build_counter_txt(mode_key, enemy_picks)
        a0 = sc[0][1]
        n0 = sc[0][0][1]
        why = ("실전 %d판 기록 + " % n0) if n0 else ""
        if enemy_picks:
            result["tip"] = "%s%s 티어 · 상대 조합 상대로 %s 계열이 유리해요" % (why, _dr_tier_of(a0), _DR_ROLE_KO.get(_drafter_role(a0), "만능형"))
        else:
            result["tip"] = "%s%s 티어 · 먼저 뽑기 좋은 안정적인 픽이에요" % (why, _dr_tier_of(a0))
    else:
        result["bans"] = [(a, _drafter_role(a)) for v, a in sc[:3]]
        result["tip"] = _DR_MODE_BAN_TIP.get(mode_key, "가장 강한 브롤러를 밴하면 편해져요")
    return result


def _dr_recommend_old(rec_mode, phase, bans, picks, my_picks, enemy_picks):
