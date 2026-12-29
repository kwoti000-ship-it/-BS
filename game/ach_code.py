# ======================= V119: 업적 · 칭호 =======================
# 저장: progress.json 의 "ac" = {"n": {세는 값}, "done": [끝낸 업적], "title": 고른 칭호}. 경기 결과에는 영향 없음 (그리기·기록만)
# 온라인에서는 칭호 번호(아래 순서)만 보냄 → 순서를 바꾸지 말고 뒤에만 더할 것
_AC = {
    "kill1": ("첫 사냥", "적을 처음으로 처치", 1, "새내기", 30, "hunter"),
    "kill100": ("백 번의 처치", "적 100명 처치", 100, "사냥꾼", 60, "hunter"),
    "kill1000": ("천 번의 처치", "적 1000명 처치", 1000, "학살자", 200, "exec"),
    "multi3": ("트리플 킬", "한 번에 셋을 연달아 처치", 1, "삼연타", 50, "split"),
    "multi4": ("쿼드라 킬", "넷을 연달아 처치", 1, "무쌍", 90, "blades"),
    "multi5": ("펜타 킬", "다섯을 연달아 처치", 1, "전설의 손", 150, "bolt"),
    "win10": ("열 번의 승리", "10번 이기기", 10, "승리의 맛", 50, "power"),
    "win100": ("백 번의 승리", "100번 이기기", 100, "승부사", 150, "power"),
    "win500": ("오백 번의 승리", "500번 이기기", 500, "정복자", 300, "power"),
    "tower5": ("5층 도착", "도전의 탑 5층 깨기", 5, "등반가", 40, "guard"),
    "tower10": ("10층 도착", "도전의 탑 10층 깨기", 10, "고층 거주자", 80, "guard"),
    "tower15": ("탑 정복", "도전의 탑 15층 깨기", 15, "탑의 주인", 200, "revive"),
    "tower20": ("구름을 넘어", "도전의 탑 20층 깨기", 20, "구름 위", 300, "swift"),
    "raid1": ("첫 레이드", "레이드 보스 처음 쓰러뜨리기", 1, "토벌대", 40, "shield"),
    "raid3": ("보스 수집", "레이드 보스를 세 종류 쓰러뜨리기", 3, "보스 사냥꾼", 100, "shield"),
    "raidh": ("재앙을 넘어", "레이드 어려움을 세 보스에게서 깨기", 3, "재앙의 천적", 300, "giant"),
    "raidfast": ("번개 토벌", "레이드를 60초 안에 깨기", 1, "번개 토벌", 100, "bolt"),
    "coop5": ("둘이서 다섯 번", "친구와 협동 모드에서 5번 이기기", 5, "좋은 친구", 100, "combo"),
    "char20": ("여러 얼굴", "캐릭터 20명 써 보기", 20, "탐험가", 60, "drone"),
    "char60": ("더 많은 얼굴", "캐릭터 60명 써 보기", 60, "수집가", 150, "drone"),
    "charall": ("모두의 주인", "모든 캐릭터 써 보기", 0, "만능", 400, "drone"),
    "lv5": ("손에 익은 캐릭터", "숙련도 5레벨 만들기", 5, "숙련자", 60, "focus"),
    "lv10": ("한 우물", "숙련도 10레벨 만들기", 10, "장인", 250, "focus"),
    "rule20": ("규칙은 없다", "변칙 규칙 경기 20번", 20, "변칙왕", 80, "glass"),
    "goal20": ("골망을 흔들다", "유준볼에서 20골", 20, "골잡이", 80, "swift"),
    "mis30": ("꾸준함", "오늘의 미션 30개 완료", 30, "성실왕", 120, "regen"),
    "clutch": ("벼랑 끝", "내 체력 10% 이하로 경기 이기기", 1, "불굴", 80, "berserk"),
    "perfect": ("무결점", "한 번도 안 쓰러지고 10번 이기기", 10, "불사신", 120, "vital"),
    "keall": ("화려한 마무리", "처치 효과 모두 모으기", 0, "멋쟁이", 150, "burn"),
    "ace": ("폭주", "한 경기에 10명 처치", 1, "폭주 기관차", 120, "haste"),
    "raid5": ("다섯 재앙", "레이드 보스 다섯을 모두 쓰러뜨리기", 5, "재앙 수집가", 200, "shield"),
    "rush": ("쉬지 않고", "보스 러시에서 다섯 보스를 모두 이기기", 5, "러시 마스터", 250, "haste"),
    "surv5": ("버텨라", "서바이벌에서 물결 5번 막기", 5, "생존자", 60, "guard"),
    "surv10": ("끝까지", "서바이벌에서 물결 10번 막기", 10, "최후의 1인", 150, "guard"),
    "surv20": ("혼자서도 군대", "서바이벌에서 물결 20번 막기", 20, "일당백", 400, "blades"),
    "adv": ("모험의 끝", "모험 15단계를 모두 깨기", 15, "모험가", 200, "hunter"),
    "adv45": ("별 수집가", "모험에서 별 45개 모으기", 45, "별을 쥔 자", 400, "focus"),
    "advn": ("악몽의 끝", "모험 악몽 15단계를 모두 깨기", 15, "악몽 사냥꾼", 500, "berserk"),
    "daily7": ("날마다 도전", "오늘의 도전 7번 성공", 7, "도전자", 150, "haste"),
    "im5": ("진짜 최종 보스", "내가 보스에서 다섯 팀 막기", 5, "최종 보스", 200, "vital"),
    "cup1": ("첫 우승", "컵 대회에서 우승하기", 1, "챔피언", 80, "power"),
    "cup5": ("전설의 컵", "다섯 컵을 모두 우승하기", 5, "세계 챔피언", 500, "power"),
}
_AC_ID = list(_AC)


