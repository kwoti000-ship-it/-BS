# ======================= V117: 탑 갈림길 · 오늘의 도전 =======================
# 갈림길: 층 주인이 아닌 층은 두 길 중 하나를 고름. 정예 = 강한 상대, 다음 능력이 전부 희귀 이상 + 다시 뽑기 1번. 샘물 = 싸우지 않고 회복, 능력은 못 받음
_T2_PATH = {
    "norm": ("보통 길", "평소처럼 싸우고 능력 하나", (90, 130, 230)),
    "elite": ("정예의 길", "강한 상대. 이기면 다음 능력이 모두 희귀 이상, 다시 뽑기 +1", (236, 120, 60)),
    "rest": ("쉬어 가는 샘물", "싸우지 않고 체력 60% 회복. 대신 능력을 못 받음", (70, 200, 160)),
}
_t2_floor_prev = _tw_make_floor
_t2_scale_prev = _tw_scale
_t2_choice_prev = _tw_choices


def _tw_make_floor(run):
    """상대를 정하고, 층 주인이 아니면 갈림길도 만듦 (첫 층은 갈림길 없음)"""
    _t2_floor_prev(run)
    run.pop("elite", None)
    run.pop("paths", None)
    fl = run["floor"]
    if fl < 2 or run["foe"]["kind"] == "boss":
        return
    R = random.Random(run["seed"] * 613 + fl * 389)
    base = run["foe"]
    P = [{"t": "norm", "foe": base}]
    if fl % 5 == 4 and not run.get("rested") == fl // 5 + 1:                      # 층 주인 바로 앞에는 샘물이 나올 수 있음 (다섯 층에 한 번)
        P.append({"t": "rest"})
    else:
        met = run.get("met", [])
        run["met"] = (met + base["en"])[-24:]
        s0 = run["seed"]
        run["seed"] = s0 + 50021
        _t2_floor_prev(run)
        f2 = run["foe"]
        run["seed"], run["met"], run["foe"] = s0, met, base
        ids = [a for a in _TW_AUG if a not in ("revive", "reach") and f2["au"].get(a, 0) < _TW_AUG[a][3] and (fl >= 6 or _TW_AUG[a][2] < 2)]
        for _ in range(1 + fl // 8):
            a = R.choice(ids)
            f2["au"][a] = min(_TW_AUG[a][3], f2["au"].get(a, 0) + 1)
        P.append({"t": "elite", "foe": f2})
    run["paths"] = P


def _tw_scale(fl, kind):
    return _t2_scale_prev(fl, kind)


def _tw_choices(run, salt=0):
    L = _t2_choice_prev(run, salt)
    if not run.get("lux"):
        return L
    R = random.Random(run["seed"] * 77 + run["floor"] * 131 + salt * 9973)         # 정예를 이긴 뒤: 전부 희귀 이상
    out = []
    A = run["aug"]
    for i in range(3):
        rar = 2 if R.random() < 0.34 else 1
        for q in (rar, 3 - rar, 0):
            S = [k for k, v in _TW_AUG.items() if v[2] == q and A.get(k, 0) < v[3] and k not in out and not (k == "split" and not run.get("gun", True))
                 and not (k == "glass" and A.get("giant")) and not (k == "giant" and A.get("glass"))]
            if S:
                out.append(R.choice(S))
                break
    return out or L


_t2_world_prev = _tw_world


def _tw_world(screen, font, kc, run, sim=False):
    w, me = _t2_world_prev(screen, font, kc, run, sim)
    if run.get("elite"):
        for p in w.players:
            if p.team == 1 and _tw_main(p):
                p.max_hp *= 1.28
                p.hp = p.max_hp
                p._tw_dm *= 1.12
                p.radius *= 1.12
                p.name = "정예 " + p.name
    return w, me


_t2_win_prev = _tw_win


def _tw_win(run):
    el = bool(run.get("elite"))
    run["lux"] = False
    b = _t2_win_prev(run)
    if el:
        run["lux"] = True
        run["reroll"] = min(5, run.get("reroll", 0) + 1)
        _mi_data()["dust"] += 6
    if run.get("daily"):
        _t2_daily_mark(run)
    return b


def _t2_paths(screen, run):
    """갈림길 고르기. 반환: 고른 길 / None (나가기 = 저장)"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    P = run["paths"]
    back = pygame.Rect(60, 40, 170, 70)
    R = [pygame.Rect(WIDTH // 2 - 810 + i * 830, 230, 790, 640) for i in range(len(P))]
    t0 = _bs_time.time()
    while True:
        clk.tick(60)
        now = _bs_time.time()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            h = None
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return None
                if pygame.K_1 <= ev.key < pygame.K_1 + len(P):
                    h = ev.key - pygame.K_1
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return None
                h = next((i for i, r in enumerate(R) if r.collidepoint(ev.pos)), None)
            if h is not None and now - t0 > 0.35:
                _sfx("step_ok", 1.0)
                return P[h]
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 저장", "t2_back", (52, 54, 66), size=30)
        ui.text(screen, "%d층, 어느 길로 갈까요?" % run["floor"], (WIDTH // 2, 56), 64, (255, 255, 255), center=True)
        ui.text(screen, "남은 체력 %d%%" % round(run["hp"] * 100), (WIDTH // 2, 148), 30, (150, 255, 190) if run["hp"] > 0.5 else (255, 190, 150), center=True)
        for i, (p, r) in enumerate(zip(P, R)):
            nm, ds, col = _T2_PATH[p["t"]]
            hv = ui._h("t2p%d" % i, r)
            q = r.move(0, int(-8 * hv))
            screen.blit(GLASSUI.slab(q.w, q.h, tuple(int(c * 0.45) for c in col), 230, 46, 9, glow=col if hv > 0.5 or p["t"] == "elite" else None), q.topleft)
            ui.text(screen, nm, (q.centerx, q.y + 34), 56, (255, 255, 255), center=True)
            f = _ui_font_big(27)
            words, lines = ds.split(" "), [""]
            for wd in words:
                if f.size((lines[-1] + " " + wd).strip())[0] > q.w - 90 and lines[-1]:
                    lines.append("")
                lines[-1] = (lines[-1] + " " + wd).strip()
            for j, s in enumerate(lines):
                ui.text(screen, s, (q.centerx, q.y + 116 + j * 38), 27, (232, 236, 252), center=True, bold=False)
            if p["t"] == "rest":
                c = (q.centerx, q.y + 390)
                for j in range(4):
                    u = (now * 0.5 + j / 4.0) % 1.0
                    pygame.draw.ellipse(screen, (120, 240, 210), (c[0] - 60 - 170 * u, c[1] + 60 - 50 * u, 120 + 340 * u, 40 + 100 * u), max(1, int(7 * (1 - u))))
                o = GLASSUI.orb(170, col)
                screen.blit(o, o.get_rect(center=(c[0], c[1] - 20 + int(math.sin(now * 2) * 6))))
                _tw_icon(screen, "vital", (c[0], c[1] - 20 + int(math.sin(now * 2) * 6)), 62)
                continue
            fo = p["foe"]
            n = len(fo["en"])
            for j, a in enumerate(fo["en"]):
                x = q.centerx + int((j - (n - 1) / 2.0) * 220)
                h = _hero(a, 190) or _v100_face(a, 140, False)
                screen.blit(h, h.get_rect(midbottom=(x, q.y + 420)))
                t = _ui_font_big(28).render(_tl_name(a), True, (255, 255, 255))
                if t.get_width() > 210:
                    t = pygame.transform.smoothscale(t, (210, t.get_height() * 210 // t.get_width()))
                screen.blit(t, t.get_rect(midtop=(x, q.y + 430)))
            if fo["au"]:
                m = len(fo["au"])
                for j, (k, lv) in enumerate(fo["au"].items()):
                    b = _tw_badge(k, 56)
                    x = q.centerx + int((j - (m - 1) / 2.0) * 98)
                    screen.blit(b, b.get_rect(center=(x, q.y + 528)))
                    ui.text(screen, _TW_AUG[k][0] + (" %d" % lv if lv > 1 else ""), (x, q.y + 564), 19, (224, 230, 248), center=True, bold=False)
            else:
                ui.text(screen, "상대 능력 없음", (q.centerx, q.y + 526), 24, (190, 200, 226), center=True, bold=False)
        x = WIDTH // 2 - 30 * (len(run["aug"]) - 1)
        for k, n in run["aug"].items():
            b = _tw_badge(k, 50)
            screen.blit(b, b.get_rect(center=(x, 960)))
            if n > 1:
                ui.text(screen, str(n), (x + 20, 962), 22, (255, 236, 150), center=True)
            x += 60
        pygame.display.flip()


_t2_pick_prev = _tw_pick


def _tw_pick(screen, run):
    """능력 고르기 → 갈림길. 샘물이면 회복하고 다음 층의 갈림길로"""
    while True:
        if run.get("got") is None:
            k = _t2_pick_prev(screen, run)
            if k is None:
                return None
            run["got"] = k
            run["aug"][k] = run["aug"].get(k, 0) + 1                               # 갈림길에서 나가도 고른 능력은 남음
            run["lux"] = False
            _pg_save()
        if run.get("paths"):
            p = _t2_paths(screen, run)
            if p is None:
                return None
            if p["t"] == "rest":
                run["hp"] = min(1.0, run["hp"] + 0.6)
                run["rested"] = run["floor"] // 5 + 1
                run["floor"] += 1
                run["salt"] = 0
                _tw_make_floor(run)
                _sfx("heal", 1.0)
                _ui_for_screen().toast("체력이 회복됐어요", (150, 255, 190))
                _pg_save()
                if run.get("paths"):
                    continue
            else:
                run["foe"] = p["foe"]
                run["elite"] = p["t"] == "elite"
                run.pop("paths", None)
        k = run.pop("got")
        run["aug"][k] -= 1                                                         # run_tower 가 다시 더함
        if run["aug"][k] <= 0:
            del run["aug"][k]
        return k


# ---------------- 오늘의 도전: 날마다 모두 같은 캐릭터 · 같은 상대 · 같은 능력 ----------------
def _t2_day():
    return _bs_time.strftime("%Y%m%d", _bs_time.gmtime(_bs_time.time() + 9 * 3600))      # 한국 날짜 (친구와 같은 날로 맞춤)


def _t2_daily_me(day=None):
    R = random.Random(int(day or _t2_day()) * 31 + 7)
    pool = sorted(a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random"))
    return R.choice(pool)


def _t2_daily():
    d = _tw_rec().setdefault("day", {})
    if not isinstance(d, dict) or d.get("d") != _t2_day():
        d = _tw_rec()["day"] = {"d": _t2_day(), "best": 0, "n": 0}
    return d


def _t2_daily_run():
    day = _t2_day()
    st = random.getstate()
    try:
        random.seed(int(day) * 101 + 3)
        run = _tw_new_run(_t2_daily_me(day), int(day) * 17 % 99999989)
    finally:
        random.setstate(st)
    run["daily"] = day
    run["life"] = 0                                                               # 오늘의 도전은 재도전 없음
    return run


def _t2_daily_mark(run):
    d = _t2_daily()
    if run["daily"] == d["d"] and run["floor"] - 1 > d["best"]:
        d["best"] = run["floor"] - 1


def _t2_share():
    d = _t2_daily()
    s = "유준스타즈 오늘의 도전 %d/%d\n%s로 %d층 (%d번 도전)" % (int(d["d"][4:6]), int(d["d"][6:]), _tl_name(_t2_daily_me()), d["best"], d["n"])
    try:
        ok = _bk_clip(s)
    except Exception:
        ok = False
    _ui_for_screen().toast("기록을 복사했어요. 친구에게 붙여 넣어 보세요" if ok else "복사가 안 되는 기기예요", (150, 255, 190) if ok else (255, 170, 130))
