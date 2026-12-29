# ======================= V130: 오늘의 모험 (날마다 모두에게 같은 캐릭터 · 규칙) + 악몽 규칙 =======================
_DY_RULE = {
    "glass": ("유리 몸", "내 피해 2배, 체력 절반"),
    "swift": ("발에 불", "나도 괴물도 훨씬 빠름"),
    "rain": ("폭탄 비", "하늘에서 계속 폭탄이 떨어짐"),
    "dark": ("깜깜한 밤", "내 둘레만 보임"),
    "giant": ("거인 나라", "괴물이 커지고 단단해짐. 대신 느림"),
    "swarm": ("떼거리", "괴물이 두 배. 대신 약함"),
    "leech": ("흡혈 부적", "준 피해의 12%만큼 회복. 물결 사이 회복은 없음"),
    "shrink": ("콩알", "내 몸이 작아지고 스킬이 빨리 돌아옴"),
    "ice": ("얼음판", "바닥이 미끄러워서 바로 못 멈춤"),
    "burst": ("뒤끝", "쓰러진 괴물이 잠시 뒤 터짐"),
    "clone": ("분신 부대", "나와 똑같은 AI 둘이 같이 싸움. 대신 괴물이 더 많음"),
    "kings": ("왕들의 밤", "마지막 물결에 왕슬라임 둘"),
}
_DY_BAD = ("dark", "rain"), ("giant", "swarm"), ("dark", "burst"), ("giant", "kings"), ("swarm", "kings"), ("swarm", "clone"), ("ice", "rain")          # 같이 안 나오는 조합