def _ac_data():
    d = _pg_load().get("ac")
    if not isinstance(d, dict):
        d = _pg_load()["ac"] = {}
    for k, v in (("n", {}), ("done", []), ("title", "")):
        if not isinstance(d.get(k), type(v)):
            d[k] = v
    return d


def _ac_need(k):
    if k == "charall":
        return len([a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random")])
    if k == "keall":
        return len(_KE)
    return _AC[k][2]


def _ac_got(k, n=None):
    """지금까지 한 만큼. 이미 저장돼 있던 기록(탑·레이드·숙련도)은 거기서 바로 읽음"""
    if n is None:
        n = _ac_data()["n"]
    P = _pg_load()
    if k.startswith("tower"):
        return int((P.get("tower") or {}).get("best", 0) or 0)
    if k in ("raid1", "raid3", "raid5", "raidh", "raidfast"):
        r = P.get("raid") or {}
        if k == "raid1":
            return int(any(":" in x for x in r))
        if k in ("raid3", "raid5"):
            return len({x.split(":")[0] for x in r if ":" in x} & set(_RD_BOSS))
        if k == "raidh":
            return sum(1 for b in _RD_BOSS if r.get(b + ":hard"))
        return int(any(":" in x and v and v <= 60 for x, v in r.items()))
    if k == "adv":
        return sum(1 for i in range(len(_AV)) if _av_stars(i, False))
    if k == "adv45":
        return _av_total(False)
    if k == "advn":
        return sum(1 for i in range(len(_AV)) if _av_stars(i, True))
    if k == "im5":
        return max([int(_im_rec().get(b, 0) or 0) for b in _RD_BOSS])
    if k == "cup1":
        return _cp_rec()["win"]
    if k == "cup5":
        return _cp_rec()["best"]
    if k == "daily7":
        return int(_dy_rec()["n"])
    if k.startswith("surv"):
        return int((P.get("surv") or {}).get("best", 0) or 0)
    if k == "rush":
        return int((P.get("raid") or {}).get("rs", 0) or 0)
    if k.startswith("char"):
        return len([a for a, v in (P.get("xp") or {}).items() if v > 0 and a in BRAWLER_KO_NAME])
    if k in ("lv5", "lv10"):
        return max([_ml_level(a) for a in (P.get("xp") or {})] or [0])
    if k == "keall":
        return len(_mi_data()["own"])
    return int(n.get({"kill1": "kill", "kill100": "kill", "kill1000": "kill", "win10": "win", "win100": "win", "win500": "win"}.get(k, k), 0))


def _ac_check():
    """새로 끝낸 업적 찾기 → 별가루 · 알림"""
    d = _ac_data()
    new = [k for k in _AC if k not in d["done"] and _ac_got(k, d["n"]) >= _ac_need(k)]
    if not new:
        return
    dust = 0
    for k in new:
        d["done"].append(k)
        dust += _AC[k][4]
    _mi_data()["dust"] += dust
    if len(new) <= 2:
        for k in new:
            _mi_say("업적 달성! %s  ·  칭호 '%s'  ·  별가루 +%d" % (_AC[k][0], _AC[k][3], _AC[k][4]), (255, 206, 92))
    else:
        _mi_say("업적 %d개 달성!  ·  별가루 +%d" % (len(new), dust), (255, 206, 92))
    if not d["title"]:
        d["title"] = new[-1]
    _pg_save()
    _sfx("win", 0.8)


def _ac_add(k, n=1):
    c = _ac_data()["n"]
    c[k] = int(c.get(k, 0)) + n


_ac_mi_prev = _mi_add


def _mi_add(kind, n=1, arch=None):
    before = sum(m["ok"] for m in _mi_data()["list"])
    _ac_mi_prev(kind, n, arch)
    done = sum(m["ok"] for m in _mi_data()["list"]) - before
    if done > 0:
        _ac_add("mis30", done)
    k = {"kill": "kill", "win": "win", "rule": "rule20", "goal": "goal20"}.get(kind)
    if k:
        _ac_add(k, n)
    if kind in ("kill", "win", "rule", "goal", "chars", "tower") or done > 0:
        _ac_check()


_ac_kill_prev = World.on_kill


def _ac_on_kill(self, attacker, victim):
    r = _ac_kill_prev(self, attacker, victim)
    try:
        me = _mi_me(self)
        if me is not None and attacker is me and victim.team != me.team and _tw_main(victim) and victim.archetype != "heist_safe":
            k = self.__dict__.get("_sk", {}).get(id(me), (0,))[0]
            if 3 <= k <= 5:
                _ac_add("multi%d" % k)
                _ac_check()
    except Exception:
        pass
    return r


World.on_kill = _ac_on_kill
_ac_fin_prev = _mi_finish


def _mi_finish(w):
    mt = _mi_team(w)
    if mt is not None:
        s = [v for v in _MI["st"].values() if len(v) > 5 and v[5] is _mi_me(w)] if _MI.get("st") else []
        kills = sum(v[0] for v in (_MI.get("me") or {}).values())
        if kills >= 10:
            _ac_add("ace")
        if w.match_winner == mt:
            me = _mi_me(w)
            if me is not None and me.alive and 0 < me.hp <= me.max_hp * 0.10:
                _ac_add("clutch")
            if s and me is not None and me.alive and not w.is_competitive and not sum(v[3] for v in _MI["st"].values() if v[0] == me.team and v[1] == me.archetype):
                _ac_add("perfect")
            if w.__dict__.get("_co"):
                _ac_add("coop5")
    _ac_fin_prev(w)
    _ac_check()


def _ac_title(k=None):
    """칭호 글자"""
    k = _ac_data()["title"] if k is None else k
    return _AC[k][3] if k in _AC else ""


def _ac_title_no():
    """온라인으로 보내는 칭호 번호 (0 = 없음)"""
    d = _ac_data()
    return _AC_ID.index(d["title"]) + 1 if d["title"] in _AC and d["title"] in d["done"] else 0


def _ac_title_of(no):
    return _AC[_AC_ID[no - 1]][3] if isinstance(no, int) and 0 < no <= len(_AC_ID) else ""


def _ac_tag(sc, text, c, size=26, center=True):
    """칭호 꼬리표"""
    if not text:
        return None
    t = _ui_font_big(size).render(text, True, (60, 38, 6))
    r = pygame.Rect(0, 0, t.get_width() + size, int(size * 1.45))
    if center:
        r.center = c
    else:
        r.midleft = c
    pygame.draw.rect(sc, (122, 78, 16), r.move(0, 3), border_radius=r.h // 2)
    pygame.draw.rect(sc, (255, 210, 96), r, border_radius=r.h // 2)
    pygame.draw.rect(sc, (255, 240, 180), r.inflate(-4, -4), 2, border_radius=r.h // 2)
    sc.blit(t, t.get_rect(center=r.center))
    return r


NETPLAY.TITLE_NO, NETPLAY.TITLE_TAG = _ac_title_no, lambda sc, no, c, size=26, center=True: _ac_tag(sc, _ac_title_of(no), c, size, center)


def _ac_medal(sc, k, c, d, on):
    col = _TW_AUG[_AC[k][5]][4] if on else (86, 92, 124)
    o = _TW_IC.get(("ac", k, d, on))
    if o is None:
        o = GLASSUI.orb(d, col).copy()
        _tw_icon(o, _AC[k][5], (o.get_width() / 2.0, o.get_height() / 2.0), d * 0.36)
        if not on:
            o.set_alpha(130)
        _TW_IC[("ac", k, d, on)] = o
    sc.blit(o, o.get_rect(center=c))


def _ac_screen(screen, font):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    _ac_check()
    back = pygame.Rect(60, 40, 170, 70)
    pv, nx = pygame.Rect(WIDTH // 2 - 230, 960, 150, 76), pygame.Rect(WIDTH // 2 + 80, 960, 150, 76)
    cw, ch = 446, 238
    R = [pygame.Rect(70 + (i % 4) * (cw + 18), 180 + (i // 4) * (ch + 16), cw, ch) for i in range(12)]
    d = _ac_data()
    ks = sorted(_AC, key=lambda k: (k not in d["done"], _AC_ID.index(k)))                   # 끝낸 것 먼저
    pg, pages = 0, (len(ks) + 11) // 12
    while True:
        clk.tick(60)
        now = _bs_time.time()
        L = ks[pg * 12:pg * 12 + 12]
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            mv = 0
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return
                mv = (ev.key == pygame.K_RIGHT) - (ev.key == pygame.K_LEFT)
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return
                mv = nx.collidepoint(ev.pos) - pv.collidepoint(ev.pos)
                for k, r in zip(L, R):
                    if r.collidepoint(ev.pos):
                        if k in d["done"]:
                            d["title"] = "" if d["title"] == k else k
                            _sfx("pick", 0.9)
                            _pg_save()
                        else:
                            ui.toast("끝내면 '%s' 칭호를 받아요" % _AC[k][3])
            if mv and 0 <= pg + mv < pages:
                pg += mv
                _sfx("pick", 0.6)
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "ac_back", (52, 54, 66), size=30)
        ui.text(screen, "업적 · 칭호", (WIDTH // 2, 36), 62, (255, 255, 255), center=True)
        ui.text(screen, "끝낸 업적을 누르면 그 칭호를 달아요. 온라인에서 친구에게도 보여요", (WIDTH // 2, 122), 26, (196, 206, 236), center=True, bold=False)
        ui.text(screen, "%d / %d" % (len(d["done"]), len(_AC)), (WIDTH - 220, 40), 46, (255, 224, 130), center=True)
        for k, r in zip(L, R):
            on, use = k in d["done"], d["title"] == k
            GLASSUI.rect(screen, (92, 74, 40) if use else (40, 52, 112) if on else (26, 31, 62), r, border_radius=26, lip=5, glow=(255, 214, 110) if use else None)
            _ac_medal(screen, k, (r.x + 66, r.y + 74), 92, on)
            ui.text(screen, _AC[k][0], (r.x + 126, r.y + 22), 31, (255, 255, 255) if on else (190, 198, 226))
            f = _ui_font_big(23)
            ln = [""]
            for wd in _AC[k][1].split(" "):
                if f.size((ln[-1] + " " + wd).strip())[0] > cw - 150:
                    ln.append("")
                ln[-1] = (ln[-1] + " " + wd).strip()
            for i, s in enumerate(ln[:2]):
                ui.text(screen, s, (r.x + 126, r.y + 66 + i * 30), 23, (196, 206, 236), bold=False)
            if on:
                _ac_tag(screen, _AC[k][3], (r.x + 28, r.y + 184), 27, center=False)
                ui.text(screen, "사용 중" if use else "", (r.right - 66, r.y + 168), 25, (255, 224, 130), center=True)
            else:
                g, nd = min(_ac_got(k), _ac_need(k)), _ac_need(k)
                GLASSUI.bar(screen, pygame.Rect(r.x + 28, r.y + 158, r.w - 190, 20), g / float(max(1, nd)), (90, 170, 255))
                ui.text(screen, "%d/%d" % (g, nd), (r.right - 86, r.y + 150), 25, (214, 222, 246), center=True)
                _mi_star(screen, r.x + 42, r.y + 206, 11)
                ui.text(screen, "%d  ·  칭호 '%s'" % (_AC[k][4], _AC[k][3]), (r.x + 60, r.y + 192), 23, (255, 232, 150), bold=False)
        if pages > 1:
            ui.button(screen, pv, "◀", "ac_p", (46, 60, 130), size=34, enabled=pg > 0)
            ui.button(screen, nx, "▶", "ac_n", (46, 60, 130), size=34, enabled=pg < pages - 1)
            ui.text(screen, "%d/%d" % (pg + 1, pages), (WIDTH // 2, 978), 34, (255, 255, 255), center=True)
        ui.draw_toasts(screen)
        _mi_strip(screen)
        pygame.display.flip()


_ac_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _ac_pgclean_prev(s)
    a = s.get("ac") if isinstance(s.get("ac"), dict) else {}
    n = a.get("n") if isinstance(a.get("n"), dict) else {}
    dn = [k for k in (a.get("done") if isinstance(a.get("done"), list) else [])[:200] if isinstance(k, str) and k in _AC]
    out["ac"] = {"n": {k: _bk_int(v, 0, 10 ** 7, 0) for k, v in n.items() if k in _AC or k in ("kill", "win")}, "done": list(dict.fromkeys(dn)), "title": a.get("title") if a.get("title") in dn else ""}
    return out
