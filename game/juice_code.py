# ======================= V99: 쿨타임 동안 할 일 · 상황별 음악 · 튜토리얼 =======================
# 1) 평타 적중: 상대 최대 체력의 10%를 깎을 때마다 내 스킬 쿨타임 0.5초 감소 (1초에 최대 0.6초)
# 2) 아슬아슬 회피: 나를 스쳐 지나간 탄 하나마다 쿨타임 0.6초 감소 (0.7초에 한 번)
#    사람·AI 모두 똑같이 적용. 스킬이 도는 동안에도 맞히고 피하는 것이 곧 다음 스킬이 된다.
_JC_HIT, _JC_HIT_CAP, _JC_DODGE, _JC_DODGE_CD = 5.0, 0.6, 0.6, 0.7
_JC_ON = [True]


def _jc_cut(p, sec):
    """돌고 있는 스킬 쿨타임을 sec 초 줄임. 실제로 줄어든 게 있으면 True"""
    t = p.world.time
    ok = False
    for s in {id(x): x for x in (getattr(p, "skill_q", None), getattr(p, "skill_e", None)) if x is not None}.values():
        ra = getattr(s, "ready_at", 0.0)
        if t < ra <= t + float(getattr(s, "cooldown", 8.0) or 8.0) + 0.5:      # 상대가 건 봉인(쿨타임보다 긴 잠금)은 못 줄임
            s.ready_at = max(t, ra - sec)
            ok = True
    return ok


_jc_fire_prev = Player.fire


def _jc_fire(self, t, aim_dir, *a, **k):
    w = self.world
    n0 = len(w.bullets)
    self._jc_in = True
    try:
        return _jc_fire_prev(self, t, aim_dir, *a, **k)
    finally:
        self._jc_in = False
        for b in w.bullets[n0:]:
            if b.owner is self:
                b._ba = True


Player.fire = _jc_fire
_jc_dmg_prev = _v74_dmg


def _v74_dmg(b, p, dmg):
    o = b.owner
    if getattr(b, "_ba", False) or (o is not None and (o.archetype == "sans" or (o.archetype == "hitman" and not getattr(b, "hm_headshot", False)))):      # 이 둘은 평타 탄이 나중에 나옴
        p._jc_b = (b.owner, p.world.time)
    return _jc_dmg_prev(b, p, dmg)


_jc_take_prev = Player.take_damage


def _jc_take(self, dmg, attacker):
    hp0 = self.hp
    if dmg and dmg > 0:
        self._jc_ht = self.world.time                 # 보호막으로 막은 것도 맞은 것 (회피 아님)
    r = _jc_take_prev(self, dmg, attacker)
    try:
        lost = hp0 - self.hp
        if lost > 0:
            w = self.world
            t = w.time
            a = attacker
            if _JC_ON[0] and a is not None and a is not self and getattr(a, "team", self.team) != self.team and self.archetype not in ("heist_safe", "sandbag", "bruiser_turret") and not getattr(self, "is_minion", False) and a.alive:
                lb = getattr(self, "_jc_b", None)
                if getattr(a, "_jc_in", False) or (lb is not None and lb[0] is a and lb[1] == t):
                    b0 = getattr(a, "_jc_bk", (t, _JC_HIT_CAP))                  # 1초에 _JC_HIT_CAP 초까지만 차오르는 통
                    have = min(_JC_HIT_CAP, b0[1] + (t - b0[0]) * _JC_HIT_CAP)
                    use = min(have, _JC_HIT * lost / max(1000.0, self.max_hp))
                    a._jc_bk = (t, have - use)
                    if use > 0.01 and _jc_cut(a, use):
                        a._jc_fl = t
    except Exception:
        pass
    return r


Player.take_damage = _jc_take