def _dy_spec(day=None):
    """그날의 도전. 날짜만으로 정해져서 누구에게나 똑같음"""
    import random as _r
    day = day or _mi_today()
    R = _r.Random("yj" + day)
    A = [a for a in _DY_POOL if a in BRAWLER_TYPES]
    me = R.choice(A)
    while True:
        ru = tuple(R.sample(sorted(_DY_RULE), 2))
        if not any(len(b) == 2 and b[0] in ru and b[1] in ru for b in _DY_BAD):
            break
    ks = R.sample(["slime", "bat", "eye", "bull", "bomb", "shroom", "crab", "ghost", "crystal", "cog"], 5)
    heavy = {"bull": 2, "cog": 2, "crab": 3, "crystal": 3, "ghost": 3, "eye": 3}
    W = [{ks[0]: heavy.get(ks[0], 4), ks[1]: heavy.get(ks[1], 4) - 1}, {ks[2]: heavy.get(ks[2], 4), ks[3]: heavy.get(ks[3], 4)}, {"king": 1, ks[4]: heavy.get(ks[4], 4) + 1}]
    if "swarm" in ru:
        W = [{k: n * 2 for k, n in q.items()} for q in W]
    if "clone" in ru:
        W = [{k: n + max(1, n // 2) for k, n in q.items()} for q in W]
    if "kings" in ru:
        W[2]["king"] = 2
    return {"day": day, "me": me, "rules": ru, "title": "오늘의 모험", "floor": R.choice(["forest", "mine", "sea", "grave", "tower"]), "stage": (4, 0, W)}


# 혼자 물결을 막기에 무난한 캐릭터만
_DY_POOL = ["ranger", "artillery", "storm", "voltrix", "ember", "vanguard", "frost", "magma", "jogo", "gojo", "sukuna", "denji", "saber", "owl", "baduk", "samul", "obsidian", "charger", "inferno", "reze", "spiderman", "reaper",
            "bunnyhop", "nebula", "okinawa", "crashno", "mocobomb", "leesin", "hakari", "coco", "worms", "indominus", "toxic", "chunram", "avantgarde", "eclipse"]


def _dy_rec():
    d = _pg_load().get("daily")
    if not isinstance(d, dict):
        d = _pg_load()["daily"] = {}
    for k, v in (("day", ""), ("n", 0), ("row", 0), ("best", 0), ("last", "")):
        if not isinstance(d.get(k), type(v)):
            d[k] = v
    if d["day"] != _mi_today():
        d["day"], d["best"] = _mi_today(), 0
    return d


def _dy_done():
    return _dy_rec()["best"] > 0


def _dy_begin(w, h, rules):
    """규칙을 경기에 심음. 괴물 쪽은 _sv_spawn 이 봄"""
    w._dyr = tuple(rules)
    h._dy_t = 0.0
    if "glass" in rules:
        h.max_hp *= 0.5
        h.hp = h.max_hp
        h._tw_dm = getattr(h, "_tw_dm", 1.0) * 2.0
    if "swift" in rules:
        h.speed *= 1.35
    if "shrink" in rules:
        h.radius = max(9, int(h.radius * 0.62))
        for sk in (h.skill_q, h.skill_e):
            sk.cooldown *= 0.55
    if "clone" in rules:
        for sg in (-1, 1):
            q = w.create_player("분신", 0, h.pos + vec2(sg * 90, 60), h.archetype, is_human=False)
            q.lane, q.control = 0, None
            q._tw, q._tw_dm = {}, 0.5
            q._bs_force_pro = True
            w.players.append(q)
    if "night" in rules:
        w._rd["sv"]["dm"] *= 1.35
        w._rd["sv"]["n"] += 1


_dy_spawn_prev = _sv_spawn


def _sv_spawn(w, k, n, q=None):
    p = _dy_spawn_prev(w, k, n, q)
    ru = w.__dict__.get("_dyr")
    if ru:
        if "night" in ru:
            p.max_hp = p.hp = p.max_hp * 1.35
            p._svs *= 1.12
        if "swift" in ru:
            p._svs *= 1.4
        if "giant" in ru:
            p.max_hp = p.hp = p.max_hp * 1.7
            p.radius = int(p.radius * 1.5)
            p._svs *= 0.75
        if "swarm" in ru:
            p.max_hp = p.hp = p.max_hp * 0.55
    return p


_dy_tick_prev = _sv_tick


def _sv_tick(w, dt):
    ru = w.__dict__.get("_dyr") or ()
    h = w._rd_party[0]
    if "rain" in ru and h.alive and w.time >= h.__dict__.get("_dy_t", 0.0) and any(p.team == 1 and p.alive for p in w.players):
        h._dy_t = w.time + 0.75
        q = h.pos if random.random() < 0.45 else vec2(random.uniform(120, WIDTH - 120), random.uniform(120, HEIGHT - 120))
        _rd_tele(w, "circle", vec2(q), 1.15, 0.16, r=112)
    if "ice" in ru and h.alive:                                                   # 움직이던 쪽으로 조금 더 미끄러짐
        q = h.__dict__.get("_dy_p")
        v = h.__dict__.get("_dy_v") or vec2()
        if q is not None:
            m = (h.pos - q) / max(dt, 1e-4)
            if m.length() > 900:                                                   # 순간이동은 빼고
                m = vec2()
            v = v + (m * 0.75 - v) * min(1.0, 2.2 * dt)
            n = h.pos + v * dt
            h.pos = vec2(max(70, min(WIDTH - 70, n.x)), max(70, min(HEIGHT - 70, n.y)))
        h._dy_v = v
        h._dy_p = vec2(h.pos)
    _dy_tick_prev(w, dt)


_dy_take_prev = Player.take_damage


def _dy_take(self, dmg, attacker=None, *a, **k):
    ru = self.world.__dict__.get("_dyr")
    if not ru or "leech" not in ru or attacker is None or attacker.team == self.team or "_svk" not in self.__dict__:
        return _dy_take_prev(self, dmg, attacker, *a, **k)
    h0 = self.hp
    r = _dy_take_prev(self, dmg, attacker, *a, **k)
    o = self.world._rd_party[0]
    if o.alive:
        o.hp = min(o.max_hp, o.hp + max(0.0, h0 - max(0.0, self.hp)) * 0.12)
    return r


Player.take_damage = _dy_take
_dy_kill_prev = World.on_kill


def _dy_on_kill(self, attacker, victim):
    r = _dy_kill_prev(self, attacker, victim)
    if "burst" in (self.__dict__.get("_dyr") or ()) and victim.__dict__.get("_svk"):
        _rd_tele(self, "circle", vec2(victim.pos), 0.9, 0.13, r=96)
    return r


World.on_kill = _dy_on_kill
_DY_FOG = {}


def _dy_draw(sc, w, h):
    if "dark" not in (w.__dict__.get("_dyr") or ()):
        return
    R = 260
    im = _DY_FOG.get(0)
    if im is None:                                                               # 내 둘레 네모만 부드럽게, 나머지는 그냥 칠함 (폰에서 빠르게)
        s = pygame.Surface((R, R), pygame.SRCALPHA)
        s.fill((4, 6, 18, 246))
        for i in range(30):
            u = i / 29.0
            pygame.draw.circle(s, (4, 6, 18, int(246 * (1 - u) ** 1.3)), (R // 2, R // 2), int(R / 2 - 2 - 52 * u))
        im = _DY_FOG[0] = pygame.transform.smoothscale(s, (R * 2, R * 2))
    q = pygame.Rect(WIDTH // 2 - 113, HEIGHT - 118, 226, 112)                       # 아래 스킬 칸은 그대로 보이게
    keep = sc.subsurface(q).copy()
    x, y, c = int(h.pos.x), int(h.pos.y), (4, 6, 18)
    sc.fill(c, (0, 0, WIDTH, max(0, y - R)))
    sc.fill(c, (0, y + R, WIDTH, max(0, HEIGHT - y - R)))
    sc.fill(c, (0, y - R, max(0, x - R), R * 2))
    sc.fill(c, (x + R, y - R, max(0, WIDTH - x - R), R * 2))
    sc.blit(im, (x - R, y - R))
    sc.blit(keep, q)


def _dy_share(sp, d):
    """오늘 점수를 글로 복사 (규칙과 캐릭터가 모두에게 같아서 바로 겨룰 수 있음)"""
    s = "유준스타즈 오늘의 모험 %s\n%s · %s\n내 점수 %d점%s" % (sp["day"], BRAWLER_KO_NAME.get(sp["me"], sp["me"]), " + ".join(_DY_RULE[k][0] for k in sp["rules"]), d["best"], " · %d일 연속" % d["row"] if d["row"] > 1 else "")
    try:
        ok = _bk_clip(s)
    except Exception:
        ok = False
    _ui_for_screen().toast("점수를 복사했어요. 친구에게 붙여 넣어 보세요" if ok else "복사가 안 되는 기기예요", (150, 255, 190) if ok else (255, 170, 130))


def _dy_card(screen, sp):
    """시작 전 화면. True 면 시작"""
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    pan = pygame.Rect(WIDTH // 2 - 720, 190, 1440, 640)
    go, back = pygame.Rect(WIDTH // 2 - 230, 870, 460, 120), pygame.Rect(60, 40, 170, 70)
    sh = pygame.Rect(WIDTH // 2 + 260, 880, 330, 100)
    f = _hero(sp["me"], 470) or _v100_face(sp["me"], 300, False)
    while True:
        clk.tick(60)
        d = _dy_rec()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return False
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                return True
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return False
                if go.collidepoint(ev.pos):
                    return True
                if d["best"] and sh.collidepoint(ev.pos):
                    _dy_share(sp, d)
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "dy_b", (52, 54, 66), size=30)
        ui.text(screen, "오늘의 모험", (WIDTH // 2, 40), 80, (255, 214, 110), center=True)
        ui.text(screen, "%s  ·  날마다 바뀌고 누구에게나 똑같아요" % sp["day"], (WIDTH // 2, 136), 28, (206, 214, 240), center=True, bold=False)
        ui.panel(screen, pan)
        screen.blit(f, f.get_rect(midbottom=(pan.x + 270, pan.y + 540)))
        ui.text(screen, BRAWLER_KO_NAME.get(sp["me"], sp["me"]), (pan.x + 270, pan.y + 560), 40, (255, 255, 255), center=True)
        for j, k in enumerate(sp["rules"]):
            r = pygame.Rect(pan.x + 560, pan.y + 50 + j * 132, 820, 114)
            pygame.draw.rect(screen, (34, 40, 78), r, border_radius=26)
            pygame.draw.rect(screen, (255, 170, 70), r, 3, border_radius=26)
            ui.text(screen, _DY_RULE[k][0], (r.x + 32, r.y + 14), 40, (255, 226, 140))
            ui.text(screen, _DY_RULE[k][1], (r.x + 34, r.y + 66), 28, (222, 228, 248), bold=False)
        ks = []
        for q in sp["stage"][2]:
            ks += [k for k in q if k not in ks]
        for j, k in enumerate(ks):
            im = _zb_mob(k, 62 / _ZB_SZ[k], 0, "")
            if im is not None:
                screen.blit(im, im.get_rect(center=(pan.x + 630 + j * 136, pan.y + 390)))
            ui.text(screen, _SV_KIND[k][0], (pan.x + 630 + j * 136, pan.y + 432), 23, (226, 232, 250), center=True)
        ui.text(screen, "오늘 최고 %d점" % d["best"] if d["best"] else "성공하면 별가루 100", (pan.x + 564, pan.y + 500), 38, (255, 232, 150))
        ui.text(screen, "성공 %d번  ·  %d일 연속" % (d["n"], d["row"]), (pan.x + 566, pan.y + 556), 28, (196, 206, 236), bold=False)
        ui.button(screen, go, "다시 하기" if d["best"] else "도전!", "dy_go", (230, 130, 40), size=48)
        if d["best"]:
            ui.button(screen, sh, "점수 자랑하기", "dy_s", (90, 110, 230), size=34)
        ui.draw_toasts(screen)
        _mi_strip(screen)
        pygame.display.flip()


def _dy_run(screen, font, kc):
    while True:
        sp = _dy_spec()
        if not _dy_card(screen, sp):
            return
        a = sp["me"]
        res, tm, low = _av_monster(screen, font, kc, 0, a, sp)
        _bs_music("menu")
        if res == "quit":
            continue
        d = _dy_rec()
        win = res == "win"
        pt = int(max(200, 1000 - 7 * tm) + 500 * low) if win else 0
        first = win and d["last"] != sp["day"]
        if win:
            d["best"] = max(d["best"], pt)
        if first:
            y = _bs_time.strftime("%Y-%m-%d", _bs_time.localtime(_bs_time.time() - 86400))
            d["row"] = d["row"] + 1 if d["last"] == y else 1
            d["last"] = sp["day"]
            d["n"] += 1
            _mi_data()["dust"] += 100
        _ml_gain(a, 40 if win else 12)
        _mi_add("chars", arch=a)
        _mi_add("play")
        if win:
            _mi_add("win")
        _ac_check()
        _pg_save()
        ui = _ui_for_screen()
        ui.toast("성공! %d점%s" % (pt, "  ·  별가루 +100" if first else "") if win else "실패! 다시 해 봐요", (150, 255, 190) if win else (255, 170, 130))
        if first and d["row"] > 1:
            ui.toast("%d일 연속 성공!" % d["row"], (255, 220, 110))


_dy_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _dy_pgclean_prev(s)
    r = s.get("daily") if isinstance(s.get("daily"), dict) else {}
    out["daily"] = {"day": str(r.get("day") or "")[:10], "last": str(r.get("last") or "")[:10], "n": _bk_int(r.get("n"), 0, 99999, 0), "row": _bk_int(r.get("row"), 0, 99999, 0), "best": _bk_int(r.get("best"), 0, 1500, 0)}
    return out
