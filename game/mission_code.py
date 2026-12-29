# ======================= V112: 오늘의 미션 · 캐릭터 숙련도 · 처치 효과 · 3대3 결과표 =======================
# 전부 이 기기의 기록과 그림만 다룸: 경기 결과나 능력치에는 영향 없음. 온라인 월드에도 아무것도 써 넣지 않음 (_MI 에만 보관)
_MI = {"w": None}
_ML_XP = (0, 100, 250, 450, 700, 1000, 1400, 1900, 2500, 3300)            # 1~10레벨이 되는 누적 경험치
_ML_COL = ((150, 160, 190), (110, 200, 130), (80, 200, 220), (90, 150, 255), (160, 120, 255), (230, 110, 230), (255, 120, 130), (255, 160, 70), (255, 210, 80), (255, 245, 190))
_MI_DEF = {
    # id: (설명, 필요 수, 셀 것)
    "kill": ("적 %d명 쓰러뜨리기", (8, 12), "kill"),
    "win": ("아무 모드에서 %d판 이기기", (2, 3), "win"),
    "play": ("경기 %d판 끝까지 하기", (4, 5), "play"),
    "multi": ("더블 킬 이상 %d번 하기", (1, 2), "multi"),
    "goal": ("유준볼에서 우리 팀이 %d골 넣기", (3, 4), "goal"),
    "tower": ("도전의 탑에서 %d층 통과하기", (3, 5), "tower"),
    "boss": ("도전의 탑 층 주인 %d번 이기기", (1, 1), "boss"),
    "rule": ("변칙전 %d판 하기", (2, 3), "rule"),
    "chars": ("서로 다른 캐릭터 %d명으로 플레이하기", (3, 4), "chars"),
    "orb": ("오브 %d개 먹기", (6, 10), "orb"),
}
_KE = {
    # id: (이름, 값, 색)
    "none": ("기본", 0, (120, 130, 160)),
    "fire": ("불꽃놀이", 120, (255, 150, 70)),
    "heart": ("하트", 120, (255, 110, 160)),
    "snow": ("눈꽃", 160, (140, 215, 255)),
    "star": ("별 소나기", 160, (255, 220, 90)),
    "bolt": ("벼락", 220, (255, 240, 120)),
    "leaf": ("꽃보라", 220, (255, 170, 210)),
    "skull": ("영혼 회수", 300, (150, 240, 190)),
    "gold": ("황금 왕관", 400, (255, 200, 60)),
}


def _mi_today():
    return _bs_time.strftime("%Y-%m-%d", _bs_time.localtime())


def _mi_data():
    d = _pg_load().setdefault("mi", {})
    d.setdefault("dust", 0)
    d.setdefault("own", ["none"])
    d.setdefault("use", "none")
    if d.get("day") != _mi_today():
        R = random.Random(int(_mi_today().replace("-", "")) * 7 + 3)
        ids = R.sample([k for k in _MI_DEF if k not in ("kill", "play")], 2) + [R.choice(["kill", "play"])]
        d["day"] = _mi_today()
        d["list"] = [{"id": k, "need": R.choice(_MI_DEF[k][1]), "got": 0, "ok": False} for k in ids]
        d["chars"] = []
        d["all"] = False
    return d


def _mi_say(text, col=(255, 224, 120)):
    _MI.setdefault("say", []).append((text, col))


def _mi_add(kind, n=1, arch=None):
    """미션 진행"""
    d = _mi_data()
    ch = False
    if kind == "chars":
        if arch in d["chars"]:
            return
        d["chars"].append(arch)
    for m in d["list"]:
        if not m["ok"] and _MI_DEF[m["id"]][2] == kind:
            m["got"] = min(m["need"], m["got"] + n)
            ch = True
            if m["got"] >= m["need"]:
                m["ok"] = True
                d["dust"] += 60
                _mi_say("미션 완료! %s  ·  별가루 +60" % (_MI_DEF[m["id"]][0] % m["need"]))
                _sfx("step_ok", 1.0)
    if ch and not d["all"] and all(m["ok"] for m in d["list"]):
        d["all"] = True
        d["dust"] += 80
        _mi_say("오늘의 미션 모두 완료!  ·  별가루 +80", (160, 255, 190))
    if ch or kind == "chars":
        _pg_save()