def _jc_dodges(w):
    """스쳐 지나간 탄 찾기 (탄 하나당 한 사람 한 번)"""
    t = w.time
    ps = [(p, p.pos.x, p.pos.y, p.radius) for p in w.players
          if p.alive and p.archetype not in ("heist_safe", "sandbag", "bruiser_turret") and t >= getattr(p, "_jc_dt", 0.0) and t - getattr(p, "_jc_ht", -9.0) > 0.12]
    if not ps:
        return
    mg = 200.0 if getattr(w, "_tut", False) else 30.0
    for b in w.bullets:
        if not b.alive or b.owner is None:
            continue
        v = b.vel
        vv = v.x * v.x + v.y * v.y
        if vv < 40000.0:
            continue
        tm = getattr(b.owner, "team", None)
        for p, x, y, r in ps:
            if p.team == tm:
                continue
            dx, dy = x - b.pos.x, y - b.pos.y
            near = r + b.radius + mg                                     # 튜토리얼은 배우는 곳이라 넉넉하게
            d2 = dx * dx + dy * dy
            if d2 > (near + mg) ** 2:
                continue
            al = dx * v.x + dy * v.y
            if al > 0:                                                   # 아직 다가오는 중
                if (dx * v.y - dy * v.x) ** 2 < near * near * vv:
                    b.__dict__.setdefault("_dg", {})[id(p)] = 1
                continue
            g = getattr(b, "_dg", None)
            if not g or g.get(id(p)) != 1:
                continue
            g[id(p)] = 2
            if p.vel.x * p.vel.x + p.vel.y * p.vel.y < 1600.0 or t < getattr(p, "_jc_dt", 0.0) or t - getattr(p, "_jc_ht", -9.0) < 0.12:
                continue
            p._jc_dt = t + _JC_DODGE_CD
            p._jc_n = getattr(p, "_jc_n", 0) + 1
            if (_jc_cut(p, _JC_DODGE) or getattr(w, "_tut", False)) and p is w.__dict__.get("_jc_me"):
                w.damage_texts.append([p.pos.copy() + vec2(0, -30), "회피! 쿨타임 -0.6초", (130, 255, 220), 0.7])
                _sfx("dodge", 0.9)


_jc_up_prev = World.update


def _jc_update(self, dt):
    r = _jc_up_prev(self, dt)
    if self.state == "playing" and _JC_ON[0]:
        try:
            _jc_dodges(self)
        except Exception:
            pass
    return r


World.update = _jc_update


# ---- 상황별 음악 (전투 · 유준볼 · 막판) ----
def _jc_track(w):
    yb = getattr(w, "yb", None) if _yb_on(w) else None
    if w.state == "playing" and not getattr(w, "is_training", False):
        left = float(getattr(w, "remaining", 99.0) or 0.0)
        cd = getattr(w, "gem_countdown_active", False)
        hot = max([0.0] + [float(v) for v in getattr(w, "hotzone_progress", {}).values()]) if getattr(w, "mode", "") == "hotzone" else 0.0
        if (yb is not None and (yb["ot"] or yb["clock"] < 25)) or cd or hot >= 80 or (yb is None and getattr(w, "mode", "") in ("gemgrab", "hotzone", "heist") and 0 < left < 20):
            return "clutch"
        w._jc_tr = "ball" if yb is not None else "battle"
    return w.__dict__.get("_jc_tr", "ball" if yb is not None else "battle") if w.state == "playing" else None


_jc_draw_prev = World.draw


def _jc_draw(self, *a, **k):
    try:
        self._jc_me = self._find_me()
        now = _bs_time.time()
        if TOUCHUI.in_match and now >= self.__dict__.get("_jc_mt", 0.0):
            self._jc_mt = now + 0.5
            tr = _jc_track(self)
            if tr is not None and tr != _MUSIC[0] and now >= self.__dict__.get("_jc_mh", 0.0):
                self._jc_mh = now + 5.0                                       # 자주 바뀌어 정신없지 않게
                _bs_music(tr)
    except Exception:
        pass
    return _jc_draw_prev(self, *a, **k)


World.draw = _jc_draw
if NETPLAY is not None:
    NETPLAY._G["sfx"] = _sfx

# ---- 유준볼 소리 ----
_jc_shoot_prev, _jc_score_prev, _jc_kick_prev = _yb_shoot, _yb_score, _yb_kickoff


def _yb_shoot(w, p, d, power=1.0):
    r = _jc_shoot_prev(w, p, d, power)
    _sfx("kick", 1.0, p.pos, w)
    return r


def _yb_score(w, team):
    r = _jc_score_prev(w, team)
    _sfx("goal", 1.0)
    return r


def _yb_kickoff(w):
    r = _jc_kick_prev(w)
    _sfx("whistle", 0.8)
    return r


# ======================= 튜토리얼 =======================
_TUT_PATH = os.path.join(os.path.dirname(_BS_SET_PATH), "tutorial.json")


def _tut_state(v=None):
    try:
        if v is None:
            with open(_TUT_PATH, encoding="utf-8") as f:
                return _sj.load(f)
        with open(_TUT_PATH, "w", encoding="utf-8") as f:
            _sj.dump(v, f)
    except Exception:
        pass
    return {} if v is None else v


def _tut_steps(touch):
    """(제목, 설명, 목표 수, 지금까지 한 수를 세는 함수)"""
    def moved(s):
        return min(1.0, s["dist"] / 420.0)
    return [
        ("움직이기", "왼쪽 조이스틱을 끌어서 움직여 보세요" if touch else "WASD 로 움직여 보세요", 1, moved, "move"),
        ("평타: 자동 조준", "공격 버튼을 톡 누르면 가까운 적을 자동으로 노려요" if touch else "스페이스를 누르면 가까운 적을 자동으로 노려요", 3, lambda s: s["auto_hit"], "atk"),
        ("평타: 직접 조준", "공격 버튼을 누른 채 끌어서 맞혀 보세요" if touch else "마우스로 겨누고 왼쪽 클릭으로 맞혀 보세요", 3, lambda s: s["man_hit"], "atk"),
        ("스킬: 자동 조준", "Q 버튼을 톡 누르면 바로 나가요" if touch else "Q 를 짧게 누르면 바로 나가요", 1, lambda s: s["q_auto"], "q"),
        ("스킬: 보고 쏘기", "E 버튼을 끌면 범위가 보여요. 놓으면 발동, 가운데로 되돌리면 취소" if touch else "E 를 꾹 누르면 범위가 보여요. 떼면 발동, 우클릭은 취소", 1, lambda s: s["e_man"], "e"),
        ("아슬아슬 회피", "날아오는 탄을 옆으로 피하세요. 스치듯 피하면 스킬 쿨타임이 줄어요", 3, lambda s: s["dodge"], "move"),
        ("이동기", "F 버튼으로 순간 이동해 보세요" if touch else "F 로 순간 이동해 보세요 (움직이는 방향)", 1, lambda s: s["blink"], "f"),
        ("유준볼: 조준 슛", "공을 들면 슛 버튼만 남아요. 끌어서 길을 보고 놓아서 골을 넣으세요" if touch else "공을 들면 왼쪽 클릭이 슛이에요. 꾹 눌러 길을 보고 떼서 골을 넣으세요", 1, lambda s: s["goal"], "atk"),
    ]