def _ml_level(a):
    xp = _pg_load().get("xp", {}).get(a, 0)
    n = 0
    while n < len(_ML_XP) and xp >= _ML_XP[n]:
        n += 1
    return n if xp > 0 else 0


def _ml_gain(a, xp):
    d = _pg_load().setdefault("xp", {})
    l0 = _ml_level(a)
    d[a] = int(d.get(a, 0) + max(0, xp))
    l1 = _ml_level(a)
    if l1 > l0 and l1 > 1:
        _mi_data()["dust"] += 40
        _mi_say("%s 숙련도 %d레벨!  ·  별가루 +40" % (_tl_name(a), l1), _ML_COL[min(9, l1 - 1)])


def _ml_badge(sc, a, x, y, z=1.0):
    """숙련도 레벨 표시 (아직 안 써 본 캐릭터는 안 그림)"""
    n = _ml_level(a)
    if n < 1:
        return
    c = _ML_COL[min(9, n - 1)]
    t = _ui_font_big(int(19 * z)).render("Lv %d" % n, True, (20, 22, 44))
    r = pygame.Rect(0, 0, t.get_width() + int(18 * z), int(28 * z))
    r.midright = (x, y)
    pygame.draw.rect(sc, c, r, border_radius=r.h // 2)
    sc.blit(t, t.get_rect(center=r.center))


# ---------------- 경기 지켜보기 (그리는 쪽에서만) ----------------
def _mi_me(w):
    if not TOUCHUI.in_match or getattr(w, "_tut", False) or getattr(w, "is_training", False):
        return None
    return w._find_me()


def _mi_team(w):
    if getattr(w, "_online", False):
        return {"wasd": 0, "arrows": 1, "gvbn": 2}.get(getattr(w, "cam_control", None) or "wasd", 0)
    return 0


def _mi_reset(w):
    _MI.update(w=w, me={}, st={}, fx=[], gold=0, done=False, orb=0, arch=None, dl={}, gain={}, say=_MI.get("say", []), seen=0)


_mi_kill_prev = World.on_kill


def _mi_on_kill(self, attacker, victim):
    r = _mi_kill_prev(self, attacker, victim)
    try:
        me = _mi_me(self)
        if me is not None and attacker is me and victim is not me and victim.team != me.team and _tw_main(victim) and victim.archetype != "heist_safe":
            if _MI["w"] is not self:
                _mi_reset(self)
            m = _MI["me"].setdefault(me.archetype, [0, 0.0])
            m[0] += 1
            _mi_add("kill")
            k = self.__dict__.get("_sk", {}).get(id(me), (0,))[0]
            if k == 2:
                _mi_add("multi")
            use = _mi_data()["use"]
            if use != "none":
                _MI["fx"].append((use, vec2(victim.pos), _bs_time.time()))
    except Exception:
        pass
    return r


World.on_kill = _mi_on_kill


def _mi_finish(w):
    """한 판이 끝났을 때 한 번: 경험치 · 미션"""
    mt = _mi_team(w)
    win = mt is not None and w.match_winner == mt
    _mi_add("play")
    if win:
        _mi_add("win")
        _mi_data()["dust"] += 10
    if w.__dict__.get("_rl"):
        _mi_add("rule")
    L = _MI["me"] or {}
    if not L and _MI.get("arch"):
        L = {_MI["arch"]: [0, 0.0]}
    gain = {}
    for a, (k, dm) in L.items():
        gain[a] = int(20 / max(1, len(L)) + (40 / max(1, len(L)) if win else 0) + 12 * k + min(60.0, dm))
        _ml_gain(a, gain[a])
        _mi_add("chars", arch=a)
    _MI["gain"] = gain
    _pg_save()


def _mi_watch(w):
    if w.__dict__.get("_tower") is not None:
        return
    if _MI["w"] is not w:
        me = _mi_me(w)
        if me is None:
            return
        _mi_reset(w)
    st = _MI["st"]
    for p in w.players:
        if not _tw_main(p):
            continue
        s = st.get(id(p))
        if s is None:
            s = st[id(p)] = [p.team, p.archetype, 0, 0, 0.0, p]
        s[2], s[3], s[4] = max(s[2], getattr(p, "kills", 0)), max(s[3], getattr(p, "deaths", 0)), max(s[4], getattr(p, "damage_dealt", 0.0))
    me = _mi_me(w)
    if me is not None and w.state == "playing":
        a = me.archetype
        _MI["arch"] = a
        m = _MI["me"].setdefault(a, [0, 0.0])
        s = st.get(id(me))
        if s is not None:                                                         # 준 피해: 내 최대 체력만큼 때릴 때마다 10점
            last = _MI.setdefault("dl", {}).get(id(me), 0.0)
            if s[4] > last:
                m[1] += (s[4] - last) / max(300.0, me.max_hp) * 10.0
                _MI["dl"][id(me)] = s[4]
        n = sum(getattr(me, "_orb_n", {}).values()) if isinstance(getattr(me, "_orb_n", None), dict) else 0
        if n > _MI["orb"]:
            _mi_add("orb", n - _MI["orb"])
        _MI["orb"] = n
        yb = getattr(w, "yb", None) if _yb_on(w) else None
        if yb is not None:
            g = yb["score"][me.team]
            if g > _MI["gold"]:
                _mi_add("goal", g - _MI["gold"])
            _MI["gold"] = g
    if w.state == "match_over" and not _MI["done"]:
        _MI["done"] = True
        if _mi_team(w) is not None:
            _mi_finish(w)


_mi_draw_prev = World.draw


def _mi_draw(self, *a, **k):
    r = _mi_draw_prev(self, *a, **k)
    if TOUCHUI.in_match:
        try:
            _mi_watch(self)
        except Exception:
            pass
        _mi_strip(getattr(self, "_real_screen", None) or self.screen)
    return r


World.draw = _mi_draw


def _mi_strip(sc):
    """전투 중 알림: 화면 위쪽에 하나씩"""
    L = _MI.get("say")
    if not L:
        return
    now = _bs_time.time()
    c = _MI.get("cur")
    if c is None or now - c[1] > 2.6:
        if c is not None:
            L.pop(0)
            _MI["cur"] = None
            if not L:
                return
        c = _MI["cur"] = (L[0], now)
    u = now - c[1]
    t = _ui_font_big(30).render(c[0][0], True, (255, 255, 255))
    s = pygame.Surface((t.get_width() + 70, 62), pygame.SRCALPHA)
    pygame.draw.rect(s, (18, 22, 52, 225), s.get_rect(), border_radius=31)
    pygame.draw.rect(s, (*c[0][1], 255), s.get_rect(), 3, border_radius=31)
    s.blit(t, t.get_rect(center=s.get_rect().center))
    e = min(1.0, u / 0.2, (2.6 - u) / 0.3)
    s.set_alpha(int(255 * max(0.0, e)))
    sc.blit(s, (WIDTH // 2 - s.get_width() // 2, int(128 - 40 * (1 - max(0.0, e)))))


# ---------------- 처치 효과 그림 ----------------
def _ke_draw(sc, kind, c, u, seed=1):
    """c 자리에 u(0~1) 만큼 진행된 처치 효과"""
    R = random.Random(seed)
    x, y = c
    col = _KE[kind][2]
    f = 1.0 - u
    if kind == "fire":
        for ring, cc in ((1.0, (255, 170, 80)), (0.62, (255, 90, 140)), (0.34, (255, 240, 170))):
            for i in range(14):
                a = i * math.tau / 14 + ring * 3
                d = 150 * ring * (1 - (1 - u) ** 3)
                px, py = x + math.cos(a) * d, y + math.sin(a) * d + 70 * u * u
                pygame.draw.circle(sc, cc, (px, py), max(1, int(8 * f)))
                pygame.draw.line(sc, cc, (px, py), (px - math.cos(a) * 18 * f, py - math.sin(a) * 18 * f), max(1, int(3 * f)))
    elif kind == "heart":
        for i in range(9):
            a, s = R.uniform(-2.6, -0.5), R.uniform(10, 24) * (0.5 + f * 0.7)
            px, py = x + math.cos(a) * 150 * u + math.sin(u * 7 + i) * 10, y - 190 * u * R.uniform(0.5, 1.0) + R.uniform(-10, 10)
            if f > 0.08:
                pygame.draw.circle(sc, col, (px - s * 0.45, py), s * 0.55)
                pygame.draw.circle(sc, col, (px + s * 0.45, py), s * 0.55)
                pygame.draw.polygon(sc, col, [(px - s * 0.95, py + s * 0.22), (px + s * 0.95, py + s * 0.22), (px, py + s * 1.25)])
    elif kind == "snow":
        for i in range(8):
            a = i * math.tau / 8 + R.uniform(-.2, .2)
            d = 130 * (1 - f ** 3)
            px, py, s = x + math.cos(a) * d, y + math.sin(a) * d, 22 * f + 4
            for j in range(3):
                v = vec2(s, 0).rotate(60 * j + 120 * u)
                pygame.draw.line(sc, (225, 246, 255) if i % 2 else col, (px - v.x, py - v.y), (px + v.x, py + v.y), max(1, int(4 * f) + 1))
        pygame.draw.circle(sc, col, c, int(30 + 120 * u), max(1, int(8 * f)))
    elif kind == "star":
        for i in range(12):
            dx, t0 = R.uniform(-130, 130), R.uniform(0, 0.4)
            k = (u - t0) / 0.6
            if 0 < k < 1:
                px, py, s = x + dx + 40 * k, y - 220 + 260 * k, 16 * (1 - k * 0.5)
                pts = [(px + math.cos(k * 6 + q * math.pi / 5 - 1.57) * (s if q % 2 == 0 else s * 0.45), py + math.sin(k * 6 + q * math.pi / 5 - 1.57) * (s if q % 2 == 0 else s * 0.45)) for q in range(10)]
                pygame.draw.line(sc, (255, 245, 190), (px - 14, py - 90 * (1 - k)), (px, py), 2)
                pygame.draw.polygon(sc, col, pts)
    elif kind == "bolt":
        if u < 0.6:
            pts = [(x + R.uniform(-34, 34) * (i > 0) * (i < 8), y - 460 + i * 57.5) for i in range(9)]
            w_ = max(2, int(22 * (1 - u / 0.6)))
            pygame.draw.lines(sc, col, False, pts, w_)
            pygame.draw.lines(sc, (255, 255, 255), False, pts, max(1, w_ // 2))
        pygame.draw.ellipse(sc, col, (x - 40 - 110 * u, y - 14 - 34 * u, 80 + 220 * u, 28 + 68 * u), max(1, int(8 * f)))
    elif kind == "leaf":
        for i in range(18):
            a, d = i * 0.9 + u * 5, 20 + (30 + i * 7) * u * 1.3
            px, py, s = x + math.cos(a) * d, y + math.sin(a) * d * 0.7 - 90 * u, (13 - i * 0.3) * (0.4 + f * 0.7)
            v, n = vec2(s, 0).rotate(i * 40 + u * 400), vec2(0, s * 0.5).rotate(i * 40 + u * 400)
            pygame.draw.polygon(sc, (255, 205, 226) if i % 3 == 0 else col, [(px + v.x, py + v.y), (px + n.x, py + n.y), (px - v.x, py - v.y), (px - n.x, py - n.y)])
    elif kind == "skull":
        py, s = y - 170 * u, 34 * (0.7 + 0.5 * u)
        if f > 0.1:
            for i in range(5):
                q = (x + math.sin(u * 9 + i) * 16, py + s + i * 20)
                pygame.draw.circle(sc, (90, 190, 150), q, max(1, int((16 - i * 3) * f)))
            pygame.draw.circle(sc, col, (x, py), s)
            pygame.draw.rect(sc, col, (x - s * 0.5, py + s * 0.6, s, s * 0.62), border_radius=6)
            for sg in (-1, 1):
                pygame.draw.circle(sc, (14, 40, 44), (x + sg * s * 0.4, py), s * 0.27)
            for i in range(-1, 2):
                pygame.draw.line(sc, (14, 40, 44), (x + i * s * 0.25, py + s * 0.78), (x + i * s * 0.25, py + s * 1.2), 3)
    elif kind == "gold":
        k = min(1.0, u / 0.25)
        py, s = y - 90 - 30 * math.sin(k * math.pi), 46 * k
        for i in range(12):
            a = i * math.tau / 12 + u
            pygame.draw.line(sc, (255, 230, 140), (x + math.cos(a) * 62, py + math.sin(a) * 62), (x + math.cos(a) * (70 + 50 * u), py + math.sin(a) * (70 + 50 * u)), max(1, int(6 * f)))
        if f > 0.12 and s > 4:
            pts = [(-1, 0.6), (-1.1, -0.5), (-0.5, 0.05), (0, -0.85), (0.5, 0.05), (1.1, -0.5), (1, 0.6)]
            pygame.draw.polygon(sc, (150, 90, 20), [(x + a * s, py + b * s + 5) for a, b in pts])
            pygame.draw.polygon(sc, col, [(x + a * s, py + b * s) for a, b in pts])
            for a, b in ((-1.1, -0.55), (0, -0.9), (1.1, -0.55)):
                pygame.draw.circle(sc, (255, 110, 120), (x + a * s, py + b * s), s * 0.16)


_mi_nfx_prev = _nfx_draw


def _nfx_draw(w):
    if TOUCHUI.in_match and w.state == "playing":                                 # 숙련도 5레벨부터 내 발밑에 고리
        try:
            me = w._find_me()
            n = _ml_level(me.archetype) if me is not None and me.alive else 0
            if n >= 5 and w.time >= getattr(me, "bs_stealth_until", 0.0):
                r = me.radius + 13
                rc = pygame.Rect(0, 0, int(r * 2.5), int(r * 1.15))
                rc.center = (int(me.pos.x), int(me.pos.y + me.radius * 1.1))
                pygame.draw.ellipse(w.screen, _ML_COL[min(9, n - 1)], rc, 3 if n < 8 else 5)
                for i in range(n - 4):
                    a = w.time * 1.6 + i * math.tau / (n - 4)
                    pygame.draw.circle(w.screen, (255, 255, 255), (rc.centerx + math.cos(a) * rc.w / 2, rc.centery + math.sin(a) * rc.h / 2), 4)
        except Exception:
            pass
    _mi_nfx_prev(w)
    if _MI["w"] is w and _MI.get("fx") or _MI.get("fx") and w.__dict__.get("_tower") is not None:
        now = _bs_time.time()
        _MI["fx"] = [f for f in _MI["fx"] if now - f[2] < 1.0]
        for kind, p, t0 in _MI["fx"]:
            try:
                _ke_draw(w.screen, kind, (p.x, p.y), now - t0, int(t0 * 100))
            except Exception:
                pass


# ---------------- 3대3 결과표 (선수별 처치 · 피해 · MVP) ----------------
_mi_over_prev = _ui95_match_over


def _ui95_match_over(self):
    rows = {}
    if _MI["w"] is self and not self.is_competitive and not self.is_3p:
        for t, a, k, d, dm, _p in _MI["st"].values():
            if t in (0, 1):
                q = rows.setdefault((t, a), [0, 0, 0.0])
                q[0] += k
                q[1] += d
                q[2] += min(dm, 999999.0)
    if len(rows) != 6:
        return _mi_over_prev(self)
    sc = self.screen
    c = self.__dict__.get("_mo_surf")
    if c is None:
        c = self._mo_surf = GLASSUI.blurred(sc, None, 16, 0.42)
    sc.blit(c, (0, 0))
    ui = _ui_for_screen()
    w, mt = self.match_winner, _mi_team(self)
    msg, col = ("무승부!", (230, 230, 240)) if w not in (0, 1) else ("승리!", (255, 232, 130)) if w == mt else ("패배", (255, 150, 145))
    ui.text(sc, msg, (WIDTH // 2, 40), 92, col, center=True)
    mx = max(1.0, max(min(v[2], 15000.0) for v in rows.values()))              # 즉사기의 큰 숫자가 MVP 를 독차지하지 않게
    score = {k: v[0] * 1.0 - v[1] * 0.4 + 3.0 * min(v[2], 15000.0) / mx + (0.8 if k[0] == w else 0) for k, v in rows.items()}
    mvp = max(score, key=score.get)
    me = _MI.get("arch")
    for t in (0, 1):
        x = WIDTH // 2 - 780 if t == 0 else WIDTH // 2 + 20
        r = pygame.Rect(x, 170, 760, 470)
        GLASSUI.panel(sc, r, (24, 32, 68), 214, 30, 10, glow=((110, 190, 255), (255, 120, 115))[t] if t == w else None)
        ui.text(sc, "우리 팀" if t == mt else "상대 팀", (r.x + 34, r.y + 20), 34, ((130, 200, 255), (255, 150, 140))[t])
        for i, h in enumerate(("처치", "쓰러짐", "피해")):
            ui.text(sc, h, (r.x + (440, 540, 668)[i], r.y + 30), 22, (170, 184, 224), center=True, bold=False)
        L = sorted([k for k in rows if k[0] == t], key=lambda k: -score[k])
        for i, k in enumerate(L):
            q = pygame.Rect(r.x + 20, r.y + 78 + i * 126, r.w - 40, 114)
            mine = t == mt and k[1] == me
            GLASSUI.rect(sc, (62, 78, 150) if mine else (34, 44, 88), q, border_radius=20, lip=4)
            f = _hero(k[1], 100) or _v100_face(k[1], 80, False)
            sc.blit(f, f.get_rect(midbottom=(q.x + 62, q.bottom - 6)))
            nm = _ui_font_big(28).render(_tl_name(k[1]), True, (255, 255, 255))
            if nm.get_width() > 236:
                nm = pygame.transform.smoothscale(nm, (236, nm.get_height() * 236 // nm.get_width()))
            up = k == mvp or mine
            sc.blit(nm, (q.x + 128, q.y + (20 if up else 38)))
            if up:
                tx = "MVP" if k == mvp else "나"
                b = _ui_font_big(20).render(tx + (" · 나" if k == mvp and mine else ""), True, (30, 24, 10) if k == mvp else (20, 26, 60))
                bb = pygame.Rect(q.x + 128, q.y + 62, b.get_width() + 24, 32)
                pygame.draw.rect(sc, (255, 210, 80) if k == mvp else (150, 200, 255), bb, border_radius=16)
                sc.blit(b, b.get_rect(center=bb.center))
            v = rows[k]
            for j, s in enumerate((str(v[0]), str(v[1]), "{:,}".format(int(v[2])) if v[2] < 100000 else "%d만" % (v[2] / 10000))):
                ui.text(sc, s, (q.x + (420, 520, 648)[j], q.y + 34), 36, (255, 255, 255), center=True)
    g = _MI.get("gain") or {}
    if me in g:
        n = _ml_level(me)
        xp = _pg_load().get("xp", {}).get(me, 0)
        lo, hi = _ML_XP[max(0, n - 1)], _ML_XP[min(9, n)]
        r = pygame.Rect(WIDTH // 2 - 520, 800, 1040, 92)
        ui.panel(sc, r)
        ui.text(sc, "%s 숙련도 Lv %d" % (_tl_name(me), n), (r.x + 30, r.y + 26), 30, (255, 255, 255))
        GLASSUI.bar(sc, pygame.Rect(r.x + 480, r.y + 34, 380, 24), 1.0 if n >= 10 else (xp - lo) / max(1, hi - lo), _ML_COL[min(9, n - 1)])
        ui.text(sc, "+%d" % g[me], (r.right - 82, r.y + 24), 32, (255, 230, 130), center=True)


# ---- 도전의 탑: 층마다 경험치 · 별가루 ----
_mi_tw_win_prev = _tw_win


def _tw_win(run):
    boss = run["foe"]["kind"] == "boss"
    b = _mi_tw_win_prev(run)
    _ml_gain(run["me"], 45 if boss else 22)
    _mi_data()["dust"] += 15 if boss else 4
    _mi_add("tower")
    if boss:
        _mi_add("boss")
    _mi_add("chars", arch=run["me"])
    return b


# ---------------- 미션 화면 ----------------
def _mi_star(sc, x, y, r, col=(255, 224, 120)):
    pygame.draw.polygon(sc, col, [(x + math.cos(q * math.pi / 4 - 1.57) * (r if q % 2 == 0 else r * 0.42), y + math.sin(q * math.pi / 4 - 1.57) * (r if q % 2 == 0 else r * 0.42)) for q in range(8)])


def _mi_card(ui, sc, r, k, now):
    """메인 화면의 작은 미션 칸"""
    d = _mi_data()
    n = sum(m["ok"] for m in d["list"])
    hv = ui._h(str(k), r)
    sc.blit(GLASSUI.slab(r.w, r.h, (38, 36, 100), 190 if hv < 0.5 else 225, 34, 0), r.topleft)
    ui.text(sc, "오늘의 미션", (r.x + 28, r.y + 24), 30, (255, 255, 255))
    for i in range(3):
        c = (r.x + 42 + i * 38, r.y + 100)
        if i < n:
            pygame.draw.circle(sc, (90, 214, 140), c, 16)
            pygame.draw.lines(sc, (255, 255, 255), False, [(c[0] - 7, c[1]), (c[0] - 2, c[1] + 6), (c[0] + 8, c[1] - 6)], 4)
        else:
            pygame.draw.circle(sc, (120, 128, 176), c, 16, 3)
    _mi_star(sc, r.x + 162, r.y + 100, 16)
    ui.text(sc, str(d["dust"]), (r.x + 184, r.y + 82), 28, (255, 232, 150))


def _mi_screen(screen, font):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    acb = pygame.Rect(260, 40, 330, 70)
    ks = list(_KE)
    IT, ow, us = _KE, "own", "use"
    TB = [(q, pygame.Rect(954 + n_ * 186, 190, 176, 66)) for n_, q in enumerate(("처치 효과", "발자국", "겉모습"))]
    _tr_data()
    _sn_data()
    P = pygame.Rect(70, 170, 820, 850)
    Q = pygame.Rect(930, 170, 980, 850)
    C = {k: pygame.Rect(Q.x + 34 + (i % 3) * 308, Q.y + 110 + (i // 3) * 240, 292, 224) for i, k in enumerate(ks)}
    while True:
        clk.tick(60)
        d = _mi_data()
        now = _bs_time.time()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return
                if acb.collidepoint(ev.pos):
                    _ac_screen(screen, font)
                    ui.enter()
                    break
                for q, r in TB:
                    if r.collidepoint(ev.pos):
                        IT, ow, us = (_KE, "own", "use") if q == "처치 효과" else (_TR, "town", "tuse") if q == "발자국" else (_SN, "sown", "suse")
                        ks = list(IT)
                        C = {k: v for k, v in zip(ks, C.values())}
                        _sfx("tick", 0.8)
                for k, r in C.items():
                    if r.collidepoint(ev.pos):
                        if k in d[ow]:
                            d[us] = k
                            _sfx("pick", 0.9)
                        elif d["dust"] >= IT[k][1]:
                            d["dust"] -= IT[k][1]
                            d[ow].append(k)
                            d[us] = k
                            _sfx("win", 0.8)
                        else:
                            ui.toast("별가루가 %d개 더 필요해요" % (IT[k][1] - d["dust"]))
                        _pg_save()
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "mi_back", (52, 54, 66), size=30)
        ui.button(screen, acb, "업적 · 칭호  %d/%d" % (len(_ac_data()["done"]), len(_AC)), "mi_ac", (170, 120, 40), size=30)
        ui.text(screen, "미션 · 꾸미기", (WIDTH // 2, 44), 66, (255, 255, 255), center=True)
        _mi_star(screen, WIDTH - 360, 78, 22)
        ui.text(screen, "%d" % d["dust"], (WIDTH - 326, 52), 44, (255, 232, 150))
        ui.panel(screen, P)
        ui.text(screen, "오늘의 미션", (P.x + 36, P.y + 28), 40, (255, 255, 255))
        ui.text(screen, "밤 12시에 새로 바뀌어요", (P.x + 280, P.y + 42), 24, (176, 188, 224), bold=False)
        for i, m in enumerate(d["list"]):
            r = pygame.Rect(P.x + 30, P.y + 106 + i * 158, P.w - 60, 140)
            GLASSUI.rect(screen, (40, 92, 84) if m["ok"] else (36, 44, 92), r, border_radius=24, lip=5)
            ui.text(screen, _MI_DEF[m["id"]][0] % m["need"], (r.x + 28, r.y + 22), 32, (255, 255, 255))
            GLASSUI.bar(screen, pygame.Rect(r.x + 28, r.y + 86, r.w - 300, 22), m["got"] / float(m["need"]), (90, 214, 140))
            ui.text(screen, "%d/%d" % (m["got"], m["need"]), (r.right - 212, r.y + 76), 28, (226, 232, 250), center=True)
            if m["ok"]:
                ui.text(screen, "완료", (r.right - 90, r.y + 76), 28, (150, 255, 190), center=True)
            else:
                _mi_star(screen, r.right - 126, r.y + 96, 14)
                ui.text(screen, "60", (r.right - 104, r.y + 78), 28, (255, 232, 150))
        ui.text(screen, "셋 다 하면 별가루 80 더" if not d["all"] else "오늘 미션을 다 했어요. 내일 또 만나요", (P.x + 36, P.y + 596), 26, (150, 255, 190) if d["all"] else (200, 208, 236), bold=False)
        L = sorted(_pg_load().get("xp", {}).items(), key=lambda v: -v[1])[:5]
        ui.text(screen, "숙련도 높은 캐릭터" if L else "경기를 하면 캐릭터 숙련도가 올라요", (P.x + 36, P.y + 650), 26, (190, 200, 226), bold=False)
        for i, (a, _x) in enumerate(L):
            cx = P.x + 100 + i * 150
            try:
                f = _hero(a, 96) or _v100_face(a, 80, False)
                screen.blit(f, f.get_rect(midbottom=(cx, P.y + 794)))
                _ml_badge(screen, a, cx + 34, P.y + 816)
            except Exception:
                pass
        ui.panel(screen, Q)
        for q, r in TB:
            ui.button(screen, r, q, "mi_t" + q, (90, 110, 230) if {"처치 효과": _KE, "발자국": _TR, "겉모습": _SN}[q] is IT else (46, 50, 92), size=30)
        ui.text(screen, "쓰러뜨릴 때 나와요 · 친구에게도 보여요" if IT is _KE else "움직일 때 나와요 · 같은 팀 친구에게도 보여요" if IT is _TR else "모든 캐릭터에 입혀요 · 친구에게도 보여요", (Q.x + 590, Q.y + 44), 20, (176, 188, 224), bold=False)
        for i, k in enumerate(ks):
            r = C[k]
            own, use = k in d[ow], d[us] == k
            GLASSUI.rect(screen, (70, 84, 170) if use else (30, 36, 78), r, border_radius=24, lip=5)
            if k != "none":
                old = screen.get_clip()
                screen.set_clip(r.inflate(-8, -8).clip(old))
                _tr_preview(screen, k, r, now, i) if IT is _TR else _sn_preview(screen, k, r, now) if IT is _SN else _ke_draw(screen, k, (r.centerx, r.y + (150 if k in ("skull", "gold", "bolt", "heart", "leaf") else 96)), ((now * 0.8 + i * 0.13) % 1.35) if (now * 0.8 + i * 0.13) % 1.35 < 1.0 else 0.999, i + 3)
                screen.set_clip(old)
            else:
                ui.text(screen, "효과 없음", (r.centerx, r.y + 80), 28, (170, 180, 214), center=True, bold=False)
            ui.text(screen, IT[k][0], (r.x + 18, r.bottom - 50), 26, (255, 255, 255))
            if use:
                ui.text(screen, "사용 중", (r.right - 62, r.bottom - 48), 24, (150, 255, 190), center=True)
            elif own:
                ui.text(screen, "가짐", (r.right - 48, r.bottom - 48), 24, (200, 210, 240), center=True, bold=False)
            else:
                _mi_star(screen, r.right - 84, r.bottom - 34, 12)
                ui.text(screen, str(IT[k][1]), (r.right - 66, r.bottom - 50), 26, (255, 232, 150) if d["dust"] >= IT[k][1] else (190, 160, 160))
        ui.draw_toasts(screen)
        pygame.display.flip()


_mi_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _mi_pgclean_prev(s)
    x = s.get("xp") if isinstance(s.get("xp"), dict) else {}
    out["xp"] = {k: _bk_int(v, 0, 10 ** 7, 0) for k, v in x.items() if k in BRAWLER_KO_NAME}
    m = s.get("mi") if isinstance(s.get("mi"), dict) else {}
    own = ["none"] + [k for k in (m.get("own") if isinstance(m.get("own"), list) else []) if isinstance(k, str) and k in _KE and k != "none"]
    out["mi"] = {"dust": _bk_int(m.get("dust"), 0, 10 ** 6, 0), "own": list(dict.fromkeys(own)), "use": m.get("use") if m.get("use") in own else "none"}
    if m.get("day") == _mi_today():                                              # 오늘 미션을 되돌려 보상을 두 번 받지 않게 진행 상황도 옮김
        L = []
        for q in (m.get("list") if isinstance(m.get("list"), list) else [])[:3]:
            if isinstance(q, dict) and q.get("id") in _MI_DEF:
                L.append({"id": q["id"], "need": _bk_int(q.get("need"), 1, 99, 1), "got": _bk_int(q.get("got"), 0, 99, 0), "ok": bool(q.get("ok"))})
        if len(L) == 3:
            out["mi"].update(day=_mi_today(), list=L, all=bool(m.get("all")), chars=[c for c in (m.get("chars") if isinstance(m.get("chars"), list) else [])[:200] if isinstance(c, str) and c in BRAWLER_KO_NAME])
    return out