def _tut_panel(screen, i, n, title, text, prog, need, done_k):
    W, H = screen.get_size()
    f1, f2, f3 = _ui_font_big(38), _ui_font_big(26), _ui_font_big(22)
    t2 = f2.render(text, True, (226, 222, 255))
    w = max(760, t2.get_width() + 80)
    r = pygame.Rect(0, 0, min(W - 60, w), 148)
    r.midtop = (W // 2, 92)
    screen.blit(GLASSUI.slab(r.w, r.h, (46, 150, 96) if done_k else (52, 46, 128), 236, 34, 4), r.topleft)
    head = f3.render("튜토리얼 %d/%d" % (i + 1, n), True, (190, 182, 240) if not done_k else (210, 255, 226))
    screen.blit(head, (r.x + 34, r.y + 14))
    screen.blit(f1.render("좋아요!" if done_k else title, True, (255, 255, 255)), (r.x + 34, r.y + 38))
    if t2.get_width() > r.w - 68:
        t2 = pygame.transform.smoothscale(t2, (r.w - 68, t2.get_height() * (r.w - 68) // t2.get_width()))
    screen.blit(t2, (r.x + 34, r.y + 94))
    x = r.right - 40
    for k in range(int(need) - 1, -1, -1):                                  # 목표 점
        c = (x - 12, r.y + 58)
        pygame.draw.circle(screen, (24, 20, 60), c, 15)
        if done_k or prog >= k + 1:
            pygame.draw.circle(screen, (255, 222, 110), c, 12)
        elif prog > k:
            pygame.draw.arc(screen, (255, 222, 110), (c[0] - 12, c[1] - 12, 24, 24), math.pi / 2 - math.tau * (prog - k), math.pi / 2, 5)
        x -= 40


def _tut_target(w, h, pos):
    """안 움직이는 연습 상대"""
    e = w.create_player("연습 상대", 1, vec2(pos), "tank", is_human=False)
    e.update_ai = lambda dt: None
    e.max_hp = e.hp = 4000.0
    return e


def run_tutorial(screen, font, key_config=None):
    """조작을 하나씩 직접 해 보는 튜토리얼. 끝까지 하면 True"""
    touch = bool(TOUCHUI.ANDROID or TOUCHUI.OVERLAY)
    steps = _tut_steps(touch)
    clk = pygame.time.Clock()
    S = dict(dist=0.0, auto_hit=0, man_hit=0, q_auto=0, e_man=0, dodge=0, blink=0, goal=0)

    def make(ball):
        globals()["_BOSS_NEXT"] = False
        lo = {0: [random_loadout_for_brawler("ranger")], 1: [random_loadout_for_brawler("tank")]}
        w = World(screen, font, mode="yujunball" if ball else "knockout", two_players=False, practice_pair=None, competitive_lineups=(["ranger"], ["tank"]),
                  competitive_loadouts=lo, key_config=key_config or load_key_config(), is_3p=False, is_training=False, training_brawler=None)
        w.grid = GridMap(mode="yujunball" if ball else "knockout", map_data=MAP_DATA_DICT["yujunball"][0][1] if ball else generate_empty_map())
        _bs_relocate(w)
        w._tut = True
        w.is_duel_mode = False
        w.gas_start = 1e9
        h = w.human
        h.pos = vec2(WIDTH * (0.62 if ball else 0.36), HEIGHT / 2)
        if ball:
            w.players[:] = [h]
            e = None
        else:
            e = _tut_target(w, h, vec2(WIDTH * 0.62, HEIGHT / 2))
            w.players[:] = [h, e]
        w.powerups = [] if hasattr(w, "powerups") else None
        return w, h, e

    w, h, e = make(False)
    TOUCHUI.in_match = True
    _bs_music("battle")
    i, ok_at, shot_at, last_pos, nf, bl = 0, None, 0.0, vec2(h.pos), h.next_fire, h.blink_ready_at
    done = False
    try:
        while True:
            dt = min(0.05, clk.tick(FPS) / 1000.0)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return False
            hp0 = e.hp if e is not None else 0.0
            kind = steps[i][4]
            n = max(1, min(4, int(dt * 60.0 + 0.5)))
            for _ in range(n):
                h.hp = h.max_hp
                h.alive = True
                w.time_in_round = min(w.time_in_round, 5.0)
                w.remaining = 99.0
                w.next_powerup_time = 1e9
                if e is None and w.yb is not None:
                    w.yb["clock"] = 99.0
                    if w.yb["phase"] == "goal" and ok_at is None:
                        S["goal"] = 1
                    if w.yb["phase"] == "play" and w.yb["own"] is None and w.yb["vel"].length_squared() < 4 and w.time > 1.0:      # 빗나가면 공을 다시 줌
                        w.yb["pos"] = vec2(h.pos)
                        w.yb["lockt"] = -9.0
                w.update(dt / n)
                w.state = "playing" if w.state in ("round_over", "match_over") else w.state
            S["dist"] += (h.pos - last_pos).length()
            last_pos = vec2(h.pos)
            if e is not None:
                if e.hp < hp0 - 1:
                    if getattr(h, "_fcode", 0) == 1:
                        S["auto_hit"] += 1
                    elif getattr(h, "_fcode", 0) >= 2:
                        S["man_hit"] += 1
                e.hp, e.alive = e.max_hp, True
                e.pos = vec2(WIDTH * 0.62, HEIGHT / 2)
                c = getattr(h, "_ccode", None)
                if c is not None:
                    h._ccode = None
                    if c[0] == 0:
                        S["q_auto"] += 1
                    elif c[1] & 255 >= 2:
                        S["e_man"] += 1
                if i == 5 and ok_at is None and w.time >= shot_at:                    # 피하기 연습용 느린 탄
                    shot_at = w.time + 1.25
                    d = h.pos - e.pos
                    if d.length_squared() > 1:
                        d = d.normalize()
                        b = Bullet(e, e.pos + d * 40, d * 430, 60, radius=11, life=4.0, max_dist=1600)
                        b.bypass_terrain = True                               # 벽 옆에서 피해도 인정되게
                        w.bullets.append(b)
                S["dodge"] = getattr(h, "_jc_n", 0) if i >= 5 else 0
                if i < 5:
                    h._jc_n = 0
                if h.blink_ready_at > bl + 0.5:
                    if i == 6:
                        S["blink"] = 1
                    bl = h.blink_ready_at
                if i == 6 and not S["blink"] and h.blink_ready_at > w.time + 1.0:
                    h.blink_ready_at = bl = w.time
                for s in (h.skill_q, h.skill_e):                                     # 연습 중엔 금방 다시 쓸 수 있게
                    s.ready_at = min(s.ready_at, w.time + 1.2)
            screen.fill((0, 0, 0))
            w.draw()
            title, text, need, cnt, _k = steps[i]
            prog = float(cnt(S))
            now = _bs_time.time()
            if ok_at is None and prog >= need:
                ok_at = now
                _sfx("step_ok", 1.0)
            _tut_panel(screen, i, len(steps), title, text, prog, need, ok_at is not None)
            _tut_point(screen, kind if ok_at is None else None, now, touch)
            pygame.display.flip()
            if ok_at is not None and now - ok_at > (1.9 if i == len(steps) - 1 else 1.0):
                ok_at = None
                i += 1
                if i >= len(steps):
                    done = True
                    return True
                if i == len(steps) - 1:
                    w, h, e = make(True)
                    last_pos = vec2(h.pos)
                    h._fcode = 0
                    w.update(1 / 60.0)
                    w.players[:] = [h]
                    w.yb["pos"] = vec2(h.pos)
                    _bs_music("ball")
                h._fcode = 0
                h._ccode = None
                S.update(q_auto=0 if i <= 3 else 1, e_man=0 if i <= 4 else 1, auto_hit=S["auto_hit"] if i > 1 else 0, man_hit=0 if i == 2 else S["man_hit"])
    finally:
        TOUCHUI.ball_mode(False)
        TOUCHUI.in_match = False
        _tut_state({"done": bool(done), "seen": True})
        _bs_music("menu")


def _tut_point(screen, kind, now, touch):
    """지금 눌러야 할 버튼을 깜빡이는 고리로 가리킴"""
    if not touch or kind is None:
        return
    if kind == "move":
        c, r = TOUCHUI.JOY_HOME, TOUCHUI.JOY_R
    else:
        b = TOUCHUI.BUTTONS[kind]
        c, r = (b[0], b[1]), b[2]
    k = (now * 1.4) % 1.0
    pygame.draw.circle(screen, (255, 226, 120), (int(c[0]), int(c[1])), int(r + 10 + 34 * k), max(1, int(8 * (1 - k))))


def _tut_offer(screen, font, key_config=None):
    """처음 켰을 때 한 번만 물어봄"""
    if os.environ.get("SDL_VIDEODRIVER") == "dummy" or _tut_state().get("seen"):
        return
    try:
        import rating as _r
        if _r.load().get("games", 0) > 0:
            _tut_state({"seen": True})
            return
    except Exception:
        pass
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    p = pygame.Rect(0, 0, 820, 340)
    p.center = (WIDTH // 2, HEIGHT // 2)
    a, b = pygame.Rect(p.x + 50, p.bottom - 124, 345, 84), pygame.Rect(p.right - 395, p.bottom - 124, 345, 84)
    while True:
        clk.tick(60)
        go = None
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                go = ev.key == pygame.K_RETURN
            if ev.type == pygame.MOUSEBUTTONDOWN:
                go = True if a.collidepoint(ev.pos) else False if b.collidepoint(ev.pos) else None
        screen.blit(GLASSUI.backdrop(WIDTH, HEIGHT), (0, 0))
        screen.blit(GLASSUI.slab(p.w, p.h, (52, 46, 128), 240, 40, 6), p.topleft)
        ui.text(screen, "처음 오셨나요?", (p.centerx, p.y + 44), 48, (255, 255, 255), center=True)
        ui.text(screen, "조작을 1~2분 동안 하나씩 해 볼 수 있어요.", (p.centerx, p.y + 112), 26, (214, 208, 250), center=True, bold=False)
        ui.text(screen, "메뉴에서 언제든 다시 할 수 있어요.", (p.centerx, p.y + 148), 26, (214, 208, 250), center=True, bold=False)
        for r, col, lab in ((a, (70, 190, 120), "튜토리얼 시작"), (b, (92, 88, 150), "바로 시작")):
            GLASSUI.button(screen, r, col, lip=5)
            ui.text(screen, lab, (r.centerx, r.centery - 18), 32, (255, 255, 255), center=True)
        pygame.display.flip()
        if go is not None:
            _tut_state({"seen": True})
            if go:
                run_tutorial(screen, font, key_config)
            return
